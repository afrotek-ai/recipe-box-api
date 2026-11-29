GET /recipes - no token -> 200 and JSON list of recipes
GET /recipes/<int:recipe_id> - no token -> 200 and JSON of that recipe -> 404 error if "recipe not found"
POST /recipes - auth token, JSON {title, ingredients, instructions}-> 201 and JSON of posted recipe -> 400 error if input data is wrong or missing -> 401 error for invalid token
PATCH /recipes/<int:recipe_id> - auth token, user_id or is_admin -> 200 and JSON of recipe -> 400 error for bad or missing data -> 403 error for failed authorization -> 404 error for recipe_id not found
DELETE /recipes/<int:recipe_id> - auth token {user_id = recipe_user_id, is_admin} -> 204 no JSON -> 403 error for bad authorizaion -> 404 error for recipe not found
POST /register - JSON {username, email, password} -> 201 and JSON for registered data -> 400 error for bad or missing data -> 409 error if username or email already exists
POST /login - JSON {username, password} -> 200 and JSON {id, username, role, token} -> 400 error for bad or missing input -> 401 error for invalid usnername or password.



## Target package layout


recipe-box-api/
  recipes.db                (stays where it is)
  init_db.py                (stays where it is)
  REFACTOR_PLAN.md
  recipe_box/               (new package, planned)
    app/
      __init__.py           (will create the Flask app)
      config.py             (configuration, like DB path, secret key)
      routes/
        recipes.py          (HTTP routes for recipes)
        auth.py             (HTTP routes for register/login)
      services/
        recipes.py          (recipe rules: owners/admins, public/private)
        auth.py             (auth rules: password check, token handling)
      data/
        db.py               (low-level DB connection helpers)
        recipes.py          (SQL for recipes)
        users.py            (SQL for users)
  wsgi.py                   (entry point to run the app)



Distinct responsibilities in app.py: 12

Acceptance list items: 7

