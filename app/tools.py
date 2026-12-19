"""Tools over the published forecast for this turn. Every tool returns only public forecast content."""

import json
import os
import re
from functools import lru_cache
from pathlib import Path

import httpx

from .published import read_forecast

DATA = Path(__file__).resolve().parent.parent / "data" / "risks"
DEFAULT_RISK = "cyber-attack-port-shutdowns"


@lru_cache(maxsize=1)
def risk_index() -> list[dict]:
    return json.loads((DATA / "index.json").read_text())


def resolve_risk(value) -> str | None:
    """The canonical risk id for an id, package slug or alias; None if the app doesn't list it."""
    if not value:
        return DEFAULT_RISK
    v = str(value).strip().lower()
    for r in risk_index():
        if v == r["risk_id"] or v in r["aliases"]:
            return r["risk_id"]
    return None


# Words that name each covered risk, for a question that arrives without a risk_id.
ROUTES = {
    "debris-launch-pause": re.compile(
        r"\b(debris|space junk|kessler|launch pause|pause[sd]? (?:orbital )?launch|launch(?:es)? (?:pause|halt|stand-?down)"
        r"|anti-?satellite|asat|long march|break-?up)", re.I),
    "satellite-reentry-suit": re.compile(
        r"\b(re-?entr|satellite (?:pollution|operator|suit|lawsuit|litigation)|ozone|stratospher|alumin|burn-?up"
        r"|starlink|starmind|constellation)", re.I),
    "cyber-attack-port-shutdowns": re.compile(
        r"\b(ports?\b|terminals?\b|cyber|ransomware|container|shipping|maersk|notpetya|vessel|hormuz|supply chain)", re.I),
}


def route_risk(message: str, earlier=(), previous: str | None = None) -> str:
    """The covered risk a question names: the message first, then the conversation, then its last risk."""
    for text in (message, " ".join(earlier)):
        scores = {rid: len(p.findall(text or "")) for rid, p in ROUTES.items()}
        best = max(scores, key=scores.get)
        if scores[best] and list(scores.values()).count(scores[best]) == 1:
            return best
    return previous or DEFAULT_RISK


def _supporting(s):
    forecasts = []
    for rid in dict.fromkeys(s["support_ids"]):
        v = read_forecast(rid)
        forecasts.append({**_overview(v), "name": v["name"], "drivers": v["drivers"], "subquestions": v["subquestions"]})
    return {"supporting_forecasts": forecasts}


def _overview(s):
    return {
        "question": s["question"],
        "published_forecast": s["forecast"],
        "as_of": s["as_of"],
        "resolves_by": s["resolves_by"],
        "previous_forecast": s.get("previous_forecast"),
        "reasoning": s["reasoning"],
        "resolution_rules": s["resolution_rules"],
        "qualifying_event": s["qualifying_event"],
        "resolution_source": s["resolution_source"],
    }


TOOLS = {
    "get_overview": {
        "label": "Reading the forecast",
        "description": "The forecast question, the published forecast and its date, the reasoning behind it, and the resolution rules.",
        "fn": _overview,
    },
    "get_drivers": {
        "label": "Checking key drivers",
        "description": "The key drivers of the forecast: what pushes it up or down, how, the current reading, and the evidence for each. Use for 'why' questions.",
        "fn": lambda s: {"drivers": s["drivers"]},
    },
    "get_scenarios": {
        "label": "Reviewing scenarios and what-ifs",
        "description": "Scenarios with their share of outcomes, pathways to a Yes, and sub-question forecasts with their chance, the stored headline forecast if each resolves Yes or No, and their connected facts. Use for 'what if' questions.",
        "fn": lambda s: {"scenarios": s["scenarios"], "pathways": s["pathways"], "subquestions": s["subquestions"]},
    },
    "get_companies": {
        "label": "Looking up the companies involved",
        "description": "Companies and organisations named in the forecast, their role and why they matter. Use for 'which companies' and exposure questions.",
        "fn": lambda s: {"companies": s["companies"]},
    },
    "get_products": {
        "label": "Checking the insurance products exposed",
        "description": "The insurance products this risk touches and what each covers, and each product's share of the forecast's average loss with what it pays for. Use for 'which insurance products' or 'which lines are exposed' questions.",
        "fn": lambda s: s.get("insurance") or {"products": [], "loss_share_by_product": []},
    },
    "get_evidence": {
        "label": "Reading the dated evidence",
        "description": "Dated facts behind the forecast, with what each means for the forecast and its source, plus related prediction markets.",
        "fn": lambda s: {"evidence": s["evidence"], "related_markets": s["related_markets"]},
    },
    "get_supporting_risks": {
        "label": "Reading the supporting forecasts",
        "description": "The supporting published forecasts this risk draws on, if any: question, forecast, reasoning, drivers with their facts, sub-questions with their facts.",
        "fn": _supporting,
    },
    "get_loss": {
        "label": "Reading the published loss estimates",
        "description": "The loss definition, inclusions and exclusions, conditional mean and median, expected loss by deadline, size bands, loss drivers, product shares and reference events. Use for questions about amounts or why losses are high or low.",
        "fn": lambda s: s["loss"],
    },
}


SEARCH = {
    "name": "search_web",
    "label": "Searching recent news",
    "description": (
        "Search the web for recent information on this risk that the published forecast does "
        "not include, such as an incident after the forecast date or a company's latest disclosure. "
        "Sources: news, industry publications, reports, think tanks and government sources. Results "
        "are context only: never a source for probabilities, prices or claims figures. Search with "
        "public terms only (the risk, the event, companies named in the forecast); never put the "
        "underwriter's client names, policy details or loss figures in a query."
    ),
}


# News, industry publications, reports, think tanks and government sources are fine.
# Social media, forums and user-generated video are not.
EXCLUDED_DOMAINS = [
    "x.com", "twitter.com", "facebook.com", "instagram.com", "tiktok.com", "reddit.com",
    "quora.com", "youtube.com", "pinterest.com", "threads.net", "linkedin.com",
]


def search_enabled() -> bool:
    return bool(os.environ.get("PERPLEXITY_API_KEY"))


def search_web(query: str) -> str:
    r = httpx.post(
        "https://api.perplexity.ai/search",
        headers={"Authorization": f"Bearer {os.environ['PERPLEXITY_API_KEY']}"},
        json={"query": query[:300], "search_type": "fast", "max_results": 5,
              "max_tokens_per_page": 600,
              "search_domain_filter": ["-" + d for d in EXCLUDED_DOMAINS]},
        timeout=12,
    )
    r.raise_for_status()
    results = [
        {"title": x.get("title"), "url": x.get("url"), "published": x.get("date"),
         "text": (x.get("snippet") or "")[:1200]}
        for x in r.json().get("results", [])
    ]
    return json.dumps({"source": "web search, not the published forecast", "results": results},
                      ensure_ascii=False)


def label(name: str) -> str:
    if name == SEARCH["name"]:
        return SEARCH["label"]
    return TOOLS.get(name, {}).get("label", name)


def tool_definitions() -> list[dict]:
    defs = [
        {
            "name": name,
            "description": t["description"],
            "input_schema": {"type": "object", "properties": {}, "additionalProperties": False},
        }
        for name, t in TOOLS.items()
    ]
    if search_enabled():
        defs.append({
            "name": SEARCH["name"],
            "description": SEARCH["description"],
            "input_schema": {
                "type": "object",
                "properties": {"query": {"type": "string", "description": "What to search for."}},
                "required": ["query"],
                "additionalProperties": False,
            },
        })
    return defs


def run_tool(name: str, args: dict | None, forecast: dict) -> str:
    if name == SEARCH["name"] and search_enabled():
        query = (args or {}).get("query")
        if not isinstance(query, str) or not query.strip():
            raise ValueError("search_web needs a query")
        return search_web(query)
    if name not in TOOLS:
        raise KeyError(name)
    return json.dumps(TOOLS[name]["fn"](forecast), ensure_ascii=False)
