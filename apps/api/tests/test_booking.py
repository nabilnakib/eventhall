from datetime import datetime, timedelta, timezone
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.db import Base, get_db
from app.main import app
from app.config import settings
from app.models import Venue, Space, Resource

@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setattr(settings, "staff_api_key", "test-key")
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(engine)
    db = TestingSession()
    venue = Venue(name="Test Venue", slug="test-venue", timezone="Asia/Dhaka", is_sample=False)
    db.add(venue); db.flush()
    space = Space(venue_id=venue.id, name="Main Hall", seated_capacity=100, standing_capacity=120, is_published=True)
    db.add(space); db.flush(); db.add(Resource(space_id=space.id, name="Main Hall resource")); db.commit()
    space_id = space.id; db.close()
    def override_db():
        session = TestingSession()
        try: yield session
        finally: session.close()
    app.dependency_overrides[get_db] = override_db
    with TestClient(app) as test_client:
        test_client.headers["X-Staff-Key"] = "test-key"
        test_client.space_id = space_id
        yield test_client
    app.dependency_overrides.clear(); Base.metadata.drop_all(engine)

def payload(client, start, end, guests=50):
    return {"space_id": client.space_id, "event_type": "Wedding", "start_at": start.isoformat(), "end_at": end.isoformat(),
            "guest_count": guests, "contact_name": "Test Customer", "contact_email": "test@example.com"}

def test_hold_created_and_conflict_rejected(client):
    start = datetime.now(timezone.utc) + timedelta(days=10)
    end = start + timedelta(hours=4)
    first = client.post("/api/v1/reservations/holds", json=payload(client, start, end))
    assert first.status_code == 201
    assert first.json()["status"] == "held"
    second = client.post("/api/v1/reservations/holds", json=payload(client, start + timedelta(hours=1), end + timedelta(hours=1)))
    assert second.status_code == 409

def test_adjacent_slots_are_allowed(client):
    start = datetime.now(timezone.utc) + timedelta(days=12)
    end = start + timedelta(hours=2)
    assert client.post("/api/v1/reservations/holds", json=payload(client, start, end)).status_code == 201
    assert client.post("/api/v1/reservations/holds", json=payload(client, end, end + timedelta(hours=2))).status_code == 201

def test_capacity_is_enforced(client):
    start = datetime.now(timezone.utc) + timedelta(days=15)
    response = client.post("/api/v1/reservations/holds", json=payload(client, start, start + timedelta(hours=2), guests=121))
    assert response.status_code == 422

def test_hold_requires_staff_key_and_future_date(client):
    start = datetime.now(timezone.utc) + timedelta(days=20)
    body = payload(client, start, start + timedelta(hours=2))
    assert client.post("/api/v1/reservations/holds", json=body, headers={"X-Staff-Key": "wrong"}).status_code == 401
    past = start - timedelta(days=60)
    body = payload(client, past, past + timedelta(hours=2))
    assert client.post("/api/v1/reservations/holds", json=body).status_code == 422
