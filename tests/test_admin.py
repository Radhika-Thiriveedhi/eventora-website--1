import pytest
from app import create_app
from app.extensions import db
from app.models import User, VendorProfile


@pytest.fixture
def client():
    app = create_app('testing')

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            admin = User(name='Admin User', email='admin@test.com', role='admin', is_active=True, is_verified=True)
            admin.set_password('admin123')
            org = User(name='Org User', email='org@test.com', role='organizer', is_active=True)
            org.set_password('pass123')
            vuser = User(name='Vendor User', email='vendor@test.com', role='vendor', is_active=True)
            vuser.set_password('pass123')
            db.session.add_all([admin, org, vuser])
            db.session.commit()

            vp = VendorProfile(
                user_id=vuser.id,
                business_name='Starlight Decor',
                category='decoration',
                base_price=15000.0,
                is_verified=False
            )
            db.session.add(vp)
            db.session.commit()
            yield client
            db.drop_all()


def test_admin_requires_admin_role(client):
    client.post('/auth/login', data={'email': 'org@test.com', 'password': 'pass123'})
    res = client.get('/admin/')
    assert res.status_code == 403


def test_admin_verify_vendor_and_toggle_user(client):
    client.post('/auth/login', data={'email': 'admin@test.com', 'password': 'admin123'})
    dash = client.get('/admin/')
    assert dash.status_code == 200

    with client.application.app_context():
        vp = VendorProfile.query.filter_by(business_name='Starlight Decor').first()
        org = User.query.filter_by(email='org@test.com').first()
        vid, uid = vp.id, org.id

    res_v = client.get(f'/admin/vendors/{vid}/verify', follow_redirects=True)
    assert res_v.status_code == 200
    res_u = client.get(f'/admin/users/{uid}/toggle', follow_redirects=True)
    assert res_u.status_code == 200

    with client.application.app_context():
        assert VendorProfile.query.get(vid).is_verified is True
        assert User.query.get(uid).is_active is False


def test_admin_api_summary_auth_and_payload(client):
    assert client.get('/admin/api/summary', follow_redirects=False).status_code == 302

    client.post('/auth/login', data={'email': 'org@test.com', 'password': 'pass123'})
    assert client.get('/admin/api/summary').status_code == 403

    client.get('/auth/logout')
    client.post('/auth/login', data={'email': 'admin@test.com', 'password': 'admin123'})
    res = client.get('/admin/api/summary')
    assert res.status_code == 200
    body = res.get_json()
    assert body['total_users'] == 3
    assert body['pending_vendors'] == 1


def test_admin_subconsoles_render(client):
    client.post('/auth/login', data={'email': 'admin@test.com', 'password': 'admin123'})
    for path in ['/admin/users', '/admin/vendors', '/admin/events', '/admin/bookings', '/admin/reports', '/admin/settings']:
        assert client.get(path).status_code == 200


def test_admin_cannot_deactivate_admin_account(client):
    client.post('/auth/login', data={'email': 'admin@test.com', 'password': 'admin123'})
    with client.application.app_context():
        aid = User.query.filter_by(email='admin@test.com').first().id

    res = client.get(f'/admin/users/{aid}/toggle', follow_redirects=True)
    assert res.status_code == 200
    assert b'Cannot deactivate admin accounts.' in res.data
    with client.application.app_context():
        assert User.query.get(aid).is_active is True
