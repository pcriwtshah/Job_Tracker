# Job Tracker

A full-stack job application tracking system built with **FastAPI + SQLite + SQLAlchemy + Jinja2 templates**.

## Features

- Create, view, update, and delete job applications.
- Track key fields like company, role, dates, source, salary, notes, and URL.
- Filter applications by status and company name.
- Dashboard summary with:
  - Total applications
  - Total interviews
  - Total offers
  - Rejection rate

## Project Structure

```text
job-tracker/
├── app/
│   ├── database.py
│   ├── main.py
│   └── models.py
├── templates/
│   ├── create.html
│   └── index.html
├── requirements.txt
└── README.md
```

## Run Locally

1. Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Start the app:

```bash
uvicorn app.main:app --reload
```

4. Open in browser:

- App UI: http://127.0.0.1:8000
- API docs: http://127.0.0.1:8000/docs

## Notes

- SQLite file (`job_tracker.db`) is created automatically at runtime.
- Status options are constrained to: Applied, Interview, Offer, Rejected, No Response.
