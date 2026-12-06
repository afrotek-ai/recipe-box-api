from flask import Blueprint, request, jsonify
from datetime import datetime, timezone, timedelta
import sqlite3
import jwt

from app import get_db, JWT_SECRET, DUMMY_HASH, generate_password_hash, check_password_hash

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be JSON"}), 400

    if not all(data.get(key) for key in ("username", "email", "password")):
        return jsonify({"error": "username, email, and password are required"}), 400

    # Reject non-text values (for example a number) before calling string methods
    if not all(isinstance(data[key], str) for key in ("username", "email", "password")):
        return jsonify({"error": "username, email, and password must be text"}), 400

    username = data["username"].strip()
    email = data["email"].strip()
    # The password is NOT stripped: login uses it exactly as typed,
    # so register has to hash it exactly as typed too.
    password = data["password"]

    if not username or not email or not password.strip():
        return jsonify({"error": "username, email, and password are required"}), 400

    password_hash = generate_password_hash(password)

    db = get_db()

    # SQLite's UNIQUE is case-sensitive, so check case-insensitively here
    # to stop "Baka" and "baka" from both registering.
    existing = db.execute(
        "SELECT 1 FROM users WHERE lower(username) = lower(?) OR lower(email) = lower(?)",
        (username, email),
    ).fetchone()
    if existing:
        return jsonify({"error": "username or email already exists"}), 409

    try:
        cursor = db.execute(
        "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (username, email, password_hash),
        )
        db.commit()
    except sqlite3.IntegrityError:
        # UNIQUE constraint failed (duplicate username or email)
        return jsonify({"error": "username or email already exists"}), 409

    new_id = cursor.lastrowid

    return jsonify(
        {
            "id": new_id,
            "username": username,
            "email": email,
        }
    ), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        data = {}
    username = data.get("username")
    password = data.get("password")

    # Validate required fields
    if not username or not password:
        return jsonify({"error": "username and password are required"}), 400

    if not isinstance(username, str) or not isinstance(password, str):
        return jsonify({"error": "username and password must be text"}), 400

    # Same trimming as register for the username; the password is left as typed
    username = username.strip()

    db = get_db()
    user = db.execute(
        "SELECT id, username, password_hash, role FROM users WHERE username = ?",
        (username,),
    ).fetchone()

    if user is None:
        # Do the same amount of hashing work as a real check
        check_password_hash(DUMMY_HASH, password)
        return jsonify({"error": "Invalid username or password"}), 401

    # Same generic failure for a wrong password
    if not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid username or password"}), 401

    # Success: issue JWT with identity + expiration
    payload = {
        "sub": str(user["id"]),             # subject must be a string
        "username": user["username"],
        "role": user["role"],
        "exp": datetime.now(timezone.utc) + timedelta(hours=12),
    }

    token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")

    return jsonify({
        "id": user["id"],
        "username": user["username"],
        "role": user["role"],  # optional but handy
        "token": token,
    }), 200
