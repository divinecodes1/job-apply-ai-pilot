from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_candidate
from app.core.database import get_db
from app.engines.duplicates import find_duplicate
from app.engines.eligibility import evaluate_eligibility
from app.engines.job_parser import parse_job_description
from app.engines.scoring import score_job
from app.models.candidate import Candidate
from app.models.job import Job
from app.models.match_report import MatchReport
from app.schemas.job import JobCreate, JobIngestResponse, JobRead
from app.schemas.match_report import MatchReportRead

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


def _build_match_report(db: Session, job: Job, candidate: Candidate) -> MatchReport:
    already_applied = db.scalar(
        select(MatchReport).where(MatchReport.job_id == job.id, MatchReport.candidate_id == candidate.id)
    )
    eligibility = evaluate_eligibility(job, candidate, already_applied=bool(already_applied))
    score = score_job(job, candidate)

    explanation = score.explanation
    if eligibility.reasons:
        explanation += "\n\nEligibility notes\n" + "\n".join(f"• {reason}" for reason in eligibility.reasons)

    report = MatchReport(
        job_id=job.id,
        candidate_id=candidate.id,
        total_score=score.total_score,
        score_breakdown=score.breakdown,
        strong_matches=score.strong_matches,
        transferable_skills=score.transferable_skills,
        missing_skills=score.missing_skills,
        eligibility_decision=eligibility.decision,
        eligibility_reasons=eligibility.reasons,
        explanation=explanation,
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


@router.post("", response_model=JobIngestResponse, status_code=status.HTTP_201_CREATED)
def ingest_job(
    payload: JobCreate,
    candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
) -> JobIngestResponse:
    """Manual job-URL/description import (Phase 1). Parses the description,
    checks for a duplicate posting, then runs eligibility + match scoring.
    """
    parsed = parse_job_description(payload.description)

    draft = Job(
        source=payload.source,
        source_tier=payload.source_tier,
        discovered_url=payload.discovered_url,
        original_url=payload.original_url or payload.discovered_url,
        company=payload.company or "Unknown company",
        title=payload.title or "Unknown role",
        description=payload.description,
        location=payload.location,
        employment_type=parsed["employment_type"],
        language_requirements=parsed["language_requirements"],
        required_skills=parsed["required_skills"],
        preferred_skills=parsed["preferred_skills"],
        weekly_hours=parsed["weekly_hours"],
        raw_parse=parsed,
    )

    duplicate = find_duplicate(db, draft)
    if duplicate:
        existing_report = db.scalar(
            select(MatchReport)
            .where(MatchReport.job_id == duplicate.id, MatchReport.candidate_id == candidate.id)
            .order_by(MatchReport.created_at.desc())
        )
        return JobIngestResponse(
            job=JobRead.model_validate(duplicate),
            is_duplicate=True,
            duplicate_of_job_id=duplicate.id,
            match_report=existing_report,
        )

    db.add(draft)
    db.commit()
    db.refresh(draft)

    report = _build_match_report(db, draft, candidate)

    return JobIngestResponse(
        job=JobRead.model_validate(draft),
        is_duplicate=False,
        duplicate_of_job_id=None,
        match_report=report,
    )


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
