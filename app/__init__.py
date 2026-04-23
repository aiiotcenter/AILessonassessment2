from flask import Flask
from app.routes.main import main_bp
from app.routes.lesson import lessons_bp
from app.routes.quiz import quiz_bp
from config import SECRET_KEY

def create_app():
    app = Flask(__name__)
    app.register_blueprint(main_bp)
    app.register_blueprint(lessons_bp)
    app.register_blueprint(quiz_bp)
    app.config["SECRET_KEY"] = SECRET_KEY

    return app