from app import create_app
from app.extensions import db
from app.models import User


def test_security_response_headers_and_error_pages():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        cust = User(name='SecCust', email='seccust@test.com', role='customer', is_active=True)
        cust.set_password('pass123')
        db.session.add(cust)
        db.session.commit()

        client = app.test_client()
        res_health = client.get('/health')
        assert res_health.status_code == 200
        assert res_health.headers.get('X-Content-Type-Options') == 'nosniff'
        assert res_health.headers.get('X-Frame-Options') == 'SAMEORIGIN'
        assert res_health.headers.get('Referrer-Policy') == 'strict-origin-when-cross-origin'

        res_404 = client.get('/missing-eventora-page')
        assert res_404.status_code == 404

        client.post('/auth/login', data={'email': 'seccust@test.com', 'password': 'pass123'})
        res_403 = client.get('/admin/')
        assert res_403.status_code == 403
        assert b'403' in res_403.data

        db.session.remove()
        db.drop_all()


def test_testing_config_cookie_hardening():
    app = create_app('testing')
    assert app.config['TESTING'] is True
    assert app.config['SESSION_COOKIE_HTTPONLY'] is True
    assert app.config['SESSION_COOKIE_SAMESITE'] == 'Lax'
