from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_candidate
from app.core.database import get_db
from app.models.candidate import Candidate
from app.models.job import Job
from app.models.match_report import MatchReport
from app.schemas.job import JobCreate, JobIngestResponse, JobRead
from app.schemas.match_report import MatchReportRead
from app.services.pipeline import ingest_job as ingest_job_service

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.post("", response_model=JobIngestResponse, status_code=status.HTTP_201_CREATED)
def ingest_job(
    payload: JobCreate,
    candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
) -> JobIngestResponse:
    """Manual job import with parsing, duplicate detection, eligibility, and scoring."""
    return ingest_job_service(db, candidate, payload, audit_source="manual_import")


@router.get("", response_model=list[JobRead])
def list_jobs(
    candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
) -> list[Job]:
    return list(db.scalars(select(Job).order_by(Job.created_at.desc())).all())


@router.get("/{job_id}", response_model=JobRead)
def get_job(
    job_id: int,
    candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
) -> Job:
    job = db.get(Job, job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    return job


@router.get("/{job_id}/match-report", response_model=list[MatchReportRead])
def get_job_match_reports(
    job_id: int,
    candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
) -> list[MatchReport]:
    return list(
        db.scalars(
            select(MatchReport)
            .where(MatchReport.job_id == job_id, MatchReport.candidate_id == candidate.id)
            .order_by(MatchReport.created_at.desc())
        ).all()
    )
