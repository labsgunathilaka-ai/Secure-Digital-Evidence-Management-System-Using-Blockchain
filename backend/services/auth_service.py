import jwt
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from flask import current_app


def hash_password(password: str) -> str:
    return generate_password_hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return check_password_hash(password_hash, password)


def create_token(user):
    payload = {
        "user_id": user.id,
        "email": user.email,
        "role": user.role,
        "exp": datetime.utcnow() + timedelta(hours=12),
        "iat": datetime.utcnow()
    }

    secret = current_app.config.get("JWT_SECRET_KEY", current_app.config["SECRET_KEY"])
    return jwt.encode(payload, secret, algorithm="HS256")


def decode_token(token: str):
    secret = current_app.config.get("JWT_SECRET_KEY", current_app.config["SECRET_KEY"])
    return jwt.decode(token, secret, algorithms=["HS256"])