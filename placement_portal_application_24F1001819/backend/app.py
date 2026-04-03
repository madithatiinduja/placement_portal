"""Flask application factory."""
import os
from flask import Flask, send_from_directory
from flask_cors import CORS
from backend import config
from backend.extensions import db, jwt
from backend.models.user import User, UserRole
from backend.models.company import Company
from backend.seed_data import run_seed_if_empty
from werkzeug.security import generate_password_hash
from flask import jsonify
import redis

# Frontend path for serving UI (optional)
FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")


def create_app(config_object=config):
    app = Flask(__name__)
    app.config.from_object(config_object)
    CORS(app, supports_credentials=True, origins=["http://localhost:5000", "http://127.0.0.1:5000", "http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:8080", "http://127.0.0.1:8080"])
    db.init_app(app)
    jwt.init_app(app)

    with app.app_context():
        db.create_all()
        _create_admin_if_not_exists()
        if Company.query.count() == 0:
            run_seed_if_empty()
            print("Seed data loaded: 2 companies, 2 drives, 2 students (admin can approve from dashboard)")
        try:
            _ensure_demo_passwords()
        except Exception:
            pass

    from backend.routes.auth import auth_bp
    from backend.routes.admin import admin_bp
    from backend.routes.company import company_bp
    from backend.routes.student import student_bp
    from backend.routes.drives import drives_bp
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(admin_bp, url_prefix="/api/admin")
    app.register_blueprint(company_bp, url_prefix="/api/company")
    app.register_blueprint(student_bp, url_prefix="/api/student")
    app.register_blueprint(drives_bp, url_prefix="/api/drives")

    # Serve frontend (single-page Vue app) - only "/" so /api/* is handled by blueprints
    @app.route("/")
    def index():
        return send_from_directory(FRONTEND_DIR, "index.html")

    return app


def _create_admin_if_not_exists():
    """Create single admin user programmatically if not exists."""
    if User.query.filter_by(role=UserRole.ADMIN).first():
        return
    admin = User(
        username="admin",
        password_hash=generate_password_hash("admin123"),
        role=UserRole.ADMIN,
    )
    db.session.add(admin)
    db.session.commit()


def _ensure_demo_passwords():
    """Ensure demo accounts always have password 'password123' for easy login."""
    demo_users = ["company1", "company2", "induja", "student2"]
    pw_hash = generate_password_hash("password123")
    for uname in demo_users:
        u = User.query.filter_by(username=uname).first()
        if u:
            u.password_hash = pw_hash
    db.session.commit()
