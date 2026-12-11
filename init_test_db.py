# init_test_db.py
from app import create_app
from app.db import get_db  # or wherever your get_db lives
from app.db import init_db  # same module as above

def main():
    app = create_app("testing")
    print("Using DATABASE:", app.config["DATABASE"])
    with app.app_context():
        init_db(app)
        db = get_db()
        # we will inspect tables / row counts in the next step

if __name__ == "__main__":
    main()

    