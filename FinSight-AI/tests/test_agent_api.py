from fastapi.testclient import TestClient

from src.api.main import app


def test_agent_requires_service_authentication(monkeypatch):
    client = TestClient(app)
    monkeypatch.delenv("AGENT_SERVICE_TOKEN", raising=False)
    assert client.post("/agent/execute", json={}).status_code == 503
    monkeypatch.setenv("AGENT_SERVICE_TOKEN", "test-token")
    assert client.post("/agent/execute", json={}, headers={"Authorization": "Bearer wrong"}).status_code == 401
    assert client.post("/ask", json={}).status_code == 401


def test_agent_uses_scoped_snapshot_not_legacy_database(monkeypatch):
    monkeypatch.setenv("AGENT_SERVICE_TOKEN", "test-token")

    def forbid_database():
        raise AssertionError("The scoped agent must not query the legacy database")

    monkeypatch.setattr("src.agents.tools.get_engine", forbid_database)
    client = TestClient(app)
    payload = {
        "question": "Show my top expenses",
        "profile_type": "personal",
        "transactions": [
            {"profile_type": "personal", "transaction_date": "2026-01-01", "category": "rent", "direction": "expense", "amount": "10.00"},
            {"profile_type": "personal", "transaction_date": "2026-01-02", "category": "rent", "direction": "expense", "amount": "20.00"},
        ],
    }
    response = client.post("/agent/execute", json=payload, headers={"Authorization": "Bearer test-token"})
    assert response.status_code == 200, response.text
    assert "$30.00" in response.json()["response"]

    payload["transactions"][0]["profile_type"] = "business"
    response = client.post("/agent/execute", json=payload, headers={"Authorization": "Bearer test-token"})
    assert response.status_code == 400
