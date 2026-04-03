"""Student: profile, apply, history, export CSV (trigger async)."""
from flask import Blueprint, request, jsonify
from backend.extensions import db, jwt
from backend.models.user import User, UserRole
from backend.models.company import Company
from backend.models.drive import Drive
from backend.models.application import Application
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime

student_bp = Blueprint("student", __name__)


def _student_user():
    uid = get_jwt_identity()
    try:
        uid = int(uid)
    except (TypeError, ValueError):
        return None
    user = User.query.get(uid)
    if not user or user.role != UserRole.STUDENT:
        return None
    return user


@student_bp.route("/dashboard", methods=["GET"])
@jwt_required()
def dashboard():
    user = _student_user()
    if not user:
        return jsonify({"error": "Student only"}), 403
    if not user.is_active:
        return jsonify({"error": "Account deactivated"}), 403
    # Approved drives (from approved companies)
    drives = Drive.query.join(Company).filter(
        Company.approval_status == "approved",
        Drive.status == "approved"
    ).all()
    my_applications = Application.query.filter_by(student_id=user.id).all()
    return jsonify({
        "user": user.to_dict(),
        "approved_drives": [d.to_dict() for d in drives],
        "my_applications": [a.to_dict() for a in my_applications],
    })


@student_bp.route("/profile", methods=["GET", "PATCH"])
@jwt_required()
def profile():
    user = _student_user()
    if not user:
        return jsonify({"error": "Student only"}), 403
    if request.method == "PATCH":
        data = request.get_json() or {}
        if "full_name" in data:
            user.full_name = data["full_name"]
        if "department" in data:
            user.department = data["department"]
        if "cgpa" in data:
            try:
                user.cgpa = float(data["cgpa"])
            except (TypeError, ValueError):
                pass
        if "year" in data:
            try:
                user.year = int(data["year"])
            except (TypeError, ValueError):
                pass
        db.session.commit()
    return jsonify(user.to_dict())


@student_bp.route("/history", methods=["GET"])
@jwt_required()
def history():
    user = _student_user()
    if not user:
        return jsonify({"error": "Student only"}), 403
    apps = Application.query.filter_by(student_id=user.id).order_by(Application.application_date.desc()).all()
    return jsonify([a.to_dict() for a in apps])


@student_bp.route("/export", methods=["POST"])
@jwt_required()
def export_csv():
    """Trigger async CSV export job; returns task id. Client can poll or get notified."""
    user = _student_user()
    if not user:
        return jsonify({"error": "Student only"}), 403
    try:
        from backend.tasks.export import export_student_applications_csv
        task = export_student_applications_csv.delay(user.id)
        return jsonify({"task_id": task.id, "message": "Export started. You will be notified when done."})
    except Exception as e:
        return jsonify({"error": str(e)}), 500
