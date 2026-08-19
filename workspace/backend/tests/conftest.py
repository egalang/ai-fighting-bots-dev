import pytest
from fastapi.testclient import TestClient

from app.database import Base, engine, SessionLocal
from app.init_defaults import init_default_actions
from app.main import app


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        init_default_actions(db)
    finally:
        db.close()
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    return TestClient(app)
