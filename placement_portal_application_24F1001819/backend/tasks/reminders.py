"""Daily reminders: students about upcoming application deadlines."""
from backend.celery_app import celery_app
from datetime import datetime, timedelta


@celery_app.task
def send_daily_reminders():
    """Send reminders to students about upcoming deadlines (e.g. next 7 days)."""
    from backend.app import create_app
    from backend.extensions import db
    from backend.models.user import User, UserRole
    from backend.models.drive import Drive
    from backend.models.company import Company
    app = create_app()
    with app.app_context():
        # Drives with deadline in next 7 days
        soon = datetime.utcnow() + timedelta(days=7)
        drives = Drive.query.join(Company).filter(
            Company.approval_status == "approved",
            Drive.status == "approved",
            Drive.application_deadline != None,
            Drive.application_deadline <= soon,
            Drive.application_deadline >= datetime.utcnow(),
        ).all()
        if not drives:
            return {"sent": 0, "message": "No upcoming deadlines"}
        # In a real app: get students and send email/SMS/webhook. For demo, just log.
        try:
            from flask_mail import Mail, Message
            mail = Mail(app)
            students = User.query.filter_by(role=UserRole.STUDENT, is_active=True).all()
            sent = 0
            for user in students:
                if not getattr(user, "full_name", None) and not user.username:
                    continue
                try:
                    msg = Message(
                        subject="Placement Portal: Upcoming application deadlines",
                        body=f"Hi {user.full_name or user.username},\n\nReminder: {len(drives)} drive(s) have deadlines in the next 7 days. Log in to apply.\n\nDrive names: {', '.join(d.name for d in drives[:5])}",
                        recipients=[f"{user.username}@example.com"] if user.username else [],
                    )
                    if msg.recipients:
                        mail.send(msg)
                        sent += 1
                except Exception:
                    pass
            return {"sent": sent, "drives_count": len(drives)}
        except Exception as e:
            return {"sent": 0, "error": str(e), "drives_count": len(drives)}
