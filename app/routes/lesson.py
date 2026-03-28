from flask import render_template, Blueprint, request
from app.services import lesson_assistant
from markdown import markdown
import bleach

lessons_bp = Blueprint("lesson", __name__)

@lessons_bp.route("/lesson", methods=["POST", "GET"])
def lesson():
    if request.method == "POST":
        topic = request.form["topic"]
        if topic.strip() != "":
            sanitized_input = bleach.clean(topic, tags=[])
            try:
                response = lesson_assistant(sanitized_input)
                return render_template("lesson.html", response= markdown(response))
            except Exception as e:
                return render_template("lesson.html", error= f"ERROR: Something went wrong")
        else:
            return render_template("lesson.html", error= "ERROR: please enter a valid question")
    else:
        return render_template("lesson.html")
    