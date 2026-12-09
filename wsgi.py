from dotenv import load_dotenv
from app import create_app

# Create the app at import time, but no env loading or prints here
app = create_app("development")

''' ONLY USE ONE AT A TIME
app = create_app("production")
'''

if __name__ == "__main__":
    load_dotenv()  # only when running directly, e.g., `python wsgi.py`
    print("DEV DEBUG =", app.config["DEBUG"])
    print("DEV DB =", app.config["DATABASE"])
    app.run(debug=app.config["DEBUG"])



    