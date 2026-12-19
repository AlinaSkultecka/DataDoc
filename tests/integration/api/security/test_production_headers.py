import pytest
from fastapi.testclient import TestClient
from backend.api.main import create_app

@pytest.mark.parametrize('path', ['/', '/health', '/health/live', '/missing'])
def test_security_headers(path):
    with TestClient(create_app()) as client:
        response = client.get(path)
    assert response.headers['X-Frame-Options'] == 'DENY'
    assert response.headers['Referrer-Policy'] == 'no-referrer'
    assert response.headers['X-Content-Type-Options'] == 'nosniff'

def test_health_not_cached():
    with TestClient(create_app()) as client:
        assert client.get('/health/live').headers['Cache-Control'] == 'no-store'
