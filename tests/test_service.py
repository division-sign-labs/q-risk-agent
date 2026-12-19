import json
from pathlib import Path

from fastapi.testclient import TestClient

from app import main
from app.numbers import ungrounded
from app.tools import TOOLS, resolve_risk, run_tool
from app.published import published_view
from .public_view import risk_view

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
            assert json.loads(run_tool(name, {}, published_view(risk_view(rid))))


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
        return {"as_of": "2026-12-03", "answer": f"echo: {message} ({len(history)})", "trace_id": "t1",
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


def test_snapshot_has_no_internal_ids():
    import re

    ids = re.compile(r"\b[FSD]\d{1,3}\b")

    def strings(o):
        if isinstance(o, dict):
            for v in o.values():
                yield from strings(v)
        elif isinstance(o, list):
            for v in o:
                yield from strings(v)
        elif isinstance(o, str):
            yield o

    for path in (ROOT / "data" / "risks").glob("*.json"):
        for s in strings(json.loads(path.read_text())):
            assert not ids.search(s), (path.name, s[:120])


def test_web_results_never_ground_a_figure(monkeypatch):
    from types import SimpleNamespace as NS

    from app import agent

    usage = NS(input_tokens=1, output_tokens=1)
    replies = iter([
        NS(stop_reason="tool_use", usage=usage,
           content=[NS(type="tool_use", id="t1", name="search_web", input={"query": "port outage odds"})]),
        NS(stop_reason="end_turn", usage=usage, content=[NS(type="text", text="The chance is now 35%.")]),
        NS(stop_reason="end_turn", usage=usage, content=[NS(type="text", text="Rewritten without the web figure.")]),
    ])
    calls = []

    def fake_create(messages, system, final):
        calls.append(final)
        return next(replies)

    monkeypatch.setattr(agent, "read_forecast", lambda rid: published_view(risk_view(rid)))
    monkeypatch.setattr(agent, "_create", fake_create)
    monkeypatch.setattr(agent, "run_tool",
                        lambda name, args, rid: '{"results": [{"text": "Analysts now put the odds at 35%."}]}')
    monkeypatch.setattr(agent.tracing, "record_turn", lambda **kw: None)
    out = agent.run_turn([], "What are the odds now?", "c-web", "cyber-attack-port-shutdowns")
    assert out["answer"] == "Rewritten without the web figure."
    assert len(calls) == 3 and calls[-1] is True  # the repair call ran


def test_route_risk_without_risk_id():
    from app.tools import route_risk

    assert route_risk("What is your published orbital-debris forecast?") == "debris-launch-pause"
    assert route_risk("Could a satellite operator be sued over reentry pollution?") == "satellite-reentry-suit"
    assert route_risk("Which ports would a cyber attack shut?") == "cyber-attack-port-shutdowns"
    assert route_risk("What drives it?", previous="debris-launch-pause") == "debris-launch-pause"
    assert route_risk("What drives it?", ["Tell me about space debris"]) == "debris-launch-pause"
    assert route_risk("Hello") == "cyber-attack-port-shutdowns"


def test_chat_routes_a_named_risk(monkeypatch):
    monkeypatch.setattr(main, "run_turn", lambda h, m, c, rid: {"as_of": "2026-12-03", "answer": rid, "trace_id": "t", "steps": [], "latency_ms": 1})
    c = TestClient(main.app)
    assert c.post("/api/chat", json={"message": "Our orbital debris forecast?", "conversation_id": "r1"}).json()["risk_id"] == "debris-launch-pause"
    assert c.post("/api/chat", json={"message": "Why?", "conversation_id": "r1"}).json()["risk_id"] == "debris-launch-pause"


def test_web_search_uses_perplexity(monkeypatch):
    from types import SimpleNamespace as NS

    from app import tools

    sent = {}

    def post(url, headers, json, timeout):
        sent.update(url=url, headers=headers, body=json)
        return NS(raise_for_status=lambda: None, json=lambda: {"results": [
            {"title": "Port outage", "url": "https://example.org/a", "date": "2026-12-01", "snippet": "x" * 2000}]})

    monkeypatch.setattr(tools.httpx, "post", post)
    monkeypatch.delenv("PERPLEXITY_API_KEY", raising=False)
    monkeypatch.setenv("EXA_API_KEY", "old")
    assert not tools.search_enabled()
    monkeypatch.setenv("PERPLEXITY_API_KEY", "key")
    assert tools.search_enabled()
    out = json.loads(tools.search_web("port outage " * 50))
    assert sent["url"] == "https://api.perplexity.ai/search" and sent["headers"]["Authorization"] == "Bearer key"
    assert len(sent["body"]["query"]) == 300 and "-x.com" in sent["body"]["search_domain_filter"]
    assert out["results"] == [{"title": "Port outage", "url": "https://example.org/a",
                               "published": "2026-12-01", "text": "x" * 1200}]
