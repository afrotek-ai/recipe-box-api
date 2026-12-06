from flask import g, jsonify, request, Blueprint
import sqlite3
from app import get_db, recipe_to_dict, require_auth

recipes_bp = Blueprint("recipes", __name__)

@recipes_bp.get("")
def list_recipes():
    rows = get_db().execute("SELECT * FROM recipes ORDER BY id").fetchall()
    return jsonify([recipe_to_dict(r) for r in rows])

@recipes_bp.get("/<int:recipe_id>")
def get_recipe(recipe_id):
    row = get_db().execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    if row is None:
        return jsonify({"error": "recipe not found"}), 404
    return jsonify(recipe_to_dict(row))

@recipes_bp.post("")
@require_auth
def create_recipe():
    # Identity comes from the verified JWT (set by require_auth)
    user_id = g.current_user["id"]

    data = request.get_json(silent=True)
    if (
        not isinstance(data, dict)
        or not data.get("title")
        or not data.get("ingredients")
    ):
        return jsonify({"error": "title and ingredients are required"}), 400

    instructions = data.get("instructions", "")
    if (
        not isinstance(data["title"], str)
        or not isinstance(data["ingredients"], str)
        or not isinstance(instructions, str)
        or not data["title"].strip()
        or not data["ingredients"].strip()
    ):
        return jsonify(
            {"error": "title, ingredients, and instructions must be text"}
        ), 400

    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO recipes (title, ingredients, instructions, is_public, owner_id)"
            " VALUES (?, ?, ?, ?, ?)",
            (
                data["title"],
                data["ingredients"],
                instructions,
                1 if data.get("is_public", True) else 0,
                user_id,  # from the JWT payload
            ),
        )
        db.commit()
    except sqlite3.IntegrityError as exc:
        if "UNIQUE" in str(exc):
            return jsonify({"error": "a recipe with that title already exists"}), 409
        # Anything else (for example the token's user no longer exists)
        # is not a duplicate title, so don't report it as one.
        return jsonify({"error": "invalid or unverifiable token"}), 401
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
    ).fetchone()
    return jsonify(recipe_to_dict(row)), 201

@recipes_bp.patch("/<int:recipe_id>")
@require_auth
def update_recipe(recipe_id):
    db = get_db()

    # 1) Load the recipe first
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    if row is None:
        return jsonify({"error": "recipe not found"}), 404

    # 2) Enforce ownership or admin
    user_id = g.current_user["id"]
    role = g.current_user["role"]

    is_owner = str(row["owner_id"]) == str(user_id)
    is_admin = role == "admin"

    if not (is_owner or is_admin):
        return jsonify({"error": "you do not have permission to modify this recipe"}), 403

    # 3) Update logic
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify({"error": "a JSON body is required"}), 400

    fields, values = [], []
    for column in ("title", "ingredients", "instructions"):
        if column in data:
            value = data[column]
            if not isinstance(value, str):
                return jsonify({"error": f"{column} must be text"}), 400
            # Same rule as create: title and ingredients can't be blank
            if column != "instructions" and not value.strip():
                return jsonify({"error": f"{column} cannot be empty"}), 400
            fields.append(f"{column} = ?")
            values.append(value)
    if "is_public" in data:
        fields.append("is_public = ?")
        values.append(1 if data["is_public"] else 0)
    if not fields:
        return jsonify({"error": "nothing to update"}), 400

    values.append(recipe_id)

    try:
        db.execute(
            f"UPDATE recipes SET {', '.join(fields)} WHERE id = ?", values
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409

    # Re-fetch updated row
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    return jsonify(recipe_to_dict(row))

@recipes_bp.delete("/<int:recipe_id>")
@require_auth
def delete_recipe(recipe_id):
    db = get_db()

    # 1) Load the recipe first
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    if row is None:
        return jsonify({"error": "recipe not found"}), 404

    # 2) Enforce ownership or admin
    user_id = g.current_user["id"]
    role = g.current_user["role"]

    is_owner = str(row["owner_id"]) == str(user_id)
    is_admin = role == "admin"

    if not (is_owner or is_admin):
        return jsonify({"error": "you do not have permission to delete this recipe"}), 403

    # 3) Perform the delete
    db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
    db.commit()

    return "", 204


