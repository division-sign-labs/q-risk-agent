# q-risk-agent

Chat service that answers underwriters' questions about Quotient's published risk forecasts:
the three risks on the x-risk home page (`cyber-attack-port-shutdowns`, `satellite-reentry-suit`,
`debris-launch-pause`). FastAPI on Render; Claude Opus 5.5 tool loop.

- The system prompt is `prompts/system.md`. Fixes from PRISM's Test your AI go there, one PR each,
  through Merget's queue. Add each fixed failure to `tests/cases/`.
- Chat reads the current public risk view from x-risk once per turn. The snapshot builder keeps
  offline copies for the PRISM Knowledge Base. Never add fields the public risk page hides.
  `CHAT_RISKS` in that script is the list of risks chat answers about; keep it equal to the
  home page.
- `kb/<risk_id>.md` is the same snapshot for PRISM's Knowledge Base (`kb/port-risk.md` is the port
  risk). Rebuild data and kb together.
- Run `pytest -q` before opening a PR.

## PRISM tracing (do not remove)

This project sends traces to PRISM. Env vars: `PRISMTRACE_API_KEY`,
`PRISMTRACE_PROJECT_ID`, `PRISMTRACE_HOST`.

Tracing is currently wired at: app/tracing.py (client, record_turn), app/agent.py (run_turn calls record_turn once per chat turn, with every tool step)

**Standing rule.** Whenever you add or change an agent, chain, graph, tool,
retriever, or any entry point that calls a model, wire it to PRISM before you
finish. Unwired code is invisible in the dashboard. If you are unsure whether
something is covered, assume it is not and wire it.
