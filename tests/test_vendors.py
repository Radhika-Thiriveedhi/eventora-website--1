import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
from app import create_app
from app.extensions import db
from app.models import User, VendorProfile


@pytest.fixture
def client():
    app = create_app('development')
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['WTF_CSRF_ENABLED'] = False

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            u = User(name='Chef Anand', email='chef@test.com', role='vendor', is_active=True)
            u.set_password('pass123')
            db.session.add(u)
            db.session.commit()

            vp = VendorProfile(
                user_id=u.id,
                business_name="Anand Gourmet",
                category="catering",
                base_price=25000,
                is_verified=True,
                is_available=True
            )
            db.session.add(vp)
            db.session.commit()
            yield client
            db.drop_all()


def test_vendors_list(client):
    res = client.get('/vendors/')
    assert res.status_code == 200
    assert b"Anand Gourmet" in res.data


def test_vendors_api_list_and_category_filter(client):
    res_cat = client.get('/vendors/api/list?category=catering')
    assert res_cat.status_code == 200
    data = res_cat.get_json()
    assert len(data) == 1
    assert data[0]['business_name'] == 'Anand Gourmet'

    assert client.get('/vendors/api/list?category=music').get_json() == []


def test_vendors_search_query_and_category_filter(client):
    res = client.get('/vendors/?q=Anand&category=catering')
    assert res.status_code == 200
    assert b'Anand Gourmet' in res.data

    res_empty = client.get('/vendors/?category=photography')
    assert b'Anand Gourmet' not in res_empty.data
