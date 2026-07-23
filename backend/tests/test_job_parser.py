from app.engines.job_parser import (
    extract_employment_type,
    extract_language_requirements,
    extract_skills,
    extract_weekly_hours,
    parse_job_description,
)
from app.models.enums import EmploymentType

WERKSTUDENT_JOB_DE_EN = """
Werkstudent (m/w/d) Cloud & DevOps Engineering

We are looking for a Working Student to support our platform team 20 hours/week.
Required: Python, Kubernetes, Docker, Terraform, CI/CD experience.
German B2 required, English C1 required.

Nice to have: Grafana, Prometheus, IAM
"""

REMOTE_JOB = """
Remote Part-Time Backend Developer (student-friendly)
Fully remote position, 15 hours/week. English C1 required.
Must have: Node.js, REST API, PostgreSQL.
"""


def test_extract_employment_type_werkstudent():
    assert extract_employment_type(WERKSTUDENT_JOB_DE_EN) == EmploymentType.WERKSTUDENT


def test_extract_employment_type_remote_part_time():
    assert extract_employment_type(REMOTE_JOB) == EmploymentType.REMOTE_PART_TIME


def test_extract_weekly_hours():
    assert extract_weekly_hours(WERKSTUDENT_JOB_DE_EN) == "20 hours/week"


def test_extract_language_requirements():
    reqs = extract_language_requirements(WERKSTUDENT_JOB_DE_EN)
    languages = {r["language"]: r for r in reqs}
    assert languages["German"]["level"] == "B2"
    assert languages["German"]["mandatory"] is True
    assert languages["English"]["level"] == "C1"


def test_extract_skills_splits_required_and_preferred():
    required, preferred = extract_skills(WERKSTUDENT_JOB_DE_EN)
    assert "python" in required
    assert "kubernetes" in required
    assert "grafana" in preferred
    assert "grafana" not in required


def test_parse_job_description_full_pipeline():
    parsed = parse_job_description(REMOTE_JOB)
    assert parsed["employment_type"] == EmploymentType.REMOTE_PART_TIME
    assert "node.js" in parsed["required_skills"]
    assert parsed["weekly_hours"] == "15 hours/week"
