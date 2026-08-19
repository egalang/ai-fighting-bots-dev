from sqlalchemy.orm import Session

from app.models import Action

DEFAULT_ACTIONS = [
    {"name": "jab", "category": "offensive", "base_damage": 4.0, "stamina_cost": 1, "base_execution_time": 0.10, "accuracy_modifier": 0.1, "dodge_modifier": 0.0},
    {"name": "cross", "category": "offensive", "base_damage": 7.0, "stamina_cost": 2, "base_execution_time": 0.15, "accuracy_modifier": 0.05, "dodge_modifier": 0.0},
    {"name": "hook", "category": "offensive", "base_damage": 8.0, "stamina_cost": 2, "base_execution_time": 0.20, "accuracy_modifier": 0.0, "dodge_modifier": 0.0},
    {"name": "uppercut", "category": "offensive", "base_damage": 9.0, "stamina_cost": 3, "base_execution_time": 0.25, "accuracy_modifier": -0.05, "dodge_modifier": 0.0},
    {"name": "low_kick", "category": "offensive", "base_damage": 6.0, "stamina_cost": 3, "base_execution_time": 0.20, "accuracy_modifier": 0.0, "dodge_modifier": 0.05},
    {"name": "high_kick", "category": "offensive", "base_damage": 10.0, "stamina_cost": 4, "base_execution_time": 0.30, "accuracy_modifier": -0.1, "dodge_modifier": 0.0},
    {"name": "block", "category": "defensive", "base_damage": 0.0, "stamina_cost": 1, "base_execution_time": 0.05, "accuracy_modifier": 0.0, "dodge_modifier": 0.0},
    {"name": "dodge", "category": "defensive", "base_damage": 0.0, "stamina_cost": 2, "base_execution_time": 0.08, "accuracy_modifier": 0.0, "dodge_modifier": 0.3},
    {"name": "recover", "category": "utility", "base_damage": 0.0, "stamina_cost": 0, "base_execution_time": 0.01, "accuracy_modifier": 0.0, "dodge_modifier": 0.0},
]


def init_default_actions(db: Session) -> None:
    existing = db.query(Action).count()
    if existing > 0:
        return
    for action_data in DEFAULT_ACTIONS:
        db.add(Action(**action_data))
    db.commit()
