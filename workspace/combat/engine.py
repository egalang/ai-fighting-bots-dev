from __future__ import annotations

import heapq
from dataclasses import dataclass, field
from typing import Optional

from combat.ai import evaluate_ai
from combat.config import DEFAULT_ACTIONS
from combat.events import BattleEvent, BattleResult, EndingReason
from combat.models import (
    ActiveFighter,
    ActionType,
    BattleConfig,
    FighterAttributes,
    FighterSnapshot,
    PendingAction,
    ScheduledAction,
)
from combat.prng import DeterministicPRNG


class CombatEngine:
    """Authoritative combat engine. No web framework dependencies."""

    def __init__(
        self,
        config: Optional[BattleConfig] = None,
        battle_id: int = 0,
    ) -> None:
        self.config = config or BattleConfig()
        self.battle_id = battle_id
        self._events: list[BattleEvent] = []
        self._timeline: list[ScheduledAction] = []
        self._sequence: int = 0
        self._time: float = 0.0

    def run_battle(
        self,
        snapshot_a: FighterSnapshot,
        snapshot_b: FighterSnapshot,
        seed: int,
    ) -> BattleResult:
        self._events = []
        self._timeline = []
        self._sequence = 0
        self._time = 0.0

        fighter_a = self._init_fighter(snapshot_a)
        fighter_b = self._init_fighter(snapshot_b)
        rng = DeterministicPRNG(seed)

        fighters = {
            snapshot_a.fighter_id: fighter_a,
            snapshot_b.fighter_id: fighter_b,
        }

        # Schedule initial actions
        self._schedule_initial(fighters)

        # Main combat loop
        while self._timeline:
            scheduled = heapq.heappop(self._timeline)

            # Skip if fighter was knocked out before this action resolved
            fighter = fighters[scheduled.fighter_id]
            if fighter.hp <= 0:
                continue

            self._time = scheduled.timestamp

            target_id = (
                snapshot_b.fighter_id
                if scheduled.fighter_id == snapshot_a.fighter_id
                else snapshot_a.fighter_id
            )
            target = fighters[target_id]

            pending = PendingAction(
                requested_action=scheduled.action_name,
                actual_action=scheduled.action_name,
                action_def=scheduled.action,
            )

            event = self._resolve_action(
                pending, fighter, target, scheduled, rng
            )
            self._events.append(event)

            # Check for KO
            if target.hp <= 0 or fighter.hp <= 0:
                break

            # Check time limit
            if self._time >= self.config.max_duration:
                break

            # Schedule next action for the fighter that just acted
            self._schedule_next(fighter, scheduled.fighter_id)

        winner, loser = self._determine_winner(fighters, snapshot_a, snapshot_b)
        ending = self._determine_ending(fighters, snapshot_a, snapshot_b)

        return BattleResult(
            battle_id=self.battle_id,
            seed=seed,
            fighter_a_id=snapshot_a.fighter_id,
            fighter_b_id=snapshot_b.fighter_id,
            winner_id=winner,
            loser_id=loser,
            duration=self._time,
            ending_reason=ending,
            final_hp_a=fighter_a.hp,
            final_hp_b=fighter_b.hp,
            final_stamina_a=fighter_a.stamina,
            final_stamina_b=fighter_b.stamina,
            event_count=len(self._events),
            events=list(self._events),
        )

    def _init_fighter(self, snapshot: FighterSnapshot) -> ActiveFighter:
        return ActiveFighter(
            snapshot=snapshot,
            hp=float(snapshot.attributes.max_hp),
            stamina=snapshot.attributes.stamina,
        )

    def _schedule_initial(self, fighters: dict[str, ActiveFighter]) -> None:
        for fighter_id, fighter in fighters.items():
            pending = evaluate_ai(fighter, self._time)
            execution_time = self._calc_execution_time(pending.action_def, fighter)
            self._sequence += 1
            scheduled = ScheduledAction(
                fighter_id=fighter_id,
                action_name=pending.actual_action,
                action=pending.action_def,
                timestamp=self._time + execution_time,
                sequence=self._sequence,
            )
            heapq.heappush(self._timeline, scheduled)

    def _schedule_next(self, fighter: ActiveFighter, fighter_id: str) -> None:
        pending = evaluate_ai(fighter, self._time)
        execution_time = self._calc_execution_time(pending.action_def, fighter)
        self._sequence += 1
        scheduled = ScheduledAction(
            fighter_id=fighter_id,
            action_name=pending.actual_action,
            action=pending.action_def,
            timestamp=self._time + execution_time,
            sequence=self._sequence,
        )
        heapq.heappush(self._timeline, scheduled)

    def _calc_execution_time(self, action, fighter: ActiveFighter) -> float:
        speed = fighter.attributes.speed
        speed_modifier = 1.0 - (speed / 100.0) * 0.5
        return action.base_execution_time * max(speed_modifier, 0.3)

    def _resolve_action(
        self,
        pending: PendingAction,
        fighter: ActiveFighter,
        target: ActiveFighter,
        scheduled: ScheduledAction,
        rng: DeterministicPRNG,
    ) -> BattleEvent:
        action = pending.action_def
        actual_name = pending.actual_action

        # Check if fighter can afford the action
        if fighter.stamina < action.stamina_cost and not pending.was_forced_recovery:
            # Force fallback
            if pending.was_fallback:
                return self._handle_forced_recovery(
                    pending, fighter, target, scheduled
                )
            pending = self._find_affordable(fighter, pending)
            action = pending.action_def
            actual_name = pending.actual_action

        # Deduct stamina
        stamina_before = fighter.stamina
        fighter.stamina = max(0, fighter.stamina - action.stamina_cost)
        hp_before = fighter.hp

        # Resolve based on action type
        if action.category == ActionType.OFFENSIVE:
            return self._resolve_offensive(
                pending, fighter, target, scheduled, rng,
                hp_before, stamina_before
            )
        elif action.category == ActionType.DEFENSIVE:
            return self._resolve_defensive(
                pending, fighter, target, scheduled,
                hp_before, stamina_before
            )
        else:
            return self._resolve_utility(
                pending, fighter, target, scheduled,
                hp_before, stamina_before
            )

    def _resolve_offensive(
        self,
        pending: PendingAction,
        fighter: ActiveFighter,
        target: ActiveFighter,
        scheduled: ScheduledAction,
        rng: DeterministicPRNG,
        hp_before: float,
        stamina_before: int,
    ) -> BattleEvent:
        action = pending.action_def

        # Determine hit/miss
        hit_chance = self._calc_hit_chance(action, fighter.attributes)
        if rng.random() > hit_chance:
            return self._create_event(
                fighter, target, pending, scheduled,
                hp_before, stamina_before,
                result="miss",
                reason="attack_missed",
            )

        # Check target's pending defensive action
        target_action = self._get_target_action(target)
        if target_action and target_action.category == ActionType.DEFENSIVE:
            if target_action.name == "block":
                return self._resolve_block(
                    pending, fighter, target, scheduled, target_action,
                    hp_before, stamina_before
                )
            elif target_action.name == "dodge":
                return self._resolve_dodge(
                    pending, fighter, target, scheduled, target_action,
                    hp_before, stamina_before, rng
                )

        # Hit lands — calculate damage
        damage, power_mod, toughness_mod = self._calc_damage(
            action, fighter.attributes, target.attributes
        )
        target.hp = max(0.0, target.hp - damage)

        return self._create_event(
            fighter, target, pending, scheduled,
            hp_before, stamina_before,
            result="hit",
            base_damage=action.base_damage,
            power_modifier=power_mod,
            toughness_modifier=toughness_mod,
            final_damage=damage,
            reason="attack_landed",
        )

    def _resolve_block(
        self,
        pending: PendingAction,
        fighter: ActiveFighter,
        target: ActiveFighter,
        scheduled: ScheduledAction,
        target_action,
        hp_before: float,
        stamina_before: int,
    ) -> BattleEvent:
        block_reduction = self.config.base_block_reduction
        action = pending.action_def
        damage, power_mod, toughness_mod = self._calc_damage(
            action, fighter.attributes, target.attributes
        )
        reduced_damage = damage * (1.0 - block_reduction)
        target.hp = max(0.0, target.hp - reduced_damage)

        return self._create_event(
            fighter, target, pending, scheduled,
            hp_before, stamina_before,
            result="blocked",
            base_damage=action.base_damage,
            power_modifier=power_mod,
            toughness_modifier=toughness_mod,
            final_damage=reduced_damage,
            reason="target_blocking",
        )

    def _resolve_dodge(
        self,
        pending: PendingAction,
        fighter: ActiveFighter,
        target: ActiveFighter,
        scheduled: ScheduledAction,
        target_action,
        hp_before: float,
        stamina_before: int,
        rng: DeterministicPRNG,
    ) -> BattleEvent:
        dodge_chance = self.config.base_dodge_chance + (
            target.attributes.agility / 100.0
        ) * 0.4 - (fighter.attributes.accuracy / 100.0) * 0.2
        dodge_chance = max(0.05, min(0.80, dodge_chance))

        if rng.random() < dodge_chance:
            return self._create_event(
                fighter, target, pending, scheduled,
                hp_before, stamina_before,
                result="dodged",
                reason="target_dodging",
            )

        # Dodge failed — hit lands
        action = pending.action_def
        damage, power_mod, toughness_mod = self._calc_damage(
            action, fighter.attributes, target.attributes
        )
        target.hp = max(0.0, target.hp - damage)

        return self._create_event(
            fighter, target, pending, scheduled,
            hp_before, stamina_before,
            result="hit",
            base_damage=action.base_damage,
            power_modifier=power_mod,
            toughness_modifier=toughness_mod,
            final_damage=damage,
            reason="dodge_failed",
        )

    def _resolve_defensive(
        self,
        pending: PendingAction,
        fighter: ActiveFighter,
        target: ActiveFighter,
        scheduled: ScheduledAction,
        hp_before: float,
        stamina_before: int,
    ) -> BattleEvent:
        return self._create_event(
            fighter, target, pending, scheduled,
            hp_before, stamina_before,
            result=pending.actual_action,
            reason=f"fighter_{pending.actual_action}",
        )

    def _resolve_utility(
        self,
        pending: PendingAction,
        fighter: ActiveFighter,
        target: ActiveFighter,
        scheduled: ScheduledAction,
        hp_before: float,
        stamina_before: int,
    ) -> BattleEvent:
        if pending.actual_action == "recover":
            old_stamina = fighter.stamina
            fighter.stamina = min(
                fighter.max_stamina,
                fighter.stamina + self.config.recovery_amount,
            )
            return self._create_event(
                fighter, target, pending, scheduled,
                hp_before, stamina_before,
                result="recover",
                stamina_after=fighter.stamina,
                reason="recovery",
            )

        return self._create_event(
            fighter, target, pending, scheduled,
            hp_before, stamina_before,
            result=pending.actual_action,
            reason=f"utility_{pending.actual_action}",
        )

    def _handle_forced_recovery(
        self,
        pending: PendingAction,
        fighter: ActiveFighter,
        target: ActiveFighter,
        scheduled: ScheduledAction,
    ) -> BattleEvent:
        stamina_before = fighter.stamina
        hp_before = fighter.hp

        old_stamina = fighter.stamina
        fighter.stamina = min(
            fighter.max_stamina,
            fighter.stamina + self.config.recovery_amount,
        )

        return self._create_event(
            fighter, target, pending, scheduled,
            hp_before, stamina_before,
            result="forced_recovery",
            stamina_after=fighter.stamina,
            reason="insufficient_stamina",
        )

    def _find_affordable(
        self, fighter: ActiveFighter, pending: PendingAction
    ) -> PendingAction:
        action_defs = fighter.action_definitions
        fallback_order = ["block", "jab", "recover"]

        for fallback_name in fallback_order:
            if fallback_name in action_defs:
                action_def = action_defs[fallback_name]
                if fighter.stamina >= action_def.stamina_cost:
                    return PendingAction(
                        requested_action=pending.requested_action,
                        actual_action=fallback_name,
                        action_def=action_def,
                        was_fallback=True,
                    )

        recover_def = action_defs.get("recover")
        return PendingAction(
            requested_action=pending.requested_action,
            actual_action="recover",
            action_def=recover_def,
            was_forced_recovery=True,
        )

    def _calc_hit_chance(self, action, attacker_attrs) -> float:
        base = self.config.base_accuracy
        accuracy_mod = attacker_attrs.accuracy / 100.0 * 0.3
        action_mod = action.accuracy_modifier
        return max(0.1, min(0.95, base + accuracy_mod + action_mod))

    def _calc_damage(self, action, attacker_attrs, defender_attrs):
        base = action.base_damage

        # Power modifier
        power_mod = self.config.power_curve_base + (
            attacker_attrs.power / 100.0
        ) * self.config.power_curve_factor * 50

        modified = base * power_mod

        # Toughness reduction
        toughness_mod = self.config.toughness_curve_base - (
            defender_attrs.toughness / 100.0
        ) * self.config.toughness_curve_factor * 50
        toughness_mod = max(0.3, toughness_mod)

        final = modified * toughness_mod
        return final, power_mod, toughness_mod

    def _get_target_action(self, target: ActiveFighter):
        """Look up target's current pending action from the timeline."""
        for scheduled in self._timeline:
            if scheduled.fighter_id == target.snapshot.fighter_id:
                return scheduled.action
        return None

    def _create_event(
        self,
        fighter: ActiveFighter,
        target: ActiveFighter,
        pending: PendingAction,
        scheduled: ScheduledAction,
        hp_before: float,
        stamina_before: int,
        result: str,
        base_damage: float = 0.0,
        power_modifier: float = 0.0,
        toughness_modifier: float = 0.0,
        final_damage: float = 0.0,
        reason: str = "",
        stamina_after: Optional[int] = None,
    ) -> BattleEvent:
        return BattleEvent(
            battle_id=self.battle_id,
            seed=0,
            timestamp=scheduled.timestamp,
            sequence=scheduled.sequence,
            fighter_id=fighter.snapshot.fighter_id,
            target_id=target.snapshot.fighter_id,
            requested_action=pending.requested_action,
            actual_action=pending.actual_action,
            action_cost=pending.action_def.stamina_cost,
            execution_time=scheduled.action.base_execution_time,
            hp_before=hp_before,
            hp_after=fighter.hp,
            stamina_before=stamina_before,
            stamina_after=stamina_after if stamina_after is not None else fighter.stamina,
            result=result,
            base_damage=base_damage,
            power_modifier=power_modifier,
            toughness_modifier=toughness_modifier,
            final_damage=final_damage,
            reason=reason,
        )

    def _determine_winner(
        self,
        fighters: dict[str, ActiveFighter],
        snapshot_a: FighterSnapshot,
        snapshot_b: FighterSnapshot,
    ) -> tuple[Optional[str], Optional[str]]:
        a = fighters[snapshot_a.fighter_id]
        b = fighters[snapshot_b.fighter_id]

        if a.hp <= 0 and b.hp <= 0:
            return None, None
        if a.hp <= 0:
            return snapshot_b.fighter_id, snapshot_a.fighter_id
        if b.hp <= 0:
            return snapshot_a.fighter_id, snapshot_b.fighter_id
        if a.hp > b.hp:
            return snapshot_a.fighter_id, snapshot_b.fighter_id
        elif b.hp > a.hp:
            return snapshot_b.fighter_id, snapshot_a.fighter_id
        return None, None

    def _determine_ending(
        self,
        fighters: dict[str, ActiveFighter],
        snapshot_a: FighterSnapshot,
        snapshot_b: FighterSnapshot,
    ) -> EndingReason:
        a = fighters[snapshot_a.fighter_id]
        b = fighters[snapshot_b.fighter_id]

        if a.hp <= 0 or b.hp <= 0:
            return EndingReason.KO
        if self._time >= self.config.max_duration:
            return EndingReason.TIME_LIMIT
        return EndingReason.DRAW
