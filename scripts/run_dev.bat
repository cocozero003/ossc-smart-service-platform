@echo off
set PYTHONPATH=src
uvicorn ossc_app.main:app --app-dir src --reload
