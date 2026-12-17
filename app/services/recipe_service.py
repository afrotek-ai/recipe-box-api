from app.models import Recipe
from sqlalchemy import desc

def list_recipes():
    # returns a list of Recipe objects
    recipes = Recipe.query.all()
    return recipes

def get_recipe_by_id(recipe_id):
    # returns one Recipe or None
    recipe = Recipe.query.filter_by(id=recipe_id).first()
    return recipe






# Filtering: only public recipes
def list_public_recipes():
    return Recipe.query.filter_by(is_public=True).all()

# filter by owner:
def list_recipes_for_owner(owner_id):
    return Recipe.query.filter_by(owner_id=owner_id).all()

# Ordering: newest first (by id descending)
def list_recipes_newest_first():
    return Recipe.query.order_by(desc(Recipe.id)).all()

# combine filter + order:
def list_public_recipes_newest_first():
    return (
        Recipe.query
        .filter_by(is_public=True)
        .order_by(desc(Recipe.id))
        .all()
    )

# Limiting: only the first N recipes
def list_top_n_recipes(limit):
    return Recipe.query.limit(limit).all()

# Combine all three:
def list_public_top_n_newest_first(limit):
    return (
        Recipe.query
        .filter_by(is_public=True)
        .order_by(desc(Recipe.id))
        .limit(limit)
        .all()
    )



