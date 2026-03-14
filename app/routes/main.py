from flask import Flask, render_template, Blueprint

main_bq = Blueprint("main_bq", __name__)

@main_bq.route("/")
def hello():
    return "Hello"

@main_bq.route("/about")
def info():
    return "An ambtious AI Engineer"