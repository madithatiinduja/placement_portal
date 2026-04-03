"""User model - unified for Admin, Company, Student."""
from backend.extensions import db
import enum


class UserRole(enum.Enum):
    ADMIN = "admin"
    COMPANY = "company"
    STUDENT = "student"


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.Enum(UserRole), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    # Student-specific (nullable for admin/company)
    full_name = db.Column(db.String(120))
    department = db.Column(db.String(80))
    cgpa = db.Column(db.Float)
    year = db.Column(db.Integer)
    resume_path = db.Column(db.String(256))

    # Link: student/company profile
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=True)
    company = db.relationship("Company", backref="user", uselist=False)

    def to_dict(self):
        d = {
            "id": self.id,
            "username": self.username,
            "role": self.role.value if self.role else None,
            "is_active": self.is_active,
            "full_name": self.full_name,
            "department": self.department,
            "cgpa": self.cgpa,
            "year": self.year,
        }
        if self.company:
            d["company"] = self.company.to_dict()
        return d
