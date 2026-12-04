import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
from app import create_app
from app.extensions import db
from app.models import Venue


@pytest.fixture
def client():
    app = create_app('development')
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['WTF_CSRF_ENABLED'] = False

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            v = Venue(name="Emerald Banquet", capacity=300, price_per_day=50000)
            db.session.add(v)
            db.session.commit()
            yield client
            db.drop_all()


def test_venues_list(client):
    res = client.get('/venues/')
    assert res.status_code == 200
    assert b"Emerald Banquet" in res.data


def test_venues_api_list_and_city_filter(client):
    with client.application.app_context():
        v2 = Venue(name="Lakefront Lawn", city="Udaipur", capacity=500, price_per_day=75000)
        db.session.add(v2)
        db.session.commit()

    res_all = client.get('/venues/api/list')
    assert res_all.status_code == 200
    assert len(res_all.get_json()) == 2

    res_city = client.get('/venues/api/list?city=Udaipur')
    names = [item['name'] for item in res_city.get_json()]
    assert names == ['Lakefront Lawn']


def test_venues_search_query_and_city_filter(client):
    with client.application.app_context():
        db.session.add(Venue(name="Royal Courtyard", city="Jaipur", capacity=400, price_per_day=65000))
        db.session.commit()

    res = client.get('/venues/?city=Jaipur')
    assert res.status_code == 200
    assert b'Royal Courtyard' in res.data
    assert b'Emerald Banquet' not in res.data
