"""Seed sample data for demo. Can be called on app startup or via admin API."""
from datetime import datetime, timedelta
from backend.extensions import db
from backend.models.user import User, UserRole
from backend.models.company import Company
from backend.models.drive import Drive
from backend.models.application import Application
from werkzeug.security import generate_password_hash
from backend import config
import redis


def add_sample_drives_for_all_companies():
    """Add sample drives for all existing companies that don't have drives yet."""
    deadline = datetime.utcnow() + timedelta(days=14)
    companies = Company.query.all()
    sample_drives = []
    
    drive_templates = [
        {
            "name": "Campus Drive 2025 - SDE",
            "job_title": "Software Development Engineer",
            "job_description": "Full-time SDE role for freshers.",
            "eligibility_criteria": "CGPA 7.5+, CSE/ECE, Final year",
            "salary": "8 LPA",
            "location": "Bangalore",
        },
        {
            "name": "Data Scientist Hiring",
            "job_title": "Data Scientist",
            "job_description": "Analytics and ML role.",
            "eligibility_criteria": "CGPA 8+, CSE/IT/ECE",
            "salary": "10 LPA",
            "location": "Hyderabad",
        },
    ]
    
    for company in companies:
        # Check if company already has drives
        existing_drives = Drive.query.filter_by(company_id=company.id).count()
        if existing_drives == 0:
            # Add first drive template for this company
            drive = Drive(
                company_id=company.id,
                name=drive_templates[0]["name"],
                job_title=drive_templates[0]["job_title"],
                job_description=drive_templates[0]["job_description"],
                eligibility_criteria=drive_templates[0]["eligibility_criteria"],
                application_deadline=deadline,
                salary=drive_templates[0]["salary"],
                location=drive_templates[0]["location"],
                status="pending",
            )
            sample_drives.append(drive)
    
    if sample_drives:
        db.session.add_all(sample_drives)
        db.session.commit()
    return len(sample_drives)


def reset_and_seed():
    """Remove all demo data (companies, drives, students, applications) and load fresh sample data. Keeps admin."""
    Application.query.delete()
    Drive.query.delete()
    User.query.filter(User.role.in_([UserRole.COMPANY, UserRole.STUDENT])).delete(synchronize_session=False)
    Company.query.delete()
    db.session.commit()
    run_seed_if_empty()
    # Also add drives for any existing companies (in case user has their own company)
    add_sample_drives_for_all_companies()
    return True


def run_seed_if_empty():
    """Add sample companies (pending), drives (pending), and students. Returns True if seed ran."""
    if Company.query.count() > 0:
        return False
    pw = generate_password_hash("password123")
    deadline = datetime.utcnow() + timedelta(days=14)

    c1 = Company(
        name="TechCorp Ltd",
        hr_contact="hr@techcorp.com",
        website="https://techcorp.com",
        overview="Software product company.",
        approval_status="pending",
    )
    c2 = Company(
        name="DataSoft Solutions",
        hr_contact="careers@datasoft.com",
        website="https://datasoft.com",
        overview="Data and analytics company.",
        approval_status="pending",
    )
    db.session.add_all([c1, c2])
    db.session.flush()
    u1 = User(username="company1", password_hash=pw, role=UserRole.COMPANY, company_id=c1.id)
    u2 = User(username="company2", password_hash=pw, role=UserRole.COMPANY, company_id=c2.id)
    db.session.add_all([u1, u2])

    s1 = User(
        username="induja",
        password_hash=pw,
        role=UserRole.STUDENT,
        full_name="Induja",
        department="CSE",
        cgpa=9.3,
        year=3,
    )
    s2 = User(
        username="student2",
        password_hash=pw,
        role=UserRole.STUDENT,
        full_name="Jane Doe",
        department="ECE",
        cgpa=8.5,
        year=3,
    )
    db.session.add_all([s1, s2])
    db.session.flush()

    d1 = Drive(
        company_id=c1.id,
        name="Campus Drive 2025 - SDE",
        job_title="Software Development Engineer",
        job_description="Full-time SDE role for freshers.",
        eligibility_criteria="CGPA 7.5+, CSE/ECE, Final year",
        application_deadline=deadline,
        salary="8 LPA",
        location="Bangalore",
        status="pending",
    )
    d2 = Drive(
        company_id=c2.id,
        name="Data Scientist Hiring",
        job_title="Data Scientist",
        job_description="Analytics and ML role.",
        eligibility_criteria="CGPA 8+, CSE/IT/ECE",
        application_deadline=deadline,
        salary="10 LPA",
        location="Hyderabad",
        status="pending",
    )
    db.session.add_all([d1, d2])
    db.session.commit()
    try:
        r = redis.from_url(config.REDIS_URL)
        r.delete("admin_dashboard_stats")
    except Exception:
        pass
    return True
