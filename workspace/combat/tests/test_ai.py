from combat.ai import evaluate_ai
from combat.config import DEFAULT_ACTIONS
from combat.models import (
    ActiveFighter,
    AICondition,
    ConditionType,
    FighterAIProgram,
    FighterAttributes,
    FighterSnapshot,
)
from combat.tests.conftest import make_snapshot


def _make_active(
    runtime_stamina: int = 25,
    hp: float = 115.0,
    program=None,
) -> ActiveFighter:
    attrs = FighterAttributes(
        power=25, speed=25, stamina=25,
        toughness=15, accuracy=5, agility=5,
    )
    if program is None:
        program = FighterAIProgram(actions=["jab", "cross"], repeat=True)
    snapshot = make_snapshot("test", attrs, program)
    return ActiveFighter(snapshot=snapshot, hp=hp, stamina=runtime_stamina)


class TestAIEvaluator:
    def test_selects_first_action(self):
        fighter = _make_active(runtime_stamina=25)
        pending = evaluate_ai(fighter, 0.0)
        assert pending.actual_action == "jab"

    def test_selects_second_action(self):
        fighter = _make_active(runtime_stamina=25)
        pending = evaluate_ai(fighter, 0.15)
        assert pending.actual_action == "cross"

    def test_fallback_when_insufficient_stamina(self):
        fighter = _make_active(runtime_stamina=0)
        pending = evaluate_ai(fighter, 0.0)
        assert pending.actual_action == "recover"
        assert pending.was_fallback is True

    def test_condition_stamina_below(self):
        program = FighterAIProgram(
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
        fighter = _make_active(runtime_stamina=5, program=program)
        pending = evaluate_ai(fighter, 0.0)
        assert pending.actual_action == "recover"

    def test_condition_hp_below(self):
        program = FighterAIProgram(
            actions=["jab", "cross"],
            conditions=[
                AICondition(
                    condition_type=ConditionType.HP_BELOW,
                    value=50.0,
                    action_name="block",
                )
            ],
            repeat=True,
        )
        fighter = _make_active(hp=40.0, program=program)
        pending = evaluate_ai(fighter, 0.0)
        assert pending.actual_action == "block"

    def test_condition_not_met(self):
        program = FighterAIProgram(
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
        fighter = _make_active(runtime_stamina=25, program=program)
        pending = evaluate_ai(fighter, 0.0)
        assert pending.actual_action == "jab"

    def test_empty_program_fallback(self):
        program = FighterAIProgram(actions=[], repeat=True)
        fighter = _make_active(runtime_stamina=25, program=program)
        pending = evaluate_ai(fighter, 0.0)
        assert pending.actual_action == "recover"

    def test_fallback_to_block(self):
        # Use a program with high-cost actions so fallback triggers
        program = FighterAIProgram(actions=["high_kick"], repeat=True)
        fighter = _make_active(runtime_stamina=1, program=program)
        pending = evaluate_ai(fighter, 0.0)
        assert pending.actual_action == "block"
        assert pending.was_fallback is True
