from __future__ import annotations

from fastapi.testclient import TestClient

from chronos_mesh.main import app


def test_agent_api_feature_flag_disabled(monkeypatch) -> None:
    monkeypatch.setenv("CHRONOS_AGENTS_ENABLED", "false")
    client = TestClient(app)
    assert client.get("/v1/agents").status_code == 404


def test_agent_api_feature_flag_enabled(monkeypatch) -> None:
    monkeypatch.setenv("CHRONOS_AGENTS_ENABLED", "true")
    client = TestClient(app)
    response = client.get("/v1/agents")
    assert response.status_code == 200
    assert response.json()["agents"]
