import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _register_and_login(username: str = "battler", email: str = "bat@test.com") -> str:
    client.post(
        "/auth/register",
        json={"username": username, "email": email, "password": "pass1234"},
    )
    resp = client.post(
        "/auth/login",
        json={"username": username, "password": "pass1234"},
    )
    return resp.json()["access_token"]


def _auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def _create_fighter(token: str, name: str = "Fighter A") -> dict:
    resp = client.post(
        "/fighters",
        json={
            "name": name,
            "description": "test",
            "power": 25,
            "speed": 25,
            "stamina": 25,
            "toughness": 15,
            "accuracy": 5,
            "agility": 5,
        },
        headers=_auth_headers(token),
    )
    return resp.json()


def _set_program(token: str, fighter_id: int):
    client.put(
        f"/fighters/{fighter_id}/program",
        json={
            "actions": [
                {"sequence": 0, "action_name": "jab"},
                {"sequence": 1, "action_name": "cross"},
                {"sequence": 2, "action_name": "recover"},
            ],
            "repeat": True,
        },
        headers=_auth_headers(token),
    )


def _publish(token: str, fighter_id: int):
    client.post(f"/fighters/{fighter_id}/publish", headers=_auth_headers(token))


class TestChallenge:
    def test_challenge_success(self):
        token_a = _register_and_login("alpha", "a@test.com")
        token_b = _register_and_login("bravo", "b@test.com")

        fa = _create_fighter(token_a, "Alpha Bot")
        fb = _create_fighter(token_b, "Bravo Bot")

        _set_program(token_a, fa["id"])
        _set_program(token_b, fb["id"])

        _publish(token_a, fa["id"])
        _publish(token_b, fb["id"])

        resp = client.post(
            "/battles/challenge",
            json={"attacker_fighter_id": fa["id"], "target_fighter_id": fb["id"]},
            headers=_auth_headers(token_a),
        )
        assert resp.status_code == 201
        data = resp.json()
        assert data["status"] == "completed"
        assert data["seed"] > 0
        assert data["event_count"] > 0
        assert data["duration"] > 0
        assert data["fighter_a_name"] == "Alpha Bot"
        assert data["fighter_b_name"] == "Bravo Bot"

    def test_challenge_self_blocked(self):
        token = _register_and_login("solo", "s@test.com")
        f = _create_fighter(token, "Solo")
        _set_program(token, f["id"])
        _publish(token, f["id"])

        resp = client.post(
            "/battles/challenge",
            json={"attacker_fighter_id": f["id"], "target_fighter_id": f["id"]},
            headers=_auth_headers(token),
        )
        assert resp.status_code == 422

    def test_challenge_unpublished_target(self):
        token_a = _register_and_login("alpha2", "a2@test.com")
        token_b = _register_and_login("bravo2", "b2@test.com")

        fa = _create_fighter(token_a, "Alpha2")
        fb = _create_fighter(token_b, "Bravo2")

        _set_program(token_a, fa["id"])
        _publish(token_a, fa["id"])
        # fb not published

        resp = client.post(
            "/battles/challenge",
            json={"attacker_fighter_id": fa["id"], "target_fighter_id": fb["id"]},
            headers=_auth_headers(token_a),
        )
        assert resp.status_code == 404

    def test_challenge_no_own_published_fighter(self):
        token_a = _register_and_login("alpha3", "a3@test.com")
        token_b = _register_and_login("bravo3", "b3@test.com")

        fa = _create_fighter(token_a, "Alpha3")
        fb = _create_fighter(token_b, "Bravo3")

        _set_program(token_b, fb["id"])
        _publish(token_b, fb["id"])
        # fa not published

        resp = client.post(
            "/battles/challenge",
            json={"attacker_fighter_id": fa["id"], "target_fighter_id": fb["id"]},
            headers=_auth_headers(token_a),
        )
        assert resp.status_code == 404


class TestBattleHistory:
    def test_list_battles_empty(self):
        token = _register_and_login("hist1", "h1@test.com")
        resp = client.get("/battles", headers=_auth_headers(token))
        assert resp.status_code == 200
        assert resp.json() == []

    def test_list_battles_after_challenge(self):
        token_a = _register_and_login("hist_a", "ha@test.com")
        token_b = _register_and_login("hist_b", "hb@test.com")

        fa = _create_fighter(token_a, "HistA")
        fb = _create_fighter(token_b, "HistB")

        _set_program(token_a, fa["id"])
        _set_program(token_b, fb["id"])

        _publish(token_a, fa["id"])
        _publish(token_b, fb["id"])

        client.post(
            "/battles/challenge",
            json={"attacker_fighter_id": fa["id"], "target_fighter_id": fb["id"]},
            headers=_auth_headers(token_a),
        )

        resp = client.get("/battles", headers=_auth_headers(token_a))
        assert resp.status_code == 200
        assert len(resp.json()) == 1


class TestBattleDetail:
    def test_get_battle_detail(self):
        token_a = _register_and_login("det_a", "da@test.com")
        token_b = _register_and_login("det_b", "db@test.com")

        fa = _create_fighter(token_a, "DetA")
        fb = _create_fighter(token_b, "DetB")

        _set_program(token_a, fa["id"])
        _set_program(token_b, fb["id"])

        _publish(token_a, fa["id"])
        _publish(token_b, fb["id"])

        battle_resp = client.post(
            "/battles/challenge",
            json={"attacker_fighter_id": fa["id"], "target_fighter_id": fb["id"]},
            headers=_auth_headers(token_a),
        )
        battle_id = battle_resp.json()["id"]

        resp = client.get(f"/battles/{battle_id}", headers=_auth_headers(token_a))
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["events"]) > 0
        assert data["status"] == "completed"


class TestPublishedList:
    def test_list_published(self):
        token_a = _register_and_login("pub1", "p1@test.com")
        token_b = _register_and_login("pub2", "p2@test.com")

        fa = _create_fighter(token_a, "PubA")
        fb = _create_fighter(token_b, "PubB")

        _set_program(token_a, fa["id"])
        _set_program(token_b, fb["id"])

        _publish(token_a, fa["id"])
        _publish(token_b, fb["id"])

        resp = client.get("/battles/published/list")
        assert resp.status_code == 200
        data = resp.json()
        fighters = data["fighters"]
        assert data["total"] == 2
        assert len(fighters) == 2
        assert fighters[0]["status"] == "published"


class TestDeterminism:
    def test_same_seed_same_result(self):
        token_a = _register_and_login("det_a2", "da2@test.com")
        token_b = _register_and_login("det_b2", "db2@test.com")

        fa = _create_fighter(token_a, "DetA2")
        fb = _create_fighter(token_b, "DetB2")

        _set_program(token_a, fa["id"])
        _set_program(token_b, fb["id"])

        _publish(token_a, fa["id"])
        _publish(token_b, fb["id"])

        from combat.engine import CombatEngine
        from combat.models import FighterAttributes, FighterAIProgram, FighterSnapshot
        from combat.config import DEFAULT_ACTIONS
        from combat.models import Action as CombatAction, ActionType

        attrs_a = FighterAttributes(power=25, speed=25, stamina=25, toughness=15, accuracy=5, agility=5)
        attrs_b = FighterAttributes(power=25, speed=25, stamina=25, toughness=15, accuracy=5, agility=5)

        program = FighterAIProgram(actions=["jab", "cross", "recover"], repeat=True)

        def make_snapshot(fid, name, attrs):
            return FighterSnapshot(
                fighter_id=fid,
                name=name,
                attributes=attrs,
                ai_program=program,
                action_definitions={k: v for k, v in DEFAULT_ACTIONS.items()},
            )

        snap_a = make_snapshot("1", "A", attrs_a)
        snap_b = make_snapshot("2", "B", attrs_b)

        seed = 12345
        engine1 = CombatEngine(battle_id=1)
        r1 = engine1.run_battle(snap_a, snap_b, seed)

        engine2 = CombatEngine(battle_id=2)
        r2 = engine2.run_battle(snap_a, snap_b, seed)

        assert r1.winner_id == r2.winner_id
        assert r1.duration == r2.duration
        assert r1.event_count == r2.event_count
        assert r1.final_hp_a == r2.final_hp_a
        assert r1.final_hp_b == r2.final_hp_b


class TestLeaderboard:
    def test_leaderboard_empty(self):
        resp = client.get("/fighters/rating/leaderboard")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 0
        assert data["entries"] == []

    def test_leaderboard_returns_published(self):
        token_a = _register_and_login("lb_a", "lba@test.com")
        token_b = _register_and_login("lb_b", "lbb@test.com")
        fa = _create_fighter(token_a, "LBA")
        fb = _create_fighter(token_b, "LBB")
        _set_program(token_a, fa["id"])
        _set_program(token_b, fb["id"])
        _publish(token_a, fa["id"])
        _publish(token_b, fb["id"])

        resp = client.get("/fighters/rating/leaderboard")
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 2
        assert len(data["entries"]) == 2
        # Both start at 1500
        assert all(e["rating"] == 1500 for e in data["entries"])
        # Ranks assigned
        assert data["entries"][0]["rank"] == 1
        assert data["entries"][1]["rank"] == 2

    def test_leaderboard_after_battle(self):
        token_a = _register_and_login("lb2_a", "lb2a@test.com")
        token_b = _register_and_login("lb2_b", "lb2b@test.com")
        fa = _create_fighter(token_a, "LBA2")
        fb = _create_fighter(token_b, "LBB2")
        _set_program(token_a, fa["id"])
        _set_program(token_b, fb["id"])
        _publish(token_a, fa["id"])
        _publish(token_b, fb["id"])

        # Run a battle
        client.post(
            "/battles/challenge",
            json={"attacker_fighter_id": fa["id"], "target_fighter_id": fb["id"]},
            headers=_auth_headers(token_a),
        )

        resp = client.get("/fighters/rating/leaderboard")
        data = resp.json()
        ratings = [e["rating"] for e in data["entries"]]
        # Winner should have higher rating than 1500
        assert max(ratings) > 1500


class TestRatingHistory:
    def test_history_empty(self):
        token = _register_and_login("rh_a", "rha@test.com")
        fa = _create_fighter(token, "RHA")
        resp = client.get(f"/fighters/{fa['id']}/rating/history")
        assert resp.status_code == 200
        data = resp.json()
        assert data["fighter_name"] == "RHA"
        assert data["current_rating"] == 1500
        assert data["history"] == []

    def test_history_after_battle(self):
        token_a = _register_and_login("rh2_a", "rh2a@test.com")
        token_b = _register_and_login("rh2_b", "rh2b@test.com")
        fa = _create_fighter(token_a, "RHA2")
        fb = _create_fighter(token_b, "RHB2")
        _set_program(token_a, fa["id"])
        _set_program(token_b, fb["id"])
        _publish(token_a, fa["id"])
        _publish(token_b, fb["id"])

        client.post(
            "/battles/challenge",
            json={"attacker_fighter_id": fa["id"], "target_fighter_id": fb["id"]},
            headers=_auth_headers(token_a),
        )

        resp = client.get(f"/fighters/{fa['id']}/rating/history")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["history"]) == 1
        entry = data["history"][0]
        assert entry["rating_before"] == 1500
        assert entry["rating_after"] == data["current_rating"]
        assert entry["rating_change"] == data["current_rating"] - 1500
        assert entry["opponent_name"] == "RHB2"
        assert entry["result"] in ("win", "loss", "draw")

    def test_history_not_found(self):
        resp = client.get("/fighters/99999/rating/history")
        assert resp.status_code == 404
