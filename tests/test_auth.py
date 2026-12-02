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
