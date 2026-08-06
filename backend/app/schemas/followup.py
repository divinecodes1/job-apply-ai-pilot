from pydantic import BaseModel

from app.models.enums import ApplicationStage


class EmailScanRequest(BaseModel):
    application_id: int
    email_text: str


class EmailScanResponse(BaseModel):
    application_id: int
    detected_stage: ApplicationStage
    confidence: float
    reasons: list[str]


class FollowUpDraftRequest(BaseModel):
    application_id: int
    tone: str = "professional"


class FollowUpDraftResponse(BaseModel):
    application_id: int
    subject: str
    body: str
    requires_review: bool = True
