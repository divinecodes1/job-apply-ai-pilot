from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_candidate
from app.core.database import get_db
from app.models.application import Application
from app.models.candidate import Candidate
from app.models.document_version import DocumentVersion
from app.models.enums import ApplicationStage, ApprovalStatus
from app.models.job import Job
from app.schemas.automation import AutomationPackage, AutomationPrepareRequest, FormFieldMapping
from app.services.audit import record_audit_event

router = APIRouter(prefix="/api/automation", tags=["automation"])


@router.post("/prepare", response_model=AutomationPackage)
def prepare_form_package(
    payload: AutomationPrepareRequest,
    candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
) -> AutomationPackage:
    application = db.get(Application, payload.application_id)
    if application is None or application.candidate_id != candidate.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

    job = db.get(Job, application.job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")

    approved_docs = db.scalars(
        select(DocumentVersion)
        .where(
            DocumentVersion.application_id == application.id,
            DocumentVersion.approval_status == ApprovalStatus.APPROVED,
        )
        .order_by(DocumentVersion.generated_at.desc())
    ).all()

    mappings = [
        FormFieldMapping(field_label="Full name", value=candidate.full_name, source="candidate.full_name"),
        FormFieldMapping(
            field_label="Availability",
            value=f"{candidate.weekly_availability_hours or 'Review'} hours/week",
            source="candidate.weekly_availability_hours",
            requires_review=candidate.weekly_availability_hours is None,
        ),
        FormFieldMapping(
            field_label="Portfolio",
            value=candidate.portfolio_url or "",
            source="candidate.portfolio_url",
            requires_review=not bool(candidate.portfolio_url),
        ),
        FormFieldMapping(
            field_label="LinkedIn",
            value=candidate.linkedin_url or "",
            source="candidate.linkedin_url",
            requires_review=not bool(candidate.linkedin_url),
        ),
    ]
    stop_conditions = [
        "CAPTCHA or bot challenge",
        "Legal declaration or e-signature",
        "Diversity, disability, health, background-check, or sensitive personal question",
        "Unknown salary requirement or relocation commitment",
        "Final submit button",
    ]

    application.stage = ApplicationStage.FORM_PREPARED
    db.commit()
    db.refresh(application)
    record_audit_event(
        db,
        application_id=application.id,
        agent_name="Form Completion Agent",
        action="automation_package_prepared",
        input_source=job.original_url or job.discovered_url,
        decision="Prepared field mappings and stopped before submission",
        user_approved=False,
    )
    return AutomationPackage(
        application_id=application.id,
        stage=application.stage,
        portal_url=job.original_url,
        automation_level="assisted_form_completion",
        field_mappings=mappings,
        upload_document_ids=[document.id for document in approved_docs],
        stop_conditions=stop_conditions,
        manual_takeover_required=True,
        submission_allowed=False,
    )
