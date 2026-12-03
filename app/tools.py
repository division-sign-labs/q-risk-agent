"""Tools over the published snapshot. Every tool returns only public forecast content."""

import json
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "port-risk.json"


@lru_cache(maxsize=1)
def snapshot() -> dict:
    return json.loads(DATA.read_text())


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
        "description": "Companies named in the forecast, their role (terminal operator, vendor, port authority...) and why they matter. Use for 'which companies' and exposure questions.",
        "fn": lambda s: {"companies": s["companies"]},
    },
    "get_evidence": {
        "label": "Reading the dated evidence",
        "description": "Dated facts behind the forecast, with what each means for the forecast and its source, plus related prediction markets.",
        "fn": lambda s: {"evidence": s["evidence"], "related_markets": s["related_markets"]},
    },
    "get_supporting_risks": {
        "label": "Reading the supporting forecasts",
        "description": "The supporting published forecasts this risk draws on (CISA exploited-vulnerability counts, Strait of Hormuz transits): question, forecast, reasoning, drivers with their facts, sub-questions with their facts.",
        "fn": lambda s: {
            "supporting_forecasts": [
                {k: v for k, v in f.items() if k not in ("evidence", "related_markets", "pathways")}
                for f in s["supporting_forecasts"]
            ]
        },
    },
}


def tool_definitions() -> list[dict]:
    return [
        {
            "name": name,
            "description": t["description"],
            "input_schema": {"type": "object", "properties": {}, "additionalProperties": False},
        }
        for name, t in TOOLS.items()
    ]


def run_tool(name: str) -> str:
    if name not in TOOLS:
        raise KeyError(name)
    return json.dumps(TOOLS[name]["fn"](snapshot()), ensure_ascii=False)
