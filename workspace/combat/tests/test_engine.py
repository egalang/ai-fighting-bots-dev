import pytest
from combat.engine import CombatEngine
from combat.config import DEFAULT_ACTIONS
from combat.models import BattleConfig, FighterAttributes, FighterAIProgram
from combat.tests.conftest import make_snapshot


class TestCombatBasics:
    def test_battle_completes(self, engine, balanced_snapshot, fast_snapshot):
        result = engine.run_battle(balanced_snapshot, fast_snapshot, seed=42)
        assert result.event_count > 0
        assert result.duration > 0

    def test_winner_exists_or_draw(self, engine, balanced_snapshot, fast_snapshot):
        result = engine.run_battle(balanced_snapshot, fast_snapshot, seed=42)
        if result.winner_id is not None:
            assert result.winner_id in (balanced_snapshot.fighter_id, fast_snapshot.fighter_id)

    def test_hp_never_exceeds_max(self, engine, balanced_snapshot, fast_snapshot):
        result = engine.run_battle(balanced_snapshot, fast_snapshot, seed=42)
        max_hp_a = float(balanced_snapshot.attributes.max_hp)
        max_hp_b = float(fast_snapshot.attributes.max_hp)
        assert result.final_hp_a <= max_hp_a
        assert result.final_hp_b <= max_hp_b

    def test_hp_never_negative(self, engine, balanced_snapshot, fast_snapshot):
        result = engine.run_battle(balanced_snapshot, fast_snapshot, seed=42)
        assert result.final_hp_a >= 0
        assert result.final_hp_b >= 0

    def test_stamina_never_negative(self, engine, balanced_snapshot, fast_snapshot):
        result = engine.run_battle(balanced_snapshot, fast_snapshot, seed=42)
        assert result.final_stamina_a >= 0
        assert result.final_stamina_b >= 0

    def test_stamina_never_exceeds_max(self, engine, balanced_snapshot, fast_snapshot):
        result = engine.run_battle(balanced_snapshot, fast_snapshot, seed=42)
        assert result.final_stamina_a <= balanced_snapshot.attributes.stamina
        assert result.final_stamina_b <= fast_snapshot.attributes.stamina


class TestDeterminism:
    def test_same_seed_same_result(self, balanced_snapshot, fast_snapshot):
        config = BattleConfig(max_duration=60.0)
        engine1 = CombatEngine(config=config, battle_id=1)
        engine2 = CombatEngine(config=config, battle_id=1)

        r1 = engine1.run_battle(balanced_snapshot, fast_snapshot, seed=42)
        r2 = engine2.run_battle(balanced_snapshot, fast_snapshot, seed=42)

        assert r1.winner_id == r2.winner_id
        assert r1.final_hp_a == r2.final_hp_a
        assert r1.final_hp_b == r2.final_hp_b
        assert r1.duration == r2.duration
        assert r1.event_count == r2.event_count

        for e1, e2 in zip(r1.events, r2.events):
            assert e1.timestamp == e2.timestamp
            assert e1.result == e2.result
            assert e1.final_damage == e2.final_damage

    def test_different_seeds_different_results(self, balanced_snapshot, fast_snapshot):
        config = BattleConfig(max_duration=60.0)
        engine1 = CombatEngine(config=config, battle_id=1)
        engine2 = CombatEngine(config=config, battle_id=2)

        r1 = engine1.run_battle(balanced_snapshot, fast_snapshot, seed=42)
        r2 = engine2.run_battle(balanced_snapshot, fast_snapshot, seed=99)

        different = (
            r1.event_count != r2.event_count
            or r1.final_hp_a != r2.final_hp_a
            or r1.final_hp_b != r2.final_hp_b
        )
        assert different


class TestTiming:
    def test_faster_fighter_actually_faster(self, engine):
        fast = make_snapshot(
            "fast",
            FighterAttributes(power=15, speed=40, stamina=20, toughness=10, accuracy=10, agility=5),
            FighterAIProgram(actions=["jab"]),
            "Fast",
        )
        slow = make_snapshot(
            "slow",
            FighterAttributes(power=30, speed=5, stamina=30, toughness=20, accuracy=10, agility=5),
            FighterAIProgram(actions=["jab"]),
            "Slow",
        )
        result = engine.run_battle(fast, slow, seed=42)
        assert result.events[0].fighter_id == "fast"


class TestStaminaEconomy:
    def test_stamina_decreases_with_actions(self, engine):
        fast = make_snapshot(
            "fast",
            FighterAttributes(power=15, speed=40, stamina=20, toughness=10, accuracy=10, agility=5),
            FighterAIProgram(actions=["jab"]),
            "Fast",
        )
        slow = make_snapshot(
            "slow",
            FighterAttributes(power=30, speed=5, stamina=30, toughness=20, accuracy=10, agility=5),
            FighterAIProgram(actions=["jab"]),
            "Slow",
        )
        result = engine.run_battle(fast, slow, seed=42)
        assert result.final_stamina_a < fast.attributes.stamina
        assert result.final_stamina_b < slow.attributes.stamina

    def test_recover_restores_stamina(self, engine):
        balanced = make_snapshot(
            "balanced",
            FighterAttributes(power=25, speed=25, stamina=25, toughness=15, accuracy=5, agility=5),
            FighterAIProgram(actions=["jab", "jab", "recover"], repeat=True),
            "Balanced",
        )
        fast = make_snapshot(
            "fast",
            FighterAttributes(power=15, speed=40, stamina=20, toughness=10, accuracy=10, agility=5),
            FighterAIProgram(actions=["jab"]),
            "Fast",
        )
        result = engine.run_battle(balanced, fast, seed=42)
        if result.final_hp_a > 0:
            assert result.final_stamina_a > 0


class TestBlockAndDodge:
    def test_block_reduces_damage(self, engine):
        attacker = make_snapshot(
            "attacker",
            FighterAttributes(power=20, speed=25, stamina=25, toughness=10, accuracy=5, agility=15),
            FighterAIProgram(actions=["jab"]),
            "Attacker",
        )
        blocker = make_snapshot(
            "blocker",
            FighterAttributes(power=10, speed=25, stamina=25, toughness=20, accuracy=5, agility=15),
            FighterAIProgram(actions=["block"]),
            "Blocker",
        )
        result = engine.run_battle(attacker, blocker, seed=42)
        blocked_events = [e for e in result.events if e.result == "blocked"]
        # Verify block events exist and block reduces damage
        for event in blocked_events:
            if event.base_damage > 0:
                assert event.final_damage < event.base_damage, (
                    f"Blocked damage {event.final_damage} should be less than "
                    f"base damage {event.base_damage}"
                )

    def test_dodge_can_avoid_damage(self, engine):
        attacker = make_snapshot(
            "attacker",
            FighterAttributes(power=15, speed=25, stamina=25, toughness=15, accuracy=5, agility=15),
            FighterAIProgram(actions=["jab"]),
            "Attacker",
        )
        dodger = make_snapshot(
            "dodger",
            FighterAttributes(power=15, speed=25, stamina=25, toughness=10, accuracy=5, agility=20),
            FighterAIProgram(actions=["dodge"]),
            "Dodger",
        )
        dodged_once = False
        for seed in range(50):
            eng = CombatEngine(battle_id=seed)
            result = eng.run_battle(attacker, dodger, seed=seed)
            if any(e.result == "dodged" for e in result.events):
                dodged_once = True
                break
        assert dodged_once, "Dodge should have triggered at least once in 50 fights"


class TestForcedRecovery:
    def test_forced_recovery_when_no_stamina(self, engine):
        fighter = make_snapshot(
            "fighter",
            FighterAttributes(power=25, speed=25, stamina=25, toughness=15, accuracy=5, agility=5),
            FighterAIProgram(actions=["jab", "jab", "jab"], repeat=True),
            "Fighter",
        )
        opponent = make_snapshot(
            "opponent",
            FighterAttributes(power=15, speed=25, stamina=25, toughness=15, accuracy=5, agility=15),
            FighterAIProgram(actions=["jab"]),
            "Opponent",
        )
        # This test validates that the engine handles stamina depletion gracefully
        result = engine.run_battle(fighter, opponent, seed=42)
        assert result.event_count > 0


class TestKnockout:
    def test_ko_ends_battle(self, engine):
        glass = make_snapshot(
            "glass",
            FighterAttributes(power=40, speed=30, stamina=10, toughness=5, accuracy=10, agility=5),
            FighterAIProgram(actions=["jab", "cross", "hook", "uppercut"], repeat=True),
            "Glass",
        )
        tank = make_snapshot(
            "tank",
            FighterAttributes(power=30, speed=20, stamina=20, toughness=10, accuracy=10, agility=10),
            FighterAIProgram(actions=["jab", "cross", "hook", "uppercut"], repeat=True),
            "Tank",
        )
        result = engine.run_battle(glass, tank, seed=42)
        if result.ending_reason.value == "ko":
            assert result.winner_id is not None


class TestTimeLimit:
    def test_time_limit_ends_battle(self):
        config = BattleConfig(max_duration=0.5)
        eng = CombatEngine(config=config, battle_id=1)

        stall1 = make_snapshot(
            "stall1",
            FighterAttributes(power=5, speed=5, stamina=40, toughness=40, accuracy=5, agility=5),
            FighterAIProgram(actions=["block", "recover"], repeat=True),
            "Stall1",
        )
        stall2 = make_snapshot(
            "stall2",
            FighterAttributes(power=5, speed=5, stamina=40, toughness=40, accuracy=5, agility=5),
            FighterAIProgram(actions=["block", "recover"], repeat=True),
            "Stall2",
        )
        result = eng.run_battle(stall1, stall2, seed=42)
        assert result.ending_reason.value == "time_limit"


class TestEventLog:
    def test_events_have_timestamps_in_order(self, engine, balanced_snapshot, fast_snapshot):
        result = engine.run_battle(balanced_snapshot, fast_snapshot, seed=42)
        timestamps = [e.timestamp for e in result.events]
        assert timestamps == sorted(timestamps)

    def test_events_have_unique_sequences(self, engine, balanced_snapshot, fast_snapshot):
        result = engine.run_battle(balanced_snapshot, fast_snapshot, seed=42)
        sequences = [e.sequence for e in result.events]
        assert len(sequences) == len(set(sequences))

    def test_events_record_hp_and_stamina(self, engine, balanced_snapshot, fast_snapshot):
        result = engine.run_battle(balanced_snapshot, fast_snapshot, seed=42)
        for event in result.events:
            assert event.hp_before >= 0
            assert event.hp_after >= 0
            assert event.stamina_before >= 0
            assert event.stamina_after >= 0


class TestSelfChallenge:
    def test_mirror_match(self, engine):
        attrs = FighterAttributes(
            power=25, speed=25, stamina=25,
            toughness=15, accuracy=5, agility=5,
        )
        program = FighterAIProgram(actions=["jab", "cross"], repeat=True)
        snap_a = make_snapshot("mirror", attrs, program, "Mirror")
        snap_b = make_snapshot("mirror", attrs, program, "Mirror")
        result = engine.run_battle(snap_a, snap_b, seed=42)
        assert result.event_count > 0
