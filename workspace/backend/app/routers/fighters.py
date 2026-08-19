from fastapi import APIRouter, HTTPException, status

from app.deps import DBSession, CurrentUser
from app.models import Battle, Fighter, FighterAction, Action, RatingSnapshot
from app.schemas import (
    ActionResponse,
    AIProgramResponse,
    AIProgramUpdate,
    FighterActionCreate,
    FighterCreate,
    FighterListResponse,
    FighterResponse,
    FighterUpdate,
    LeaderboardEntry,
    LeaderboardResponse,
    RatingHistoryEntry,
    RatingHistoryResponse,
)

router = APIRouter(prefix="/fighters", tags=["fighters"])

TOTAL_POINTS = 100


def _validate_attributes(body: FighterCreate | FighterUpdate) -> None:
    attrs = {}
    for field in ("power", "speed", "stamina", "toughness", "accuracy", "agility"):
        val = getattr(body, field, None)
        if val is not None:
            attrs[field] = val
    if len(attrs) == 6:
        total = sum(attrs.values())
        if total != TOTAL_POINTS:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Attribute points must sum to {TOTAL_POINTS}, got {total}",
            )


def _calc_max_hp(toughness: int) -> int:
    return 100 + toughness


@router.get("", response_model=FighterListResponse)
def list_fighters(
    db: DBSession,
    user: CurrentUser,
    skip: int = 0,
    limit: int = 20,
):
    total = db.query(Fighter).filter(Fighter.owner_id == user.id).count()
    fighters = (
        db.query(Fighter)
        .filter(Fighter.owner_id == user.id)
        .offset(skip)
        .limit(limit)
        .all()
    )
    return FighterListResponse(fighters=fighters, total=total)


@router.get("/rating/leaderboard", response_model=LeaderboardResponse)
def get_leaderboard(db: DBSession, skip: int = 0, limit: int = 50):
    total = db.query(Fighter).filter(Fighter.status == "published").count()
    fighters = (
        db.query(Fighter)
        .filter(Fighter.status == "published")
        .order_by(Fighter.rating.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    entries = []
    for rank, f in enumerate(fighters, start=skip + 1):
        entries.append(LeaderboardEntry(
            rank=rank,
            fighter_id=f.id,
            name=f.name,
            rating=f.rating,
            wins=f.wins,
            losses=f.losses,
            max_hp=f.max_hp,
            power=f.power,
            speed=f.speed,
            stamina=f.stamina,
            toughness=f.toughness,
            accuracy=f.accuracy,
            agility=f.agility,
        ))
    return LeaderboardResponse(entries=entries, total=total)


@router.get("/{fighter_id}/rating/history", response_model=RatingHistoryResponse)
def get_rating_history(fighter_id: int, db: DBSession):
    fighter = db.query(Fighter).filter(Fighter.id == fighter_id).first()
    if not fighter:
        raise HTTPException(status_code=404, detail="Fighter not found")

    snapshots = (
        db.query(RatingSnapshot)
        .filter(RatingSnapshot.fighter_id == fighter_id)
        .order_by(RatingSnapshot.created_at)
        .all()
    )

    history = []
    for snap in snapshots:
        battle = db.get(Battle, snap.battle_id)
        opponent_name = ""
        result = "draw"
        if battle:
            if battle.fighter_a_id == fighter_id:
                opponent_fighter = db.get(Fighter, battle.fighter_b_id)
                if battle.winner_id == fighter_id:
                    result = "win"
                elif battle.winner_id is not None:
                    result = "loss"
            else:
                opponent_fighter = db.get(Fighter, battle.fighter_a_id)
                if battle.winner_id == fighter_id:
                    result = "win"
                elif battle.winner_id is not None:
                    result = "loss"
            if opponent_fighter:
                opponent_name = opponent_fighter.name

        history.append(RatingHistoryEntry(
            battle_id=snap.battle_id,
            opponent_name=opponent_name,
            result=result,
            rating_before=snap.rating_before,
            rating_after=snap.rating_after,
            rating_change=snap.rating_change,
            created_at=snap.created_at,
        ))

    return RatingHistoryResponse(
        fighter_id=fighter.id,
        fighter_name=fighter.name,
        current_rating=fighter.rating,
        history=history,
    )


@router.post("", response_model=FighterResponse, status_code=201)
def create_fighter(body: FighterCreate, db: DBSession, user: CurrentUser):
    _validate_attributes(body)
    fighter = Fighter(
        owner_id=user.id,
        name=body.name,
        description=body.description,
        power=body.power,
        speed=body.speed,
        stamina=body.stamina,
        toughness=body.toughness,
        accuracy=body.accuracy,
        agility=body.agility,
        max_hp=_calc_max_hp(body.toughness),
    )
    db.add(fighter)
    db.commit()
    db.refresh(fighter)
    return fighter


@router.get("/{fighter_id}", response_model=FighterResponse)
def get_fighter(fighter_id: int, db: DBSession, user: CurrentUser):
    fighter = (
        db.query(Fighter)
        .filter(Fighter.id == fighter_id, Fighter.owner_id == user.id)
        .first()
    )
    if not fighter:
        raise HTTPException(status_code=404, detail="Fighter not found")
    return fighter


@router.patch("/{fighter_id}", response_model=FighterResponse)
def update_fighter(
    fighter_id: int, body: FighterUpdate, db: DBSession, user: CurrentUser
):
    fighter = (
        db.query(Fighter)
        .filter(Fighter.id == fighter_id, Fighter.owner_id == user.id)
        .first()
    )
    if not fighter:
        raise HTTPException(status_code=404, detail="Fighter not found")

    update_data = body.model_dump(exclude_unset=True)
    if not update_data:
        return fighter

    merged = FighterCreate(
        name=update_data.get("name", fighter.name),
        description=update_data.get("description", fighter.description),
        power=update_data.get("power", fighter.power),
        speed=update_data.get("speed", fighter.speed),
        stamina=update_data.get("stamina", fighter.stamina),
        toughness=update_data.get("toughness", fighter.toughness),
        accuracy=update_data.get("accuracy", fighter.accuracy),
        agility=update_data.get("agility", fighter.agility),
    )
    _validate_attributes(merged)

    for key, val in update_data.items():
        setattr(fighter, key, val)

    fighter.max_hp = _calc_max_hp(fighter.toughness)
    db.commit()
    db.refresh(fighter)
    return fighter


@router.delete("/{fighter_id}", status_code=204)
def delete_fighter(fighter_id: int, db: DBSession, user: CurrentUser):
    fighter = (
        db.query(Fighter)
        .filter(Fighter.id == fighter_id, Fighter.owner_id == user.id)
        .first()
    )
    if not fighter:
        raise HTTPException(status_code=404, detail="Fighter not found")
    db.query(FighterAction).filter(FighterAction.fighter_id == fighter_id).delete()
    db.delete(fighter)
    db.commit()


@router.post("/{fighter_id}/publish", response_model=FighterResponse)
def publish_fighter(fighter_id: int, db: DBSession, user: CurrentUser):
    fighter = (
        db.query(Fighter)
        .filter(Fighter.id == fighter_id, Fighter.owner_id == user.id)
        .first()
    )
    if not fighter:
        raise HTTPException(status_code=404, detail="Fighter not found")
    if fighter.status == "published":
        return fighter
    actions = (
        db.query(FighterAction)
        .filter(FighterAction.fighter_id == fighter_id)
        .all()
    )
    if not actions:
        raise HTTPException(
            status_code=422,
            detail="Cannot publish fighter without an AI program",
        )
    fighter.status = "published"
    db.commit()
    db.refresh(fighter)
    return fighter


@router.post("/{fighter_id}/unpublish", response_model=FighterResponse)
def unpublish_fighter(fighter_id: int, db: DBSession, user: CurrentUser):
    fighter = (
        db.query(Fighter)
        .filter(Fighter.id == fighter_id, Fighter.owner_id == user.id)
        .first()
    )
    if not fighter:
        raise HTTPException(status_code=404, detail="Fighter not found")
    fighter.status = "draft"
    db.commit()
    db.refresh(fighter)
    return fighter


# ── AI Program ────────────────────────────────────────────────────────


@router.get("/{fighter_id}/program", response_model=AIProgramResponse)
def get_program(fighter_id: int, db: DBSession, user: CurrentUser):
    fighter = (
        db.query(Fighter)
        .filter(Fighter.id == fighter_id, Fighter.owner_id == user.id)
        .first()
    )
    if not fighter:
        raise HTTPException(status_code=404, detail="Fighter not found")
    fa_rows = (
        db.query(FighterAction)
        .filter(FighterAction.fighter_id == fighter_id)
        .order_by(FighterAction.sequence)
        .all()
    )
    actions = []
    for row in fa_rows:
        action = db.query(Action).filter(Action.id == row.action_id).first()
        actions.append(
            FighterActionCreate(sequence=row.sequence, action_name=action.name)
        )
    return AIProgramResponse(actions=actions, repeat=True)


@router.put("/{fighter_id}/program", response_model=AIProgramResponse)
def update_program(
    fighter_id: int, body: AIProgramUpdate, db: DBSession, user: CurrentUser
):
    fighter = (
        db.query(Fighter)
        .filter(Fighter.id == fighter_id, Fighter.owner_id == user.id)
        .first()
    )
    if not fighter:
        raise HTTPException(status_code=404, detail="Fighter not found")

    db.query(FighterAction).filter(FighterAction.fighter_id == fighter_id).delete()

    for item in body.actions:
        action = (
            db.query(Action).filter(Action.name == item.action_name).first()
        )
        if not action:
            raise HTTPException(
                status_code=422,
                detail=f"Unknown action: {item.action_name}",
            )
        if not action.enabled:
            raise HTTPException(
                status_code=422,
                detail=f"Action disabled: {item.action_name}",
            )
        fa = FighterAction(
            fighter_id=fighter_id,
            sequence=item.sequence,
            action_id=action.id,
        )
        db.add(fa)

    db.commit()
    return AIProgramResponse(actions=body.actions, repeat=body.repeat)


# ── Actions ───────────────────────────────────────────────────────────


@router.get("/actions/all", response_model=list[ActionResponse])
def list_actions(db: DBSession):
    return db.query(Action).filter(Action.enabled == True).all()
