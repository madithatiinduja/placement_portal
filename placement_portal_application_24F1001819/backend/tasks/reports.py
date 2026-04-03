"""Monthly activity report for Admin (HTML, sent via mail)."""
from backend.celery_app import celery_app
from datetime import datetime, timedelta


@celery_app.task
def send_monthly_report():
    """Generate monthly placement report (HTML) and send to admin via email."""
    from backend.app import create_app
    from backend.extensions import db
    from backend.models.user import User, UserRole
    from backend.models.company import Company
    from backend.models.drive import Drive
    from backend.models.application import Application
    app = create_app()
    with app.app_context():
        last_month = datetime.utcnow() - timedelta(days=30)
        drives_count = Drive.query.filter(Drive.created_at >= last_month).count()
        apps = Application.query.filter(Application.application_date >= last_month).all()
        applied = len(apps)
        selected = sum(1 for a in apps if a.status == "selected")
        html = f"""
        <html><body>
        <h2>Monthly Placement Activity Report</h2>
        <p>Generated on: {datetime.utcnow().strftime('%Y-%m-%d %H:%M')} UTC</p>
        <ul>
        <li>Drives conducted (last 30 days): {drives_count}</li>
        <li>Applications received: {applied}</li>
        <li>Students selected: {selected}</li>
        </ul>
        </body></html>
        """
        try:
            from flask_mail import Mail, Message
            admin = User.query.filter_by(role=UserRole.ADMIN).first()
            if not admin:
                return {"sent": False, "error": "No admin"}
            mail = Mail(app)
            msg = Message(
                subject="Placement Portal: Monthly Activity Report",
                recipients=["admin@institute.example.com"],
                html=html,
            )
            mail.send(msg)
            return {"sent": True, "drives_count": drives_count, "applied": applied, "selected": selected}
        except Exception as e:
            return {"sent": False, "error": str(e), "html_preview": html[:200]}
