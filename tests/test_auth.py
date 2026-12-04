import os
import sys

import pytest
from app import create_app
from app.extensions import db
from app.models import User


@pytest.fixture
def client():
    app = create_app('testing')

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client
            db.drop_all()


def test_home_page(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b"Eventora" in response.data


def test_user_registration(client):
    response = client.post('/auth/register', data={
        'name': 'Rakesh Sharma',
        'email': 'rakesh@test.com',
        'phone': '9876543210',
        'role': 'customer',
        'password': 'password123',
        'confirm_password': 'password123'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Account created! Please log in." in response.data


def test_public_pages_and_health(client):
    assert client.get('/about').status_code == 200
    assert client.get('/contact').status_code == 200
    res = client.get('/health')
    assert res.status_code == 200
    assert res.get_json() == {'status': 'ok', 'service': 'Eventora'}


def test_login_invalid_credentials_and_duplicate_registration_rejected(client):
    res_bad = client.post('/auth/login', data={'email': 'nobody@test.com', 'password': 'wrong'}, follow_redirects=True)
    assert b'Invalid email or password' in res_bad.data

    reg_payload = {
        'name': 'Priya Dev',
        'email': 'priya_dup@test.com',
        'phone': '9988776655',
        'role': 'customer',
        'password': 'password123',
        'confirm_password': 'password123',
    }
    assert client.post('/auth/register', data=reg_payload, follow_redirects=True).status_code == 200
    res_dup = client.post('/auth/register', data=reg_payload, follow_redirects=True)
    assert b'already registered' in res_dup.data
