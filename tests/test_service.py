import json
from pathlib import Path

from fastapi.testclient import TestClient

from app import main
from app.numbers import ungrounded
from app.tools import TOOLS, run_tool

ROOT = Path(__file__).resolve().parent.parent
DENIED = ["p_state", "cost", "base_rate", "ledger", "factor", "members", "held_back", "checks",
          "p_after", "blind_", "raw_share", "p_node", "key_if", "state_attribution", "run_id"]


def test_snapshot_has_no_hidden_fields():
    raw = (ROOT / "data" / "port-risk.json").read_text()
    for key in DENIED:
        assert f'"{key}' not in raw, key


def test_every_tool_returns_json():
    for name in TOOLS:
        assert json.loads(run_tool(name))


def test_number_check():
    sources = ["The published forecast is 4% as of Dec 2.", "Scenario share 2.2%"]
    assert ungrounded("The forecast is 4%, and 2.2% for S1.", sources) == []
    assert ungrounded("The forecast is about 12%.", sources) == ["12"]
    assert ungrounded("It rises 5 percent.", sources) == ["5"]


def test_contract(monkeypatch):
    def fake_turn(history, message, conversation_id):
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
    assert c.post("/api/chat", json={"message": "x", "risk_id": "other"}).status_code == 400
