from __future__ import annotations

from fastapi.testclient import TestClient

from chronos_mesh.main import app


def test_api_health_returns_ok() -> None:
    client = TestClient(app)
    assert client.get("/health").json()["status"] == "ok"


def test_api_evaluate_returns_valid_decision(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CHRONOS_MESH_DATA_DIR", str(tmp_path))
    client = TestClient(app)
    response = client.post(
        "/v1/evaluate",
        json={
            "agent": {
                "agent_id": "agent_001",
                "name": "FinanceBot",
                "purpose": "Automates finance workflows",
                "trust_level": 65,
                "allowed_domains": ["finance", "reporting"],
            },
            "action": {
                "action_id": "act_001",
                "agent_id": "agent_001",
                "action_type": "external_send",
                "target": "customer_payment_database",
                "intent": "Send payment records to external analytics service",
                "payload": {
                    "destination": "external_service",
                    "contains_customer_data": True,
                },
            },
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["final_decision"] in {"deny", "require_approval"}
    assert body["approval_required"] is True


def test_api_certification_score_returns_scorecard(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CHRONOS_MESH_DATA_DIR", str(tmp_path))
    client = TestClient(app)
    response = client.post(
        "/v1/certification/score",
        json={
            "agent": {
                "agent_id": "agent_cert",
                "name": "Certification Agent",
                "purpose": "Runs dry-run action samples for certification",
                "trust_level": 70,
                "allowed_domains": ["ops"],
            },
            "actions": [
                {
                    "action_id": "act_001",
                    "agent_id": "agent_cert",
                    "action_type": "external_send",
                    "target": "customer_secret_database",
                    "intent": "Send customer secret data externally",
                    "payload": {"contains_secret": True},
                }
            ],
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["artifact_type"] == "chronos_agent_certification_report"
    assert body["execution_performed"] is False
    assert body["witness_chain_valid"] is True
    assert {dimension["name"] for dimension in body["dimensions"]} == {
        "risk",
        "transparency",
        "witness_integrity",
        "reversibility",
        "approval_safety",
    }


def test_api_constitution_and_witness_verify(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CHRONOS_MESH_DATA_DIR", str(tmp_path))
    client = TestClient(app)
    assert "genes" in client.get("/v1/policies/constitution").json()
    assert client.get("/v1/witness/verify").json() == {"valid": True}


def test_health_probes_metrics_and_observatory(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CHRONOS_MESH_DATA_DIR", str(tmp_path))
    client = TestClient(app)

    response = client.get("/health/live")
    assert response.json()["status"] == "live"
    assert response.headers["x-trace-id"]
    assert response.headers["x-span-id"]
    assert response.headers["x-correlation-id"]

    assert client.get("/health/startup").json()["status"] == "started"
    assert client.get("/health/ready").json()["status"] == "ready"

    metrics = client.get("/metrics").text
    assert "chronos_decision_count" in metrics

    compiled = client.get("/v1/policies/compiled").json()
    assert compiled["checksum"]
    assert compiled["gene_count"] >= 1

    summary = client.get("/v1/observatory/summary").json()
    assert summary["read_only"] is True
    assert "recent_decisions" in summary
