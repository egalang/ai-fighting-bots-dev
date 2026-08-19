import random
import math

from fastapi import APIRouter, HTTPException, status

from app.deps import DBSession, CurrentUser
from app.models import (
    Action,
    Battle,
    BattleEventRecord,
    Fighter,
    FighterAction,
    RatingSnapshot,
    User,
)
from app.schemas import (
    BattleDetailResponse,
    BattleEventResponse,
    BattleResponse,
    ChallengeRequest,
    FighterProfileResponse,
    PublishedFighterListResponse,
    PublishedFighterResponse,
)
from combat.engine import CombatEngine
from combat.models import (
    Action as CombatAction,
    ActionType,
    BattleConfig,
    FighterAttributes,
    FighterAIProgram,
    FighterSnapshot,
)

router = APIRouter(prefix="/battles", tags=["battles"])


# ── Helpers ────────────────────────────────────────────────────────


def _build_snapshot(fighter: Fighter, db: DBSession) -> FighterSnapshot:
    """Build a combat-engine FighterSnapshot from a DB Fighter."""
    attrs = FighterAttributes(
        power=fighter.power,
        speed=fighter.speed,
        stamina=fighter.stamina,
        toughness=fighter.toughness,
        accuracy=fighter.accuracy,
        agility=fighter.agility,
    )

    # Load AI program
    fa_rows = (
        db.query(FighterAction, Action)
        .join(Action, FighterAction.action_id == Action.id)
        .filter(FighterAction.fighter_id == fighter.id)
        .order_by(FighterAction.sequence)
        .all()
    )
    action_names = [action.name for _, action in fa_rows]

    # Build action definitions dict from ALL enabled actions
    all_actions = db.query(Action).filter(Action.enabled == True).all()
    action_defs: dict[str, CombatAction] = {}
    for action in all_actions:
        action_defs[action.name] = CombatAction(
            name=action.name,
            category=ActionType(action.category),
            stamina_cost=action.stamina_cost,
            base_damage=action.base_damage,
            base_execution_time=action.base_execution_time,
            accuracy_modifier=action.accuracy_modifier,
            dodge_modifier=action.dodge_modifier,
        )

    program = FighterAIProgram(actions=action_names, repeat=True)

    return FighterSnapshot(
        fighter_id=str(fighter.id),
        name=fighter.name,
        attributes=attrs,
        ai_program=program,
        action_definitions=action_defs,
    )


def _update_elo(winner: Fighter, loser: Fighter, k: int = 32) -> tuple[int, int]:
    """Update Elo ratings. Returns (change_a, change_b) where a=winner."""
    expected_winner = 1.0 / (1.0 + math.pow(10, (loser.rating - winner.rating) / 400.0))
    expected_loser = 1.0 - expected_winner

    winner_change = round(k * (1.0 - expected_winner))
    loser_change = round(k * (0.0 - expected_loser))

    winner.rating += winner_change
    winner.wins += 1
    loser.rating += loser_change
    loser.losses += 1

    return winner_change, loser_change


def _to_battle_response(battle: Battle, fighter_a: Fighter, fighter_b: Fighter) -> BattleResponse:
    winner_name = None
    if battle.winner_id:
        if battle.winner_id == fighter_a.id:
            winner_name = fighter_a.name
        else:
            winner_name = fighter_b.name

    return BattleResponse(
        id=battle.id,
        fighter_a_id=battle.fighter_a_id,
        fighter_b_id=battle.fighter_b_id,
        winner_id=battle.winner_id,
        loser_id=battle.loser_id,
        seed=battle.seed,
        status=battle.status,
        ending_reason=battle.ending_reason,
        duration=battle.duration,
        final_hp_a=battle.final_hp_a,
        final_hp_b=battle.final_hp_b,
        final_stamina_a=battle.final_stamina_a,
        final_stamina_b=battle.final_stamina_b,
        event_count=battle.event_count,
        rating_change_a=battle.rating_change_a,
        created_at=battle.created_at,
        fighter_a_name=fighter_a.name,
        fighter_b_name=fighter_b.name,
        winner_name=winner_name,
    )


# ── Endpoints ──────────────────────────────────────────────────────


@router.post("/challenge", response_model=BattleResponse, status_code=201)
def challenge_fighter(
    body: ChallengeRequest,
    db: DBSession,
    user: CurrentUser,
):
    attacker = (
        db.query(Fighter)
        .filter(Fighter.id == body.attacker_fighter_id, Fighter.owner_id == user.id, Fighter.status == "published")
        .first()
    )
    if not attacker:
        raise HTTPException(status_code=404, detail="Attacker fighter not found or not published")

    defender = (
        db.query(Fighter)
        .filter(Fighter.id == body.target_fighter_id, Fighter.status == "published")
        .first()
    )
    if not defender:
        raise HTTPException(status_code=404, detail="Target fighter not found or not published")
    if defender.id == attacker.id:
        raise HTTPException(status_code=422, detail="Cannot challenge your own fighter")

    # Build snapshots
    snapshot_a = _build_snapshot(attacker, db)
    snapshot_b = _build_snapshot(defender, db)

    seed = random.randint(1, 2**31 - 1)

    # Run combat
    engine = CombatEngine(battle_id=0)
    result = engine.run_battle(snapshot_a, snapshot_b, seed)

    # Create battle record
    battle = Battle(
        fighter_a_id=attacker.id,
        fighter_b_id=defender.id,
        winner_id=_resolve_winner_id(result.winner_id, attacker.id, defender.id),
        loser_id=_resolve_loser_id(result.loser_id, attacker.id, defender.id),
        seed=seed,
        status="completed",
        ending_reason=result.ending_reason.value,
        duration=result.duration,
        final_hp_a=result.final_hp_a,
        final_hp_b=result.final_hp_b,
        final_stamina_a=result.final_stamina_a,
        final_stamina_b=result.final_stamina_b,
        event_count=result.event_count,
    )
    db.add(battle)
    db.flush()

    # Store events
    for evt in result.events:
        rec = BattleEventRecord(
            battle_id=battle.id,
            seed=evt.seed,
            sequence=evt.sequence,
            timestamp=evt.timestamp,
            fighter_id=evt.fighter_id,
            target_id=evt.target_id,
            requested_action=evt.requested_action,
            actual_action=evt.actual_action,
            action_cost=evt.action_cost,
            execution_time=evt.execution_time,
            hp_before=evt.hp_before,
            hp_after=evt.hp_after,
            stamina_before=evt.stamina_before,
            stamina_after=evt.stamina_after,
            result=evt.result,
            base_damage=evt.base_damage,
            power_modifier=evt.power_modifier,
            toughness_modifier=evt.toughness_modifier,
            final_damage=evt.final_damage,
            reason=evt.reason,
        )
        db.add(rec)

    # Update Elo and store snapshots
    rating_before_a = attacker.rating
    rating_before_b = defender.rating
    if battle.winner_id and battle.loser_id:
        winner_fighter = attacker if battle.winner_id == attacker.id else defender
        loser_fighter = defender if battle.winner_id == attacker.id else attacker
        w_change, l_change = _update_elo(winner_fighter, loser_fighter)
        battle.rating_change_a = w_change if battle.fighter_a_id == winner_fighter.id else l_change
    else:
        # Draw — no rating change
        battle.rating_change_a = 0

    # Store rating snapshots
    db.add(RatingSnapshot(
        fighter_id=attacker.id, battle_id=battle.id,
        rating_before=rating_before_a, rating_after=attacker.rating,
        rating_change=attacker.rating - rating_before_a,
    ))
    db.add(RatingSnapshot(
        fighter_id=defender.id, battle_id=battle.id,
        rating_before=rating_before_b, rating_after=defender.rating,
        rating_change=defender.rating - rating_before_b,
    ))

    db.commit()
    db.refresh(battle)
    return _to_battle_response(battle, attacker, defender)


@router.get("", response_model=list[BattleResponse])
def list_battles(db: DBSession, user: CurrentUser, skip: int = 0, limit: int = 20):
    user_fighter_ids = [
        f.id for f in db.query(Fighter.id).filter(Fighter.owner_id == user.id).all()
    ]
    if not user_fighter_ids:
        return []

    battles = (
        db.query(Battle)
        .filter(
            (Battle.fighter_a_id.in_(user_fighter_ids))
            | (Battle.fighter_b_id.in_(user_fighter_ids))
        )
        .order_by(Battle.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    fighter_cache: dict[int, Fighter] = {}
    results = []
    for b in battles:
        for fid in (b.fighter_a_id, b.fighter_b_id):
            if fid not in fighter_cache:
                f = db.get(Fighter, fid)
                if f:
                    fighter_cache[fid] = f
        results.append(_to_battle_response(b, fighter_cache.get(b.fighter_a_id), fighter_cache.get(b.fighter_b_id)))
    return results


@router.get("/{battle_id}", response_model=BattleDetailResponse)
def get_battle(battle_id: int, db: DBSession, user: CurrentUser):
    battle = db.get(Battle, battle_id)
    if not battle:
        raise HTTPException(status_code=404, detail="Battle not found")

    fighter_a = db.get(Fighter, battle.fighter_a_id)
    fighter_b = db.get(Fighter, battle.fighter_b_id)

    resp = _to_battle_response(battle, fighter_a, fighter_b)

    events = (
        db.query(BattleEventRecord)
        .filter(BattleEventRecord.battle_id == battle_id)
        .order_by(BattleEventRecord.sequence)
        .all()
    )

    return BattleDetailResponse(
        **resp.model_dump(),
        events=[BattleEventResponse.model_validate(e) for e in events],
    )


@router.get("/published/list", response_model=PublishedFighterListResponse)
def list_published_fighters(
    db: DBSession,
    skip: int = 0,
    limit: int = 20,
    search: str = "",
):
    q = db.query(Fighter).filter(Fighter.status == "published")
    if search:
        q = q.filter(Fighter.name.ilike(f"%{search}%"))
    total = q.count()
    fighters = q.order_by(Fighter.rating.desc()).offset(skip).limit(limit).all()
    return PublishedFighterListResponse(
        fighters=fighters,
        total=total,
    )


@router.get("/published/{fighter_id}", response_model=FighterProfileResponse)
def get_fighter_profile(fighter_id: int, db: DBSession):
    fighter = (
        db.query(Fighter)
        .filter(Fighter.id == fighter_id, Fighter.status == "published")
        .first()
    )
    if not fighter:
        raise HTTPException(status_code=404, detail="Fighter not found or not published")

    battle_count = (
        db.query(Battle)
        .filter(
            (Battle.fighter_a_id == fighter_id) | (Battle.fighter_b_id == fighter_id)
        )
        .count()
    )

    recent_battles = (
        db.query(Battle)
        .filter(
            (Battle.fighter_a_id == fighter_id) | (Battle.fighter_b_id == fighter_id)
        )
        .order_by(Battle.created_at.desc())
        .limit(10)
        .all()
    )

    fighter_cache: dict[int, Fighter] = {fighter.id: fighter}
    recent_responses = []
    for b in recent_battles:
        for fid in (b.fighter_a_id, b.fighter_b_id):
            if fid not in fighter_cache:
                f = db.get(Fighter, fid)
                if f:
                    fighter_cache[fid] = f
        recent_responses.append(_to_battle_response(b, fighter_cache.get(b.fighter_a_id), fighter_cache.get(b.fighter_b_id)))

    return FighterProfileResponse(
        **PublishedFighterResponse.model_validate(fighter).model_dump(),
        battle_count=battle_count,
        recent_battles=recent_responses,
    )


# ── Internal helpers ───────────────────────────────────────────────


def _resolve_winner_id(winner_id: str | None, id_a: int, id_b: int) -> int | None:
    if winner_id is None:
        return None
    return id_a if winner_id == str(id_a) else id_b


def _resolve_loser_id(loser_id: str | None, id_a: int, id_b: int) -> int | None:
    if loser_id is None:
        return None
    return id_a if loser_id == str(id_a) else id_b
