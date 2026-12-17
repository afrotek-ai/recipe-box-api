from app import create_app
from app.extensions import db


def main():
    app = create_app("testing")
    print("Using DATABASE:", app.config["DATABASE"])

    with app.app_context():
        # Create all tables for the testing database using the ORM models
        db.create_all()

        client = app.test_client()

        # 1) register
        register_response = client.post(
            "/register",
            json={
                "username": "test_user",
                "email": "test_user@example.com",
                "password": "test_password",
            },
        )
        print("REGISTER:", register_response.status_code, register_response.get_json())

        # 2) login
        login_response = client.post(
            "/login",
            json={
                "username": "test_user",
                "password": "test_password",
            },
        )
        print("LOGIN:", login_response.status_code, login_response.get_json())

        # 3) list recipes
        recipes_response = client.get("/recipes")
        print("RECIPES:", recipes_response.status_code, recipes_response.get_json())


if __name__ == "__main__":
    main()
    