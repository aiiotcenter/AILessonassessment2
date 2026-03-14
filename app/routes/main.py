from flask import Flask, render_template

app = Flask(__name__)

@app.route("/")
def hello():
    return "Hello"

@app.route("/about")
def info():
    return "An ambtious AI Engineer"

@app.route("/lesson")
def temp():
    return render_template("index.html")