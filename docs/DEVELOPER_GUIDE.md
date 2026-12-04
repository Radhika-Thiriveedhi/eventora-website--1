# Eventora Developer Onboarding Guide

## 1. Local Installation

```bash
python -m venv venv
venv\Scripts\activate      # Windows PowerShell
pip install -r requirements.txt
```

## 2. Database Initialization & Launch

```bash
python scripts/seed_data.py
python run.py
```

Open `http://127.0.0.1:5000` in your browser.

## 3. Running Automated Tests & Health Check

```bash
python -m pytest -v
python scripts/verify_platform.py
```

All tests execute cleanly inside isolated in-memory SQLite (`TestingConfig`) without touching `instance/eventora.db`.
