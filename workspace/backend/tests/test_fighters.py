import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


@pytest.fixture
def auth_token():
    client.post(
        "/auth/register",
        json={
            "username": "fighter_user",
            "email": "fig@example.com",
            "password": "pass1234",
        },
    )
    resp = client.post(
        "/auth/login",
        json={"username": "fighter_user", "password": "pass1234"},
    )
    return resp.json()["access_token"]


def auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


VALID_FIGHTER = {
    "name": "Iron Mike",
    "description": "A balanced fighter",
    "power": 25,
    "speed": 25,
    "stamina": 25,
    "toughness": 15,
    "accuracy": 5,
    "agility": 5,
}


class TestFighterCRUD:
    def test_create_fighter(self, auth_token):
        resp = client.post(
            "/fighters",
            json=VALID_FIGHTER,
            headers=auth_header(auth_token),
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["name"] == "Iron Mike"
        assert data["max_hp"] == 115  # 100 + 15 toughness
        assert data["status"] == "draft"

    def test_create_fighter_bad_points(self, auth_token):
        bad = {**VALID_FIGHTER, "power": 30}
        resp = client.post(
            "/fighters", json=bad, headers=auth_header(auth_token)
        )
        assert resp.status_code == 422

    def test_list_fighters(self, auth_token):
        client.post(
            "/fighters",
            json=VALID_FIGHTER,
            headers=auth_header(auth_token),
        )
        resp = client.get("/fighters", headers=auth_header(auth_token))
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 1
        assert data["fighters"][0]["name"] == "Iron Mike"

    def test_get_fighter(self, auth_token):
        create = client.post(
            "/fighters",
            json=VALID_FIGHTER,
            headers=auth_header(auth_token),
        )
        fid = create.json()["id"]
        resp = client.get(
            f"/fighters/{fid}", headers=auth_header(auth_token)
        )
        assert resp.status_code == 200
        assert resp.json()["id"] == fid

    def test_get_fighter_not_found(self, auth_token):
        resp = client.get("/fighters/9999", headers=auth_header(auth_token))
        assert resp.status_code == 404

    def test_update_fighter(self, auth_token):
        create = client.post(
            "/fighters",
            json=VALID_FIGHTER,
            headers=auth_header(auth_token),
        )
        fid = create.json()["id"]
        resp = client.patch(
            f"/fighters/{fid}",
            json={"name": "Speed Demon", "power": 20, "speed": 30},
            headers=auth_header(auth_token),
        )
        assert resp.status_code == 200
        assert resp.json()["name"] == "Speed Demon"
        assert resp.json()["power"] == 20
        assert resp.json()["speed"] == 30

    def test_delete_fighter(self, auth_token):
        create = client.post(
            "/fighters",
            json=VALID_FIGHTER,
            headers=auth_header(auth_token),
        )
        fid = create.json()["id"]
        resp = client.delete(
            f"/fighters/{fid}", headers=auth_header(auth_token)
        )
        assert resp.status_code == 204
        resp = client.get(
            f"/fighters/{fid}", headers=auth_header(auth_token)
        )
        assert resp.status_code == 404


class TestPublish:
    def test_publish_without_program_fails(self, auth_token):
        create = client.post(
            "/fighters",
            json=VALID_FIGHTER,
            headers=auth_header(auth_token),
        )
        fid = create.json()["id"]
        resp = client.post(
            f"/fighters/{fid}/publish",
            headers=auth_header(auth_token),
        )
        assert resp.status_code == 422

    def test_publish_with_program(self, auth_token):
        create = client.post(
            "/fighters",
            json=VALID_FIGHTER,
            headers=auth_header(auth_token),
        )
        fid = create.json()["id"]
        client.put(
            f"/fighters/{fid}/program",
            json={
                "actions": [
                    {"sequence": 0, "action_name": "jab"},
                    {"sequence": 1, "action_name": "cross"},
                    {"sequence": 2, "action_name": "recover"},
                ],
                "repeat": True,
            },
            headers=auth_header(auth_token),
        )
        resp = client.post(
            f"/fighters/{fid}/publish",
            headers=auth_header(auth_token),
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "published"

    def test_unpublish(self, auth_token):
        create = client.post(
            "/fighters",
            json=VALID_FIGHTER,
            headers=auth_header(auth_token),
        )
        fid = create.json()["id"]
        client.put(
            f"/fighters/{fid}/program",
            json={
                "actions": [{"sequence": 0, "action_name": "jab"}],
                "repeat": True,
            },
            headers=auth_header(auth_token),
        )
        client.post(
            f"/fighters/{fid}/publish",
            headers=auth_header(auth_token),
        )
        resp = client.post(
            f"/fighters/{fid}/unpublish",
            headers=auth_header(auth_token),
        )
        assert resp.status_code == 200
        assert resp.json()["status"] == "draft"


class TestAIProgram:
    def test_update_and_get_program(self, auth_token):
        create = client.post(
            "/fighters",
            json=VALID_FIGHTER,
            headers=auth_header(auth_token),
        )
        fid = create.json()["id"]
        program = {
            "actions": [
                {"sequence": 0, "action_name": "jab"},
                {"sequence": 1, "action_name": "cross"},
                {"sequence": 2, "action_name": "hook"},
                {"sequence": 3, "action_name": "recover"},
            ],
            "repeat": True,
        }
        resp = client.put(
            f"/fighters/{fid}/program",
            json=program,
            headers=auth_header(auth_token),
        )
        assert resp.status_code == 200
        assert len(resp.json()["actions"]) == 4

        resp = client.get(
            f"/fighters/{fid}/program",
            headers=auth_header(auth_token),
        )
        assert resp.status_code == 200
        assert resp.json()["actions"][0]["action_name"] == "jab"

    def test_invalid_action_name(self, auth_token):
        create = client.post(
            "/fighters",
            json=VALID_FIGHTER,
            headers=auth_header(auth_token),
        )
        fid = create.json()["id"]
        resp = client.put(
            f"/fighters/{fid}/program",
            json={
                "actions": [{"sequence": 0, "action_name": "fireball"}],
                "repeat": True,
            },
            headers=auth_header(auth_token),
        )
        assert resp.status_code == 422


class TestActions:
    def test_list_actions(self):
        resp = client.get("/fighters/actions/all")
        assert resp.status_code == 200
        actions = resp.json()
        assert len(actions) == 9
        names = {a["name"] for a in actions}
        assert "jab" in names
        assert "recover" in names
