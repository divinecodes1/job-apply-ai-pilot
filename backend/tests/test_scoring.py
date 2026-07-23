from app.engines.scoring import score_job
from app.models.candidate import Candidate
from app.models.enums import EmploymentType
from app.models.job import Job


def make_job(**overrides) -> Job:
    defaults = dict(
        source="manual",
        company="Acme GmbH",
        title="Working Student Cloud Engineer",
        description="",
        location="Berlin",
        employment_type=EmploymentType.WERKSTUDENT,
        language_requirements=[],
        required_skills=["python", "kubernetes", "azure"],
        preferred_skills=["ci/cd"],
        weekly_hours="20 hours/week",
        raw_parse={},
    )
    defaults.update(overrides)
    return Job(**defaults)


def make_candidate(**overrides) -> Candidate:
    defaults = dict(
        user_id=1,
        full_name="Test Candidate",
        education=[{"field": "computer science"}],
        experience=[{"title": "Backend Intern"}],
        skills=["python", "kubernetes", "azure", "ci/cd", "react native"],
        projects=[{"name": "p1"}, {"name": "p2"}],
        certifications=[],
        languages=[{"language": "English", "level": "C1"}],
        work_authorization={},
        preferred_locations=["Berlin"],
    )
    defaults.update(overrides)
    return Candidate(**defaults)


def test_score_never_returned_without_explanation():
    result = score_job(make_job(), make_candidate())
    assert result.explanation
    assert f"Match score: {result.total_score:.0f}%" in result.explanation


def test_full_skill_overlap_scores_high():
    result = score_job(make_job(), make_candidate())
    assert result.total_score >= 75
    assert "python" in result.strong_matches
    assert "kubernetes" in result.strong_matches
    assert result.missing_skills == []


def test_missing_skills_reduce_score_and_are_reported():
    job = make_job(required_skills=["python", "rust", "golang"])
    candidate = make_candidate(skills=["python"])
    result = score_job(job, candidate)
    assert "rust" in result.missing_skills
    assert "golang" in result.missing_skills
    assert result.total_score < 100


def test_remote_scoring_profile_used_for_remote_jobs():
    job = make_job(employment_type=EmploymentType.REMOTE_PART_TIME, raw_parse={"germany_employment_compatible": True})
    candidate = make_candidate(weekly_availability_hours=20, remote_preference="remote")
    result = score_job(job, candidate)
    assert set(result.breakdown.keys()) == {
        "technology_match",
        "part_time_student_compatibility",
        "germany_employment_compatibility",
        "english_language_suitability",
        "remote_work_compatibility",
        "experience_level_match",
    }


def test_score_breakdown_weights_sum_to_total():
    result = score_job(make_job(), make_candidate())
    assert round(sum(result.breakdown.values()), 1) == result.total_score
