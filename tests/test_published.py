import json
from types import SimpleNamespace

import httpx
import pytest
from fastapi.testclient import TestClient

from app import agent, main, published
from app.tools import run_tool
from .public_view import risk_view


def test_two_turns_follow_the_published_run(monkeypatch):
    view = risk_view()
    monkeypatch.setenv("QRISK_AGENT_SECRET", "test")
    monkeypatch.setenv("XRISK_URL", "https://forecast.test")
    reads = []

    def get(url, *, headers, timeout):
        assert url == "https://forecast.test/api/agent/risks/satellite-reentry-suit"
        assert headers == {"x-api-key": "test"}
        reads.append(view["asOf"])
        return httpx.Response(200, json={"risk": view}, request=httpx.Request("GET", url))

    monkeypatch.setattr(httpx, "get", get)
    monkeypatch.setattr(agent.tracing, "record_turn", lambda **kw: None)

    def model(messages, system, final):
        assert view["asOf"][:10] in system and view["lossForecast"]["definition"]["label"] in system
        usage = SimpleNamespace(input_tokens=1, output_tokens=1)
        if isinstance(messages[-1]["content"], str):
            tool = SimpleNamespace(type="tool_use", name="get_loss", input={}, id="loss")
            return SimpleNamespace(stop_reason="tool_use", usage=usage, content=[tool])
        data = json.loads(messages[-1]["content"][0]["content"])
        answer = " / ".join((data["average_if_event"]["mean"], data["median_if_event"],
                            data["expected_loss_by_deadline"]["mean"], data["definition"]["notCovered"][0]))
        return SimpleNamespace(stop_reason="end_turn", usage=usage, content=[SimpleNamespace(type="text", text=answer)])

    monkeypatch.setattr(agent, "_create", model)
    c = TestClient(main.app)
    body = {"message": "Why are the loss estimates so low?", "risk_id": view["id"]}
    first = c.post("/api/chat", json=body).json()
    assert first["answer"] == "$3 million / $20 thousand / $800 thousand / self-insured retentions"
    assert first["as_of"] == view["asOf"]
    view["asOf"] = "2026-12-04T12:00:00Z"
    view["lossForecast"]["median"] = 150_000
    view["lossForecast"]["definition"]["label"] = "Covered defense costs"
    second = c.post("/api/chat", json={**body, "message": "What about the median?",
                                      "conversation_id": first["conversation_id"]}).json()
    assert second["as_of"] == view["asOf"] and "$150 thousand" in second["answer"]
    assert reads == [first["as_of"], second["as_of"]]


def test_legacy_bounds_and_absent_loss():
    v = risk_view()
    v["lossForecast"]["average"] = {"kind": "bounds", "lo": 20, "hi": 40, "point": 30}
    v["lossForecast"]["median"] = None
    loss = published.published_view(v)["loss"]
    assert loss["average_if_event"] == {"lower_bound": "$20", "upper_bound": "$40"}
    assert loss["median_if_event"] is None
    v.update(lossForecast=None, lossWhy="The outcome is an approval.")
    assert published.published_view(v)["loss"] == {"available": False, "reason": v["lossWhy"]}


def test_forecast_read_failure_does_not_use_stale_figures(monkeypatch):
    monkeypatch.delenv("QRISK_AGENT_SECRET", raising=False)
    c = TestClient(main.app)
    assert c.post("/api/chat", json={"message": "How much?"}).status_code == 503
    monkeypatch.setenv("QRISK_AGENT_SECRET", "test")
    monkeypatch.setattr(httpx, "get", lambda *a, **k: httpx.Response(200, json={"risk": {}}, request=httpx.Request("GET", "https://forecast.test")))
    with pytest.raises(published.ForecastUnavailable):
        published.read_forecast("satellite-reentry-suit")


def test_supporting_risk_reads_its_own_run(monkeypatch):
    from app import tools
    parent = risk_view()
    parent["forecasts"] = [{"href": "/risk/supporting"}, {"href": "/risk/supporting"}]
    child = risk_view("supporting")
    child["forecast"] = 0.4
    seen = []
    def read(rid):
        seen.append(rid)
        return published.published_view(child)
    monkeypatch.setattr(tools, "read_forecast", read)
    data = json.loads(run_tool("get_supporting_risks", {}, published.published_view(parent)))
    assert seen == ["supporting"] and data["supporting_forecasts"][0]["published_forecast"] == "40%"
