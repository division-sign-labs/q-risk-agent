# q-risk-agent

Chat service that answers underwriters' questions about Quotient's published port-risk forecast
(x-risk risk `cyber-attack-port-shutdowns`). FastAPI on Render; Claude Opus 5.5 tool loop.

- The system prompt is `prompts/system.md`. Fixes from PRISM's Test your AI go there, one PR each,
  through Merget's queue. Add each fixed failure to `tests/cases/`.
- The agent reads only `data/port-risk.json`, built by `scripts/build_snapshot.py` from x-risk's
  published packages with an allowlist. Never add fields the public risk page hides.
- `kb/port-risk.md` is the same snapshot for PRISM's Knowledge Base. Rebuild both together.
- Run `pytest -q` before opening a PR.

## PRISM tracing (do not remove)

This project sends traces to PRISM. Env vars: `PRISMTRACE_API_KEY`,
`PRISMTRACE_PROJECT_ID`, `PRISMTRACE_HOST`.

Tracing is currently wired at: app/tracing.py (client, record_turn), app/agent.py (run_turn calls record_turn once per chat turn, with every tool step)

**Standing rule.** Whenever you add or change an agent, chain, graph, tool,
retriever, or any entry point that calls a model, wire it to PRISM before you
finish. Unwired code is invisible in the dashboard. If you are unsure whether
something is covered, assume it is not and wire it.
