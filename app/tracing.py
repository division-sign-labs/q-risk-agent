"""PRISM tracing. One trace and one trajectory per chat turn, grouped by conversation_id.

Tracing is off when PRISMTRACE_API_KEY is unset, and a tracing failure never breaks a reply.
"""

import logging
import os

log = logging.getLogger("q-risk-agent.tracing")

AGENT_NAME = "q-risk-agent"
_pt = None


def agent_id() -> str:
    version = os.environ.get("AGENT_VERSION") or os.environ.get("RENDER_GIT_COMMIT", "local")[:7]
    return f"{AGENT_NAME}@{version}"


def client():
    global _pt
    if _pt is None and os.environ.get("PRISMTRACE_API_KEY"):
        try:
            from prismtrace import FailMode, PRISMtrace

            _pt = PRISMtrace(
                api_key=os.environ["PRISMTRACE_API_KEY"],
                host=os.environ.get("PRISMTRACE_HOST", "https://prism-api-prod.up.railway.app"),
                project_id=os.environ.get("PRISMTRACE_PROJECT_ID", "05f9226a-38c5-400a-817d-4707a7a0eb62"),
                fail_mode=FailMode.OPEN,
            )
        except Exception:
            log.exception("PRISM client failed to start; tracing off")
    return _pt


def record_turn(*, conversation_id, trace_id, model, input_messages, answer, latency_ms,
                tokens_in, tokens_out, steps, as_of, rounds, status="success", risk_id=None):
    pt = client()
    if pt is None:
        return
    try:
        import prismtrace

        with prismtrace.session(conversation_id):
            pt.trace_llm(
                model=model,
                input_messages=input_messages,
                output=answer,
                latency_ms=latency_ms,
                token_count_input=tokens_in,
                token_count_output=tokens_out,
                trace_id=trace_id,
                agent_id=agent_id(),
                agent_name=AGENT_NAME,
                session_id=conversation_id,
                metadata={"risk_id": risk_id, "as_of": as_of, "rounds": rounds, "tools": [s["tool"] for s in steps]},
            )
            pt.submit_trajectory(
                steps
                + [{"step_type": "final_answer", "label": "answer", "output_summary": answer[:500]}],
                agent_name=AGENT_NAME,
                agent_id=agent_id(),
                conversation_id=conversation_id,
                request_id=trace_id,
                model=model,
                final_status=status,
                async_send=True,
            )
    except Exception:
        log.exception("PRISM trace failed")


def close():
    if _pt is not None:
        try:
            _pt.close()
        except Exception:
            log.exception("PRISM close failed")
