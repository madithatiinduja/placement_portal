"""Authentication: login, register (student/company)."""
from flask import Blueprint, request, jsonify
from werkzeug.security import check_password_hash, generate_password_hash
from backend.extensions import db, jwt
from backend.models.user import User, UserRole
from backend.models.company import Company
from flask_jwt_extended import create_access_token, get_jwt_identity, get_jwt, jwt_required

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    username = data.get("username")
    password = data.get("password")
    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400
    user = User.query.filter_by(username=username).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Invalid credentials"}), 401
    if not user.is_active:
        return jsonify({"error": "Account deactivated"}), 403
    # Identity must be a string for some JWT backends
    token = create_access_token(identity=str(user.id))
    return jsonify({"token": token, "user": user.to_dict()})


@auth_bp.route("/register/student", methods=["POST"])
def register_student():
    data = request.get_json() or {}
    username = data.get("username")
    password = data.get("password")
    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400
    if User.query.filter_by(username=username).first():
        return jsonify({"error": "Username already exists"}), 400
    user = User(
        username=username,
        password_hash=generate_password_hash(password),
        role=UserRole.STUDENT,
        full_name=data.get("full_name", ""),
        department=data.get("department", ""),
        cgpa=float(data.get("cgpa")) if data.get("cgpa") else None,
        year=int(data.get("year")) if data.get("year") else None,
    )
    db.session.add(user)
    db.session.commit()
    token = create_access_token(identity=str(user.id))
    return jsonify({"token": token, "user": user.to_dict()}), 201


@auth_bp.route("/register/company", methods=["POST"])
def register_company():
    data = request.get_json() or {}
    username = data.get("username")
    password = data.get("password")
    company_name = data.get("company_name")
    if not username or not password or not company_name:
        return jsonify({"error": "Username, password and company_name required"}), 400
    if User.query.filter_by(username=username).first():
        return jsonify({"error": "Username already exists"}), 400
    company = Company(
        name=company_name,
        hr_contact=data.get("hr_contact", ""),
        website=data.get("website", ""),
        overview=data.get("overview", ""),
        approval_status="pending",
    )
    db.session.add(company)
    db.session.flush()
    user = User(
        username=username,
        password_hash=generate_password_hash(password),
        role=UserRole.COMPANY,
        company_id=company.id,
    )
    db.session.add(user)
    db.session.commit()
    token = create_access_token(identity=str(user.id))
    return jsonify({"token": token, "user": user.to_dict()}), 201


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    # Cast back to int because we stored identity as string
    uid = int(get_jwt_identity())
    user = User.query.get(uid)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user.to_dict())
