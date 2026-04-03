"""Admin: dashboard, approve companies/drives, search, blacklist."""
from flask import Blueprint, request, jsonify
from backend.extensions import db, jwt
from backend.models.user import User, UserRole
from backend.models.company import Company
from backend.models.drive import Drive
from backend.models.application import Application
from backend.seed_data import run_seed_if_empty, reset_and_seed, add_sample_drives_for_all_companies
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import or_
import redis
from backend import config

admin_bp = Blueprint("admin", __name__)


def _admin_required():
    uid = get_jwt_identity()
    try:
        uid = int(uid)
    except (TypeError, ValueError):
        return None
    user = User.query.get(uid)
    if not user or user.role != UserRole.ADMIN:
        return None
    return user


def _get_cache():
    try:
        return redis.from_url(config.REDIS_URL)
    except Exception:
        return None


def _invalidate_dashboard_cache():
    try:
        r = redis.from_url(config.REDIS_URL)
        r.delete("admin_dashboard_stats")
    except Exception:
        pass


@admin_bp.route("/dashboard", methods=["GET"])
@jwt_required()
def dashboard():
    admin = _admin_required()
    if not admin:
        return jsonify({"error": "Admin only"}), 403
    # Skip cache so admin always sees current data (seed, approvals, etc.)
    # Count all students irrespective of active/blacklisted status so admin
    # sees the true total number of student accounts.
    students_count = User.query.filter_by(role=UserRole.STUDENT).count()
    companies_count = Company.query.filter(Company.approval_status == "approved").count()
    drives_count = Drive.query.count()
    pending_companies = Company.query.filter_by(approval_status="pending").all()
    pending_drives = Drive.query.filter_by(status="pending").all()
    recent_applications = Application.query.order_by(Application.application_date.desc()).limit(20).all()
    result = {
        "students_count": students_count,
        "companies_count": companies_count,
        "drives_count": drives_count,
        "pending_companies": [c.to_dict() for c in pending_companies],
        "pending_drives": [d.to_dict() for d in pending_drives],
        "recent_applications": [a.to_dict() for a in recent_applications],
    }
    return jsonify(result)


@admin_bp.route("/seed", methods=["POST"])
@jwt_required()
def seed_sample_data():
    """Load sample data. Use ?reset=1 to clear existing demo data first. Admin only."""
    if not _admin_required():
        return jsonify({"error": "Admin only"}), 403
    try:
        reset = request.args.get("reset", "").strip().lower() in ("1", "true", "yes")
        if reset:
            reset_and_seed()
            return jsonify({"loaded": True, "message": "Data reset and sample data loaded."})
        loaded = run_seed_if_empty()
        # Always add drives for companies that don't have any
        drives_added = add_sample_drives_for_all_companies()
        if loaded:
            return jsonify({"loaded": True, "message": "Sample data loaded."})
        if drives_added > 0:
            return jsonify({"loaded": True, "message": f"Added {drives_added} sample drive(s) for existing companies."})
        return jsonify({"loaded": False, "message": "Data already exists. Use 'Reset & load sample data' to replace."})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@admin_bp.route("/companies", methods=["GET"])
@jwt_required()
def list_companies():
    if not _admin_required():
        return jsonify({"error": "Admin only"}), 403
    q = request.args.get("q", "").strip()
    query = Company.query
    if q:
        query = query.filter(Company.name.ilike(f"%{q}%"))
    companies = query.all()
    return jsonify([c.to_dict() for c in companies])


@admin_bp.route("/companies/<int:cid>/approve", methods=["POST"])
@jwt_required()
def approve_company(cid):
    if not _admin_required():
        return jsonify({"error": "Admin only"}), 403
    company = Company.query.get(cid)
    if not company:
        return jsonify({"error": "Company not found"}), 404
    company.approval_status = "approved"
    db.session.commit()
    _invalidate_dashboard_cache()
    return jsonify(company.to_dict())


@admin_bp.route("/companies/<int:cid>/reject", methods=["POST"])
@jwt_required()
def reject_company(cid):
    if not _admin_required():
        return jsonify({"error": "Admin only"}), 403
    company = Company.query.get(cid)
    if not company:
        return jsonify({"error": "Company not found"}), 404
    company.approval_status = "rejected"
    db.session.commit()
    _invalidate_dashboard_cache()
    return jsonify(company.to_dict())


@admin_bp.route("/companies/<int:cid>/blacklist", methods=["POST"])
@jwt_required()
def blacklist_company(cid):
    if not _admin_required():
        return jsonify({"error": "Admin only"}), 403
    company = Company.query.get(cid)
    if not company:
        return jsonify({"error": "Company not found"}), 404
    company.approval_status = "blacklisted"
    Drive.query.filter_by(company_id=cid).update({"status": "closed"})
    db.session.commit()
    _invalidate_dashboard_cache()
    return jsonify(company.to_dict())


@admin_bp.route("/students", methods=["GET"])
@jwt_required()
def list_students():
    if not _admin_required():
        return jsonify({"error": "Admin only"}), 403
    q = request.args.get("q", "").strip()
    query = User.query.filter_by(role=UserRole.STUDENT)
    if q:
        query = query.filter(
            or_(User.username.ilike(f"%{q}%"), User.full_name.ilike(f"%{q}%"))
        )
    students = query.all()
    return jsonify([s.to_dict() for s in students])


@admin_bp.route("/students/<int:sid>/blacklist", methods=["POST"])
@jwt_required()
def blacklist_student(sid):
    if not _admin_required():
        return jsonify({"error": "Admin only"}), 403
    user = User.query.get(sid)
    if not user or user.role != UserRole.STUDENT:
        return jsonify({"error": "Student not found"}), 404
    user.is_active = False
    db.session.commit()
    _invalidate_dashboard_cache()
    return jsonify(user.to_dict())


@admin_bp.route("/drives/<int:did>/approve", methods=["POST"])
@jwt_required()
def approve_drive(did):
    if not _admin_required():
        return jsonify({"error": "Admin only"}), 403
    drive = Drive.query.get(did)
    if not drive:
        return jsonify({"error": "Drive not found"}), 404
    drive.status = "approved"
    db.session.commit()
    _invalidate_dashboard_cache()
    return jsonify(drive.to_dict())


@admin_bp.route("/drives/<int:did>/reject", methods=["POST"])
@jwt_required()
def reject_drive(did):
    if not _admin_required():
        return jsonify({"error": "Admin only"}), 403
    drive = Drive.query.get(did)
    if not drive:
        return jsonify({"error": "Drive not found"}), 404
    drive.status = "closed"
    db.session.commit()
    _invalidate_dashboard_cache()
    return jsonify(drive.to_dict())


@admin_bp.route("/applications", methods=["GET"])
@jwt_required()
def list_applications():
    if not _admin_required():
        return jsonify({"error": "Admin only"}), 403
    applications = Application.query.order_by(Application.application_date.desc()).all()
    return jsonify([a.to_dict() for a in applications])
