"""Transparent match-scoring engine (README section 9).

Two weight profiles - German Werkstudent roles and remote roles - each
scored 0-100 across weighted criteria. A score is never returned without
its explanation: strong matches, transferable skills, and missing/uncertain
requirements.
"""

from dataclasses import dataclass, field

from app.models.candidate import Candidate
from app.models.enums import EmploymentType
from app.models.job import Job

WERKSTUDENT_WEIGHTS = {
    "required_technical_skills": 0.30,
    "professional_experience": 0.20,
    "projects_and_domain_knowledge": 0.15,
    "education_relevance": 0.10,
    "cloud_devops_relevance": 0.10,
    "ai_fullstack_relevance": 0.10,
    "location_and_availability": 0.05,
}

REMOTE_WEIGHTS = {
    "technology_match": 0.30,
    "part_time_student_compatibility": 0.25,
    "germany_employment_compatibility": 0.15,
    "english_language_suitability": 0.10,
    "remote_work_compatibility": 0.10,
    "experience_level_match": 0.10,
}

_CLOUD_DEVOPS_KEYWORDS = {
    "kubernetes", "docker", "terraform", "ci/cd", "devops", "aws", "azure", "gcp",
    "prometheus", "grafana", "iam", "platform engineering",
}
_AI_FULLSTACK_KEYWORDS = {
    "python", "react", "typescript", "machine learning", "ai", "llm", "rest api",
    "node", "next.js", "pytorch", "tensorflow",
}


@dataclass
class ScoreResult:
    total_score: float
    breakdown: dict[str, float]
    strong_matches: list[str] = field(default_factory=list)
    transferable_skills: list[str] = field(default_factory=list)
    missing_skills: list[str] = field(default_factory=list)
    explanation: str = ""


def _normalize(items: list[str]) -> set[str]:
    return {str(item).strip().lower() for item in items if str(item).strip()}


def _skill_overlap_ratio(required: set[str], candidate: set[str]) -> tuple[float, set[str], set[str]]:
    if not required:
        return 1.0, set(), set()
    matched = required & candidate
    missing = required - candidate
    return len(matched) / len(required), matched, missing


def _keyword_relevance(candidate_skills: set[str], keywords: set[str]) -> float:
    if not keywords:
        return 0.0
    hits = candidate_skills & keywords
    return min(len(hits) / max(len(keywords) * 0.3, 1), 1.0)


def score_werkstudent(job: Job, candidate: Candidate) -> ScoreResult:
    required = _normalize(job.required_skills)
    preferred = _normalize(job.preferred_skills)
    candidate_skills = _normalize([s.get("name", s) if isinstance(s, dict) else s for s in candidate.skills])

    skill_ratio, matched, missing = _skill_overlap_ratio(required, candidate_skills)
    preferred_ratio, pref_matched, _ = _skill_overlap_ratio(preferred, candidate_skills)

    experience_score = 1.0 if candidate.experience else 0.3
    projects_score = min(len(candidate.projects) / 3, 1.0) if candidate.projects else 0.0
    education_score = 1.0 if candidate.education else 0.0
    cloud_devops_score = _keyword_relevance(candidate_skills, _CLOUD_DEVOPS_KEYWORDS)
    ai_fullstack_score = _keyword_relevance(candidate_skills, _AI_FULLSTACK_KEYWORDS)

    location_score = 1.0
    if job.location and candidate.preferred_locations:
        location_score = 1.0 if job.location.strip().lower() in _normalize(candidate.preferred_locations) else 0.5

    breakdown = {
        "required_technical_skills": skill_ratio * 100 * WERKSTUDENT_WEIGHTS["required_technical_skills"],
        "professional_experience": experience_score * 100 * WERKSTUDENT_WEIGHTS["professional_experience"],
        "projects_and_domain_knowledge": projects_score * 100 * WERKSTUDENT_WEIGHTS["projects_and_domain_knowledge"],
        "education_relevance": education_score * 100 * WERKSTUDENT_WEIGHTS["education_relevance"],
        "cloud_devops_relevance": cloud_devops_score * 100 * WERKSTUDENT_WEIGHTS["cloud_devops_relevance"],
        "ai_fullstack_relevance": ai_fullstack_score * 100 * WERKSTUDENT_WEIGHTS["ai_fullstack_relevance"],
        "location_and_availability": location_score * 100 * WERKSTUDENT_WEIGHTS["location_and_availability"],
    }
    breakdown = {k: round(v, 1) for k, v in breakdown.items()}
    total = round(sum(breakdown.values()), 1)

    strong = sorted(matched | pref_matched)
    transferable = sorted(candidate_skills & (_CLOUD_DEVOPS_KEYWORDS | _AI_FULLSTACK_KEYWORDS) - required)

    return ScoreResult(
        total_score=total,
        breakdown=breakdown,
        strong_matches=strong,
        transferable_skills=transferable,
        missing_skills=sorted(missing),
        explanation=_explain(total, strong, transferable, sorted(missing)),
    )


def score_remote(job: Job, candidate: Candidate) -> ScoreResult:
    required = _normalize(job.required_skills)
    candidate_skills = _normalize([s.get("name", s) if isinstance(s, dict) else s for s in candidate.skills])
    skill_ratio, matched, missing = _skill_overlap_ratio(required, candidate_skills)

    student_compat = 1.0 if candidate.weekly_availability_hours else 0.4
    germany_compat = 1.0 if job.raw_parse.get("germany_employment_compatible") else 0.3
    english_levels = {
        str(entry.get("language", "")).strip().lower(): entry.get("level")
        for entry in (candidate.languages or [])
    }
    english_score = 1.0 if str(english_levels.get("english", "")).upper() in {"C1", "C2", "NATIVE", "FLUENT"} else 0.5
    remote_compat = 1.0 if (candidate.remote_preference or "").lower() in {"remote", "any"} else 0.5
    experience_score = 1.0 if candidate.experience else 0.3

    breakdown = {
        "technology_match": skill_ratio * 100 * REMOTE_WEIGHTS["technology_match"],
        "part_time_student_compatibility": student_compat * 100 * REMOTE_WEIGHTS["part_time_student_compatibility"],
        "germany_employment_compatibility": germany_compat * 100 * REMOTE_WEIGHTS["germany_employment_compatibility"],
        "english_language_suitability": english_score * 100 * REMOTE_WEIGHTS["english_language_suitability"],
        "remote_work_compatibility": remote_compat * 100 * REMOTE_WEIGHTS["remote_work_compatibility"],
        "experience_level_match": experience_score * 100 * REMOTE_WEIGHTS["experience_level_match"],
    }
    breakdown = {k: round(v, 1) for k, v in breakdown.items()}
    total = round(sum(breakdown.values()), 1)
    strong = sorted(matched)

    return ScoreResult(
        total_score=total,
        breakdown=breakdown,
        strong_matches=strong,
        transferable_skills=[],
        missing_skills=sorted(missing),
        explanation=_explain(total, strong, [], sorted(missing)),
    )


def _explain(total: float, strong: list[str], transferable: list[str], missing: list[str]) -> str:
    lines = [f"Match score: {total:.0f}%", ""]
    if strong:
        lines.append("Strong matches")
        lines.extend(f"• {item}" for item in strong)
        lines.append("")
    if transferable:
        lines.append("Transferable experience")
        lines.extend(f"• {item}" for item in transferable)
        lines.append("")
    if missing:
        lines.append("Missing or uncertain")
        lines.extend(f"• {item}" for item in missing)
    return "\n".join(lines).strip()


def score_job(job: Job, candidate: Candidate) -> ScoreResult:
    if job.employment_type == EmploymentType.REMOTE_PART_TIME:
        return score_remote(job, candidate)
    return score_werkstudent(job, candidate)
