import os
import sys
from datetime import datetime, timedelta

import pytest
from app import create_app
from app.extensions import db
from app.models import User, Event, Budget, Expense


@pytest.fixture
def client():
    app = create_app('testing')

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            org = User(name='Org B', email='orgb@test.com', role='organizer', is_active=True)
            org.set_password('pass123')
            db.session.add(org)
            db.session.commit()

            ev = Event(
                title='Corporate Expo',
                slug='corporate-expo',
                status='planned',
                event_date=datetime.utcnow() + timedelta(days=10),
                organizer_id=org.id,
                ticket_price=0.0
            )
            db.session.add(ev)
            db.session.commit()

            b = Budget(event_id=ev.id, total_budget=100000.0)
            db.session.add(b)
            db.session.commit()

            exp = Expense(
                budget_id=b.id,
                category='venue',
                description='Hall Advance',
                estimated_amount=40000.0,
                actual_amount=40000.0,
                paid=True
            )
            db.session.add(exp)
            db.session.commit()
            yield client
            db.drop_all()


def test_budget_calculation(client):
    with client.application.app_context():
        b = Budget.query.first()
        expenses = b.expenses.all()
        spent = sum(e.actual_amount for e in expenses)
        remaining = b.total_budget - spent
        assert spent == 40000.0
        assert remaining == 60000.0


def test_budget_api_summary_and_auth(client):
    with client.application.app_context():
        eid = Event.query.filter_by(slug='corporate-expo').first().id
        other = User(name='Other Org', email='otherorg@test.com', role='organizer', is_active=True)
        other.set_password('pass123')
        db.session.add(other)
        db.session.commit()

    client.post('/auth/login', data={'email': 'orgb@test.com', 'password': 'pass123'})
    res = client.get(f'/budget/api/event/{eid}/summary')
    assert res.status_code == 200
    data = res.get_json()
    assert data['total_budget'] == 100000.0
    assert data['total_actual'] == 40000.0
    assert data['remaining'] == 60000.0

    client.get('/auth/logout')
    client.post('/auth/login', data={'email': 'otherorg@test.com', 'password': 'pass123'})
    assert client.get(f'/budget/api/event/{eid}/summary').status_code == 403


def test_http_budget_view_and_add_expense(client):
    with client.application.app_context():
        eid = Event.query.filter_by(slug='corporate-expo').first().id

    client.post('/auth/login', data={'email': 'orgb@test.com', 'password': 'pass123'})
    assert client.get(f'/budget/event/{eid}').status_code == 200

    res = client.post(f'/budget/event/{eid}/add-expense', data={
        'category': 'lighting',
        'description': 'Stage Rig',
        'estimated_amount': '15000',
        'actual_amount': '14500',
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b'Stage Rig' in res.data
