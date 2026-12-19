from fastapi.testclient import TestClient

from backend.api.main import create_app


client = TestClient(create_app())


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200

    assert response.json() == {
        "name": "DataDoc API",
        "version": "0.1.0",
        "documentation": "/docs",
    }


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_swagger_documentation():
    response = client.get("/docs")

    assert response.status_code == 200


def test_openapi_schema():
    response = client.get("/openapi.json")

    assert response.status_code == 200

    schema = response.json()

    assert schema["info"]["title"] == "DataDoc API"
    assert "/health" in schema["paths"]


def test_unknown_endpoint():
    response = client.get("/unknown")

    assert response.status_code == 404


def test_cors_allowed_origin():
    response = client.get(
        "/health",
        headers={"Origin": "http://localhost:5173"},
    )

    assert response.status_code == 200

    assert (
        response.headers["access-control-allow-origin"]
        == "http://localhost:5173"
    )


def test_cors_disallowed_origin():
    response = client.get(
        "/health",
        headers={"Origin": "https://unknown.example"},
    )

    assert (
        "access-control-allow-origin"
        not in response.headers
    )