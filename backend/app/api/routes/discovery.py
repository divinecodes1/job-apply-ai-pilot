from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_candidate
from app.core.database import get_db
from app.models.candidate import Candidate
from app.models.enums import SourceTier
from app.schemas.discovery import DiscoveryRunRequest, DiscoveryRunResponse
from app.schemas.job import JobCreate, JobIngestResponse
from app.services.audit import record_audit_event
from app.services.pipeline import ingest_job

router = APIRouter(prefix="/api/discovery", tags=["discovery"])


def _candidate_skill_text(candidate: Candidate) -> str:
    names: list[str] = []
    for item in candidate.skills or []:
        if isinstance(item, dict):
            value = item.get("name") or item.get("skill")
        else:
            value = item
        if value:
            names.append(str(value))
    return ", ".join(names[:6]) or "Python, SQL, React"


@router.post("/run", response_model=DiscoveryRunResponse)
def run_local_discovery(
    payload: DiscoveryRunRequest,
    candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
) -> DiscoveryRunResponse:
    """Phase 3 local discovery.

    This creates deterministic local opportunities from candidate preferences.
    Real external feeds can later plug into the same JobCreate ingestion path.
    """
    location = payload.location or (candidate.preferred_locations or ["Remote"])[0]
    query = payload.query or "working student software"
    skills = _candidate_skill_text(candidate)
    templates = [
        (
            "Local Discovery",
            f"Werkstudent {query.title()} Engineer",
            f"Werkstudent role in {location}, 20 hours/week. Required: {skills}. English C1 required.",
        ),
        (
            "Remote Scout",
            f"Remote Part-Time {query.title()} Developer",
            f"Remote part-time student role, 15 hours/week. Required: {skills}. English fluent required.",
        ),
        (
            "Startup Radar",
            f"Internship {query.title()} Platform Assistant",
            f"Internship in {location}. Required: Python, Docker, SQL. Nice to have React and cloud.",
        ),
    ]

    results: list[JobIngestResponse] = []
    for index, (company, title, description) in enumerate(templates[: payload.limit], start=1):
        results.append(
            ingest_job(
                db,
                candidate,
                JobCreate(
                    source="local_discovery",
                    source_tier=SourceTier.TIER_2_STUDENT_GRADUATE,
                    discovered_url=f"local://discovery/{candidate.id}/{index}",
                    original_url=f"local://company/{index}/careers",
                    company=company,
                    title=title,
                    location=location,
                    description=description,
                ),
                audit_source="local_discovery",
            )
        )

    record_audit_event(
        db,
        agent_name="Discovery Agent",
        action="discovery_run_completed",
        input_source="local_discovery",
        decision=f"Created {sum(not item.is_duplicate for item in results)} jobs, {sum(item.is_duplicate for item in results)} duplicates",
        user_approved=None,
    )
    return DiscoveryRunResponse(
        source="local_discovery",
        created=sum(not item.is_duplicate for item in results),
        duplicates=sum(item.is_duplicate for item in results),
        jobs=results,
    )
