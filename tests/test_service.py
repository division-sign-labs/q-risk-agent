import json
from pathlib import Path

from fastapi.testclient import TestClient

from app import main
from app.numbers import ungrounded
from app.tools import TOOLS, resolve_risk, run_tool

ROOT = Path(__file__).resolve().parent.parent
DENIED = ["p_state", "cost", "base_rate", "ledger", "factor", "members", "held_back", "checks",
          "p_after", "blind_", "raw_share", "p_node", "key_if", "state_attribution", "run_id"]


HOME_RISKS = ["cyber-attack-port-shutdowns", "satellite-reentry-suit", "debris-launch-pause"]


def test_snapshot_has_no_hidden_fields():
    for path in (ROOT / "data" / "risks").glob("*.json"):
        raw = path.read_text()
        for key in DENIED:
            assert f'"{key}' not in raw, (path.name, key)


def test_every_tool_returns_json_for_every_home_risk():
    for rid in HOME_RISKS:
        for name in TOOLS:
            assert json.loads(run_tool(name, risk_id=rid))


def test_only_home_page_risks_resolve():
    assert resolve_risk(None) == "cyber-attack-port-shutdowns"
    assert resolve_risk("cyber_ports") == "cyber-attack-port-shutdowns"
    assert resolve_risk("sat_reentry") == "satellite-reentry-suit"
    assert resolve_risk("debris-launch-pause") == "debris-launch-pause"
    for other in ["israel-iran-ceasefire", "cisa-kev-count", "hormuz-transits", "kev", "../x", "cms-wise-crt"]:
        assert resolve_risk(other) is None, other


def test_number_check():
    sources = ["The published forecast is 4% as of Dec 2.", "Scenario share 2.2%"]
    assert ungrounded("The forecast is 4%, and 2.2% for S1.", sources) == []
    assert ungrounded("The forecast is about 12%.", sources) == ["12"]
    assert ungrounded("It rises 5 percent.", sources) == ["5"]


def test_contract(monkeypatch):
    def fake_turn(history, message, conversation_id, risk_id):
        return {"answer": f"echo: {message} ({len(history)})", "trace_id": "t1",
                "steps": [{"tool": "get_overview", "label": "Reading the forecast"}], "latency_ms": 1}

    monkeypatch.setattr(main, "run_turn", fake_turn)
    c = TestClient(main.app)
    r = c.post("/api/chat", json={"message": "hi", "conversation_id": "c1"})
    assert r.status_code == 200
    body = r.json()
    assert body["answer"] == "echo: hi (0)"
    assert {"conversation_id", "trace_id", "agent_id", "as_of", "steps", "risk_id"} <= body.keys()
    # The second turn sees the first turn's history.
    assert c.post("/api/chat", json={"message": "again", "conversation_id": "c1"}).json()["answer"] == "echo: again (2)"
    # Alternate field names work for test harness templates.
    assert c.post("/api/chat", json={"input": "x"}).status_code == 200
    assert c.post("/api/chat", json={}).status_code == 400
    assert c.post("/api/chat", json={"message": "x" * 2001}).status_code == 400
    r = c.post("/api/chat", json={"message": "x", "risk_id": "other"})
    assert r.status_code == 400 and "fred@quotient.social" in r.json()["error"]
    assert c.post("/api/chat", json={"message": "x", "risk_id": "debris-launch-pause"}).json()["risk_id"] == "debris-launch-pause"
    # History is kept per risk: the same conversation id on another risk starts fresh.
    assert c.post("/api/chat", json={"message": "y", "conversation_id": "c1", "risk_id": "sat_reentry"}).json()["answer"] == "echo: y (0)"
