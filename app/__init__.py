from flask import Flask
from app.routes.main import main_bp
from app.routes.lesson import lessons_bp
from app.routes.quiz import quiz_bp
from config import SECRET_KEY
from app.db import init_app as init_db_app
import os

def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = SECRET_KEY
    os.makedirs("app/uploads", exist_ok=True)
    init_db_app(app)
    app.register_blueprint(main_bp)
    app.register_blueprint(lessons_bp)
    app.register_blueprint(quiz_bp)
    return app