from flask import render_template, Blueprint, request, abort
from app.services import quiz_generator
import json
from app.db import get_db

quiz_bp = Blueprint("quiz", __name__)

@quiz_bp.route("/lesson/<int:lesson_id>/quiz")
def quiz(lesson_id):
    db = get_db()
    lesson = db.execute("SELECT * FROM lessons WHERE id = ?", (lesson_id,)).fetchone()
    if lesson is None:
        abort(404)
    try:
        questions = quiz_generator(lesson["summary"])
        clean_questions = json.loads(questions.strip())

        cursor = db.execute(
        "INSERT INTO quizzes (lesson_id, questions) VALUES (?, ?)",
        (lesson_id, json.dumps(clean_questions)),
                )
        db.commit()
        quiz_id = cursor.lastrowid

        return render_template("quiz.html", questions= clean_questions, quiz_id=quiz_id)
    except Exception as e:
        return render_template("quiz.html", error=f"Something went wrong: {e}")
    
@quiz_bp.route("/quiz/<int:quiz_id>/submit", methods=["POST"])
def correction(quiz_id):
    db = get_db()
    quiz = db.execute("SELECT * FROM quizzes WHERE id = ?", (quiz_id,)).fetchone()
    if quiz is None:
        abort(404)
    correct_answers = json.loads(quiz["questions"])

    score = 0
    user_answers = []
    looks = []
    for i in range(len(correct_answers)):
        answer = request.form.get(f"question_{i}")
        user_answers.append(answer)

        if correct_answers[i]["answer"] == user_answers[i]:
            looks.append("O")
            score += 1
        else:
            looks.append("X")
    
    db.execute("UPDATE quizzes SET score = ? WHERE id = ?",(score, quiz_id))
    db.commit()
    
    return render_template("quiz.html", score=score , user_answers=user_answers, looks=looks, correct_answers= correct_answers, quiz_id=quiz_id)