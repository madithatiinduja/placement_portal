"""Company profile model."""
from backend.extensions import db


class Company(db.Model):
    __tablename__ = "companies"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    hr_contact = db.Column(db.String(120))
    website = db.Column(db.String(256))
    overview = db.Column(db.Text)
    approval_status = db.Column(db.String(20), default="pending")  # pending, approved, rejected, blacklisted
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    drives = db.relationship("Drive", backref="company", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "hr_contact": self.hr_contact,
            "website": self.website,
            "overview": self.overview,
            "approval_status": self.approval_status,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
