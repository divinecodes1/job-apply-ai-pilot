from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_candidate
from app.core.database import get_db
from app.models.application import Application
from app.models.candidate import Candidate
from app.models.document_version import DocumentVersion
from app.models.job import Job
from app.models.match_report import MatchReport
from app.models.mixins import utcnow
from app.schemas.document import (
    DocumentContentRead,
    DocumentApprovalUpdate,
    DocumentGenerateRequest,
    DocumentVersionRead,
)
from app.services.audit import record_audit_event
from app.services.documents import render_document, write_document_file

router = APIRouter(prefix="/api/documents", tags=["documents"])


def _get_candidate_job(db: Session, candidate: Candidate, job_id: int) -> Job:
    job = db.get(Job, job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    return job


@router.post("/generate", response_model=DocumentVersionRead, status_code=status.HTTP_201_CREATED)
def generate_document(
    payload: DocumentGenerateRequest,
    candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
) -> DocumentVersion:
    job = _get_candidate_job(db, candidate, payload.job_id)
    application: Application | None = None
    if payload.application_id is not None:
        application = db.get(Application, payload.application_id)
        if application is None or application.candidate_id != candidate.id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

    match_report = db.scalar(
        select(MatchReport)
        .where(MatchReport.job_id == job.id, MatchReport.candidate_id == candidate.id)
        .order_by(MatchReport.created_at.desc())
    )
    content = render_document(
        candidate=candidate,
        job=job,
        match_report=match_report,
        doc_type=payload.doc_type,
        master_variant=payload.master_variant,
    )
    file_path = write_document_file(
        candidate=candidate,
        job=job,
        content=content,
        doc_type=payload.doc_type,
    )

    document = DocumentVersion(
        candidate_id=candidate.id,
        job_id=job.id,
        application_id=application.id if application else None,
        doc_type=payload.doc_type,
        master_variant=payload.master_variant,
        file_path=file_path,
        generated_at=utcnow(),
    )
    db.add(document)
    db.commit()
    db.refresh(document)

    if application:
        application.submitted_document_ids = sorted(set(application.submitted_document_ids + [document.id]))
        db.commit()
        db.refresh(application)

    record_audit_event(
        db,
        application_id=application.id if application else None,
        agent_name="Document Agent",
        action=f"generated_{payload.doc_type.value}",
        input_source=f"job:{job.id}",
        decision=f"Generated {payload.doc_type.value} draft at {file_path}",
        user_approved=False,
    )
    return document


@router.get("", response_model=list[DocumentVersionRead])
def list_documents(
    candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
) -> list[DocumentVersion]:
    return list(
        db.scalars(
            select(DocumentVersion)
            .where(DocumentVersion.candidate_id == candidate.id)
            .order_by(DocumentVersion.generated_at.desc())
        ).all()
    )


@router.get("/{document_id}/content", response_model=DocumentContentRead)
def get_document_content(
    document_id: int,
    candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
) -> DocumentContentRead:
    document = db.get(DocumentVersion, document_id)
    if document is None or document.candidate_id != candidate.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    path = Path(document.file_path)
    if not path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document file not found")
    return DocumentContentRead(id=document.id, file_path=document.file_path, content=path.read_text(encoding="utf-8"))


@router.patch("/{document_id}/approval", response_model=DocumentVersionRead)
def update_document_approval(
    document_id: int,
    payload: DocumentApprovalUpdate,
    candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
) -> DocumentVersion:
    document = db.get(DocumentVersion, document_id)
    if document is None or document.candidate_id != candidate.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")

    document.approval_status = payload.approval_status
    db.commit()
    db.refresh(document)
    record_audit_event(
        db,
        application_id=document.application_id,
        agent_name="Approval Gate",
        action="document_approval_updated",
        input_source=f"document:{document.id}",
        decision=f"Document marked {payload.approval_status.value}",
        user_approved=payload.approval_status.value == "approved",
    )
    return document
