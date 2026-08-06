from pathlib import Path

from app.core.config import get_settings
from app.models.candidate import Candidate
from app.models.enums import DocumentType, ResumeVariant
from app.models.job import Job
from app.models.match_report import MatchReport


def _safe_part(value: str) -> str:
    return "".join(ch.lower() if ch.isalnum() else "-" for ch in value).strip("-") or "draft"


def _skill_names(skills: list) -> list[str]:
    names: list[str] = []
    for item in skills or []:
        if isinstance(item, dict):
            name = item.get("name") or item.get("skill")
        else:
            name = item
        if name:
            names.append(str(name))
    return names


def _format_list(items: list[str]) -> str:
    if not items:
        return "- To be completed during review"
    return "\n".join(f"- {item}" for item in items)


def _latest_title(items: list) -> str:
    if not items:
        return "Relevant project and experience details pending"
    first = items[0]
    if isinstance(first, dict):
        return str(first.get("title") or first.get("name") or first)
    return str(first)


def render_document(
    *,
    candidate: Candidate,
    job: Job,
    match_report: MatchReport | None,
    doc_type: DocumentType,
    master_variant: ResumeVariant | None,
) -> str:
    skills = _skill_names(candidate.skills)
    matched = match_report.strong_matches if match_report else []
    missing = match_report.missing_skills if match_report else []
    score_line = f"{match_report.total_score:.0f}% match" if match_report else "Match report pending"

    if doc_type == DocumentType.RESUME:
        return f"""# {candidate.full_name}

{candidate.headline or "Candidate profile"}

## Target Role
- {job.title} at {job.company}
- Variant: {(master_variant or ResumeVariant.FULL_STACK_AI).value.replace("_", " ")}
- Score: {score_line}

## Relevant Skills
{_format_list(skills)}

## Strong Matches For This Role
{_format_list([str(item) for item in matched])}

## Recent Experience
- {_latest_title(candidate.experience)}

## Projects
{_format_list([_latest_title([project]) for project in (candidate.projects or [])])}

## Review Notes
{_format_list([f"Confirm or strengthen: {item}" for item in missing])}
"""

    return f"""# Cover Letter Draft

Dear {job.company} hiring team,

I am applying for the {job.title} role. My background in {", ".join(skills[:5]) or "software engineering"} aligns with the role requirements, especially around {", ".join([str(item) for item in matched[:4]]) or "the responsibilities described in the posting"}.

I am particularly interested in this opportunity because it fits my current target profile: {candidate.headline or "technology-focused working student and part-time roles"}. I can currently contribute {candidate.weekly_availability_hours or "part-time"} hours per week and prefer {", ".join(candidate.preferred_locations or ["remote or hybrid-compatible roles"])}.

Before submission, I would review the following gaps or uncertain items:

{_format_list([str(item) for item in missing])}

Sincerely,
{candidate.full_name}
"""


def write_document_file(
    *,
    candidate: Candidate,
    job: Job,
    content: str,
    doc_type: DocumentType,
) -> str:
    settings = get_settings()
    base_dir = Path(settings.storage_local_path) / "documents"
    base_dir.mkdir(parents=True, exist_ok=True)

    filename = f"{candidate.id}-{job.id}-{doc_type.value}-{_safe_part(job.company)}-{_safe_part(job.title)}.md"
    path = base_dir / filename
    path.write_text(content, encoding="utf-8")
    return str(path)
