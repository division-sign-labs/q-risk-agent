# q-risk-agent

A chat API that answers underwriters' questions about Quotient's published risk forecasts. It
covers the three risks on the x-risk home page and answers only from the published forecast, what
the underwriter says in the conversation, and (for recent news) a web search it labels as such.

- Service: `https://q-risk-agent.onrender.com`
- Through the x-risk app: `https://quo-risk.vercel.app/api/chat` (the chat panel on each risk page)
- Model: Claude Opus 5.5 (effort medium, fast mode), in a tool loop. Most answers take 3 to 15 s.
- Every turn is traced in PRISM.

Agents: read [SKILL.md](SKILL.md) for a short how-to.

## Quick start

```bash
curl -s https://q-risk-agent.onrender.com/api/chat \
  -H 'content-type: application/json' \
  -d '{"message": "Why is the forecast this low?", "risk_id": "cyber-attack-port-shutdowns", "conversation_id": "demo-1"}'
```

```json
{
  "answer": "The published forecast is 4% ...",
  "conversation_id": "demo-1",
  "trace_id": "696f04418b734237b1937310c8cea21d",
  "agent_id": "q-risk-agent@94035e7",
  "as_of": "2026-12-02T18:38:34+00:00",
  "risk_id": "cyber-attack-port-shutdowns",
  "steps": [{"tool": "get_overview", "label": "Reading the forecast"}],
  "latency_ms": 2982
}
```

## Risks

| `risk_id` | Also accepted | Question |
|---|---|---|
| `cyber-attack-port-shutdowns` (default) | `cyber_ports`, `cyber-supply-chain` | Will a single cyber-attack shut down five or more major container ports before January 1, 2028? |
| `satellite-reentry-suit` | `sat_reentry` | By December 31, 2031, will a plaintiff sue a commercial satellite operator in U.S. federal court over pollution from satellite reentries? |
| `debris-launch-pause` | `debris_launch_pause` | By December 31, 2031, will a major launching country pause orbital launches for more than 30 days because of orbital debris? |

`GET /health` lists them with the date of the forecast most recently read by this instance (null until its first read). Any other `risk_id` gets a 400
with the coverage message (see Errors).

## API

### `GET /health` (also `GET /`)

```json
{"ok": true, "agent_id": "q-risk-agent@94035e7",
 "risks": [{"risk_id": "cyber-attack-port-shutdowns", "name": "Cyber-attacks disrupt global supply chains", "as_of": "2026-12-02T18:38:34+00:00"}]}
```

### `POST /api/chat`

Request body (JSON):

| Field | Required | Notes |
|---|---|---|
| `message` | yes | The question, up to 2,000 characters. `input`, `question`, `query` and `prompt` are accepted as other names for it. |
| `risk_id` | no | One of the risks above. Default `cyber-attack-port-shutdowns`. `risk` is accepted as another name for it. |
| `conversation_id` | no | Send the same id for follow-up questions. Default: a new id, returned in the reply. `session_id` is accepted as another name for it. Up to 128 characters. |
| `messages` | no | Instead of `message`: the whole conversation as `[{"role": "user" \| "assistant", "content": "..."}]`, ending with a user message. The server then uses this history and ignores its own. |

Reply (200):

| Field | Meaning |
|---|---|
| `answer` | The answer text: short, plain sentences or `- ` bullet lines. |
| `conversation_id` | The id to send with the next question. |
| `trace_id` | The PRISM trace of this turn. |
| `agent_id` | The deployed version, `q-risk-agent@<commit>`. It changes with every deploy. |
| `as_of` | When the published forecast the answer read was published. |
| `risk_id` | The risk answered about. |
| `steps` | The tools the agent used, in order, each with the label the chat panel shows. The last step is always `check_figures`. |
| `latency_ms` | Time to answer. |

Tools the agent can call (the `steps[].tool` values):

| Tool | Label | Used for |
|---|---|---|
| `get_overview` | Reading the forecast | The question, forecast, reasoning and resolution rules |
| `get_drivers` | Checking key drivers | Why the forecast is where it is |
| `get_scenarios` | Reviewing scenarios and what-ifs | Scenarios, pathways, sub-question forecasts and their stored if-Yes/if-No numbers |
| `get_loss` | Reading the published loss estimates | Measure, conditional and expected amounts, distribution, exclusions, drivers and other deadlines |
| `get_products` | Checking the insurance products exposed | Products the risk touches and their share of the average loss |
| `get_companies` | Looking up the companies involved | Companies named in the forecast |
| `get_evidence` | Reading the dated evidence | Dated facts with sources, related markets |
| `get_supporting_risks` | Reading the supporting forecasts | The forecasts this risk draws on |
| `search_web` | Searching recent news | News after the forecast date (Exa; news, industry, reports, think tanks, government) |
| `check_figures` | Checking figures against the forecast | Every percentage in the answer must come from the forecast or the user; otherwise the answer is rewritten once |

### Conversations

- The server keeps the last 12 turns of each conversation for 2 hours, per risk. The same
  `conversation_id` on another risk starts a new conversation.
- Memory is in-process: a redeploy clears it. Send `messages` if you need the history to survive.

### Limits

- 60 questions per IP per 10 minutes, and 3,000 a day in total.
- x-risk's proxy allows 6 questions a minute per IP and calls the service with a shared secret
  (`X-QRisk-Secret`), which skips the per-IP limit.

### Errors

Errors are `{"error": "<message>"}`.

| Status | When |
|---|---|
| 400 | No message, a message over 2,000 characters, or a `risk_id` the service does not cover. For the last, the message is: "We don't cover that yet. If you'd like to request coverage, please email fred@quotient.social." |
| 429 | A rate limit. Wait a few minutes. |
| 502 | The model is unavailable. Retry once. |
| 500 | Anything else. Retry once. |

## What the agent answers and what it refuses

It answers why the forecast is where it is, what would change it (using stored numbers only),
which products and companies are exposed, what evidence the forecast rests on, what to ask a
client, and what is in recent news (labeled as a web search).

It refuses, in one sentence plus what to check instead:

- pricing: premiums, rates, rate changes, limits, deductibles;
- probabilities or probability changes that are not in the published forecast;
- other customers' data, private claims, portfolio records and benchmarks;
- bind, decline, renew or sign-off advice;
- how the forecast system works internally.

A question about a risk, peril or topic it does not cover gets the coverage message above.

## Tracing

Each turn sends one LLM trace and one trajectory (one step per tool call) to PRISM, in the
Quotient project. `session_id` is the `conversation_id`. `agent_id` is `q-risk-agent@<commit>`,
so each deploy shows as its own agent. Tracing is off when `PRISMTRACE_API_KEY` is unset, and a
tracing failure never breaks a reply. Code: `app/tracing.py`, called from `app/agent.py`.

## Run it locally

```bash
python3.13 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
cp .env.example .env   # fill in the keys
set -a; . ./.env; set +a
.venv/bin/uvicorn app.main:app --port 8077
.venv/bin/python -m pytest -q
```

Environment: `ANTHROPIC_API_KEY` (required), `PERPLEXITY_API_KEY` (turns on web search),
`PRISMTRACE_API_KEY`, `PRISMTRACE_PROJECT_ID` and `PRISMTRACE_HOST` (tracing),
`QRISK_AGENT_SECRET` (x-risk's shared secret), and optionally `MODEL`, `EFFORT`, `SPEED`,
`RATE_PER_IP`, `RATE_WINDOW_S`, `DAILY_LIMIT`.

## Data

Each turn reads the current public forecast view from x-risk using `XRISK_URL` (default `https://quo-risk.vercel.app`) and `QRISK_AGENT_SECRET`. Its tools, figure check and displayed date use that run. If x-risk is unavailable, chat returns 503.

For the offline PRISM Knowledge Base, `scripts/build_snapshot.py` builds `data/risks/<risk_id>.json`
from x-risk's published forecast packages with an allowlist of the fields the public risk page
shows, removes internal ids, and writes the matching Knowledge Base files in `kb/` for PRISM.
Rebuild both together:

```bash
XRISK_URL=https://quo-risk.vercel.app QRISK_AGENT_SECRET=... python scripts/build_snapshot.py ../x-risk
```

## Fixing a failure found by PRISM

1. Change `prompts/system.md` (or the tool that caused it).
2. Add the case to `tests/cases/`.
3. Open a PR. Merget queues it; merge the batch. Render deploys `main`, and the new commit gives a
   new `agent_id`.
4. In PRISM, click "Re-test the same tests".
