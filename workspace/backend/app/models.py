import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, default=datetime.datetime.utcnow
    )

    fighters: Mapped[list["Fighter"]] = relationship(back_populates="owner")


class Fighter(Base):
    __tablename__ = "fighters"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    owner_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(String(500), default="")
    status: Mapped[str] = mapped_column(String(20), default="draft")
    power: Mapped[int] = mapped_column(Integer)
    speed: Mapped[int] = mapped_column(Integer)
    stamina: Mapped[int] = mapped_column(Integer)
    toughness: Mapped[int] = mapped_column(Integer)
    accuracy: Mapped[int] = mapped_column(Integer)
    agility: Mapped[int] = mapped_column(Integer)
    max_hp: Mapped[int] = mapped_column(Integer)
    rating: Mapped[int] = mapped_column(Integer, default=1500)
    wins: Mapped[int] = mapped_column(Integer, default=0)
    losses: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, default=datetime.datetime.utcnow
    )
    updated_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow
    )

    owner: Mapped["User"] = relationship(back_populates="fighters")
    actions: Mapped[list["FighterAction"]] = relationship(
        back_populates="fighter", order_by="FighterAction.sequence"
    )


class Action(Base):
    __tablename__ = "actions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)
    category: Mapped[str] = mapped_column(String(20))
    base_damage: Mapped[float] = mapped_column(Float, default=0.0)
    stamina_cost: Mapped[int] = mapped_column(Integer)
    base_execution_time: Mapped[float] = mapped_column(Float)
    accuracy_modifier: Mapped[float] = mapped_column(Float, default=0.0)
    dodge_modifier: Mapped[float] = mapped_column(Float, default=0.0)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True)


class FighterAction(Base):
    __tablename__ = "fighter_actions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    fighter_id: Mapped[int] = mapped_column(Integer, ForeignKey("fighters.id"))
    sequence: Mapped[int] = mapped_column(Integer)
    action_id: Mapped[int] = mapped_column(Integer, ForeignKey("actions.id"))

    fighter: Mapped["Fighter"] = relationship(back_populates="actions")
    action: Mapped["Action"] = relationship()


from sqlalchemy import Index


class Battle(Base):
    __tablename__ = "battles"
    __table_args__ = (
        Index("ix_battles_fighter_a", "fighter_a_id"),
        Index("ix_battles_fighter_b", "fighter_b_id"),
        Index("ix_battles_created", "created_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    fighter_a_id: Mapped[int] = mapped_column(Integer, ForeignKey("fighters.id"))
    fighter_b_id: Mapped[int] = mapped_column(Integer, ForeignKey("fighters.id"))
    winner_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("fighters.id"), nullable=True)
    loser_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("fighters.id"), nullable=True)
    seed: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(20), default="pending")
    ending_reason: Mapped[str] = mapped_column(String(20), default="")
    duration: Mapped[float] = mapped_column(Float, default=0.0)
    final_hp_a: Mapped[float] = mapped_column(Float, default=0.0)
    final_hp_b: Mapped[float] = mapped_column(Float, default=0.0)
    final_stamina_a: Mapped[int] = mapped_column(Integer, default=0)
    final_stamina_b: Mapped[int] = mapped_column(Integer, default=0)
    event_count: Mapped[int] = mapped_column(Integer, default=0)
    rating_change_a: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, default=datetime.datetime.utcnow
    )

    fighter_a: Mapped["Fighter"] = relationship(foreign_keys=[fighter_a_id])
    fighter_b: Mapped["Fighter"] = relationship(foreign_keys=[fighter_b_id])
    winner: Mapped["Fighter | None"] = relationship(foreign_keys=[winner_id])
    events: Mapped[list["BattleEventRecord"]] = relationship(
        back_populates="battle", order_by="BattleEventRecord.sequence"
    )


class BattleEventRecord(Base):
    __tablename__ = "battle_events"
    __table_args__ = (
        Index("ix_battle_events_battle_seq", "battle_id", "sequence"),
        Index("ix_battle_events_battle_ts", "battle_id", "timestamp"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    battle_id: Mapped[int] = mapped_column(Integer, ForeignKey("battles.id"))
    seed: Mapped[int] = mapped_column(Integer)
    sequence: Mapped[int] = mapped_column(Integer)
    timestamp: Mapped[float] = mapped_column(Float)
    fighter_id: Mapped[str] = mapped_column(String(50))
    target_id: Mapped[str] = mapped_column(String(50))
    requested_action: Mapped[str] = mapped_column(String(50))
    actual_action: Mapped[str] = mapped_column(String(50))
    action_cost: Mapped[int] = mapped_column(Integer)
    execution_time: Mapped[float] = mapped_column(Float)
    hp_before: Mapped[float] = mapped_column(Float)
    hp_after: Mapped[float] = mapped_column(Float)
    stamina_before: Mapped[int] = mapped_column(Integer)
    stamina_after: Mapped[int] = mapped_column(Integer)
    result: Mapped[str] = mapped_column(String(30))
    base_damage: Mapped[float] = mapped_column(Float, default=0.0)
    power_modifier: Mapped[float] = mapped_column(Float, default=0.0)
    toughness_modifier: Mapped[float] = mapped_column(Float, default=0.0)
    final_damage: Mapped[float] = mapped_column(Float, default=0.0)
    reason: Mapped[str] = mapped_column(String(100), default="")

    battle: Mapped["Battle"] = relationship(back_populates="events")


class RatingSnapshot(Base):
    __tablename__ = "rating_snapshots"
    __table_args__ = (
        Index("ix_rating_snapshots_fighter_ts", "fighter_id", "battle_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    fighter_id: Mapped[int] = mapped_column(Integer, ForeignKey("fighters.id"), index=True)
    battle_id: Mapped[int] = mapped_column(Integer, ForeignKey("battles.id"))
    rating_before: Mapped[int] = mapped_column(Integer)
    rating_after: Mapped[int] = mapped_column(Integer)
    rating_change: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime, default=datetime.datetime.utcnow
    )
