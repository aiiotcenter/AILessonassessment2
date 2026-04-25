import sqlite3
from flask import g
from config import DATABASE

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
    return db

def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_app(app):
    app.teardown_appcontext(close_connection)

# TODO: use __file__-relative path so this works from any cwd
def init_db():
    db = sqlite3.connect(DATABASE)
    with open("app/db/database.sql") as f:
        db.executescript(f.read())
    db.commit()
    db.close()

