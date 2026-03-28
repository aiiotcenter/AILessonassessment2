from flask import Flask, render_template, Blueprint

main_bp = Blueprint("main", __name__)

@main_bp.route("/")
def hello():
    return render_template("base.html")

@main_bp.route("/about")
def info():
    return render_template("about.html")
