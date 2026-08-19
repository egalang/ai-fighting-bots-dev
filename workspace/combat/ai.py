from __future__ import annotations

from combat.models import (
    ActiveFighter,
    ActionType,
    AICondition,
    ConditionType,
    PendingAction,
)


def evaluate_ai(fighter: ActiveFighter, current_time: float) -> PendingAction:
    """Evaluate the fighter's AI program and select the next action."""
    program = fighter.ai_program
    action_defs = fighter.action_definitions

    # Check conditions (limited to own fighter state)
    for condition in program.conditions:
        if _check_condition(condition, fighter):
            action_name = condition.action_name
            if action_name in action_defs:
                action_def = action_defs[action_name]
                if fighter.stamina >= action_def.stamina_cost:
                    return PendingAction(
                        requested_action=action_name,
                        actual_action=action_name,
                        action_def=action_def,
                    )

    # Select from program list based on elapsed time
    if not program.actions:
        return _make_fallback(fighter, "recover")

    # Determine which action in the loop based on time
    # Each action conceptually takes its execution_time
    action_index = _get_action_index(fighter, current_time)
    action_name = program.actions[action_index % len(program.actions)]

    if action_name not in action_defs:
        return _make_fallback(fighter, "recover")

    action_def = action_defs[action_name]

    if fighter.stamina >= action_def.stamina_cost:
        return PendingAction(
            requested_action=action_name,
            actual_action=action_name,
            action_def=action_def,
        )

    return _find_affordable_fallback(fighter, action_name)


def _get_action_index(fighter: ActiveFighter, current_time: float) -> int:
    """Determine which action in the program loop the fighter should execute."""
    # Simple approach: advance through actions based on cumulative execution time
    action_defs = fighter.action_definitions
    program = fighter.ai_program

    if not program.actions:
        return 0

    elapsed = 0.0
    index = 0
    while elapsed <= current_time and index < len(program.actions) * 100:
        action_name = program.actions[index % len(program.actions)]
        if action_name in action_defs:
            elapsed += action_defs[action_name].base_execution_time
        else:
            elapsed += 0.1
        if elapsed <= current_time:
            index += 1
        else:
            break
    return index


def _check_condition(condition: AICondition, fighter: ActiveFighter) -> bool:
    """Check if a condition is met for the fighter's own state."""
    if condition.condition_type == ConditionType.STAMINA_BELOW:
        return fighter.stamina < condition.value
    elif condition.condition_type == ConditionType.HP_BELOW:
        return fighter.hp < condition.value
    return False


def _find_affordable_fallback(fighter: ActiveFighter, requested: str) -> PendingAction:
    """Find an affordable action when the requested action costs too much stamina."""
    action_defs = fighter.action_definitions

    # Priority: defensive actions first, then affordable attacks, then recover
    fallback_order = ["block", "jab", "recover"]

    for fallback_name in fallback_order:
        if fallback_name in action_defs:
            action_def = action_defs[fallback_name]
            if fighter.stamina >= action_def.stamina_cost:
                return PendingAction(
                    requested_action=requested,
                    actual_action=fallback_name,
                    action_def=action_def,
                    was_fallback=True,
                )

    # Nothing affordable — forced recovery
    return _make_fallback(fighter, requested)


def _make_fallback(fighter: ActiveFighter, requested: str) -> PendingAction:
    """Create a forced recovery action."""
    action_defs = fighter.action_definitions
    recover_def = action_defs.get("recover")
    if recover_def is None:
        raise ValueError("recover action not found in action definitions")
    return PendingAction(
        requested_action=requested,
        actual_action="recover",
        action_def=recover_def,
        was_forced_recovery=True,
    )
