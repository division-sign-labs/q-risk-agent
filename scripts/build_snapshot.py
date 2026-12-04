"""Build the published snapshot the agent reads, and the matching Knowledge Base file.

Reads x-risk's committed forecast packages and keeps only fields the public risk page shows.
Everything not listed here is dropped: costs, base rates, ledgers, checks, held-back facts,
state-actor and state-attribution numbers, driver factors, model-member forecasts and internal
ids. Run from the repo root:

    python scripts/build_snapshot.py ../x-risk

The insurance products and each product's share of the average loss are what the risk page shows,
computed by x-risk. Set XRISK_URL and QRISK_AGENT_SECRET to read them from x-risk's key-guarded
GET /api/agent/risks/{id}; without them the products in the current snapshot are kept.
"""

import json
import os
import re
import sys
import urllib.request
from pathlib import Path

# The risks on the x-risk home page: listed and forecast at two or more deadlines.
CHAT_RISKS = ["cyber-attack-port-shutdowns", "satellite-reentry-suit", "debris-launch-pause"]

ROOT = Path(__file__).resolve().parent.parent


def pct(p):
    if p is None:
        return None
    v = round(float(p) * 100, 1)
    return f"{v:g}%"


def load(xrisk: Path, slug: str) -> dict:
    return json.loads((xrisk / "catalog" / "risks" / "packages" / f"{slug}.json").read_text())


# Internal fact, scenario and driver ids in free text: "(F17)", "(F20, F39)", "(F15-F17, F4)".
_ID = r"[FSD]\d{1,3}"
ID_GROUP = re.compile(rf"\s*\((?:{_ID}(?:\s*[-\u2013]\s*{_ID})?)(?:\s*,\s*{_ID}(?:\s*[-\u2013]\s*{_ID})?)*\)")
SCENARIO_ID = re.compile(r"\bS\d{1,2}\b")
INTERNAL_ID = re.compile(rf"\b{_ID}\b")


def scrub(obj, scenario_names: dict):
    """Remove internal ids from every string: cited ids are dropped, scenario ids become names."""
    if isinstance(obj, dict):
        return {k: scrub(v, scenario_names) for k, v in obj.items()}
    if isinstance(obj, list):
        return [scrub(v, scenario_names) for v in obj]
    if isinstance(obj, str):
        text = ID_GROUP.sub("", obj)
        return SCENARIO_ID.sub(
            lambda m: f'the "{scenario_names[m.group(0)]}" scenario' if m.group(0) in scenario_names else m.group(0),
            text,
        )
    return obj


def risk_view(p: dict) -> dict:
    """The public view of one forecast package: no ids, no hidden numbers."""
    names = {s.get("id"): s.get("name") for s in p.get("scenarios", []) if s.get("id") and s.get("name")}
    return scrub(_risk_view(p), names)


def _risk_view(p: dict) -> dict:
    facts = p.get("facts", [])
    facts_by_id = {f["id"]: f for f in facts}

    def fact_view(f):
        return {
            "date": f.get("date"),
            "claim": f.get("claim"),
            "why_it_matters": f.get("so_what"),
            "direction": {"up": "raises the forecast", "down": "lowers the forecast"}.get(
                f.get("tagged_sign"), "context"
            ),
            "source": f.get("url") or f.get("host"),
        }

    def claims_for_driver(driver_id):
        return [f.get("claim") for f in facts if driver_id and f.get("driver_id") == driver_id]

    drivers = [
        {
            "name": d.get("name"),
            "direction": {"up": "pushes the forecast up", "down": "pushes the forecast down"}.get(
                d.get("direction"), d.get("direction")
            ),
            "mechanism": d.get("mechanism"),
            "what_to_watch": d.get("indicator"),
            "current_reading": d.get("reading"),
            "evidence": [facts_by_id[i]["claim"] for i in d.get("fact_ids", []) if i in facts_by_id],
        }
        for d in p.get("drivers", [])
    ]
    driver_names = {d.get("id"): d.get("name") for d in p.get("drivers", [])}

    scenarios = sorted(p.get("scenarios", []), key=lambda s: -(s.get("share") or 0))
    subquestions = []
    for n in p.get("nodes", []):
        lead = n.get("lead") or {}
        subquestions.append(
            {
                "question": n.get("question"),
                "resolves_by": n.get("resolves_by"),
                "chance": pct(lead.get("p_node")),
                "headline_forecast_if_yes": pct(lead.get("key_if_yes")),
                "headline_forecast_if_no": pct(lead.get("key_if_no")),
                "why_it_matters": n.get("basis_note"),
                "related_driver": driver_names.get(n.get("driver_id")),
                "evidence": claims_for_driver(n.get("driver_id")),
            }
        )
    prev = p.get("previous") or {}
    return {
        "question": p.get("question"),
        "as_of": p.get("as_of"),
        "resolves_by": p.get("end"),
        "forecast": pct((p.get("premium") or {}).get("p")),
        "previous_forecast": {"forecast": pct(prev.get("p")), "as_of": prev.get("at")} if prev else None,
        "reasoning": p.get("thesis"),
        "resolution_rules": p.get("rules"),
        "qualifying_event": p.get("qualifying_event"),
        "resolution_source": p.get("resolution_source"),
        "drivers": drivers,
        "scenarios": [
            {
                "name": s.get("name"),
                "description": s.get("description"),
                "resolves": s.get("resolves"),
                "share_of_outcomes": pct(s.get("share")),
            }
            for s in scenarios
        ],
        "pathways": [
            {"name": w.get("name"), "steps": [s.get("text") for s in w.get("steps", []) if s.get("text")]}
            for w in p.get("pathways", [])
        ],
        "subquestions": subquestions,
        "companies": [
            {"name": e.get("name"), "role": e.get("role"), "why": e.get("why")} for e in p.get("entities", [])
        ],
        "evidence": [fact_view(f) for f in facts],
        "related_markets": [
            {"market_question": r.get("question"), "market_price": pct(r.get("price")), "ends": r.get("end")}
            for r in p.get("related", [])
        ],
    }


def insurance(rid: str) -> dict:
    """The products a risk touches and each product's share of the average loss, as the page shows them."""
    base, secret = os.environ.get("XRISK_URL"), os.environ.get("QRISK_AGENT_SECRET")
    if not (base and secret):
        current = ROOT / "data" / "risks" / f"{rid}.json"
        kept = json.loads(current.read_text()).get("insurance") if current.exists() else None
        return kept or {"products": [], "loss_share_by_product": []}
    req = urllib.request.Request(f"{base.rstrip('/')}/api/agent/risks/{rid}", headers={"x-api-key": secret})
    with urllib.request.urlopen(req, timeout=60) as r:
        body = json.load(r)
    risk = body.get("risk", body)
    by_product = sorted(((risk.get("lossForecast") or {}).get("byProduct") or []), key=lambda b: -(b.get("share") or 0))
    return {
        "products": [{"name": p.get("name"), "covers": p.get("covers")} for p in risk.get("products") or []],
        "loss_share_by_product": [
            {"product": b.get("name"), "share_of_average_loss": pct(b.get("share")), "pays_for": b.get("paysFor")}
            for b in by_product
        ],
    }


def registry(xrisk: Path) -> list[dict]:
    r = json.loads((xrisk / "catalog" / "risks" / "registry.json").read_text())
    return r["risks"] if isinstance(r, dict) else r


def build(xrisk: Path, entry: dict, entries: list[dict]) -> dict:
    by_package = {e["package"]: e for e in entries}
    main = risk_view(load(xrisk, entry["package"]))
    supporting = []
    for slug in entry.get("supporting") or []:
        v = risk_view(load(xrisk, slug))
        v["name"] = by_package.get(slug, {}).get("name", slug)
        supporting.append(v)
    return {"risk_id": entry["id"], "name": entry["name"], **main, "insurance": insurance(entry["id"]),
            "supporting_forecasts": supporting}


def to_markdown(s: dict) -> str:
    out = [
        f"# {s['name']}: published forecast",
        "",
        f"Question: {s['question']}",
        f"Published forecast: {s['forecast']} (as of {s['as_of']}). Resolves by {s['resolves_by']}.",
    ]
    if s.get("previous_forecast"):
        pf = s["previous_forecast"]
        out.append(f"Previous forecast: {pf['forecast']} (as of {pf['as_of']}).")
    out += ["", "## Reasoning", s["reasoning"] or "", "", "## Resolution rules", s["resolution_rules"] or ""]
    out += ["", "## Key drivers"]
    for d in s["drivers"]:
        out.append(f"- **{d['name']}** ({d['direction']}). {d['mechanism']} Current reading: {d['current_reading']}")
    out += ["", "## Scenarios"]
    for sc in s["scenarios"]:
        out.append(f"- **{sc['name']}** (resolves {sc['resolves']}, {sc['share_of_outcomes']} of outcomes). {sc['description']}")
    out += ["", "## Sub-questions"]
    for q in s["subquestions"]:
        out.append(
            f"- {q['question']} Chance: {q['chance']}. Headline forecast if Yes: "
            f"{q['headline_forecast_if_yes']}; if No: {q['headline_forecast_if_no']}."
        )
    ins = s.get("insurance") or {}
    if ins.get("products"):
        out += ["", "## Insurance products this risk touches"]
        for p in ins["products"]:
            out.append(f"- **{p['name']}**: {p['covers']}")
    if ins.get("loss_share_by_product"):
        out += ["", "## Share of the forecast's average loss, by product"]
        for b in ins["loss_share_by_product"]:
            out.append(f"- {b['product']}: {b['share_of_average_loss']}." + (f" Pays for: {b['pays_for']}" if b.get("pays_for") else ""))
    out += ["", "## Companies named in the forecast"]
    for c in s["companies"]:
        out.append(f"- **{c['name']}** ({c['role']}). {c['why']}")
    out += ["", "## Dated evidence"]
    for e in s["evidence"]:
        out.append(f"- {e['date']}: {e['claim']} ({e['direction']}; source: {e['source']})")
    out += ["", "## Supporting forecasts"]
    for sp in s["supporting_forecasts"]:
        out.append(f"### {sp['name']}")
        out.append(f"{sp['question']} Published forecast {sp['forecast']} (as of {sp['as_of']}). {sp['reasoning'] or ''}")
        for d in sp["drivers"]:
            out.append(f"- Driver: **{d['name']}** ({d['direction']}). {d['mechanism']}")
        for q in sp["subquestions"]:
            out.append(f"- Sub-question: {q['question']} Chance: {q['chance']}.")
        for e in sp["evidence"]:
            out.append(f"- {e['date']}: {e['claim']} (source: {e['source']})")
    out += [
        "",
        "## What the forecast does not contain",
        "No premiums, rates or prices; no claims data, recovery times or loss benchmarks; no customer or "
        "portfolio information.",
        "",
    ]
    return "\n".join(out)


def main():
    xrisk = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT.parent / "x-risk").resolve()
    entries = registry(xrisk)
    by_id = {e["id"]: e for e in entries}
    (ROOT / "data" / "risks").mkdir(parents=True, exist_ok=True)
    (ROOT / "kb").mkdir(exist_ok=True)
    index = []
    for rid in CHAT_RISKS:
        e = by_id[rid]
        snap = build(xrisk, e, entries)
        (ROOT / "data" / "risks" / f"{rid}.json").write_text(json.dumps(snap, indent=2, ensure_ascii=False) + "\n")
        md = to_markdown(snap)
        (ROOT / "kb" / f"{rid}.md").write_text(md)
        if rid == "cyber-attack-port-shutdowns":
            (ROOT / "kb" / "port-risk.md").write_text(md)
        index.append({"risk_id": rid, "name": e["name"], "aliases": [e["package"], *(e.get("aliases") or [])],
                      "as_of": snap["as_of"]})
        print(f"wrote {rid} (as_of {snap['as_of']})")
    (ROOT / "data" / "risks" / "index.json").write_text(json.dumps(index, indent=2) + "\n")


if __name__ == "__main__":
    main()
