from app.db import get_db
from app import create_app

app = create_app()
with app.app_context():
    db = get_db()
    db.execute(
        "INSERT INTO users (username, password_hash) VALUES (?, ?)",
        ("demo_user", "not_a_real_hash"),
    )
    db.commit()
    print("Seeded user_id=1")