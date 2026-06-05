#!/usr/bin/env bash
set -e
export PYTHONPATH=src
uvicorn ossc_app.main:app --app-dir src --reload
