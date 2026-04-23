from flask import render_template, Blueprint, request, session
from app.services import quiz_generator
import json

quiz_bp = Blueprint("quiz", __name__)

@quiz_bp.route("/quiz", methods=["POST", "GET"])
def quiz():
    lesson = session["summary"]
    try:
        questions = quiz_generator(lesson).replace("```json", "").replace("```", "").replace("\\", "\\\\")
        clean_questions = json.loads(questions.strip())
        session["questions"] = clean_questions
        return render_template("quiz.html", questions= clean_questions)
    except Exception as e:
        return render_template("quiz.html", error=f"Something went wrong: {e}")
    
@quiz_bp.route("/quiz/submit", methods=["POST", "GET"])
def correction():
    correct_answers = session["questions"]

    score = 0
    user_answers = []
    looks = []
    for i in range(len(session["questions"])):
        answer = request.form.get(f"question_{i}")
        user_answers.append(answer)
        correct_letter = correct_answers[i]["answer"].strip().upper()[0]

        if correct_answers[i]["answer"] == user_answers[i]:
            looks.append("O")
            score += 1
        else:
            looks.append("X")
    
    return render_template("quiz.html", score=score , user_answers=user_answers, looks=looks, correct_answers= correct_answers)