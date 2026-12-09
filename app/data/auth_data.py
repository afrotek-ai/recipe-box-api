from app import get_db


def find_user(username, email):
    db = get_db()
    
    # SQLite's UNIQUE is case-sensitive, so check case-insensitively here
    # to stop "Baka" and "baka" from both registering.
    return db.execute(
        "SELECT 1 FROM users WHERE lower(username) = lower(?) OR lower(email) = lower(?)",
        (username, email),
    ).fetchone()
    
    

def create_user(username, email, password_hash):
    db = get_db()

    cursor = db.execute(
        "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (username, email, password_hash),
    )
    db.commit()
    return cursor.lastrowid


def find_user_by_username(username):
    db = get_db()

    return db.execute(
        "SELECT id, username, password_hash, role FROM users WHERE username = ?",
        (username,),
    ).fetchone()

