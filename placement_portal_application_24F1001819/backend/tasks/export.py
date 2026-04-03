"""User-triggered async job: export student applications as CSV."""
import os
import csv
from backend.celery_app import celery_app


@celery_app.task(bind=True)
def export_student_applications_csv(self, student_id):
    """Export applications for student_id to CSV; notify when done."""
    from backend.app import create_app
    from backend.extensions import db
    from backend.models.user import User
    from backend.models.application import Application
    app = create_app()
    with app.app_context():
        user = User.query.get(student_id)
        if not user:
            return {"success": False, "error": "User not found"}
        apps = Application.query.filter_by(student_id=student_id).order_by(Application.application_date.desc()).all()
        out_dir = os.path.join(os.path.dirname(__file__), "..", "exports")
        os.makedirs(out_dir, exist_ok=True)
        filename = f"applications_{user.username}_{self.request.id[:8]}.csv"
        filepath = os.path.join(out_dir, filename)
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["Student ID", "Company Name", "Drive Title", "Job Title", "Application Status", "Application Date"])
            for a in apps:
                w.writerow([
                    user.id,
                    a.drive.company.name if a.drive and a.drive.company else "",
                    a.drive.name if a.drive else "",
                    a.drive.job_title if a.drive else "",
                    a.status,
                    a.application_date.strftime("%Y-%m-%d") if a.application_date else "",
                ])
        # Notify: in a real app send email or push. For demo we just return the path.
        return {"success": True, "file": filename, "path": filepath, "rows": len(apps)}
