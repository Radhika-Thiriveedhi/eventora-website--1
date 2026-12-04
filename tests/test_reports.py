from datetime import datetime, timedelta
import pytest
from app import create_app
from app.extensions import db
from app.models import User, Event, Booking, Budget, Expense


@pytest.fixture
def client():
    app = create_app('testing')

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            org = User(name='Org R', email='orgr@test.com', role='organizer', is_active=True)
            org.set_password('pass123')
            cust = User(name='Cust R', email='custr@test.com', role='customer', is_active=True)
            cust.set_password('pass123')
            db.session.add_all([org, cust])
            db.session.commit()

            ev = Event(
                title='Tech Leadership Forum',
                slug='tech-leadership-forum',
                category='corporate',
                status='planned',
                event_date=datetime.utcnow() + timedelta(days=20),
                organizer_id=org.id,
                ticket_price=1500.0
            )
            db.session.add(ev)
            db.session.commit()

            bk = Booking(
                booking_ref='EVT-REP001',
                event_id=ev.id,
                customer_id=cust.id,
                tickets=2,
                total_amount=3000.0,
                status='confirmed',
                payment_status='paid'
            )
            b = Budget(event_id=ev.id, total_budget=50000.0)
            db.session.add_all([bk, b])
            db.session.commit()

            exp = Expense(budget_id=b.id, category='catering', description='Lunch', estimated_amount=12000.0, actual_amount=10000.0, paid=True)
            db.session.add(exp)
            db.session.commit()
            yield client
            db.drop_all()


def test_reports_index_and_event_summary(client):
    client.post('/auth/login', data={'email': 'orgr@test.com', 'password': 'pass123'})
    res_idx = client.get('/reports/')
    assert res_idx.status_code == 200
    assert b'Tech Leadership Forum' in res_idx.data

    with client.application.app_context():
        eid = Event.query.filter_by(slug='tech-leadership-forum').first().id

    res_ev = client.get(f'/reports/event/{eid}')
    assert res_ev.status_code == 200
    assert b'Tech Leadership Forum' in res_ev.data


def test_reports_blocks_unauthenticated_and_customer(client):
    assert client.get('/reports/', follow_redirects=False).status_code == 302
    client.post('/auth/login', data={'email': 'custr@test.com', 'password': 'pass123'})
    assert client.get('/reports/').status_code == 403


def test_reports_api_summary(client):
    client.post('/auth/login', data={'email': 'orgr@test.com', 'password': 'pass123'})
    res = client.get('/reports/api/summary')
    assert res.status_code == 200
    assert res.get_json() == {'total_events': 1, 'total_bookings': 1, 'total_revenue': 3000.0}
