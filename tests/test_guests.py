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


def test_guests_api_rsvp_summary_and_isolation(client):
    with client.application.app_context():
        eid = Event.query.filter_by(slug='annual-gala').first().id
        other = User(name='OtherOrg', email='otherorgg@test.com', role='organizer', is_active=True)
        other.set_password('pass123')
        db.session.add(other)
        db.session.flush()
        db.session.add(Guest(event_id=eid, name='Guest One', rsvp_status='confirmed', invitation_code='INV-0001'))
        db.session.add(Guest(event_id=eid, name='Guest Two', rsvp_status='pending', invitation_code='INV-0002'))
        db.session.commit()

    client.post('/auth/login', data={'email': 'orgg@test.com', 'password': 'pass123'})
    res = client.get(f'/guests/api/event/{eid}/summary')
    assert res.status_code == 200
    assert res.get_json() == {'event_id': eid, 'confirmed': 1, 'declined': 0, 'pending': 1, 'total': 2}

    client.get('/auth/logout')
    client.post('/auth/login', data={'email': 'otherorgg@test.com', 'password': 'pass123'})
    assert client.get(f'/guests/api/event/{eid}/summary').status_code == 403


def test_guests_search_and_rsvp_filter(client):
    with client.application.app_context():
        eid = Event.query.filter_by(slug='annual-gala').first().id
        db.session.add(Guest(event_id=eid, name='Aarav Patel', email='aarav@example.com', rsvp_status='confirmed', invitation_code='INV-A1'))
        db.session.add(Guest(event_id=eid, name='Meera Rao', email='meera@example.com', rsvp_status='declined', invitation_code='INV-M1'))
        db.session.commit()

    client.post('/auth/login', data={'email': 'orgg@test.com', 'password': 'pass123'})
    res = client.get(f'/guests/event/{eid}?rsvp=confirmed')
    assert b'Aarav Patel' in res.data
    assert b'Meera Rao' not in res.data


def test_guests_csv_import_adds_records(client):
    import io
    client.post('/auth/login', data={'email': 'orgg@test.com', 'password': 'pass123'})
    with client.application.app_context():
        eid = Event.query.filter_by(slug='annual-gala').first().id

    csv_bytes = io.BytesIO(b'name,email,phone\nRohan Das,rohan@example.com,9123456789\n')
    res = client.post(
        f'/guests/event/{eid}/import',
        data={'csv_file': (csv_bytes, 'guests.csv')},
        content_type='multipart/form-data',
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert b'Rohan Das' in res.data
