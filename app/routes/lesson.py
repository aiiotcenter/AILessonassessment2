from flask import render_template, Blueprint, request, session
from app.services import lesson_assistant
from markdown import markdown
import bleach

lessons_bp = Blueprint("lesson", __name__)

@lessons_bp.route("/lesson", methods=["POST", "GET"])
def lesson():
    if request.method == "POST":
        topic = request.form["topic"]
        if "file" not in request.files or request.files["file"].filename == "":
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
            file = request.files["file"] 
            pdf = file.read()
            if (file.filename).endswith(".pdf"):
                if pdf == b"":
                    return render_template("lesson.html", error= f"ERROR: The File is Empty")
                else:
                    try:
                        response = lesson_assistant("summarize this pdf", pdf)
                        session["summary"] = response[:2000]
                        return render_template("lesson.html", response= markdown(response))
                    except Exception as e:
                        return render_template("lesson.html", error= "ERROR: Something went wrong")

    else:
        return render_template("lesson.html")
    