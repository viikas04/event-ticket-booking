"""Shared fixtures: every test gets a fresh, file-backed SQLite database."""
import pytest
from fastapi.testclient import TestClient

from app import database
from app.database import Base, get_db, make_engine
from app.main import app


@pytest.fixture()
def db_engine(tmp_path):
    engine = make_engine(f"sqlite:///{tmp_path / 'test.db'}")
    Base.metadata.create_all(bind=engine)
    yield engine
    engine.dispose()


@pytest.fixture()
def client(db_engine):
    from sqlalchemy.orm import sessionmaker

    TestingSession = sessionmaker(bind=db_engine, autoflush=False, expire_on_commit=False)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
