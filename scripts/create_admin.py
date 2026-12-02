import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.extensions import db
from app.models import User


def create_admin():
    app = create_app('development')
    with app.app_context():
        pass

if __name__ == '__main__':
    create_admin()
