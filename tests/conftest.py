import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database.database import init_db
from app.database.session import SessionLocal

@pytest.fixture(scope="session", autouse=True)
def setup_database():
    init_db()

@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c

@pytest.fixture
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
