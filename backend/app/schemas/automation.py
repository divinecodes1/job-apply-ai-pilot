from pydantic import BaseModel

from app.models.enums import ApplicationStage


class AutomationPrepareRequest(BaseModel):
    application_id: int


class FormFieldMapping(BaseModel):
    field_label: str
    value: str
    source: str
    requires_review: bool = False


class AutomationPackage(BaseModel):
    application_id: int
    stage: ApplicationStage
    portal_url: str | None
    automation_level: str
    field_mappings: list[FormFieldMapping]
    upload_document_ids: list[int]
    stop_conditions: list[str]
    manual_takeover_required: bool
    submission_allowed: bool
