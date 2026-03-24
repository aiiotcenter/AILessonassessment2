from flask import render_template, Blueprint, request

lessons_bp = Blueprint("lesson", __name__)

@lessons_bp.route("/lesson")
def lesson():
    return render_template("lesson.html")

@lessons_bp.route("/lesson", methods=["POST"])
def lesson_post():
    topic = request.form["topic"]
    return topic