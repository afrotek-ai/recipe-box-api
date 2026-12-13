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
from flask import Flask, g, jsonify, request, current_app
from werkzeug.security import check_password_hash, generate_password_hash
from .config import DevelopmentConfig, ProductionConfig, Config, TestingConfig
from .db import get_db, close_db, init_db
from app.extensions import db


load_dotenv()
JWT_SECRET = os.getenv("JWT_SECRET")
if not JWT_SECRET:
    # Fail fast: without a secret, every protected route would crash later.
    raise RuntimeError("JWT_SECRET is not set. Add it to your .env file.")


# Used so a login for a missing user takes about as long as a wrong password,
# which makes it harder to guess which usernames exist.
DUMMY_HASH = generate_password_hash("not-a-real-password")

config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}

def create_app(config_name="development"):
    app = Flask(
        __name__,
        instance_path=os.path.join(os.path.dirname(__file__), "..", "instance"),
    )
    os.makedirs(app.instance_path, exist_ok=True)
    
    # Pick the config class based on the name; default to base Config
    config_class = config_map.get(config_name, Config)

    # X: Load configuration for this environment
    # Y: So DATABASE, JWT_SECRET, etc. all come from one place
    app.config.from_object(config_class)

    db.init_app(app)

    # DB + auth hooks
    # X: Attach teardown + before_request hooks
    # Y: So every request gets DB cleanup and user loading
    app.teardown_appcontext(close_db)
    # app.before_request(load_current_user) taken out for now

    # X: Initialize DB schema for this configured app
    # Y: Tables exist even if the DB file was just created
    init_db(app)

    from app.routes.auth import auth_bp
    from app.routes.recipes import recipes_bp

    app.register_blueprint(auth_bp, url_prefix="")
    app.register_blueprint(recipes_bp, url_prefix="/recipes")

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

def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
        "owner_id": row["owner_id"],
    }

