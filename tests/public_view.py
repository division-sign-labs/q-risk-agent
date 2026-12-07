def risk_view(rid="satellite-reentry-suit"):
    # Representative public API fields. Change the measure and date in tests to prove neither is fixed.
    loss = {
        "definition": {"label": "Insured litigation liability loss", "notCovered": ["self-insured retentions"]},
        "currency": "USD", "side": "yes", "eventProbability": 0.265,
        "average": {"kind": "forecasters", "point": 3_000_000, "lo": 1_300_000, "hi": 5_600_000},
        "median": 20_000, "buckets": [{"label": "$0 to $1 million", "p": 0.8}],
        "quantiles": {"p50": 20_000}, "sizes": None, "drivers": [], "references": [], "scenarios": [],
        "byProduct": [{"name": "Space liability", "paysFor": "defense", "share": 0.36}],
    }
    return dict(id=rid, name="Satellite reentry suit", question="Will a qualifying suit be filed?", forecast=0.265,
                asOf="2026-12-03T19:00:00Z", close="2031-12-31", thesis="Filing is uncertain.",
                qualifyingEvent="First qualifying filing", resolutionSource="Court filing", rules="Federal court",
                reasons=[], facts=[], drivers=[], scenarios=[], pathways=[], nodes=[], products=[], entities=[],
                related=[], forecasts=[], lossForecast=loss)
