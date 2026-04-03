"""Placement drive model."""
from backend.extensions import db


class Drive(db.Model):
    __tablename__ = "drives"
    id = db.Column(db.Integer, primary_key=True)
    company_id = db.Column(db.Integer, db.ForeignKey("companies.id"), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    job_title = db.Column(db.String(120), nullable=False)
    job_description = db.Column(db.Text)
    eligibility_criteria = db.Column(db.Text)  # e.g. branch, CGPA, year
    application_deadline = db.Column(db.DateTime)
    salary = db.Column(db.String(80))
    location = db.Column(db.String(120))
    status = db.Column(db.String(20), default="pending")  # pending, approved, closed
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    applications = db.relationship("Application", backref="drive", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id,
            "company_id": self.company_id,
            "company_name": self.company.name if self.company else None,
            "name": self.name,
            "job_title": self.job_title,
            "job_description": self.job_description,
            "eligibility_criteria": self.eligibility_criteria,
            "application_deadline": self.application_deadline.isoformat() if self.application_deadline else None,
            "salary": self.salary,
            "location": self.location,
            "status": self.status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "applicant_count": self.applications.count(),
        }
