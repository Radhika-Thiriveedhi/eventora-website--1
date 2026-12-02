from flask import Flask
from config import config
from app.extensions import db, login_manager


def create_app(config_name='default'):
    app = Flask(__name__,
                template_folder='templates',
                static_folder='../static')
    app.config.from_object(config[config_name])

    db.init_app(app)
    login_manager.init_app(app)

    return app
