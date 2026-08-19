import sys
from contextlib import asynccontextmanager
from pathlib import Path

# Make combat engine importable
_workspace = str(Path(__file__).resolve().parent.parent.parent)
if _workspace not in sys.path:
    sys.path.insert(0, _workspace)

from fastapi import FastAPI

from app.database import Base, SessionLocal, engine
from app.init_defaults import init_default_actions
from app.routers import auth, battles, fighters


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        init_default_actions(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="AI Fighting Bots API",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(auth.router)
app.include_router(fighters.router)
app.include_router(battles.router)


@app.get("/health")
def health():
    return {"status": "ok"}
