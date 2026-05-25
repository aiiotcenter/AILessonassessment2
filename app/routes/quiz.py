from flask import render_template, Blueprint, request, abort, redirect, url_for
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
    user_id = 1
    db = get_db()
    quiz = db.execute("SELECT * FROM quizzes WHERE id = ?", (quiz_id,)).fetchone()
    if quiz is None:
        abort(404)

    existing = db.execute("SELECT id FROM submissions WHERE user_id = ? AND quiz_id = ?", (user_id, quiz_id),).fetchone()
    if existing:
        return redirect(url_for("quiz.view_submission", submission_id=existing["id"]))


    correct_answers = json.loads(quiz["questions"])
    user_answers = [request.form.get(f"question_{i}") for i in range(len(correct_answers))]

    if all(a is None for a in user_answers):
        return render_template( "quiz.html", questions=correct_answers, quiz_id=quiz_id, error="ERROR: please answer at least one question")

    score = 0
    looks = []
    for i in range(len(correct_answers)):
        if correct_answers[i]["answer"] == user_answers[i]:
            looks.append("O")
            score += 1
        else:
            looks.append("X")
    
    cursor = db.execute("INSERT INTO submissions (user_id, quiz_id, score, user_answers) VALUES (?, ?, ?, ?)",(user_id, quiz_id, score, json.dumps(user_answers)),)
    db.commit()
    submission_id = cursor.lastrowid
    return redirect(url_for("quiz.view_submission", submission_id=submission_id))    

@quiz_bp.route("/submissions/<int:submission_id>")
def view_submission(submission_id):
    db = get_db()
    submission = db.execute("SELECT * FROM submissions WHERE id = ?", (submission_id,)).fetchone()
    if submission is None:
        abort(404)
    
    quiz = db.execute("SELECT * FROM quizzes WHERE id = ?", (submission["quiz_id"],)).fetchone()
    
    user_answers = json.loads(submission["user_answers"])
    correct_answers = json.loads(quiz["questions"])

    looks = []
    for i in range(len(correct_answers)):
        if correct_answers[i]["answer"] == user_answers[i]:
            looks.append("O")
        else:
            looks.append("X")
    
    return render_template("quiz.html", score = submission["score"], user_answers = user_answers, looks= looks, correct_answers= correct_answers, quiz_id= submission["quiz_id"])