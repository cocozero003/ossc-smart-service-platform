# Architecture

The application uses a modular FastAPI structure.

```text
User Browser
    |
FastAPI App
    |
Feature Routers
    |
SQLite Database
```

## Main modules

- `auth`: user registration and login
- `booking`: appointment creation and QR code generation
- `dashboard`: user and admin views
- `db`: database initialization and seed data
- `core`: configuration and shared settings
