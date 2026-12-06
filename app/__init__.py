"""Recipe Box API — BE104 course project.

A Flask + SQLite CRUD API for recipes with JWT authentication.
- /register and /login create users and issue tokens.
- Write routes (POST, PATCH, DELETE on /recipes) require a valid bearer token.
- PATCH and DELETE also require that the caller owns the recipe or is an admin.
"""

import os
import sqlite3
from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from dotenv import load_dotenv
from flask import Flask, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash
from .config import DevelopmentConfig, ProductionConfig, Config

load_dotenv()
JWT_SECRET = os.getenv("JWT_SECRET")
if not JWT_SECRET:
    # Fail fast: without a secret, every protected route would crash later.
    raise RuntimeError("JWT_SECRET is not set. Add it to your .env file.")


# Used so a login for a missing user takes about as long as a wrong password,
# which makes it harder to guess which usernames exist.
DUMMY_HASH = generate_password_hash("not-a-real-password")


def create_app(config_name):
    app = Flask(__name__)
    # maybe later: use config_name here

    config_map = {      # A simple dictionary that maps the string you pass ("development" / "production") to the class you want.
        "development": DevelopmentConfig,
        "production": ProductionConfig,
    }

    config_class = config_map.get(config_name, Config)  # Look up the class for that name; if someone passes something unknown, fall back to Config
    app.config.from_object(config_class)    # Tell Flask: “load all the uppercase attributes from this class into app.config.”

    global DATABASE
    DATABASE = app.config["DATABASE"]

    from app.routes.auth import auth_bp
    from app.routes.recipes import recipes_bp

    app.register_blueprint(auth_bp, url_prefix="")
    app.register_blueprint(recipes_bp, url_prefix="/recipes")

    @app.teardown_appcontext
    def close_db(exception):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.get("/")
    def hello():
        return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})
    
    
    return app


def require_auth(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        # 1) Read the Authorization header
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "missing or invalid authorization header"}), 401

        token = auth_header[len("Bearer "):].strip()

        # 2) Verify the token
        try:
            payload = jwt.decode(
                token,
                JWT_SECRET,
                algorithms=["HS256"],
                options={"require": ["exp", "sub"]},
            )
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "token has expired; please log in again"}), 401
        except jwt.PyJWTError:
            return jsonify({"error": "invalid or unverifiable token"}), 401

        # 3) Store identity for the route to use
        g.current_user = {
            "id": payload.get("sub"),
            "role": payload.get("role"),
            "raw": payload,
        }

        # 4) Continue to the original route
        return f(*args, **kwargs)

    return wrapper


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
        "owner_id": row["owner_id"],
    }

