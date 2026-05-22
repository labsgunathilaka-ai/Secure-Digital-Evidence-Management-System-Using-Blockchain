from functools import wraps
from flask import request, jsonify, g
from services.auth_service import decode_token
from models.user import User


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", None)

        if not auth_header or not auth_header.startswith("Bearer "):
            return jsonify({"error": "Authorization token missing"}), 401

        token = auth_header.split(" ")[1]

        try:
            data = decode_token(token)
            current_user = User.query.get(data["user_id"])

            if not current_user:
                return jsonify({"error": "User not found"}), 401

            g.current_user = current_user

        except Exception as e:
            return jsonify({"error": "Invalid or expired token", "details": str(e)}), 401

        return f(*args, **kwargs)

    return decorated


def roles_required(*allowed_roles):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            user = getattr(g, "current_user", None)

            if not user:
                return jsonify({"error": "Unauthorized"}), 401

            if user.role not in allowed_roles:
                return jsonify({"error": "Access denied"}), 403

            return f(*args, **kwargs)

        return decorated
    return decorator