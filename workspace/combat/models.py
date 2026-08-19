from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class ActionType(Enum):
    OFFENSIVE = "offensive"
    DEFENSIVE = "defensive"
    UTILITY = "utility"


class ActionOutcome(Enum):
    HIT = "hit"
    MISS = "miss"
    BLOCKED = "blocked"
    DODGED = "dodged"
    INTERRUPTED = "interrupted"
    CANCELLED = "cancelled"


class ConditionType(Enum):
    STAMINA_BELOW = "stamina_below"
    HP_BELOW = "hp_below"


@dataclass(frozen=True)
class AICondition:
    condition_type: ConditionType
    value: float
    action_name: str


@dataclass(frozen=True)
class FighterAttributes:
    power: int
    speed: int
    stamina: int
    toughness: int
    accuracy: int
    agility: int

    MIN_VALUE: int = 1
    MAX_VALUE: int = 100
    TOTAL_POINTS: int = 100

    def __post_init__(self) -> None:
        total = self.power + self.speed + self.stamina + self.toughness + self.accuracy + self.agility
        for name in ("power", "speed", "stamina", "toughness", "accuracy", "agility"):
            val = getattr(self, name)
            if val < self.MIN_VALUE:
                raise ValueError(f"{name} must be >= {self.MIN_VALUE}, got {val}")
            if val > self.MAX_VALUE:
                raise ValueError(f"{name} must be <= {self.MAX_VALUE}, got {val}")
        if total != self.TOTAL_POINTS:
            raise ValueError(f"Attribute points must sum to {self.TOTAL_POINTS}, got {total}")

    @property
    def max_hp(self) -> int:
        return 100 + self.toughness


@dataclass(frozen=True)
class Action:
    name: str
    category: ActionType
    stamina_cost: int
    base_damage: float
    base_execution_time: float
    accuracy_modifier: float
    dodge_modifier: float


@dataclass(frozen=True)
class FighterAIProgram:
    actions: list[str]
    conditions: list[AICondition] = field(default_factory=list)
    repeat: bool = True


@dataclass(frozen=True)
class BattleConfig:
    max_duration: float = 60.0
    base_hp: int = 100
    power_curve_base: float = 1.0
    power_curve_factor: float = 0.02
    base_accuracy: float = 0.7
    base_block_reduction: float = 0.6
    base_dodge_chance: float = 0.3
    toughness_curve_base: float = 1.0
    toughness_curve_factor: float = 0.01
    recovery_amount: int = 5


@dataclass
class FighterSnapshot:
    fighter_id: str
    name: str
    attributes: FighterAttributes
    ai_program: FighterAIProgram
    action_definitions: dict[str, Action]


@dataclass
class ActiveFighter:
    snapshot: FighterSnapshot
    hp: float
    stamina: int

    @property
    def max_hp(self) -> float:
        return float(self.snapshot.attributes.max_hp)

    @property
    def max_stamina(self) -> int:
        return self.snapshot.attributes.stamina

    @property
    def attributes(self) -> FighterAttributes:
        return self.snapshot.attributes

    @property
    def action_definitions(self) -> dict[str, Action]:
        return self.snapshot.action_definitions

    @property
    def ai_program(self) -> FighterAIProgram:
        return self.snapshot.ai_program


@dataclass
class ScheduledAction:
    fighter_id: str
    action_name: str
    action: Action
    timestamp: float
    sequence: int

    def __lt__(self, other: "ScheduledAction") -> bool:
        if self.timestamp != other.timestamp:
            return self.timestamp < other.timestamp
        return self.sequence < other.sequence


@dataclass
class PendingAction:
    requested_action: str
    actual_action: str
    action_def: Action
    was_forced_recovery: bool = False
    was_fallback: bool = False
