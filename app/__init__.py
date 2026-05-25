from flask import Flask, redirect, url_for
from app.routes.lesson import lessons_bp
from app.routes.quiz import quiz_bp
from config import SECRET_KEY, UPLOAD_DIR
from app.db import init_app as init_db_app
from app.db import get_db
import os

def create_app():
    app = Flask(__name__)
    @app.route("/")
    def index():
        return redirect(url_for("lesson.lesson"))
    
    app.config["SECRET_KEY"] = SECRET_KEY
    os.makedirs(UPLOAD_DIR,  exist_ok=True)
    init_db_app(app)
    app.register_blueprint(lessons_bp)
    app.register_blueprint(quiz_bp)
    
    @app.context_processor
    def inject_sidebar():
        db = get_db()
        user_id = 1
        lessons = db.execute("SELECT id, title FROM lessons WHERE user_id = ?",(user_id,)).fetchall()
        result = []
        for lesson in lessons:
            quizzes = db.execute("SELECT quizzes.id, submissions.score FROM quizzes LEFT JOIN submissions on quizzes.id = submissions.quiz_id AND submissions.user_id = ? WHERE quizzes.lesson_id = ?", (user_id, lesson["id"],)).fetchall()
            result.append({"id": lesson["id"], "title": lesson["title"], "quizzes": quizzes,})
        
        return {"sidebar_lessons": result}
    return app