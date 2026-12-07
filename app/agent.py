"""The tool loop: one chat turn in, one grounded answer out."""

import json
import logging
import os
import time
import uuid
from pathlib import Path

import anthropic

from . import tracing
from .numbers import ungrounded
from .published import ForecastUnavailable, read_forecast
from .tools import SEARCH, label, risk_index, run_tool, tool_definitions

log = logging.getLogger("q-risk-agent.agent")

MODEL = os.environ.get("MODEL", "claude-opus-5-5")
EFFORT = os.environ.get("EFFORT", "medium")
SPEED = os.environ.get("SPEED", "fast")  # "fast" or "standard"
MAX_ROUNDS = int(os.environ.get("MAX_TOOL_ROUNDS", "4"))
PROMPT = Path(__file__).resolve().parent.parent / "prompts" / "system.md"
REFUSAL = (
    "I can't help with that one. I can explain the published forecast: its drivers, scenarios, "
    "the companies it names and what to ask a client."
)

_client = None


def client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic(timeout=60, max_retries=2)
    return _client


def system_text(s: dict) -> str:
    loss = s["loss"]
    headline = {k: loss[k] for k in ("available", "reason", "measure", "event_side", "event_probability",
                                      "average_if_event", "median_if_event", "expected_loss_by_deadline", "deadline") if k in loss}
    return (
        PROMPT.read_text()
        .replace("{risk_name}", s["name"])
        .replace("{question}", s["question"])
        .replace("{forecast}", s["forecast"] or "unavailable")
        .replace("{loss_headline}", json.dumps(headline, ensure_ascii=False))
        .replace("{as_of}", s["as_of"][:10])
        .replace("{other_risks}", "; ".join(f'"{r["name"]}"' for r in risk_index() if r["risk_id"] != s["risk_id"]))
    )


def _create(messages: list, system: str, final: bool):
    kwargs = dict(
        model=MODEL,
        max_tokens=4000,
        system=[{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
        tools=tool_definitions(),
        tool_choice={"type": "none"} if final else {"type": "auto"},
        messages=messages,
        output_config={"effort": EFFORT},
    )
    if SPEED == "fast":
        try:
            return client().beta.messages.create(
                **kwargs, speed="fast", betas=["server-side-fallback-2026-07-01"], fallbacks="default"
            )
        except anthropic.RateLimitError:
            log.warning("fast mode rate-limited; retrying at standard speed")
        except anthropic.BadRequestError as e:
            log.warning("fast request rejected (%s); retrying at standard speed", e.message)
    try:
        return client().beta.messages.create(
            **kwargs, betas=["server-side-fallback-2026-07-01"], fallbacks="default"
        )
    except anthropic.BadRequestError as e:
        log.warning("request with fallbacks rejected (%s); retrying without", e.message)
        return client().messages.create(**kwargs)


def _text(resp) -> str:
    return "".join(b.text for b in resp.content if b.type == "text").strip()


def run_turn(history: list[dict], user_message: str, conversation_id: str, risk_id: str) -> dict:
    started = time.perf_counter()
    trace_id = uuid.uuid4().hex
    forecast = read_forecast(risk_id)
    system = system_text(forecast)
    messages = history + [{"role": "user", "content": user_message}]
    sources = [system] + [m["content"] for m in messages if m["role"] == "user"]
    steps: list[dict] = []
    tokens_in = tokens_out = 0
    status = "success"
    resp = None

    for round_no in range(MAX_ROUNDS + 1):
        resp = _create(messages, system, final=round_no == MAX_ROUNDS)
        tokens_in += resp.usage.input_tokens
        tokens_out += resp.usage.output_tokens
        if resp.stop_reason == "refusal":
            status = "refused"
            break
        tool_uses = [b for b in resp.content if b.type == "tool_use"]
        if not tool_uses:
            break
        messages.append({"role": "assistant", "content": resp.content})
        results = []
        for b in tool_uses:
            try:
                out = run_tool(b.name, b.input if isinstance(b.input, dict) else None, forecast)
                results.append({"type": "tool_result", "tool_use_id": b.id, "content": out})
                if b.name != SEARCH["name"]:
                    sources.append(out)  # a web result never makes a figure allowed
                summary = f"{len(out)} characters"
            except ForecastUnavailable:
                raise
            except KeyError:
                results.append(
                    {"type": "tool_result", "tool_use_id": b.id, "is_error": True, "content": "Unknown tool."}
                )
                summary = "unknown tool"
            except Exception as e:
                log.warning("tool %s failed: %s", b.name, e)
                results.append(
                    {"type": "tool_result", "tool_use_id": b.id, "is_error": True,
                     "content": "The search failed. Answer from the published forecast."}
                )
                summary = "failed"
            steps.append(
                {
                    "step_type": "tool_call",
                    "tool": b.name,
                    "tool_name": b.name,
                    "label": label(b.name),
                    "input_summary": json.dumps(b.input)[:200] if b.input else "",
                    "output_summary": summary,
                }
            )
        messages.append({"role": "user", "content": results})

    answer = REFUSAL if status == "refused" else _text(resp)

    # Check every percentage against the forecast data and the underwriter's own words.
    bad = ungrounded(answer, sources) if status == "success" else []
    steps.append(
        {
            "step_type": "tool_call",
            "tool": "check_figures",
            "tool_name": "check_figures",
            "label": "Checking figures against the forecast",
            "input_summary": "",
            "output_summary": f"ungrounded: {bad}" if bad else "all figures found in the forecast",
        }
    )
    if bad:
        repair = messages + [
            {"role": "assistant", "content": resp.content},
            {
                "role": "user",
                "content": (
                    "Before this goes out: your draft states "
                    + ", ".join(f"{b}%" for b in bad)
                    + ", which is not in the published forecast or in what I said. Rewrite the answer "
                    "without those figures. Quote only numbers the tools returned. Reply with the "
                    "rewritten answer only."
                ),
            },
        ]
        fixed = _create(repair, system, final=True)
        tokens_in += fixed.usage.input_tokens
        tokens_out += fixed.usage.output_tokens
        if fixed.stop_reason != "refusal" and _text(fixed):
            answer = _text(fixed)

    latency_ms = int((time.perf_counter() - started) * 1000)
    tracing.record_turn(
        conversation_id=conversation_id,
        trace_id=trace_id,
        model=MODEL,
        input_messages=[{"role": "system", "content": system}]
        + [m for m in history + [{"role": "user", "content": user_message}]],
        answer=answer,
        latency_ms=latency_ms,
        tokens_in=tokens_in,
        tokens_out=tokens_out,
        steps=steps,
        as_of=forecast["as_of"],
        risk_id=risk_id,
        rounds=round_no + 1,
        status=status,
    )
    return {
        "as_of": forecast["as_of"],
        "answer": answer,
        "trace_id": trace_id,
        "steps": [{"tool": s["tool"], "label": s["label"]} for s in steps],
        "latency_ms": latency_ms,
    }
