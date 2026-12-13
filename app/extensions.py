from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()  # Make a single db object that knows how to do ORM things.
                   # It is not yet tied to any specific Flask app.

