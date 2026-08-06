from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_candidate
from app.core.database import get_db
from app.models.application import Application
from app.models.audit_event import AuditEvent
from app.models.candidate import Candidate
from app.schemas.audit_event import AuditEventRead

router = APIRouter(prefix="/api/audit-events", tags=["audit"])


@router.get("", response_model=list[AuditEventRead])
def list_audit_events(
    candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
) -> list[AuditEvent]:
    application_ids = select(Application.id).where(Application.candidate_id == candidate.id)
    rows = db.scalars(
        select(AuditEvent)
        .where((AuditEvent.application_id.is_(None)) | (AuditEvent.application_id.in_(application_ids)))
        .order_by(AuditEvent.created_at.desc())
        .limit(100)
    ).all()
    return list(rows)
