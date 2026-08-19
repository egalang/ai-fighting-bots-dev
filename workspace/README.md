# AI Fighting Bots Development Workspace

This directory is mounted into `/workspace` inside the single Ubuntu development container.

## Project Structure

```text
workspace/
├── frontend/          # Vite + React + TypeScript
│   ├── src/pages/     # 11 pages: Login, Register, Dashboard, CreateFighter, FighterDetail, Challenge, BattleView, FighterDiscovery, FighterProfile, Leaderboard, RatingHistory
│   └── src/components/ # BattleReplayCanvas (2D stick figure replay)
├── backend/           # FastAPI + Python
│   ├── app/routers/   # auth.py, fighters.py, battles.py
│   └── tests/         # 38 backend tests
├── combat/            # Standalone combat engine (no web framework dependency)
│   ├── engine.py      # CombatEngine — timeline scheduler, combat resolution
│   ├── models.py      # FighterAttributes, Action, BattleConfig, FighterSnapshot
│   ├── ai.py          # AI program evaluator
│   ├── config.py      # DEFAULT_ACTIONS (9 actions)
│   ├── prng.py        # DeterministicPRNG
│   ├── events.py      # BattleEvent, BattleResult
│   └── tests/         # 43 combat engine tests
└── AI_Fighting_Bots_MVP_Development_Plan_v2.md
```

## Start the environment

From the package root:

```bash
docker compose build
docker compose up -d
docker compose exec dev bash
```

## Frontend

```bash
cd /workspace/frontend
npm install
npm run dev -- --host 0.0.0.0
```

Open: http://localhost:5173

## Backend

```bash
cd /workspace/backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Open: http://localhost:8000/docs

## Run Tests

```bash
# Combat engine (43 tests)
cd /workspace/combat && python -m pytest tests/ -v

# Backend API (38 tests)
cd /workspace/backend && python -m pytest tests/ -v

# Frontend type check
cd /workspace/frontend && npx tsc --noEmit
```

## Development Progress

| Phase | Status |
|---|---|
| Phase 1 — Combat Engine | ✅ Complete |
| Phase 2 — Project Foundation | ✅ Complete |
| Phase 3 — Authentication | ✅ Complete |
| Phase 4 — Fighter Builder | ✅ Complete |
| Phase 5 — Action Library | ✅ Complete |
| Phase 6 — AI Programmer | ✅ Complete |
| Phase 7 — Challenge / Battle API | ✅ Complete |
| Phase 8 — Battle UI | ✅ Complete |
| Phase 9 — Replay | ✅ Complete |
| Phase 10 — Post-Fight Report | ✅ Complete |
| Phase 11 — Fighter Discovery | ✅ Complete |
| Phase 12 — Rating | ✅ Complete |

## Architecture

The combat engine is independent from the web UI. The authoritative flow:

```text
Fighter Snapshot → Combat Engine → BattleEvent Log → BattleResult
                                                     ├── Battle API
                                                     ├── Replay (Phase 9)
                                                     └── Post-Fight Report (Phase 10)
```

SQLite is used for MVP. PostgreSQL can be added later.
