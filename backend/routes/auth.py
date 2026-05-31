from flask import Blueprint, request, jsonify
from backend.models.user import User
from backend.utils.auth_utils import check_password, generate_token, hash_password, admin_required
from backend.database import db

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    email    = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    user = User.query.filter_by(email=email, is_active=True).first()
    if not user or not check_password(password, user.password_hash):
        return jsonify({"error": "Invalid credentials"}), 401

    token = generate_token(user.id, user.role, user.department)
    return jsonify({"token": token, "user": user.to_dict()})


@auth_bp.route("/staff", methods=["GET"])
@admin_required
def list_staff():
    users = User.query.filter_by(role="staff").all()
    return jsonify([u.to_dict() for u in users])


@auth_bp.route("/staff", methods=["POST"])
@admin_required
def create_staff():
    data = request.get_json()
    if User.query.filter_by(email=data["email"]).first():
        return jsonify({"error": "Email already exists"}), 409
    user = User(
        name=data["name"],
        email=data["email"],
        password_hash=hash_password(data["password"]),
        role="staff",
        department=data.get("department"),
    )
    db.session.add(user)
    db.session.commit()
    return jsonify(user.to_dict()), 201


@auth_bp.route("/staff/<int:uid>", methods=["PATCH"])
@admin_required
def toggle_staff(uid):
    user = User.query.get_or_404(uid)
    user.is_active = not user.is_active
    db.session.commit()
    return jsonify(user.to_dict())
