from unittest.mock import Mock
from backend.api.routers import admin_users
from backend.security.users import DuplicateEmailError

URL = "/api/v1/admin/users"
PAYLOAD = {"email": "new@example.com", "password": "Synthetic-password-2026!", "role": "user"}

def test_anonymous(anonymous_client):
    assert anonymous_client.get(URL).status_code == 401
    assert anonymous_client.post(URL, json=PAYLOAD).status_code == 401

def test_regular_user(authenticated_client):
    assert authenticated_client.get(URL).status_code == 403
    assert authenticated_client.post(URL, json=PAYLOAD).status_code == 403

def test_create(admin_client, api_user, monkeypatch):
    service = Mock(return_value=api_user)
    monkeypatch.setattr(admin_users, "create_user", service)
    response = admin_client.post(URL, json=PAYLOAD)
    assert response.status_code == 201
    assert "password_hash" not in response.json()
    service.assert_called_once()

def test_duplicate(admin_client, monkeypatch):
    monkeypatch.setattr(admin_users, "create_user", Mock(side_effect=DuplicateEmailError()))
    assert admin_client.post(URL, json=PAYLOAD).status_code == 409

def test_origin(admin_client, monkeypatch):
    service = Mock()
    monkeypatch.setattr(admin_users, "create_user", service)
    assert admin_client.post(URL, json=PAYLOAD, headers={"Origin": "https://evil.example"}).status_code == 403
    service.assert_not_called()

def test_list(admin_client, api_db, api_admin):
    api_db.scalars.return_value.all.return_value = [api_admin]
    response = admin_client.get(URL)
    assert response.status_code == 200
    assert response.json()[0]["role"] == "admin"
    assert "password_hash" not in response.json()[0]

def test_admin_deactivation_blocked(admin_client, api_db, api_admin):
    api_db.get.return_value = api_admin
    assert admin_client.patch(f"{URL}/{api_admin.id}", json={"is_active": False}).status_code == 403
