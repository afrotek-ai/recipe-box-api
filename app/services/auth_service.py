import jwt
from app import JWT_SECRET


def get_user_from_token(token):
    payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
    return {
        "id": payload["sub"],
        "username": payload["username"],
        "role": payload["role"],
    }


