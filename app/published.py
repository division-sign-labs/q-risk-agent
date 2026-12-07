"""Read the same published RiskView that supplies the risk page, once per chat turn."""

import math
import os
import re
from decimal import Decimal, ROUND_HALF_UP

import httpx

from scripts.build_snapshot import scrub


class ForecastUnavailable(Exception):
    pass


def percent(p):
    if p is None:
        return None
    value = p * 100
    if 0 < value < 0.05:
        return "<0.1%"
    if 99.5 <= value < 100:
        return ">99%"
    if value < 9.95:
        tenth = Decimal.from_float(value).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        return str(tenth).removesuffix(".0") + "%"
    return f"{math.floor(value + 0.5)}%"


def money(value, currency):
    if value is None:
        return None
    n = Decimal(value)
    rounded = float(n.quantize(Decimal(1).scaleb(n.adjusted() - 1), rounding=ROUND_HALF_UP))
    prefix = "$" if currency == "USD" else f"{currency} " if currency else ""
    for scale, unit in ((1e12, "trillion"), (1e9, "billion"), (1e6, "million"), (1e3, "thousand")):
        if rounded >= scale:
            return f"{prefix}{rounded / scale:g} {unit}"
    return f"{prefix}{math.floor(rounded + 0.5)}"


def amounts(average, currency, factor=1):
    if not average:
        return None
    low = money(average["lo"] * factor, currency)
    high = money(average["hi"] * factor, currency)
    if average["kind"] == "bounds":
        return {"lower_bound": low, "upper_bound": high}
    return {"mean": money(average["point"] * factor, currency),
            "lowest_forecaster_mean": low, "highest_forecaster_mean": high}


def distribution(row, currency):
    return {"average": amounts(row.get("average"), currency),
            "median": money(row.get("median"), currency),
            "bands": [{"loss": b["label"], "chance": percent(b["p"])} for b in row.get("buckets") or []]}


def driver(d, facts):
    return {"name": d["name"], "direction": d.get("direction"), "affects": d.get("actsOn"),
            "mechanism": d.get("mechanism"), "reason": d.get("reason"), "what_to_watch": d.get("indicator"),
            "current_reading": d.get("reading"), "evidence": [facts[i]["claim"] for i in d["factIds"] if i in facts]}


def loss_summary(loss):
    currency = loss["currency"]
    return {"measure": loss["definition"]["label"], "currency": currency, "event_side": loss["side"],
            "event_probability": percent(loss["eventProbability"]),
            "average_if_event": amounts(loss["average"], currency), "median_if_event": money(loss["median"], currency),
            "expected_loss_by_deadline": amounts(loss["average"], currency, loss["eventProbability"])}


def published_view(v):
    facts = {f["id"]: f for f in v["facts"]}
    drivers = {d["id"]: d for d in v["drivers"]}
    cells = (v.get("family") or {}).get("cells", [])
    loss = v["lossForecast"]
    products = [{"name": p["name"], "covers": p["covers"]} for p in v["products"]]
    shares = []
    detail = {"available": False, "reason": v.get("lossWhy")}
    if loss:
        currency = loss["currency"]
        shares = [{"product": p["name"], "pays_for": p["paysFor"], "share_of_average_loss": percent(p["share"])}
                  for p in loss.get("byProduct") or []]
        detail = {"available": True, **loss_summary(loss), "deadline": v["close"], "definition": loss["definition"],
                  "loss_given_event": distribution(loss, currency),
                  "percentiles_given_event": {k: money(n, currency) for k, n in (loss.get("quantiles") or {}).items()},
                  "drivers": [driver(d, facts) for d in loss["drivers"]],
                  "reference_events": [{k: r.get(k) for k in ("event", "measure", "amount", "asOf", "claim", "url", "verdict")}
                                       for r in loss["references"]],
                  "loss_by_size": [{"size": r["label"], **distribution(r, currency)} for r in loss.get("sizes") or []],
                  "loss_by_scenario": [{"scenario": r["name"], **distribution(r, currency)} for r in loss["scenarios"]],
                  "share_by_product": shares, "other_thresholds_and_deadlines": []}
        for cell in cells:
            if cell["isKey"]:
                continue
            own = ((cell.get("own") or {}).get("loss") or {}).get("lossForecast")
            detail["other_thresholds_and_deadlines"].append({
                "question": cell["question"], "deadline": cell["end"], "loss": loss_summary(own) if own else None})
    prev = v.get("previous")
    result = {
        "risk_id": v["id"], "name": v["name"], "question": v["question"], "as_of": v["asOf"],
        "forecast": percent(v["forecast"]), "resolves_by": v["close"],
        "previous_forecast": {"forecast": percent(prev["p"]), "as_of": prev["at"]} if prev else None,
        "reasoning": v["thesis"] or [r["text"] for r in v["reasons"]], "resolution_rules": v["rules"],
        "qualifying_event": v["qualifyingEvent"], "resolution_source": v["resolutionSource"],
        "loss": detail, "insurance": {"products": products, "loss_share_by_product": shares},
        "drivers": [driver(d, facts) for d in drivers.values()],
        "scenarios": [{"name": s["name"], "description": s["description"], "resolves": s["resolves"],
                       "share_of_outcomes": percent(s["share"])} for s in v["scenarios"]],
        "pathways": [{"name": w["name"], "steps": [s["text"] for s in w["steps"]]} for w in v["pathways"]],
        "subquestions": [{"question": n["question"], "resolves_by": n["resolvesBy"], "chance": percent(n["chance"]),
                          "headline_forecast_if_yes": percent(n["keyIfYes"]), "headline_forecast_if_no": percent(n["keyIfNo"]),
                          "why_it_matters": n["basisNote"], "related_driver": drivers.get(n["driverId"], {}).get("name"),
                          "evidence": [f["claim"] for f in facts.values() if n["driverId"] and f["driverId"] == n["driverId"]]}
                         for n in v["nodes"]],
        "companies": [{k: c[k] for k in ("name", "role", "why")} for c in v["entities"]],
        "evidence": [{"claim": f["claim"], "date": f["date"], "why_it_matters": f["soWhat"],
                      "direction": f["sign"], "source": f["url"] or f["host"]} for f in facts.values()],
        "related_markets": [{"market_question": r["question"], "market_price": percent(r["price"]), "ends": r["end"]}
                            for r in v["related"]],
        "support_ids": [m[1] for r in v["forecasts"] if (m := re.fullmatch(r"/risk/([a-z0-9-]+)", r["href"]))
                        and m[1] != v["id"]],
    }
    return scrub(result, {s["id"]: s["name"] for s in v["scenarios"]})


def read_forecast(risk_id):
    base = os.environ.get("XRISK_URL", "https://quo-risk.vercel.app").rstrip("/")
    secret = os.environ.get("QRISK_AGENT_SECRET")
    if not secret or not re.fullmatch(r"[a-z0-9-]+", risk_id):
        raise ForecastUnavailable()
    try:
        response = httpx.get(f"{base}/api/agent/risks/{risk_id}", headers={"x-api-key": secret}, timeout=12)
        response.raise_for_status()
        view = response.json()["risk"]
        if view["id"] != risk_id or not view["asOf"]:
            raise ForecastUnavailable()
        return published_view(view)
    except (httpx.HTTPError, KeyError, TypeError, ValueError) as exc:
        raise ForecastUnavailable() from exc
