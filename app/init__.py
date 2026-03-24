from flask import Flask
from app.routes.main import main_bp
from app.routes.lesson import lessons_bp

def create_app():
    app = Flask(__name__)
    app.register_blueprint(main_bp)
    app.register_blueprint(lessons_bp)

    return app