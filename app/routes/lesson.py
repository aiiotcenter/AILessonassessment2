from flask import render_template, Blueprint, request, abort, jsonify, redirect, url_for
from app.services import lesson_assistant
from markdown import markdown
import bleach
from app.db import get_db
import os
import uuid
from config import UPLOAD_DIR

# TODO (feature): persist chat history per lesson — new table, load on view_lesson, insert on chat
# TODO (post-auth): submit route exposes correct answers to anyone who knows quiz_id.
# Restrict to authenticated user who actually submitted, via a submissions table.
# TODO: replace hardcoded user_id=1 with session-based user when auth is added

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
                    summary = response
                    title = topic[:100]
                    db = get_db()
                    cursor = db.execute(
                        "INSERT INTO lessons (user_id, title, summary, pdf_path) VALUES (?, ?, ?, ?)",
                        (1, title, summary, None),
                    )
                    db.commit()
                    lesson_id = cursor.lastrowid
                    return redirect(url_for("lesson.view_lesson", lesson_id=lesson_id))
                except Exception as e:
                    return render_template("lesson.html", error= f"ERROR: {e}")
            else:
                return render_template("lesson.html", error= "ERROR: please enter a valid question")
        else:
            file = request.files["file"] 
            pdf = file.read()
            if (file.filename).lower().endswith(".pdf"):
                if pdf == b"":
                    return render_template("lesson.html", error= f"ERROR: The File is Empty")
                else:
                    try:
                        response = lesson_assistant("summarize this pdf", pdf)
                        summary = response

                        uuid_filename = uuid.uuid4().hex + ".pdf"
                        pdf_path = os.path.join(UPLOAD_DIR, uuid_filename)
                        title = file.filename.rsplit(".", 1)[0]
                        with open(pdf_path, "wb") as f:
                            f.write(pdf)

                        db = get_db()
                        cursor = db.execute(
                        "INSERT INTO lessons (user_id, title, summary, pdf_path) VALUES (?, ?, ?, ?)",
                        (1, title, summary, uuid_filename),
                                )
                        db.commit()
                        lesson_id = cursor.lastrowid
                        return redirect(url_for("lesson.view_lesson", lesson_id=lesson_id))
                    except Exception as e:
                        return render_template("lesson.html", error= f"ERROR: {e}")
            else:
                return render_template("lesson.html", error= "ERROR: Only PDF files are supported")

    else:
        return render_template("lesson.html")
    
@lessons_bp.route("/lesson/<int:lesson_id>")
def view_lesson(lesson_id):
    db = get_db()
    lesson = db.execute("SELECT * FROM lessons WHERE id = ?", (lesson_id,)).fetchone()
    if lesson is None:
        abort(404)
    else:
        return render_template("lesson_view.html", lesson=lesson, summary_html=markdown(lesson["summary"]))


@lessons_bp.route("/lesson/<int:lesson_id>/chat", methods=["POST"])
def chat(lesson_id):
    try:
        data = request.get_json(silent=True)
        if not data:
            return jsonify({"error": "Invalid JSON"}), 400
        
        db = get_db()
        lesson = db.execute("SELECT * FROM lessons WHERE id = ?", (lesson_id,)).fetchone()
        if lesson is None:
            return jsonify({"error": "Lesson not found"}), 404
        
        question = data.get("question", "").strip()    
        if not question:
            return jsonify({"error": "Question cannot be empty"}), 400
        
        if lesson["pdf_path"]:
            chat_prompt = (f"Answer this question using only the content of the attached lesson PDF. "
                            f"If the answer isn't in the lesson, say so clearly.\n\n"
                            f"Question: {question}")
            with open(os.path.join(UPLOAD_DIR,lesson["pdf_path"]), "rb") as f:
                pdf_bytes = f.read()
            return jsonify({"answer": markdown(lesson_assistant(chat_prompt, pdf_bytes))}), 200
        else:
            chat_prompt = (f"The user is studying this topic. Here's the summary:\n\n{lesson['summary']}\n\n"
                           f"Answer their question. Use the summary above as context, but you may "
                           f"draw on general knowledge about this topic for related factual questions. "
                           f"If the question is completely unrelated to the topic, say so.\n\n"
                           f"Question: {question}")
            return jsonify({"answer": markdown(lesson_assistant(chat_prompt))}), 200
    except Exception as e:
                    return jsonify({"error": str(e)}), 500