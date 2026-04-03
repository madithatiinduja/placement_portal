"""Company: profile, create drives, view applications, shortlist."""
from flask import Blueprint, request, jsonify
from backend.extensions import db, jwt
from backend.models.user import User, UserRole
from backend.models.company import Company
from backend.models.drive import Drive
from backend.models.application import Application
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime

company_bp = Blueprint("company", __name__)


def _company_user():
    uid = get_jwt_identity()
    try:
        uid = int(uid)
    except (TypeError, ValueError):
        return None
    user = User.query.get(uid)
    if not user or user.role != UserRole.COMPANY or not user.company_id:
        return None
    return user


@company_bp.route("/dashboard", methods=["GET"])
@jwt_required()
def dashboard():
    user = _company_user()
    if not user:
        return jsonify({"error": "Company only"}), 403
    company = Company.query.get(user.company_id)
    if not company:
        return jsonify({"error": "Company not found"}), 404
    # Return dashboard with drives even when pending (company can see their data)
    drives = Drive.query.filter_by(company_id=company.id).all()
    return jsonify({
        "company": company.to_dict(),
        "drives": [d.to_dict() for d in drives],
    })


@company_bp.route("/drives", methods=["POST"])
@jwt_required()
def create_drive():
    user = _company_user()
    if not user:
        return jsonify({"error": "Company only"}), 403
    company = Company.query.get(user.company_id)
    if not company or company.approval_status != "approved":
        return jsonify({"error": "Company not approved"}), 403
    data = request.get_json() or {}
    name = data.get("name") or data.get("drive_name")
    job_title = data.get("job_title")
    if not name or not job_title:
        return jsonify({"error": "Drive name and job title required"}), 400
    deadline = data.get("application_deadline")
    if deadline:
        try:
            deadline = datetime.fromisoformat(deadline.replace("Z", "+00:00"))
        except Exception:
            deadline = None
    drive = Drive(
        company_id=company.id,
        name=name,
        job_title=job_title,
        job_description=data.get("job_description", ""),
        eligibility_criteria=data.get("eligibility_criteria", ""),
        application_deadline=deadline,
        salary=data.get("salary", ""),
        location=data.get("location", ""),
        status="pending",
    )
    db.session.add(drive)
    db.session.commit()
    return jsonify(drive.to_dict()), 201


@company_bp.route("/drives/<int:did>/applications", methods=["GET"])
@jwt_required()
def drive_applications(did):
    user = _company_user()
    if not user:
        return jsonify({"error": "Company only"}), 403
    drive = Drive.query.get(did)
    if not drive or drive.company_id != user.company_id:
        return jsonify({"error": "Drive not found"}), 404
    apps = Application.query.filter_by(drive_id=did).all()
    return jsonify([a.to_dict() for a in apps])


@company_bp.route("/drives/<int:did>/complete", methods=["POST"])
@jwt_required()
def mark_drive_complete(did):
    """Mark drive as closed/complete."""
    user = _company_user()
    if not user:
        return jsonify({"error": "Company only"}), 403
    drive = Drive.query.get(did)
    if not drive or drive.company_id != user.company_id:
        return jsonify({"error": "Drive not found"}), 404
    drive.status = "closed"
    db.session.commit()
    return jsonify(drive.to_dict())


@company_bp.route("/applications/<int:aid>/status", methods=["PATCH"])
@jwt_required()
def update_application_status(aid):
    user = _company_user()
    if not user:
        return jsonify({"error": "Company only"}), 403
    app = Application.query.get(aid)
    if not app:
        return jsonify({"error": "Application not found"}), 404
    drive = Drive.query.get(app.drive_id)
    if not drive or drive.company_id != user.company_id:
        return jsonify({"error": "Forbidden"}), 403
    data = request.get_json() or {}
    status = data.get("status")
    if status in ("applied", "shortlisted", "selected", "rejected"):
        app.status = status
        app.remark = data.get("remark", app.remark)
        db.session.commit()
    return jsonify(app.to_dict())
