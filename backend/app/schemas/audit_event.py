from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AuditEventRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    application_id: int | None
    agent_name: str
    action: str
    input_source: str | None
    decision: str
    user_approved: bool | None
    screenshot_path: str | None
    submission_result: dict
    created_at: datetime
    updated_at: datetime
