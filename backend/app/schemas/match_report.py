from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import EligibilityDecision


class MatchReportRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    job_id: int
    candidate_id: int
    total_score: float
    score_breakdown: dict
    strong_matches: list
    transferable_skills: list
    missing_skills: list
    eligibility_decision: EligibilityDecision
    eligibility_reasons: list
    explanation: str
    created_at: datetime
