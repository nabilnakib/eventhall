from datetime import datetime, timedelta, timezone
from fastapi.testclient import TestClient
import pytest
from app.main import app

@pytest.fixture()
def client():
    with TestClient(app) as test_client:
        yield test_client

def test_health(client):
    assert client.get('/health').json() == {'status': 'ok'}

def test_inquiry_returns_reference_and_not_confirmation(client):
    start = datetime.now(timezone.utc) + timedelta(days=30)
    payload = {'event_type':'Wedding','preferred_start':start.isoformat(),'preferred_end':(start+timedelta(hours=5)).isoformat(),'guest_count':120,'contact_name':'Sample Customer','contact_email':'customer@example.com','message':'Please share availability.'}
    response = client.post('/api/v1/inquiries', json=payload)
    assert response.status_code == 201
    body = response.json()
    assert body['reference'].startswith('EH-')
    assert 'not a reservation' in body['message']

def test_rejects_naive_datetime(client):
    payload = {'event_type':'Wedding','preferred_start':'2027-01-01T10:00:00','preferred_end':'2027-01-01T12:00:00','guest_count':10,'contact_name':'Sample Customer','contact_email':'customer@example.com'}
    assert client.post('/api/v1/inquiries', json=payload).status_code == 422
