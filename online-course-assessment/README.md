# Online Course Assessment App

A small Django course app for the IBM final project. It includes course lessons, multiple-choice assessments, automatic scoring, an exam result page, and Django admin setup.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/` for the course list and `/admin/` for Django admin.
