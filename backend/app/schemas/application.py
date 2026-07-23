from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import ApplicationStage


class ApplicationCreate(BaseModel):
    job_id: int


class ApplicationStageUpdate(BaseModel):
    stage: ApplicationStage
    notes: str | None = None


class ApplicationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    job_id: int
    candidate_id: int
    match_report_id: int | None
    stage: ApplicationStage
    submitted_document_ids: list
    screening_answers: dict
    submitted_at: datetime | None
    recruiter_name: str | None
    recruiter_email: str | None
    follow_up_date: datetime | None
    notes: str
    outcome: str | None
    created_at: datetime
    updated_at: datetime
