from flask import Flask
from app.routes.main import main_bq

def create_app():
    app = Flask(__name__)
    app.register_blueprint(main_bq)

    return app