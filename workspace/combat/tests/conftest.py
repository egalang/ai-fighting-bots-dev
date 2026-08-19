import pytest
from combat.config import DEFAULT_ACTIONS
from combat.models import (
    AICondition,
    BattleConfig,
    ConditionType,
    FighterAIProgram,
    FighterAttributes,
    FighterSnapshot,
)

# ─── Hardcoded Test Fighters ────────────────────────────────────────


def _balanced_attrs() -> FighterAttributes:
    return FighterAttributes(
        power=25, speed=25, stamina=25,
        toughness=15, accuracy=5, agility=5,
    )


def _fast_attrs() -> FighterAttributes:
    return FighterAttributes(
        power=15, speed=40, stamina=20,
        toughness=10, accuracy=10, agility=5,
    )


def _tank_attrs() -> FighterAttributes:
    return FighterAttributes(
        power=15, speed=15, stamina=20,
        toughness=40, accuracy=5, agility=5,
    )


def _glass_cannon_attrs() -> FighterAttributes:
    return FighterAttributes(
        power=40, speed=20, stamina=15,
        toughness=5, accuracy=10, agility=10,
    )


def _slow_attrs() -> FighterAttributes:
    return FighterAttributes(
        power=30, speed=5, stamina=30,
        toughness=20, accuracy=10, agility=5,
    )


def _evader_attrs() -> FighterAttributes:
    return FighterAttributes(
        power=10, speed=20, stamina=20,
        toughness=10, accuracy=10, agility=30,
    )


def _stall_attrs() -> FighterAttributes:
    return FighterAttributes(
        power=10, speed=10, stamina=40,
        toughness=25, accuracy=5, agility=10,
    )


def _low_hp_attrs() -> FighterAttributes:
    """Fighter with minimum toughness — lowest possible max HP."""
    return FighterAttributes(
        power=20, speed=20, stamina=20,
        toughness=1, accuracy=19, agility=20,
    )


# ─── AI Programs ────────────────────────────────────────────────────


def _jab_loop() -> FighterAIProgram:
    return FighterAIProgram(actions=["jab"], repeat=True)


def _jab_cross_loop() -> FighterAIProgram:
    return FighterAIProgram(actions=["jab", "cross"], repeat=True)


def _aggressive_loop() -> FighterAIProgram:
    return FighterAIProgram(
        actions=["jab", "cross", "hook", "uppercut", "high_kick"],
        repeat=True,
    )


def _defensive_loop() -> FighterAIProgram:
    return FighterAIProgram(
        actions=["block", "jab", "block", "cross", "recover"],
        repeat=True,
    )


def _recovery_loop() -> FighterAIProgram:
    return FighterAIProgram(
        actions=["jab", "jab", "recover"],
        repeat=True,
    )


def _condition_stamina_loop() -> FighterAIProgram:
    return FighterAIProgram(
        actions=["jab", "cross"],
        conditions=[
            AICondition(
                condition_type=ConditionType.STAMINA_BELOW,
                value=10,
                action_name="recover",
            )
        ],
        repeat=True,
    )


def _empty_program() -> FighterAIProgram:
    return FighterAIProgram(actions=[], repeat=True)


# ─── Snapshot Factory ───────────────────────────────────────────────


def make_snapshot(
    fighter_id: str,
    attrs: FighterAttributes,
    program: FighterAIProgram,
    name: str = "",
) -> FighterSnapshot:
    return FighterSnapshot(
        fighter_id=fighter_id,
        name=name or fighter_id,
        attributes=attrs,
        ai_program=program,
        action_definitions=dict(DEFAULT_ACTIONS),
    )


# ─── Fixtures ───────────────────────────────────────────────────────


@pytest.fixture
def balanced_snapshot() -> FighterSnapshot:
    return make_snapshot("balanced", _balanced_attrs(), _jab_cross_loop(), "Balanced")


@pytest.fixture
def fast_snapshot() -> FighterSnapshot:
    return make_snapshot("fast", _fast_attrs(), _jab_loop(), "Fast")


@pytest.fixture
def tank_snapshot() -> FighterSnapshot:
    return make_snapshot("tank", _tank_attrs(), _jab_loop(), "Tank")


@pytest.fixture
def glass_cannon_snapshot() -> FighterSnapshot:
    return make_snapshot("glass_cannon", _glass_cannon_attrs(), _aggressive_loop(), "Glass Cannon")


@pytest.fixture
def slow_snapshot() -> FighterSnapshot:
    return make_snapshot("slow", _slow_attrs(), _jab_loop(), "Slow")


@pytest.fixture
def evader_snapshot() -> FighterSnapshot:
    return make_snapshot("evader", _evader_attrs(), _jab_loop(), "Evader")


@pytest.fixture
def stall_snapshot() -> FighterSnapshot:
    return make_snapshot("stall", _stall_attrs(), _defensive_loop(), "Stall")


@pytest.fixture
def low_hp_snapshot() -> FighterSnapshot:
    return make_snapshot("low_hp", _low_hp_attrs(), _jab_loop(), "Low HP")


@pytest.fixture
def recovery_fighter_snapshot() -> FighterSnapshot:
    return make_snapshot("recovery", _balanced_attrs(), _recovery_loop(), "Recovery")


@pytest.fixture
def condition_fighter_snapshot() -> FighterSnapshot:
    return make_snapshot(
        "condition", _balanced_attrs(), _condition_stamina_loop(), "Conditional"
    )


@pytest.fixture
def default_config() -> BattleConfig:
    return BattleConfig()


@pytest.fixture
def engine() -> "CombatEngine":
    from combat.engine import CombatEngine
    return CombatEngine(config=BattleConfig(max_duration=60.0), battle_id=1)
