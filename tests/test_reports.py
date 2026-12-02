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
