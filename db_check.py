import sqlite3
from config import DATABASE

conn = sqlite3.connect(DATABASE)
conn.row_factory = sqlite3.Row
rows = conn.execute("SELECT * FROM quizzes").fetchall()
for row in rows:
    print(dict(row))
conn.close()