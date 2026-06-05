# OSSC Smart Service Platform

Queue booking and consultation management web application for the ศูนย์บริการผลิตภัณฑ์สุขภาพเบ็ดเสร็จ (OSSC).

## Overview

This project provides a GitHub-ready FastAPI web application for OSSC appointment booking. It supports user registration, login, service category selection, screening questions, time-slot booking, QR code generation, user appointment history, and an admin dashboard.

## Core features

- User registration and login
- Service category and consultation type selection
- Basic screening form
- Appointment slot generation
- Booking confirmation with QR code
- User appointment history
- Admin dashboard
- SQLite database for local development
- GitHub Actions CI workflow
- Project documentation and contribution templates

## Project structure

```text
ossc-smart-service-platform/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   ├── workflows/
│   └── PULL_REQUEST_TEMPLATE.md
├── docs/
│   ├── api.md
│   ├── architecture.md
│   └── deployment.md
├── scripts/
│   ├── create_admin.py
│   ├── run_dev.bat
│   └── run_dev.sh
├── src/
│   └── ossc_app/
│       ├── core/
│       ├── db/
│       ├── features/
│       ├── static/
│       ├── templates/
│       └── main.py
├── tests/
├── .env.example
├── .gitignore
├── CHANGELOG.md
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── LICENSE
├── pyproject.toml
├── requirements-dev.txt
├── requirements.txt
└── SECURITY.md
```

## Quick start

```bash
python -m venv .venv
```

On Windows:

```bash
.venv\Scripts\activate
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements-dev.txt
```

Run the application:

```bash
uvicorn ossc_app.main:app --app-dir src --reload
```

Open the application:

```text
http://127.0.0.1:8000
```

## Default admin account

```text
Email: admin@example.com
Password: admin
```

Change the default admin password before production use.

## Development commands

Run tests:

```bash
pytest
```

Run linting:

```bash
ruff check src tests
```

## Production notes

This demo uses SQLite for local development. For production, migrate to PostgreSQL, configure HTTPS, enforce stronger authentication, add audit logging, and store uploaded documents in secure object storage.

## Roadmap

- Document upload module
- LINE OA notification
- Email notification
- QR check-in workflow
- Officer queue console
- Satisfaction survey
- Analytics dashboard
- AI triage for service routing
