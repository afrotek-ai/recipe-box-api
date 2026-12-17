from flask import g, jsonify, request, Blueprint
from app import recipe_to_dict, require_auth
from app.services.recipe_service import list_recipes as list_recipes_service
from app.extensions import db
from app.models import Recipe
import sqlite3

# “My routes read HTTP and return HTTP; helpers (and db modules) do the actual work.”

recipes_bp = Blueprint("recipes", __name__)


@recipes_bp.get("")
def list_recipes():
    recipes = list_recipes_service()
    return jsonify([recipe_to_dict(r) for r in recipes])

@recipes_bp.get("/<int:recipe_id>")
def get_recipe(recipe_id):
    recipe = Recipe.query.get(recipe_id)
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404
    return jsonify(recipe_to_dict(recipe))

@recipes_bp.post("")     # HTTP: defines POST /recipes
@require_auth            # HTTP-ish / middleware: auth check
def create_recipe():
    # Identity comes from the verified JWT (set by require_auth)
    user_id = g.current_user["id"]   # BUSINESS: use current user

    data = request.get_json(silent=True)     # HTTP: read JSON
    if (
        not isinstance(data, dict)
        or not data.get("title")
        or not data.get("ingredients")
    ):
        return jsonify({"error": "title and ingredients are required"}), 400     # HTTP + business message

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
        ), 400  # HTTP + business message

    # 🔽 DATA ACCESS + some business decisions, now using ORM
    try:
        # 1. Create a Recipe object in Python (not in the database yet)
        recipe = Recipe(
            title=data["title"],
            ingredients=data["ingredients"],
            instructions=instructions,
            is_public=data.get("is_public", True),
            user_id=user_id,  # from the JWT payload
        )

        # 2. Tell the session about this new object (stage the change)
        db.session.add(recipe)

        # 3. Make the change permanent in the database
        db.session.commit()

    except sqlite3.IntegrityError as exc:
        # This still catches the UNIQUE(title) error raised by the database
        if "UNIQUE" in str(exc):
            return jsonify({"error": "a recipe with that title already exists"}), 409
        return jsonify({"error": "invalid or unverifiable token"}), 401

    # After commit, recipe.id is set. Build the response from the object.
    return jsonify(
        {
            "id": recipe.id,
            "title": recipe.title,
            "ingredients": recipe.ingredients,
            "instructions": recipe.instructions,
            "is_public": recipe.is_public,
            "user_id": recipe.user_id,
        }
    ), 201

@recipes_bp.patch("/<int:recipe_id>")
@require_auth
def update_recipe(recipe_id):
    # 1) Load the recipe using ORM
    recipe = Recipe.query.get(recipe_id)
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    print("DEBUG recipe:", type(recipe), getattr(recipe, "__dict__", recipe))

    # 2) Enforce ownership or admin
    user_id = g.current_user["id"]
    role = g.current_user["role"]

    is_owner = str(recipe.user_id) == str(user_id)
    is_admin = role == "admin"

    if not (is_owner or is_admin):
        return jsonify({"error": "you do not have permission to modify this recipe"}), 403

    # 3) Update logic (same rules as before, but on the object)
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return jsonify({"error": "a JSON body is required"}), 400

    changed = False

    # title, ingredients, instructions
    for column in ("title", "ingredients", "instructions"):
        if column in data:
            value = data[column]
            if not isinstance(value, str):
                return jsonify({"error": f"{column} must be text"}), 400
            if column != "instructions" and not value.strip():
                return jsonify({"error": f"{column} cannot be empty"}), 400

            setattr(recipe, column, value)
            changed = True

    # is_public
    if "is_public" in data:
        recipe.is_public = bool(data["is_public"])
        changed = True

    if not changed:
        return jsonify({"error": "nothing to update"}), 400

    # 4) Save the changes
    try:
        # Stage: changes are on the recipe object already
        # Commit: make them permanent in the database
        db.session.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409

    # 5) Build the response from the updated object
    return jsonify(
        {
            "id": recipe.id,
            "title": recipe.title,
            "ingredients": recipe.ingredients,
            "instructions": recipe.instructions,
            "is_public": recipe.is_public,
            "user_id": recipe.user_id,
        }
    )

    

@recipes_bp.delete("/<int:recipe_id>")
@require_auth
def delete_recipe(recipe_id):
    # 1) Load the recipe using ORM
    recipe = Recipe.query.get(recipe_id)
    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    # 2) Enforce ownership or admin
    user_id = g.current_user["id"]
    role = g.current_user["role"]

    is_owner = str(recipe.user_id) == str(user_id)
    is_admin = role == "admin"

    if not (is_owner or is_admin):
        return jsonify({"error": "you do not have permission to delete this recipe"}), 403

    # 3) Delete via ORM
    db.session.delete(recipe)   # stage: mark this object to be deleted
    db.session.commit()         # commit: actually remove the row in the database

    return "", 204


