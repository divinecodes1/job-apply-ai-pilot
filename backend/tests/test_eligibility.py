from app.engines.eligibility import evaluate_eligibility
from app.models.candidate import Candidate
from app.models.enums import EligibilityDecision, EmploymentType, JobStatus
from app.models.job import Job


def make_job(**overrides) -> Job:
    defaults = dict(
        source="manual",
        company="Acme GmbH",
        title="Working Student AI Engineer",
        description="",
        location="Berlin",
        employment_type=EmploymentType.WERKSTUDENT,
        language_requirements=[],
        required_skills=[],
        preferred_skills=[],
        weekly_hours="20 hours/week",
        status=JobStatus.OPEN,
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
        skills=["python", "kubernetes"],
        projects=[],
        certifications=[],
        languages=[{"language": "English", "level": "C1"}],
        work_authorization={},
        weekly_availability_hours=20,
        preferred_locations=["Berlin"],
        relocation_willingness=False,
        target_job_categories=[EmploymentType.WERKSTUDENT.value],
    )
    defaults.update(overrides)
    return Candidate(**defaults)


def test_eligible_role_passes():
    job = make_job()
    candidate = make_candidate()
    result = evaluate_eligibility(job, candidate)
    assert result.decision == EligibilityDecision.ELIGIBLE
    assert result.reasons == []


def test_closed_job_rejected():
    job = make_job(status=JobStatus.CLOSED)
    candidate = make_candidate()
    result = evaluate_eligibility(job, candidate)
    assert result.decision == EligibilityDecision.REJECTED
    assert any("no longer active" in r for r in result.reasons)


def test_full_time_only_rejected():
    job = make_job(employment_type=EmploymentType.FULL_TIME)
    candidate = make_candidate()
    result = evaluate_eligibility(job, candidate)
    assert result.decision == EligibilityDecision.REJECTED
    assert any("Full-time position only" in r for r in result.reasons)


def test_mandatory_german_c1_rejected():
    job = make_job(language_requirements=[{"language": "German", "level": "C1", "mandatory": True}])
    candidate = make_candidate(languages=[{"language": "English", "level": "C1"}])
    result = evaluate_eligibility(job, candidate)
    assert result.decision == EligibilityDecision.REJECTED
    assert any("German C1 mandatory" in r for r in result.reasons)


def test_preferred_german_b2_routes_to_manual_review():
    job = make_job(language_requirements=[{"language": "German", "level": "B2", "mandatory": False}])
    candidate = make_candidate(languages=[{"language": "English", "level": "C1"}])
    result = evaluate_eligibility(job, candidate)
    assert result.decision == EligibilityDecision.MANUAL_REVIEW


def test_location_outside_preferences_rejected_without_relocation():
    job = make_job(location="Munich")
    candidate = make_candidate(preferred_locations=["Berlin"], relocation_willingness=False)
    result = evaluate_eligibility(job, candidate)
    assert result.decision == EligibilityDecision.REJECTED


def test_location_outside_preferences_manual_review_with_relocation():
    job = make_job(location="Munich")
    candidate = make_candidate(preferred_locations=["Berlin"], relocation_willingness=True)
    result = evaluate_eligibility(job, candidate)
    assert result.decision == EligibilityDecision.MANUAL_REVIEW


def test_insufficient_weekly_hours_rejected():
    job = make_job(weekly_hours="30 hours/week")
    candidate = make_candidate(weekly_availability_hours=15)
    result = evaluate_eligibility(job, candidate)
    assert result.decision == EligibilityDecision.REJECTED


def test_already_applied_rejected():
    job = make_job()
    candidate = make_candidate()
    result = evaluate_eligibility(job, candidate, already_applied=True)
    assert result.decision == EligibilityDecision.REJECTED
    assert result.reasons == ["Rejected: Position already submitted"]


def test_remote_job_unconfirmed_germany_compatibility_manual_review():
    job = make_job(employment_type=EmploymentType.REMOTE_PART_TIME, location=None, raw_parse={})
    candidate = make_candidate(target_job_categories=[EmploymentType.REMOTE_PART_TIME.value])
    result = evaluate_eligibility(job, candidate)
    assert result.decision == EligibilityDecision.MANUAL_REVIEW


def test_remote_job_confirmed_incompatible_rejected():
    job = make_job(
        employment_type=EmploymentType.REMOTE_PART_TIME,
        location=None,
        raw_parse={"germany_employment_compatible": False},
    )
    candidate = make_candidate(target_job_categories=[EmploymentType.REMOTE_PART_TIME.value])
    result = evaluate_eligibility(job, candidate)
    assert result.decision == EligibilityDecision.REJECTED
