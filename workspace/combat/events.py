from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class EndingReason(Enum):
    KO = "ko"
    TIME_LIMIT = "time_limit"
    DRAW = "draw"
    SYSTEM_ABORT = "system_abort"


@dataclass
class BattleEvent:
    battle_id: int
    seed: int
    timestamp: float
    sequence: int
    fighter_id: str
    target_id: str
    requested_action: str
    actual_action: str
    action_cost: int
    execution_time: float
    hp_before: float
    hp_after: float
    stamina_before: int
    stamina_after: int
    result: str
    base_damage: float = 0.0
    power_modifier: float = 0.0
    toughness_modifier: float = 0.0
    final_damage: float = 0.0
    reason: str = ""


@dataclass
class BattleResult:
    battle_id: int
    seed: int
    fighter_a_id: str
    fighter_b_id: str
    winner_id: Optional[str]
    loser_id: Optional[str]
    duration: float
    ending_reason: EndingReason
    final_hp_a: float
    final_hp_b: float
    final_stamina_a: int
    final_stamina_b: int
    event_count: int
    events: list[BattleEvent] = field(default_factory=list)
