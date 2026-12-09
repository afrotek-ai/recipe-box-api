from flask import Blueprint, request, jsonify
from datetime import datetime, timezone, timedelta
import sqlite3
import jwt

from app import get_db, JWT_SECRET, DUMMY_HASH, generate_password_hash, check_password_hash
from app.data.auth_data import find_user, create_user, find_user_by_username
from app.services.auth_service import get_user_from_token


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

    existing = find_user(username, email)
    if existing:
        return jsonify({"error": "username or email already exists"}), 409
    

    try:
        new_id = create_user(username, email, password_hash)
    except sqlite3.IntegrityError:
        return jsonify({"error": "username or email already exists"}), 409
   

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

    user = find_user_by_username(username)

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


@auth_bp.get("/me")
def me():
    auth_header = request.headers.get("Authorization", "")

    if not auth_header.startswith("Bearer "):
         return jsonify({"error": "Missing or invalid Authorization header"}), 401
    
    token = auth_header.removeprefix("Bearer ").strip()

    user_info = get_user_from_token(token)
    return jsonify(user_info), 200

