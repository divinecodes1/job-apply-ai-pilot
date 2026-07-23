"""Duplicate Detection Agent: catches the same role reposted across portals.

Exact matches on original URL or (source, external_id) are authoritative.
Otherwise falls back to fuzzy similarity on company + title + location,
since the same role is frequently reposted with minor text differences.
"""

from difflib import SequenceMatcher

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.job import Job

FUZZY_MATCH_THRESHOLD = 0.85


def _similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a.strip().lower(), b.strip().lower()).ratio()


def find_duplicate(db: Session, candidate_job: Job) -> Job | None:
    if candidate_job.original_url:
        exact = db.scalar(
            select(Job).where(Job.original_url == candidate_job.original_url, Job.id != candidate_job.id)
        )
        if exact:
            return exact

    if candidate_job.external_id:
        exact = db.scalar(
            select(Job).where(
                Job.source == candidate_job.source,
                Job.external_id == candidate_job.external_id,
                Job.id != candidate_job.id,
            )
        )
        if exact:
            return exact

    candidates = db.scalars(select(Job).where(Job.id != candidate_job.id)).all()
    fingerprint = f"{candidate_job.company} {candidate_job.title} {candidate_job.location or ''}"
    for other in candidates:
        other_fingerprint = f"{other.company} {other.title} {other.location or ''}"
        if _similarity(fingerprint, other_fingerprint) >= FUZZY_MATCH_THRESHOLD:
            return other
    return None
