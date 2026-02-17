from datetime import date

from fastapi import Depends, FastAPI, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import func
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .models import ApplicationStatus, JobApplication

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Job Tracker")
templates = Jinja2Templates(directory="templates")


@app.get("/")
def list_applications(
    request: Request,
    status: ApplicationStatus | None = None,
    company: str | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(JobApplication)
    if status:
        query = query.filter(JobApplication.status == status)
    if company:
        query = query.filter(JobApplication.company_name.ilike(f"%{company}%"))

    applications = query.order_by(JobApplication.date_applied.desc()).all()

    total_applications = db.query(func.count(JobApplication.id)).scalar() or 0
    total_interviews = (
        db.query(func.count(JobApplication.id))
        .filter(JobApplication.status == ApplicationStatus.INTERVIEW)
        .scalar()
        or 0
    )
    total_offers = (
        db.query(func.count(JobApplication.id))
        .filter(JobApplication.status == ApplicationStatus.OFFER)
        .scalar()
        or 0
    )
    total_rejected = (
        db.query(func.count(JobApplication.id))
        .filter(JobApplication.status == ApplicationStatus.REJECTED)
        .scalar()
        or 0
    )
    rejection_rate = (total_rejected / total_applications * 100) if total_applications else 0

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "applications": applications,
            "statuses": list(ApplicationStatus),
            "selected_status": status,
            "selected_company": company or "",
            "summary": {
                "total_applications": total_applications,
                "total_interviews": total_interviews,
                "total_offers": total_offers,
                "rejection_rate": round(rejection_rate, 2),
            },
        },
    )


@app.get("/applications/new")
def new_application_form(request: Request):
    return templates.TemplateResponse(
        "create.html", {"request": request, "statuses": list(ApplicationStatus)}
    )


@app.post("/applications")
def create_application(
    company_name: str = Form(...),
    job_title: str = Form(...),
    location: str = Form(...),
    date_applied: date = Form(...),
    resume_version: str = Form(...),
    job_source: str = Form(...),
    status: ApplicationStatus = Form(...),
    response_date: date | None = Form(None),
    follow_up_date: date | None = Form(None),
    salary_range: str | None = Form(None),
    job_url: str | None = Form(None),
    notes: str | None = Form(None),
    db: Session = Depends(get_db),
):
    application = JobApplication(
        company_name=company_name,
        job_title=job_title,
        location=location,
        date_applied=date_applied,
        resume_version=resume_version,
        job_source=job_source,
        status=status,
        response_date=response_date,
        follow_up_date=follow_up_date,
        salary_range=salary_range,
        job_url=job_url,
        notes=notes,
    )
    db.add(application)
    db.commit()

    return RedirectResponse(url="/", status_code=303)


@app.post("/applications/{application_id}/status")
def update_status(
    application_id: int,
    status: ApplicationStatus = Form(...),
    db: Session = Depends(get_db),
):
    application = db.get(JobApplication, application_id)
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    application.status = status
    db.commit()

    return RedirectResponse(url="/", status_code=303)


@app.post("/applications/{application_id}/delete")
def delete_application(application_id: int, db: Session = Depends(get_db)):
    application = db.get(JobApplication, application_id)
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    db.delete(application)
    db.commit()

    return RedirectResponse(url="/", status_code=303)
