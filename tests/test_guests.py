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


def test_add_checkin_and_export_guests(client):
    client.post('/auth/login', data={'email': 'orgg@test.com', 'password': 'pass123'})
    with client.application.app_context():
        eid = Event.query.filter_by(slug='annual-gala').first().id

    res_add = client.post(f'/guests/event/{eid}/add', data={
        'name': 'Priya Nair',
        'email': 'priya@example.com',
        'phone': '9988776655'
    }, follow_redirects=True)
    assert res_add.status_code == 200
    assert b'Priya Nair' in res_add.data

    with client.application.app_context():
        gid = Guest.query.filter_by(event_id=eid, name='Priya Nair').first().id

    res_chk = client.post(f'/guests/event/{eid}/checkin/{gid}', follow_redirects=True)
    assert res_chk.status_code == 200

    res_exp = client.get(f'/guests/event/{eid}/export')
    assert res_exp.status_code == 200
    assert 'text/csv' in res_exp.content_type
    assert b'Priya Nair' in res_exp.data
