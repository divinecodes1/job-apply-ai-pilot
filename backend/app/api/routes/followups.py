from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_candidate
from app.core.database import get_db
from app.models.application import Application
from app.models.candidate import Candidate
from app.models.enums import ApplicationStage
from app.models.job import Job
from app.schemas.followup import (
    EmailScanRequest,
    EmailScanResponse,
    FollowUpDraftRequest,
    FollowUpDraftResponse,
)
from app.services.audit import record_audit_event

router = APIRouter(prefix="/api/follow-ups", tags=["follow-ups"])


def _get_application(db: Session, candidate: Candidate, application_id: int) -> Application:
    application = db.get(Application, application_id)
    if application is None or application.candidate_id != candidate.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    return application


@router.post("/scan-email", response_model=EmailScanResponse)
def scan_email_status(
    payload: EmailScanRequest,
    candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
) -> EmailScanResponse:
    application = _get_application(db, candidate, payload.application_id)
    text = payload.email_text.lower()
    stage = application.stage
    reasons: list[str] = []
    confidence = 0.45

    if any(word in text for word in ["interview", "gespräch", "call with"]):
        stage, confidence = ApplicationStage.INTERVIEW, 0.86
        reasons.append("Interview language detected")
    elif any(word in text for word in ["assessment", "coding challenge", "take-home", "test"]):
        stage, confidence = ApplicationStage.ASSESSMENT, 0.82
        reasons.append("Assessment language detected")
    elif any(word in text for word in ["offer", "angebot"]):
        stage, confidence = ApplicationStage.OFFER, 0.88
        reasons.append("Offer language detected")
    elif any(word in text for word in ["unfortunately", "not move forward", "rejected", "absage"]):
        stage, confidence = ApplicationStage.REJECTED, 0.84
        reasons.append("Rejection language detected")
    elif any(word in text for word in ["received your application", "thank you for applying"]):
        stage, confidence = ApplicationStage.SUBMITTED, 0.72
        reasons.append("Application receipt detected")
    else:
        reasons.append("No strong status signal detected")

    application.stage = stage
    application.notes = (application.notes + "\n" if application.notes else "") + f"Email scan: {', '.join(reasons)}"
    db.commit()
    db.refresh(application)
    record_audit_event(
        db,
        application_id=application.id,
        agent_name="Email Status Agent",
        action="email_status_scanned",
        input_source="pasted_email",
        decision=f"Detected {stage.value} with confidence {confidence:.2f}",
        user_approved=None,
    )
    return EmailScanResponse(
        application_id=application.id,
        detected_stage=stage,
        confidence=confidence,
        reasons=reasons,
    )


@router.post("/draft", response_model=FollowUpDraftResponse)
def draft_follow_up(
    payload: FollowUpDraftRequest,
    candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
) -> FollowUpDraftResponse:
    application = _get_application(db, candidate, payload.application_id)
    job = db.get(Job, application.job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")

    subject = f"Follow-up on {job.title} application"
    body = (
        f"Dear {job.company} hiring team,\n\n"
        f"I hope you are doing well. I wanted to follow up on my application for the {job.title} role. "
        "I remain interested in the opportunity and would be happy to provide any additional information.\n\n"
        f"Best regards,\n{candidate.full_name}"
    )
    record_audit_event(
        db,
        application_id=application.id,
        agent_name="Follow-Up Agent",
        action="follow_up_drafted",
        input_source=f"application:{application.id}",
        decision="Prepared follow-up draft for human review",
        user_approved=False,
    )
    return FollowUpDraftResponse(application_id=application.id, subject=subject, body=body)
