import os
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
from app import create_app
from app.extensions import db
from app.models import User, Event


@pytest.fixture
def client():
    app = create_app('development')
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['WTF_CSRF_ENABLED'] = False

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            org = User(name='Test Org', email='org@test.com', role='organizer', is_active=True)
            org.set_password('pass123')
            db.session.add(org)
            db.session.commit()

            ev = Event(
                title='Sample Summit',
                slug='sample-summit',
                category='corporate',
                status='planned',
                event_date=datetime.utcnow() + timedelta(days=5),
                organizer_id=org.id,
                ticket_price=500.0,
                is_public=True
            )
            db.session.add(ev)
            db.session.commit()
            yield client
            db.drop_all()


def test_public_events_list(client):
    res = client.get('/events')
    assert res.status_code == 200
    assert b"Sample Summit" in res.data


def test_public_event_detail(client):
    res = client.get('/events/1')
    assert res.status_code == 200
    assert b"Sample Summit" in res.data


def test_public_api_events_and_category_filter(client):
    res_all = client.get('/api/events')
    assert res_all.status_code == 200
    items = res_all.get_json()
    assert len(items) == 1
    assert items[0]['title'] == 'Sample Summit'

    res_corp = client.get('/api/events?category=corporate')
    assert len(res_corp.get_json()) == 1
    assert client.get('/api/events?category=wedding').get_json() == []


def test_organizer_events_api_list(client):
    assert client.get('/organizer/events/api/list', follow_redirects=False).status_code == 302
    client.post('/auth/login', data={'email': 'org@test.com', 'password': 'pass123'})
    res = client.get('/organizer/events/api/list')
    assert res.status_code == 200
    items = res.get_json()
    assert len(items) == 1
    assert items[0]['title'] == 'Sample Summit'


def test_organizer_create_calendar_and_budget_ownership_guard(client):
    with client.application.app_context():
        other = User(name='OtherOrgE', email='otherorge@test.com', role='organizer', is_active=True)
        other.set_password('pass123')
        db.session.add(other)
        db.session.commit()

    client.post('/auth/login', data={'email': 'org@test.com', 'password': 'pass123'})
    assert client.get('/organizer/events/calendar').status_code == 200
    assert client.post('/organizer/events/create', data={'title': ''}, follow_redirects=True).status_code == 200

    client.get('/auth/logout')
    client.post('/auth/login', data={'email': 'otherorge@test.com', 'password': 'pass123'})
    res = client.get('/budget/event/1', follow_redirects=True)
    assert b'Not authorised' in res.data
