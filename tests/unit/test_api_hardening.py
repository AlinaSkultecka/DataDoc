from unittest.mock import Mock
import pytest
from fastapi.testclient import TestClient
from src.api.main import create_app
from src.api.routers import health, ingestion

@pytest.mark.parametrize("key,header,status", [("",None,503),("x"*32,None,401),("x"*32,"wrong",401)])
def test_protection(monkeypatch,key,header,status):
    monkeypatch.setenv("INGESTION_API_KEY",key)
    service = Mock()
    monkeypatch.setattr(ingestion,"ingest_single",service)
    response = TestClient(create_app()).post("/api/v1/ingestion/article",json={"pmcid":"PMC1"},headers={"X-API-Key":header} if header else {})
    assert response.status_code == status
    service.assert_not_called()

@pytest.mark.parametrize("failed", [False,True])
def test_readiness(monkeypatch,failed):
    monkeypatch.setattr(health,"get_required_env",lambda name: "configured")
    monkeypatch.setattr(health,"check_database",Mock(side_effect=RuntimeError("secret")) if failed else Mock())
    monkeypatch.setattr(health,"get_namespace_count",Mock(return_value=0))
    response = TestClient(create_app()).get("/health/ready")
    assert response.status_code == (503 if failed else 200)
    assert "secret" not in response.text

def test_cors_and_request_id(monkeypatch):
    monkeypatch.setenv("API_CORS_ORIGINS","https://frontend.example")
    client = TestClient(create_app())
    response = client.get("/health/live",headers={"Origin":"https://frontend.example"})
    assert response.headers["access-control-allow-origin"] == "https://frontend.example"
    assert len(response.headers["X-Request-ID"]) == 32
    assert response.json() == {"status":"alive"}

def test_validation_does_not_echo_input():
    response = TestClient(create_app()).post("/api/v1/research",json={"question":{"secret":"private"}})
    assert response.status_code == 422
    assert "private" not in response.text

def test_unhandled_error():
    app = create_app()
    @app.get("/failure")
    def failure():
        raise RuntimeError("secret")
    response = TestClient(app).get("/failure")
    assert response.status_code == 500
    assert "secret" not in response.text
    assert response.headers["X-Request-ID"]
