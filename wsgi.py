from dotenv import load_dotenv  # NEW
from app import create_app

load_dotenv()  # NEW: load .env into environment variables

app = create_app("development")
print("DEV DEBUG =", app.config["DEBUG"])
print("DEV DB =", app.config["DATABASE"])

''' ONLY USE ONE AT A TIME
app = create_app("production")
print("PROD DEBUG =", app.config["DEBUG"])
print("PROD DB =", app.config["DATABASE"])
'''
if __name__ == "__main__":
    app.run(debug=app.config["DEBUG"])


    