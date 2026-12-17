from app.extensions import db
from app.models import User


def find_user(username, email):
    # Case-insensitive username OR email check
    username_lower = username.lower()
    email_lower = email.lower()

    return (
        User.query.filter(
            db.or_(
                db.func.lower(User.username) == username_lower,
                db.func.lower(User.email) == email_lower,
            )
        )
        .first()
    )


def create_user(username, email, password_hash):
    user = User(
        username=username,
        email=email,
        password_hash=password_hash,
        # role will default to "user"
    )
    db.session.add(user)
    db.session.commit()
    return user.id


def find_user_by_username(username):
    return User.query.filter_by(username=username).first()


