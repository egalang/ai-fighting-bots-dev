import datetime

from pydantic import BaseModel, EmailStr, Field


# ── Auth ──────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=6, max_length=128)


class UserResponse(BaseModel):
    id: int
    username: str
    email: str

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    username: str
    password: str


# ── Fighter ───────────────────────────────────────────────────────────

class FighterCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=500)
    power: int = Field(ge=1, le=100)
    speed: int = Field(ge=1, le=100)
    stamina: int = Field(ge=1, le=100)
    toughness: int = Field(ge=1, le=100)
    accuracy: int = Field(ge=1, le=100)
    agility: int = Field(ge=1, le=100)


class FighterUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    power: int | None = Field(default=None, ge=1, le=100)
    speed: int | None = Field(default=None, ge=1, le=100)
    stamina: int | None = Field(default=None, ge=1, le=100)
    toughness: int | None = Field(default=None, ge=1, le=100)
    accuracy: int | None = Field(default=None, ge=1, le=100)
    agility: int | None = Field(default=None, ge=1, le=100)


class FighterResponse(BaseModel):
    id: int
    owner_id: int
    name: str
    description: str
    status: str
    power: int
    speed: int
    stamina: int
    toughness: int
    accuracy: int
    agility: int
    max_hp: int
    rating: int
    wins: int
    losses: int

    model_config = {"from_attributes": True}


class FighterListResponse(BaseModel):
    fighters: list[FighterResponse]
    total: int


# ── AI Program ────────────────────────────────────────────────────────

class FighterActionCreate(BaseModel):
    sequence: int = Field(ge=0)
    action_name: str


class AIProgramUpdate(BaseModel):
    actions: list[FighterActionCreate]
    repeat: bool = True


class AIProgramResponse(BaseModel):
    actions: list[FighterActionCreate]
    repeat: bool


# ── Action ────────────────────────────────────────────────────────────

class ActionResponse(BaseModel):
    id: int
    name: str
    category: str
    base_damage: float
    stamina_cost: int
    base_execution_time: float
    accuracy_modifier: float
    dodge_modifier: float

    model_config = {"from_attributes": True}


# ── Battle ─────────────────────────────────────────────────────────

class ChallengeRequest(BaseModel):
    attacker_fighter_id: int
    target_fighter_id: int


class BattleEventResponse(BaseModel):
    seed: int
    sequence: int
    timestamp: float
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
    base_damage: float
    power_modifier: float
    toughness_modifier: float
    final_damage: float
    reason: str

    model_config = {"from_attributes": True}


class BattleResponse(BaseModel):
    id: int
    fighter_a_id: int
    fighter_b_id: int
    winner_id: int | None
    loser_id: int | None
    seed: int
    status: str
    ending_reason: str
    duration: float
    final_hp_a: float
    final_hp_b: float
    final_stamina_a: int
    final_stamina_b: int
    event_count: int
    rating_change_a: int
    created_at: datetime.datetime
    fighter_a_name: str
    fighter_b_name: str
    winner_name: str | None

    model_config = {"from_attributes": True}


class BattleDetailResponse(BattleResponse):
    events: list[BattleEventResponse] = []


class PublishedFighterResponse(BaseModel):
    id: int
    owner_id: int
    name: str
    description: str
    status: str
    power: int
    speed: int
    stamina: int
    toughness: int
    accuracy: int
    agility: int
    max_hp: int
    rating: int
    wins: int
    losses: int

    model_config = {"from_attributes": True}


class PublishedFighterListResponse(BaseModel):
    fighters: list[PublishedFighterResponse]
    total: int


class FighterProfileResponse(PublishedFighterResponse):
    battle_count: int
    recent_battles: list[BattleResponse] = []


class LeaderboardEntry(BaseModel):
    rank: int
    fighter_id: int
    name: str
    rating: int
    wins: int
    losses: int
    max_hp: int
    power: int
    speed: int
    stamina: int
    toughness: int
    accuracy: int
    agility: int


class LeaderboardResponse(BaseModel):
    entries: list[LeaderboardEntry]
    total: int


class RatingHistoryEntry(BaseModel):
    battle_id: int
    opponent_name: str
    result: str
    rating_before: int
    rating_after: int
    rating_change: int
    created_at: datetime.datetime


class RatingHistoryResponse(BaseModel):
    fighter_id: int
    fighter_name: str
    current_rating: int
    history: list[RatingHistoryEntry]
