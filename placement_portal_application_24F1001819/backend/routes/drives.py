"""Shared: list drives (with search), drive detail, apply (student)."""
from flask import Blueprint, request, jsonify
from backend.extensions import db, jwt
from backend.models.user import User, UserRole
from backend.models.company import Company
from backend.models.drive import Drive
from backend.models.application import Application
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import or_

drives_bp = Blueprint("drives", __name__)


@drives_bp.route("", methods=["GET"])
def list_drives():
    """Public/search: approved drives. Optional q= and role-based filter."""
    q = request.args.get("q", "").strip()
    query = Drive.query.join(Company).filter(
        Company.approval_status == "approved",
        Drive.status == "approved"
    )
    if q:
        query = query.filter(
            or_(
                Drive.name.ilike(f"%{q}%"),
                Drive.job_title.ilike(f"%{q}%"),
                Company.name.ilike(f"%{q}%")
            )
        )
    drives = query.all()
    return jsonify([d.to_dict() for d in drives])


@drives_bp.route("/<int:did>", methods=["GET"])
def drive_detail(did):
    drive = Drive.query.get(did)
    if not drive:
        return jsonify({"error": "Drive not found"}), 404
    return jsonify(drive.to_dict())


@drives_bp.route("/<int:did>/apply", methods=["POST"])
@jwt_required()
def apply(did):
    uid = get_jwt_identity()
    try:
        uid = int(uid)
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid token"}), 401
    user = User.query.get(uid)
    if not user or user.role != UserRole.STUDENT:
        return jsonify({"error": "Students only can apply"}), 403
    if not user.is_active:
        return jsonify({"error": "Account deactivated"}), 403
    drive = Drive.query.get(did)
    if not drive:
        return jsonify({"error": "Drive not found"}), 404
    if drive.status != "approved":
        return jsonify({"error": "Drive is not open for applications"}), 400
    if Application.query.filter_by(student_id=user.id, drive_id=did).first():
        return jsonify({"error": "Already applied to this drive"}), 400
    # Simple eligibility: optional CGPA/year check if drive has criteria
    if drive.eligibility_criteria and user.cgpa is not None:
        try:
            # Assume criteria may contain "CGPA: 7" style
            import re
            m = re.search(r"(\d+\.?\d*)\s*(\+\s*)?", drive.eligibility_criteria)
            if m:
                min_cgpa = float(m.group(1))
                if user.cgpa < min_cgpa:
                    return jsonify({"error": f"Eligibility: minimum CGPA {min_cgpa}"}), 400
        except Exception:
            pass
    app = Application(student_id=user.id, drive_id=did, status="applied")
    db.session.add(app)
    db.session.commit()
    return jsonify(app.to_dict()), 201
