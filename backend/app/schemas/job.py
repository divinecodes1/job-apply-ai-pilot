from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import EmploymentType, JobStatus, SourceTier
from app.schemas.match_report import MatchReportRead


class JobCreate(BaseModel):
    """Manual job import: paste a URL and/or the raw description text.
    Phase 1 supports manual input; Phase 3 adds automated discovery adapters.
    """

    source: str = "manual"
    source_tier: SourceTier = SourceTier.MANUAL
    discovered_url: str | None = None
    original_url: str | None = None
    company: str | None = None
    title: str | None = None
    description: str
    location: str | None = None


class JobRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source: str
    source_tier: SourceTier
    external_id: str | None
    discovered_url: str | None
    original_url: str | None
    company: str
    title: str
    description: str
    location: str | None
    employment_type: EmploymentType
    language_requirements: list
    required_skills: list
    preferred_skills: list
    weekly_hours: str | None
    published_at: datetime | None
    application_deadline: datetime | None
    status: JobStatus
    created_at: datetime


class JobIngestResponse(BaseModel):
    job: JobRead
    is_duplicate: bool
    duplicate_of_job_id: int | None
    match_report: MatchReportRead | None
