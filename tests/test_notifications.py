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


def test_notifications_count_and_mark_all_read(client):
    client.post('/auth/login', data={'email': 'custn@test.com', 'password': 'pass123'})

    res_count = client.get('/notifications/count')
    assert res_count.status_code == 200
    assert res_count.get_json()['count'] == 2

    res_page = client.get('/notifications/')
    assert res_page.status_code == 200
    assert b'Ticket Ready' in res_page.data

    res_read = client.post('/notifications/mark-all-read', follow_redirects=True)
    assert res_read.status_code == 200
    assert client.get('/notifications/count').get_json()['count'] == 0


def test_notifications_require_authentication(client):
    assert client.get('/notifications/', follow_redirects=False).status_code == 302
    assert client.get('/notifications/count', follow_redirects=False).status_code == 302


def test_notifications_mark_single_read(client):
    client.post('/auth/login', data={'email': 'custn@test.com', 'password': 'pass123'})
    with client.application.app_context():
        nid = Notification.query.filter_by(title='Ticket Ready').first().id

    res = client.get(f'/notifications/{nid}/read', follow_redirects=True)
    assert res.status_code == 200
    assert client.get('/notifications/count').get_json()['count'] == 1
