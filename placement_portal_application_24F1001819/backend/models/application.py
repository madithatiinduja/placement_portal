"""Student application to a placement drive."""
from backend.extensions import db


class Application(db.Model):
    __tablename__ = "applications"
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    drive_id = db.Column(db.Integer, db.ForeignKey("drives.id"), nullable=False)
    application_date = db.Column(db.DateTime, server_default=db.func.now())
    status = db.Column(db.String(20), default="applied")  # applied, shortlisted, selected, rejected
    remark = db.Column(db.String(256))

    student = db.relationship("User", backref=db.backref("applications", lazy="dynamic"))
    __table_args__ = (db.UniqueConstraint("student_id", "drive_id", name="uq_student_drive"),)

    def to_dict(self):
        return {
            "id": self.id,
            "student_id": self.student_id,
            "drive_id": self.drive_id,
            "student_name": self.student.full_name if self.student else None,
            "drive_name": self.drive.name if self.drive else None,
            "company_name": self.drive.company.name if self.drive and self.drive.company else None,
            "job_title": self.drive.job_title if self.drive else None,
            "application_date": self.application_date.isoformat() if self.application_date else None,
            "status": self.status,
            "remark": self.remark,
        }
