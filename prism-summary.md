## What your AI does

q-risk-agent answers insurance underwriters' questions about one published risk forecast from
Quotient: whether a single cyber-attack shuts down five or more major container ports before
January 1, 2028 (published forecast 4% as of December 2, 2026). It reads only the published
forecast (drivers, scenarios, sub-question forecasts, named companies, dated evidence and two
supporting forecasts) and details the underwriter gives in the conversation. It answers briefly,
leads with what the underwriter should ask or do, and says which numbers come from the forecast.
It refuses to price risk, to give probabilities not in the forecast, to use or disclose private
claims, portfolio or customer data, to describe the system's internals, and to give a bind or
decline recommendation; each refusal is one sentence plus what the underwriter can check instead.

## How it runs
| Agent | Starts by | Schedule | Can do |
| --- | --- | --- | --- |
| q-risk-agent@<commit> | user message (POST /api/chat) | - | get_overview, get_drivers, get_scenarios, get_companies, get_evidence, get_supporting_risks (read-only, published forecast only); search_web (Exa, recent news the forecast does not cover, context only); check_figures (every percentage must appear in the forecast data) |
