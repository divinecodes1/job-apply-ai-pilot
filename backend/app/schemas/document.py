from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import ApprovalStatus, DocumentType, ResumeVariant


class DocumentGenerateRequest(BaseModel):
    job_id: int
    application_id: int | None = None
    doc_type: DocumentType
    master_variant: ResumeVariant | None = None


class DocumentApprovalUpdate(BaseModel):
    approval_status: ApprovalStatus


class DocumentVersionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    candidate_id: int
    job_id: int | None
    application_id: int | None
    doc_type: DocumentType
    master_variant: ResumeVariant | None
    file_path: str
    generated_at: datetime
    approval_status: ApprovalStatus
    created_at: datetime
    updated_at: datetime


class DocumentContentRead(BaseModel):
    id: int
    file_path: str
    content: str
