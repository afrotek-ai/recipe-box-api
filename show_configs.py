# show_configs.py
from app import create_app

def show(name):
    app = create_app(name)
    print(f"{name} DATABASE:", app.config["DATABASE"])

if __name__ == "__main__":
    show("development")
    show("testing")

    