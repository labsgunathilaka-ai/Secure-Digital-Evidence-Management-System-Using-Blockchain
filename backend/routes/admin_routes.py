from flask import Blueprint, request, jsonify, g
from models.db import db
from models.user import User
from utils.decorators import token_required, roles_required
from werkzeug.security import generate_password_hash

admin_bp = Blueprint("admin_bp", __name__)


# ==============================
# GET ALL USERS
# ==============================

@admin_bp.route("/api/admin/users", methods=["GET"])
@token_required
@roles_required("admin")
def get_users():

    users = User.query.all()

    results = []

    for u in users:
        results.append({
            "id": u.id,
            "full_name": u.full_name,
            "email": u.email,
            "role": u.role,
            "status": u.status
        })

    return jsonify(results), 200


# ==============================
# CREATE USER
# ==============================

@admin_bp.route("/api/admin/users", methods=["POST"])
@token_required
@roles_required("admin")
def create_user():

    data = request.get_json()

    full_name = data.get("full_name")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role", "investigator")
    status = data.get("status", "active")

    if not full_name or not email or not password:
        return jsonify({"error": "Missing required fields"}), 400

    existing = User.query.filter_by(email=email).first()

    if existing:
        return jsonify({"error": "Email already exists"}), 400

    hashed_password = generate_password_hash(password)

    user = User(
        full_name=full_name,
        email=email,
        password_hash=hashed_password,
        role=role,
        status=status
    )

    db.session.add(user)
    db.session.commit()

    return jsonify({
        "message": "User created successfully"
    }), 201


# ==============================
# UPDATE USER
# ==============================

@admin_bp.route("/api/admin/users/<int:user_id>", methods=["PUT"])
@token_required
@roles_required("admin")
def update_user(user_id):

    data = request.get_json()

    role = data.get("role")
    status = data.get("status")

    user = User.query.get(user_id)

    if not user:
        return jsonify({"error": "User not found"}), 404

    if role:
        user.role = role

    if status:
        user.status = status

    db.session.commit()

    return jsonify({
        "message": "User updated successfully"
    })


# ==============================
# DELETE USER
# ==============================

@admin_bp.route("/api/admin/users/<int:user_id>", methods=["DELETE"])
@token_required
@roles_required("admin")
def delete_user(user_id):

    user = User.query.get(user_id)

    if not user:
        return jsonify({"error": "User not found"}), 404

    db.session.delete(user)
    db.session.commit()

    return jsonify({
        "message": "User deleted successfully"
    })