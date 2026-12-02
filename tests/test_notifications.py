import pytest
from app import create_app
from app.extensions import db
from app.models import User, Notification


@pytest.fixture
def client():
    app = create_app('testing')

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            u = User(name='Cust N', email='custn@test.com', role='customer', is_active=True)
            u.set_password('pass123')
            db.session.add(u)
            db.session.commit()

            n1 = Notification(user_id=u.id, title='Ticket Ready', message='Your pass is confirmed.', is_read=False)
            n2 = Notification(user_id=u.id, title='Event Reminder', message='Starts in 2 days.', is_read=False)
            db.session.add_all([n1, n2])
            db.session.commit()
            yield client
            db.drop_all()
