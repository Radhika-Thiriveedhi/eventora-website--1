from datetime import datetime, timedelta
import pytest
from app import create_app
from app.extensions import db
from app.models import User, Event, Guest


@pytest.fixture
def client():
    app = create_app('testing')

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            org = User(name='Org G', email='orgg@test.com', role='organizer', is_active=True)
            org.set_password('pass123')
            db.session.add(org)
            db.session.commit()

            ev = Event(
                title='Annual Gala',
                slug='annual-gala',
                status='planned',
                event_date=datetime.utcnow() + timedelta(days=15),
                organizer_id=org.id
            )
            db.session.add(ev)
            db.session.commit()
            yield client
            db.drop_all()
