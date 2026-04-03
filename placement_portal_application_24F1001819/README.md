# Placement Portal Application (PPA) - V2

A simple Placement Portal for Institutes to manage campus recruitment: Admin (Institute), Companies, and Students.

**Stack:** Flask (API), Vue 3 + Bootstrap (UI), SQLite (DB), Redis (cache), Celery (batch jobs).

---

## Project Structure

```
placement_portal_application_24F1001819/
├── frontend/
│   └── index.html          # Single-page Vue 3 + Bootstrap UI
├── backend/
│   ├── app.py              # Flask app factory, DB creation, admin user
│   ├── run.py              # Entry point to run server
│   ├── config.py           # Configuration (DB, Redis, Celery, Mail)
│   ├── extensions.py       # Flask-SQLAlchemy, JWT
│   ├── requirements.txt
│   ├── models/             # User, Company, Drive, Application
│   ├── routes/             # auth, admin, company, student, drives
│   ├── tasks/              # Celery: reminders, monthly report, CSV export
│   └── celery_app.py       # Celery app + beat schedule
└── README.md
```

---

## Quick Start (Local Demo)

### 1. Backend (Flask + SQLite)

From **project root** (parent of `backend/` and `frontend/`):

```bash
cd backend
pip install -r requirements.txt
python -m backend.run
```

Or from project root:

```bash
pip install -r backend/requirements.txt
set PYTHONPATH=%CD%
python -m backend.run
```

- API: `http://localhost:5000/api/`
- UI: `http://localhost:5000/` (Flask serves `frontend/index.html`)

**Default admin:** username `admin`, password `admin123` (created programmatically on first run).

### 2. Redis (for cache and Celery)

- Install and start Redis (e.g. `redis-server`).
- If Redis is not running, the app still works; admin dashboard cache is skipped.

### 3. Celery (optional – for daily reminders, monthly report, CSV export)

In a **separate terminal** from project root:

```bash
set PYTHONPATH=%CD%
celery -A backend.celery_app worker -l info
```

For **scheduled** jobs (daily reminders, monthly report):

```bash
celery -A backend.celery_app beat -l info
```

- **Daily reminders:** task `backend.tasks.reminders.send_daily_reminders` (e.g. 9:00 AM).
- **Monthly report:** task `backend.tasks.reports.send_monthly_report` (1st of month).
- **CSV export:** student clicks "Export my applications" → triggers async task; file is written under `backend/exports/`.

---

## Core Features

- **Auth:** Login (admin/student/company), Register (student/company). JWT.
- **Admin:** Dashboard (counts, pending companies/drives, recent applications), approve/reject companies and drives, search students/companies, blacklist.
- **Company:** Register company, dashboard, create drives (after approval), view applications, shortlist/update status.
- **Student:** Register, dashboard, edit profile, view approved drives, apply (no duplicate), view applications and history, trigger CSV export (async).
- **DB:** SQLite, created programmatically via Flask-SQLAlchemy models.
- **Cache:** Redis used for admin dashboard stats (with TTL).
- **Jobs:** Celery for daily reminders, monthly HTML report email, and CSV export.

---

## API Overview

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/login` | Login |
| POST | `/api/auth/register/student` | Register student |
| POST | `/api/auth/register/company` | Register company |
| GET | `/api/auth/me` | Current user (JWT) |
| GET | `/api/admin/dashboard` | Admin stats + pending lists |
| GET | `/api/admin/companies` | List companies (optional `?q=`) |
| POST | `/api/admin/companies/<id>/approve` | Approve company |
| POST | `/api/admin/companies/<id>/reject` | Reject company |
| POST | `/api/admin/companies/<id>/blacklist` | Blacklist company |
| GET | `/api/admin/students` | List students (optional `?q=`) |
| POST | `/api/admin/drives/<id>/approve` | Approve drive |
| POST | `/api/admin/drives/<id>/reject` | Reject drive |
| GET | `/api/company/dashboard` | Company dashboard |
| POST | `/api/company/drives` | Create drive |
| GET | `/api/company/drives/<id>/applications` | Applications for drive |
| PATCH | `/api/company/applications/<id>/status` | Update application status |
| GET | `/api/student/dashboard` | Student dashboard |
| GET/PATCH | `/api/student/profile` | Get/update profile |
| GET | `/api/student/history` | Application history |
| POST | `/api/student/export` | Trigger CSV export (async) |
| GET | `/api/drives` | List approved drives (optional `?q=`) |
| GET | `/api/drives/<id>` | Drive detail |
| POST | `/api/drives/<id>/apply` | Apply (student, JWT) |

---

## Zipping for Submission

Zip the **root folder** (e.g. `placement_portal_application_24F1001819`) so that after unzipping you get:

- `placement_portal_application_24F1001819/frontend/`
- `placement_portal_application_24F1001819/backend/`
- `placement_portal_application_24F1001819/README.md`
