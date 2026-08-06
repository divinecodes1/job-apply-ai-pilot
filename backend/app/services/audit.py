from sqlalchemy.orm import Session

from app.models.audit_event import AuditEvent


def record_audit_event(
    db: Session,
    *,
    agent_name: str,
    action: str,
    decision: str,
    application_id: int | None = None,
    input_source: str | None = None,
    user_approved: bool | None = None,
    screenshot_path: str | None = None,
    submission_result: dict | None = None,
) -> AuditEvent:
    event = AuditEvent(
        application_id=application_id,
        agent_name=agent_name,
        action=action,
        input_source=input_source,
        decision=decision,
        user_approved=user_approved,
        screenshot_path=screenshot_path,
        submission_result=submission_result or {},
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event
