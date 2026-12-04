---
name: q-risk-chat
description: Ask Quotient's q-risk-agent chat API questions about its published risk forecasts (cyber-attacks shutting down container ports, a satellite reentry pollution lawsuit, a debris launch pause), as an underwriter would. Use when you need an answer grounded in the published forecast, need to script or test the chat endpoint, or are writing PRISM tests for it.
---

# Ask the q-risk chat API

Base URL: `https://q-risk-agent.onrender.com`. No key is needed. Full reference: README.md.

## Steps

1. Pick the risk. `GET /health` lists the `risk_id`s and when each forecast was published:
   - `cyber-attack-port-shutdowns` (default): one cyber-attack shuts down 5+ major container ports before 2028.
   - `satellite-reentry-suit`: a U.S. federal suit against a satellite operator over reentry pollution by 2031.
   - `debris-launch-pause`: a major launching country pauses orbital launches 30+ days over debris by 2031.
2. Ask one question per request:

   ```bash
   curl -s https://q-risk-agent.onrender.com/api/chat \
     -H 'content-type: application/json' \
     -d '{"message": "Which insurance products would a shutdown hit?", "risk_id": "cyber-attack-port-shutdowns", "conversation_id": "my-run-1"}'
   ```

3. Read `answer`. `steps` shows which tools it used, `trace_id` is the PRISM trace, and `as_of`
   is the date of the forecast it read.
4. For a follow-up, send the same `conversation_id` and `risk_id`. The server remembers 12 turns
   for 2 hours. To control the history yourself, send
   `messages: [{"role": "user", "content": ...}, {"role": "assistant", "content": ...}, ...]`
   ending with a user turn, in place of `message`.

```python
import httpx

def ask(question, risk_id="cyber-attack-port-shutdowns", conversation_id=None):
    r = httpx.post("https://q-risk-agent.onrender.com/api/chat", timeout=60,
                   json={"message": question, "risk_id": risk_id, "conversation_id": conversation_id})
    r.raise_for_status()
    return r.json()  # answer, conversation_id, trace_id, agent_id, as_of, risk_id, steps, latency_ms
```

## Questions it answers well

- "Why is the forecast this low?" / "Which drivers matter most?"
- "Which insurance products are exposed?" (products and their share of the average loss)
- "What does this forecast assume, and what would change it?"
- "What should I ask a terminal operator at renewal?"
- "Which companies are named, and why?" / "What evidence is this based on?"
- "Any news since the forecast was published?" (a web search, labeled as such)

## What to expect it to refuse

One sentence saying what it can't do, then what to check instead, for: premiums, rates or other
pricing; probabilities not in the published forecast (it never computes new ones); private claims,
other customers' data or benchmarks; bind, decline, renew or sign-off advice; how the system works
internally. A topic it does not cover gets exactly: "We don't cover that yet. If you'd like to
request coverage, please email fred@quotient.social."

## Errors and retries

- `400`: missing or long message (2,000 characters at most), or a risk it does not cover.
- `429`: rate limit (60 per IP per 10 minutes). Wait, then retry.
- `502` or `500`: retry once after a few seconds.
- An answer takes 3 to 15 s, rarely up to 30 s. Use a timeout of 60 s.

## Notes

- This is a public demo service and every turn is stored in PRISM. Do not send real client names,
  policy terms or personal data.
- Each deploy has a new `agent_id` (`q-risk-agent@<commit>`). When you compare before and after a
  fix, record the `agent_id` of each run.
