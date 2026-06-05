# Deployment

## Local development

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
uvicorn ossc_app.main:app --app-dir src --reload
```

## Production suggestion

Use Uvicorn behind Nginx or deploy in a container platform.

Store secrets in environment variables and never commit `.env`.
