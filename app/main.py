"""HTTP service: POST /api/chat answers one underwriter message about the published port risk."""

import hmac
import logging
import os
import threading
import time
import uuid
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from datetime import date

import anthropic
from fastapi import Body, FastAPI, Request
from fastapi.responses import JSONResponse

from . import tracing
from .agent import run_turn
from .published import ForecastUnavailable
from .tools import resolve_risk, risk_index, route_risk

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("q-risk-agent")

NOT_COVERED = "We don't cover that yet. If you'd like to request coverage, please email fred@quotient.social."
MAX_CHARS = 2000
MAX_TURNS = 12
TTL_S = 2 * 3600
RATE_PER_IP = int(os.environ.get("RATE_PER_IP", "60"))
RATE_WINDOW_S = int(os.environ.get("RATE_WINDOW_S", "600"))
DAILY_LIMIT = int(os.environ.get("DAILY_LIMIT", "3000"))

_lock = threading.Lock()
_last_read: dict[str, str] = {}
_store: dict[str, dict] = {}
_hits: dict[str, deque] = defaultdict(deque)
_daily = {"day": date.today().isoformat(), "count": 0}


@asynccontextmanager
async def lifespan(app):
    yield
    tracing.close()


app = FastAPI(title="q-risk-agent", lifespan=lifespan)


def _error(status: int, message: str) -> JSONResponse:
    return JSONResponse({"error": message}, status_code=status)


def _trusted(request: Request) -> bool:
    secret = os.environ.get("QRISK_AGENT_SECRET", "")
    sent = request.headers.get("x-qrisk-secret", "")
    return bool(secret) and hmac.compare_digest(secret.encode(), sent.encode())


def _client_ip(request: Request) -> str:
    fwd = request.headers.get("x-forwarded-for", "")
    return fwd.split(",")[0].strip() if fwd else (request.client.host if request.client else "unknown")


def _limited(ip: str, trusted: bool) -> str | None:
    now = time.time()
    with _lock:
        today = date.today().isoformat()
        if _daily["day"] != today:
            _daily.update(day=today, count=0)
        if _daily["count"] >= DAILY_LIMIT:
            return "The chat has reached today's limit. Please try again tomorrow."
        if not trusted:
            q = _hits[ip]
            while q and now - q[0] > RATE_WINDOW_S:
                q.popleft()
            if len(q) >= RATE_PER_IP:
                return "Too many messages. Please wait a few minutes and try again."
            q.append(now)
        _daily["count"] += 1
        for cid in [c for c, v in _store.items() if now - v["t"] > TTL_S]:
            del _store[cid]
    return None


def _read_message(body: dict) -> tuple[str, list[dict] | None]:
    for key in ("message", "input", "question", "query", "prompt"):
        v = body.get(key)
        if isinstance(v, str) and v.strip():
            return v.strip(), None
    msgs = body.get("messages")
    if isinstance(msgs, list) and msgs:
        clean = [
            {"role": m["role"], "content": m["content"]}
            for m in msgs
            if isinstance(m, dict) and m.get("role") in ("user", "assistant") and isinstance(m.get("content"), str)
        ]
        if clean and clean[-1]["role"] == "user":
            return clean[-1]["content"].strip(), clean[:-1]
    return "", None


@app.get("/")
@app.get("/health")
def health():
    return {"ok": True, "agent_id": tracing.agent_id(),
            "risks": [{"risk_id": r["risk_id"], "name": r["name"], "as_of": _last_read.get(r["risk_id"])} for r in risk_index()]}


@app.post("/api/chat")
def chat(request: Request, body: dict = Body(default_factory=dict)):
    message, given_history = _read_message(body)
    if not message:
        return _error(400, "Send a message in the 'message' field.")
    if len(message) > MAX_CHARS:
        return _error(400, f"Messages are limited to {MAX_CHARS} characters.")
    conversation_id = str(body.get("conversation_id") or body.get("session_id") or uuid.uuid4().hex)[:128]
    explicit = body.get("risk_id") or body.get("risk")
    if explicit:
        risk_id = resolve_risk(explicit)
        if risk_id is None:
            return _error(400, NOT_COVERED)
    else:
        # No risk named by the caller (e.g. a test harness): answer about the covered risk the question names.
        with _lock:
            previous = _store.get(f"route:{conversation_id}", {}).get("risk")
        earlier = [m["content"] for m in (given_history or []) if m["role"] == "user"]
        risk_id = route_risk(message, earlier, previous)

    blocked = _limited(_client_ip(request), _trusted(request))
    if blocked:
        return _error(429, blocked)

    with _lock:
        stored = list(_store.get(f"{risk_id}:{conversation_id}", {}).get("history", []))
    history = given_history if given_history is not None else stored
    history = history[-2 * MAX_TURNS :]

    try:
        result = run_turn(history, message, conversation_id, risk_id)
    except ForecastUnavailable:
        log.exception("published forecast read failed for %s", risk_id)
        return _error(503, "The published forecast is unavailable right now. Please try again.")
    except anthropic.APIError:
        log.exception("model call failed")
        return _error(502, "The model is unavailable right now. Please try again.")
    except Exception:
        log.exception("chat turn failed")
        return _error(500, "Something went wrong answering that. Please try again.")

    with _lock:
        _last_read[risk_id] = result["as_of"]
        _store[f"{risk_id}:{conversation_id}"] = {
            "history": (history + [{"role": "user", "content": message}, {"role": "assistant", "content": result["answer"]}])[
                -2 * MAX_TURNS :
            ],
            "t": time.time(),
        }
        _store[f"route:{conversation_id}"] = {"risk": risk_id, "t": time.time()}

    return {
        "answer": result["answer"],
        "conversation_id": conversation_id,
        "trace_id": result["trace_id"],
        "agent_id": tracing.agent_id(),
        "as_of": result["as_of"],
        "risk_id": risk_id,
        "steps": result["steps"],
        "latency_ms": result["latency_ms"],
    }
