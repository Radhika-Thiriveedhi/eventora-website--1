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
