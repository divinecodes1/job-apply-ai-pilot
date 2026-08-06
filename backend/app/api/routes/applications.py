from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_candidate
from app.core.database import get_db
from app.models.application import Application
from app.models.candidate import Candidate
from app.models.job import Job
from app.models.match_report import MatchReport
from app.schemas.application import ApplicationCreate, ApplicationRead, ApplicationStageUpdate
from app.services.audit import record_audit_event

router = APIRouter(prefix="/api/applications", tags=["applications"])


@router.post("", response_model=ApplicationRead, status_code=status.HTTP_201_CREATED)
def create_application(
    payload: ApplicationCreate,
    candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
) -> Application:
    job = db.get(Job, payload.job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")

    existing = db.scalar(
        select(Application).where(Application.job_id == job.id, Application.candidate_id == candidate.id)
    )
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Application already tracked for this job")

    latest_report = db.scalar(
        select(MatchReport)
        .where(MatchReport.job_id == job.id, MatchReport.candidate_id == candidate.id)
        .order_by(MatchReport.created_at.desc())
    )

    application = Application(
        job_id=job.id,
        candidate_id=candidate.id,
        match_report_id=latest_report.id if latest_report else None,
    )
    db.add(application)
    db.commit()
    db.refresh(application)
    record_audit_event(
        db,
        application_id=application.id,
        agent_name="Tracker",
        action="application_created",
        input_source=f"job:{job.id}",
        decision="Application added to tracker",
        user_approved=None,
    )
    return application


@router.get("", response_model=list[ApplicationRead])
def list_applications(
    candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
) -> list[Application]:
    return list(
        db.scalars(
            select(Application)
            .where(Application.candidate_id == candidate.id)
            .order_by(Application.updated_at.desc())
        ).all()
    )


@router.get("/{application_id}", response_model=ApplicationRead)
def get_application(
    application_id: int,
    candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
) -> Application:
    application = db.get(Application, application_id)
    if application is None or application.candidate_id != candidate.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    return application


@router.patch("/{application_id}/stage", response_model=ApplicationRead)
def update_application_stage(
    application_id: int,
    payload: ApplicationStageUpdate,
    candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
) -> Application:
    application = db.get(Application, application_id)
    if application is None or application.candidate_id != candidate.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    application.stage = payload.stage
    if payload.notes is not None:
        application.notes = payload.notes
    db.commit()
    db.refresh(application)
    record_audit_event(
        db,
        application_id=application.id,
        agent_name="Tracker",
        action="stage_updated",
        input_source=f"application:{application.id}",
        decision=f"Application stage changed to {payload.stage.value}",
        user_approved=payload.stage.value in {"submitted", "offer"},
    )
    return application
