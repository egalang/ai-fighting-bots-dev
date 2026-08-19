import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


@pytest.fixture
def registered_user():
    resp = client.post(
        "/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "secret123",
        },
    )
    assert resp.status_code == 201
    return resp.json()


@pytest.fixture
def auth_token(registered_user):
    resp = client.post(
        "/auth/login",
        json={"username": "testuser", "password": "secret123"},
    )
    assert resp.status_code == 200
    return resp.json()["access_token"]


def auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


class TestRegistration:
    def test_register_success(self):
        resp = client.post(
            "/auth/register",
            json={
                "username": "alice",
                "email": "alice@example.com",
                "password": "pass1234",
            },
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["username"] == "alice"
        assert data["email"] == "alice@example.com"
        assert "id" in data

    def test_register_duplicate_username(self, registered_user):
        resp = client.post(
            "/auth/register",
            json={
                "username": "testuser",
                "email": "other@example.com",
                "password": "pass1234",
            },
        )
        assert resp.status_code == 409

    def test_register_short_password(self):
        resp = client.post(
            "/auth/register",
            json={
                "username": "bob",
                "email": "bob@example.com",
                "password": "ab",
            },
        )
        assert resp.status_code == 422


class TestLogin:
    def test_login_success(self, registered_user):
        resp = client.post(
            "/auth/login",
            json={"username": "testuser", "password": "secret123"},
        )
        assert resp.status_code == 200
        assert "access_token" in resp.json()

    def test_login_wrong_password(self, registered_user):
        resp = client.post(
            "/auth/login",
            json={"username": "testuser", "password": "wrong"},
        )
        assert resp.status_code == 401

    def test_login_nonexistent_user(self):
        resp = client.post(
            "/auth/login",
            json={"username": "nobody", "password": "pass"},
        )
        assert resp.status_code == 401


class TestMe:
    def test_get_me(self, auth_token):
        resp = client.get("/auth/me", headers=auth_header(auth_token))
        assert resp.status_code == 200
        assert resp.json()["username"] == "testuser"

    def test_get_me_no_token(self):
        resp = client.get("/auth/me")
        assert resp.status_code == 401

    def test_get_me_invalid_token(self):
        resp = client.get("/auth/me", headers=auth_header("bad.token.here"))
        assert resp.status_code == 401
