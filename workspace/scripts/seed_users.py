"""Seed the database with 10 users, each owning 10 published fighters with AI programs.

Usage: cd /workspace/backend && python ../scripts/seed_users.py
"""

import random
import sys
import os

# Ensure the backend package is importable
backend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "backend")
sys.path.insert(0, backend_dir)

# Change working directory so the relative SQLite path resolves correctly
os.chdir(backend_dir)

from app.database import SessionLocal, engine
from app.models import Base, User, Fighter, FighterAction, Action
from app.auth import hash_password
from app.init_defaults import init_default_actions

FIGHTER_NAMES = [
    "Iron Fist", "Shadow Strike", "Thunder Bolt", "Crimson Tide", "Steel Viper",
    "Neon Blaze", "Ghost Walker", "Storm Chaser", "Dark Pulse", "Frost Bite",
    "Inferno", "Phantom", "Titan", "Venom", "Blaze",
    "Fury", "Viper", "Avalanche", "Eclipse", "Reaper",
    "Sentinel", "Nova", "Onslaught", "Wraith", "Bolt",
    "Rampage", "Specter", "Crusher", "Striker", "Havoc",
    "Berserker", "Shade", "Annihilator", "Predator", "Cyclone",
    "Warlord", "Oblivion", "Tempest", "Ronin", "Savage",
    "Warbringer", "Nemesis", "Behemoth", "Abyss", "Vandal",
    "Diablo", "Kraken", "Juggernaut", "Spartan", "Maverick",
]

AI_PROGRAMS = [
    ["jab", "jab", "cross", "hook", "recover"],
    ["jab", "cross", "uppercut", "recover"],
    ["jab", "jab", "jab", "cross", "low_kick", "recover"],
    ["jab", "cross", "hook", "high_kick", "recover"],
    ["jab", "hook", "block", "jab", "cross", "recover"],
    ["cross", "hook", "uppercut", "high_kick", "recover"],
    ["jab", "jab", "cross", "block", "jab", "recover"],
    ["jab", "low_kick", "cross", "hook", "recover"],
    ["jab", "cross", "jab", "cross", "uppercut", "recover"],
    ["jab", "block", "jab", "cross", "hook", "recover"],
]

ATTRIBUTE_DISTRIBUTIONS = [
    {"power": 25, "speed": 25, "stamina": 25, "toughness": 15, "accuracy": 5, "agility": 5},
    {"power": 20, "speed": 30, "stamina": 20, "toughness": 15, "accuracy": 10, "agility": 5},
    {"power": 30, "speed": 20, "stamina": 20, "toughness": 10, "accuracy": 10, "agility": 10},
    {"power": 15, "speed": 25, "stamina": 30, "toughness": 20, "accuracy": 5, "agility": 5},
    {"power": 20, "speed": 20, "stamina": 20, "toughness": 20, "accuracy": 10, "agility": 10},
    {"power": 10, "speed": 35, "stamina": 20, "toughness": 10, "accuracy": 10, "agility": 15},
    {"power": 35, "speed": 15, "stamina": 25, "toughness": 15, "accuracy": 5, "agility": 5},
    {"power": 15, "speed": 15, "stamina": 35, "toughness": 25, "accuracy": 5, "agility": 5},
    {"power": 20, "speed": 20, "stamina": 20, "toughness": 10, "accuracy": 15, "agility": 15},
    {"power": 10, "speed": 10, "stamina": 40, "toughness": 25, "accuracy": 10, "agility": 5},
]


def main():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        init_default_actions(db)

        actions = {a.name: a for a in db.query(Action).all()}
        if not actions:
            print("ERROR: No actions found. Run the backend first to seed actions.")
            sys.exit(1)

        existing_users = db.query(User).count()
        if existing_users > 0:
            print(f"Database already has {existing_users} user(s). Clearing existing seed data...")
            db.query(FighterAction).delete()
            db.query(Fighter).delete()
            db.query(User).delete()
            db.commit()
            print("Cleared.")

        password_hash = hash_password("password123")
        name_idx = 0
        total_fighters = 0

        for user_num in range(1, 11):
            username = f"player{user_num}"
            email = f"player{user_num}@example.com"

            user = User(
                username=username,
                email=email,
                password_hash=password_hash,
            )
            db.add(user)
            db.flush()

            for fighter_num in range(1, 11):
                dist = ATTRIBUTE_DISTRIBUTIONS[(fighter_num - 1) % len(ATTRIBUTE_DISTRIBUTIONS)]
                program = AI_PROGRAMS[(fighter_num - 1) % len(AI_PROGRAMS)]
                fighter_name = FIGHTER_NAMES[name_idx % len(FIGHTER_NAMES)]
                name_idx += 1

                fighter = Fighter(
                    owner_id=user.id,
                    name=fighter_name,
                    description=f"A skilled fighter owned by {username}",
                    status="published",
                    power=dist["power"],
                    speed=dist["speed"],
                    stamina=dist["stamina"],
                    toughness=dist["toughness"],
                    accuracy=dist["accuracy"],
                    agility=dist["agility"],
                    max_hp=100 + dist["toughness"],
                )
                db.add(fighter)
                db.flush()

                for seq, action_name in enumerate(program):
                    action = actions.get(action_name)
                    if action:
                        fa = FighterAction(
                            fighter_id=fighter.id,
                            sequence=seq,
                            action_id=action.id,
                        )
                        db.add(fa)

                total_fighters += 1

            print(f"  Created {username} with 10 fighters")

        db.commit()
        print(f"\nDone! Created 10 users with {total_fighters} fighters total.")
        print("All fighters are published with AI programs assigned.")
        print(f"\nLogin credentials: player1@example.com / password123 through player10@example.com / password123")

    except Exception as e:
        db.rollback()
        print(f"ERROR: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
