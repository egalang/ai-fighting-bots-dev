import pytest
from combat.config import DEFAULT_ACTIONS
from combat.models import (
    ActionType,
    FighterAIProgram,
    FighterAttributes,
    FighterSnapshot,
)
from combat.tests.conftest import make_snapshot


class TestFighterAttributes:
    def test_valid_attributes(self):
        attrs = FighterAttributes(
            power=25, speed=25, stamina=25,
            toughness=15, accuracy=5, agility=5,
        )
        assert attrs.power == 25

    def test_sum_must_be_100(self):
        with pytest.raises(ValueError, match="sum to 100"):
            FighterAttributes(
                power=25, speed=25, stamina=25,
                toughness=15, accuracy=5, agility=10,
            )

    def test_minimum_value(self):
        with pytest.raises(ValueError, match="must be >="):
            FighterAttributes(
                power=0, speed=25, stamina=25,
                toughness=15, accuracy=5, agility=5,
            )

    def test_maximum_value(self):
        with pytest.raises(ValueError, match="must be <="):
            FighterAttributes(
                power=101, speed=0, stamina=0,
                toughness=0, accuracy=0, agility=0,
            )

    def test_max_hp_formula(self):
        attrs = FighterAttributes(
            power=25, speed=25, stamina=25,
            toughness=15, accuracy=5, agility=5,
        )
        assert attrs.max_hp == 115  # 100 + 15

    def test_max_hp_minimum_toughness(self):
        attrs = FighterAttributes(
            power=20, speed=20, stamina=20,
            toughness=1, accuracy=19, agility=20,
        )
        assert attrs.max_hp == 101  # 100 + 1


class TestActionLibrary:
    def test_all_actions_present(self):
        expected = [
            "jab", "cross", "hook", "uppercut",
            "low_kick", "high_kick", "block", "dodge", "recover",
        ]
        for name in expected:
            assert name in DEFAULT_ACTIONS, f"Missing action: {name}"

    def test_offensive_actions_have_damage(self):
        for name, action in DEFAULT_ACTIONS.items():
            if action.category == ActionType.OFFENSIVE:
                assert action.base_damage > 0, f"{name} should have damage"

    def test_defensive_actions_no_damage(self):
        for name in ["block", "dodge"]:
            assert DEFAULT_ACTIONS[name].base_damage == 0

    def test_recover_no_cost(self):
        assert DEFAULT_ACTIONS["recover"].stamina_cost == 0

    def test_all_actions_have_execution_time(self):
        for name, action in DEFAULT_ACTIONS.items():
            assert action.base_execution_time > 0, f"{name} missing execution time"


class TestFighterSnapshot:
    def test_snapshot_creation(self):
        attrs = FighterAttributes(
            power=25, speed=25, stamina=25,
            toughness=15, accuracy=5, agility=5,
        )
        program = FighterAIProgram(actions=["jab", "cross"], repeat=True)
        snapshot = make_snapshot("test_fighter", attrs, program, "Test Fighter")

        assert snapshot.fighter_id == "test_fighter"
        assert snapshot.name == "Test Fighter"
        assert snapshot.attributes.max_hp == 115
        assert len(snapshot.action_definitions) == 9
