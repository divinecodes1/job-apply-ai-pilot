"""Rule-based baseline for the Job Parser Agent.

Extracts structured fields from a raw (EN/DE) job-description paste:
employment type, required/preferred skills, language requirements, and
weekly hours. This is a deterministic first pass so Phase 1 works without
an LLM key configured; an LLM-backed extraction pass can later populate the
same `raw_parse` shape with higher recall and override low-confidence fields.
"""

import re

from app.models.enums import EmploymentType

SKILLS_TAXONOMY = [
    "python", "java", "javascript", "typescript", "golang", "rust", "c++", "c#",
    "kubernetes", "docker", "terraform", "ansible", "ci/cd", "linux", "git",
    "aws", "azure", "gcp", "cloud",
    "react", "react native", "next.js", "node.js", "vue", "angular",
    "rest api", "graphql", "microservices",
    "sql", "postgresql", "mongodb", "redis",
    "machine learning", "deep learning", "tensorflow", "pytorch", "llm", "nlp",
    "mlops", "data engineering", "spark", "kafka", "airflow", "etl",
    "iot", "edge ai", "embedded systems", "embedded software",
  "automotive software", "autosar", "can bus",
    "prometheus", "grafana", "observability", "devops", "platform engineering",
    "iam", "identity and access management", "cybersecurity", "security",
    "agile", "scrum",
]

_MANDATORY_MARKERS = ["must", "required", "zwingend", "erforderlich", "voraussetzung", "muss"]
_PREFERRED_MARKERS = [
    "preferred", "nice to have", "plus", "von vorteil", "wünschenswert", "vorteilhaft", "bonus",
]
_PREFERRED_SECTION_MARKERS = [
    "nice to have", "von vorteil", "wünschenswert", "preferred qualifications", "bonus points",
]

_LANGUAGE_NAMES = {
    "german": "German", "deutsch": "German",
    "english": "English", "englisch": "English",
}
_LEVEL_PATTERN = r"(A1|A2|B1|B2|C1|C2|native|fluent|fließend|verhandlungssicher|muttersprache)"

_HOURS_PATTERN = re.compile(
    r"(\d{1,2})\s*(?:-\s*\d{1,2})?\s*(?:h/week|hours?(?:\s*/\s*week)?|std\.?|stunden)",
    re.IGNORECASE,
)


def extract_employment_type(text: str) -> EmploymentType:
    lowered = text.lower()
    if "werkstudent" in lowered or "working student" in lowered:
        return EmploymentType.WERKSTUDENT
    if "freelance" in lowered or "freelancer" in lowered:
        return EmploymentType.FREELANCE
    if "praktikum" in lowered or "internship" in lowered or "intern " in lowered:
        return EmploymentType.INTERNSHIP
    if "remote" in lowered and ("part-time" in lowered or "part time" in lowered or "student" in lowered):
        return EmploymentType.REMOTE_PART_TIME
    if "vollzeit" in lowered or "full-time" in lowered or "full time" in lowered:
        return EmploymentType.FULL_TIME
    return EmploymentType.UNCLASSIFIED


def extract_weekly_hours(text: str) -> str | None:
    match = _HOURS_PATTERN.search(text)
    return match.group(0).strip() if match else None


def extract_language_requirements(text: str) -> list[dict]:
    requirements: list[dict] = []
    seen_languages: set[str] = set()
    for raw_name, canonical in _LANGUAGE_NAMES.items():
        if canonical in seen_languages:
            continue
        pattern = re.compile(rf"\b{re.escape(raw_name)}\b(?:[^.\n]{{0,25}}?){_LEVEL_PATTERN}", re.IGNORECASE)
        match = pattern.search(text)
        if not match:
            continue
        level = match.group(1).upper() if len(match.group(1)) <= 2 else match.group(1).title()
        context = text[max(0, match.start() - 30): match.end() + 30].lower()
        mandatory = not any(marker in context for marker in _PREFERRED_MARKERS)
        if any(marker in context for marker in _MANDATORY_MARKERS):
            mandatory = True
        requirements.append({"language": canonical, "level": level, "mandatory": mandatory})
        seen_languages.add(canonical)
    return requirements


def extract_skills(text: str) -> tuple[list[str], list[str]]:
    lowered = text.lower()
    split_index = len(lowered)
    for marker in _PREFERRED_SECTION_MARKERS:
        idx = lowered.find(marker)
        if idx != -1:
            split_index = min(split_index, idx)

    required_text, preferred_text = lowered[:split_index], lowered[split_index:]
    required = [skill for skill in SKILLS_TAXONOMY if re.search(rf"\b{re.escape(skill)}\b", required_text)]
    preferred = [
        skill for skill in SKILLS_TAXONOMY
        if skill not in required and re.search(rf"\b{re.escape(skill)}\b", preferred_text)
    ]
    return required, preferred


def parse_job_description(text: str) -> dict:
    required_skills, preferred_skills = extract_skills(text)
    return {
        "employment_type": extract_employment_type(text),
        "required_skills": required_skills,
        "preferred_skills": preferred_skills,
        "language_requirements": extract_language_requirements(text),
        "weekly_hours": extract_weekly_hours(text),
    }
