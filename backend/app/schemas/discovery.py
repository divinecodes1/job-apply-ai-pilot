from pydantic import BaseModel, Field

from app.schemas.job import JobIngestResponse


class DiscoveryRunRequest(BaseModel):
    query: str | None = None
    location: str | None = None
    limit: int = Field(default=3, ge=1, le=10)


class DiscoveryRunResponse(BaseModel):
    source: str
    created: int
    duplicates: int
    jobs: list[JobIngestResponse]
