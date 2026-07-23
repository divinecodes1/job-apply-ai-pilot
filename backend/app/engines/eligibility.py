"""Deterministic eligibility rule engine (README section 8).

Legal/eligibility decisions are rule-based on purpose - never left to an LLM.
Every check either passes silently, rejects with a reason, or routes the job
to manual review with a reason. The overall decision is the strictest one:
any rejection wins over any manual-review, which wins over eligible.
"""

from dataclasses import dataclass, field

from app.models.candidate import Candidate
from app.models.enums import EligibilityDecision, EmploymentType, JobStatus
from app.models.job import Job

# Rough proficiency ordering for CEFR-style levels plus common free-text values.
_LEVEL_RANK = {"a1": 1, "a2": 2, "b1": 3, "b2": 4, "c1": 5, "c2": 6, "native": 7, "fluent": 6}


def _level_rank(level: str | None) -> int | None:
    if not level:
        return None
    return _LEVEL_RANK.get(level.strip().lower())


@dataclass
class EligibilityResult:
    decision: EligibilityDecision
    reasons: list[str] = field(default_factory=list)


def _check_job_status(job: Job, candidate: Candidate) -> tuple[EligibilityDecision, str] | None:
    if job.status == JobStatus.CLOSED:
        return EligibilityDecision.REJECTED, "Rejected: Application no longer active"
    return None


def _check_employment_type(job: Job, candidate: Candidate) -> tuple[EligibilityDecision, str] | None:
    if job.employment_type == EmploymentType.FULL_TIME:
        if EmploymentType.FULL_TIME.value not in (candidate.target_job_categories or []):
            return EligibilityDecision.REJECTED, "Rejected: Full-time position only"
    if job.employment_type == EmploymentType.SHIFT_BASED:
        return EligibilityDecision.MANUAL_REVIEW, "Shift-based role - route to Shift-Work mode, not the core pipeline"
    return None


def _check_language_requirements(job: Job, candidate: Candidate) -> tuple[EligibilityDecision, str] | None:
    candidate_levels = {
        str(entry.get("language", "")).strip().lower(): _level_rank(entry.get("level"))
        for entry in (candidate.languages or [])
    }

    worst: tuple[EligibilityDecision, str] | None = None
    for req in job.language_requirements or []:
        language = str(req.get("language", "")).strip()
        required_level = _level_rank(req.get("level"))
        mandatory = bool(req.get("mandatory", True))
        candidate_level = candidate_levels.get(language.lower())

        if required_level is None:
            continue

        if candidate_level is None:
            outcome = (
                EligibilityDecision.REJECTED
                if mandatory
                else EligibilityDecision.MANUAL_REVIEW
            )
            reason = (
                f"Rejected: {language} {req.get('level')} mandatory"
                if mandatory
                else f"{language} {req.get('level')} preferred but not confirmed - manual review"
            )
        elif candidate_level < required_level:
            gap = required_level - candidate_level
            if mandatory and gap >= 2:
                outcome, reason = EligibilityDecision.REJECTED, f"Rejected: {language} {req.get('level')} mandatory"
            else:
                outcome, reason = (
                    EligibilityDecision.MANUAL_REVIEW,
                    f"{language} level below stated requirement - manual review",
                )
        else:
            continue

        if outcome == EligibilityDecision.REJECTED:
            return outcome, reason
        worst = worst or (outcome, reason)

    return worst


def _check_location(job: Job, candidate: Candidate) -> tuple[EligibilityDecision, str] | None:
    if job.employment_type == EmploymentType.REMOTE_PART_TIME:
        germany_ok = job.raw_parse.get("germany_employment_compatible")
        if germany_ok is False:
            return EligibilityDecision.REJECTED, "Rejected: Position restricted to another country"
        if germany_ok is None:
            return (
                EligibilityDecision.MANUAL_REVIEW,
                "Remote employer's ability to legally employ from Germany is unconfirmed",
            )
        return None

    if not job.location:
        return EligibilityDecision.MANUAL_REVIEW, "Job location not specified - manual review"

    preferred = [loc.strip().lower() for loc in (candidate.preferred_locations or [])]
    if preferred and job.location.strip().lower() not in preferred:
        if candidate.relocation_willingness:
            return (
                EligibilityDecision.MANUAL_REVIEW,
                f"{job.location} is outside stated preferences but candidate is open to relocation",
            )
        return EligibilityDecision.REJECTED, "Rejected: Position restricted to another country"
    return None


def _check_weekly_hours(job: Job, candidate: Candidate) -> tuple[EligibilityDecision, str] | None:
    if not job.weekly_hours or candidate.weekly_availability_hours is None:
        return None
    digits = "".join(ch if ch.isdigit() else " " for ch in job.weekly_hours).split()
    if not digits:
        return EligibilityDecision.MANUAL_REVIEW, "Working hours are unclear - manual review"
    required_hours = int(digits[0])
    if required_hours > candidate.weekly_availability_hours:
        return (
            EligibilityDecision.REJECTED,
            f"Rejected: Requires {required_hours}h/week, candidate available for "
            f"{candidate.weekly_availability_hours}h/week",
        )
    return None


def _check_degree_field(job: Job, candidate: Candidate) -> tuple[EligibilityDecision, str] | None:
    required_field = job.raw_parse.get("required_degree_field")
    if not required_field:
        return None
    candidate_fields = {
        str(edu.get("field", "")).strip().lower() for edu in (candidate.education or [])
    }
    required = str(required_field).strip().lower()
    if required in candidate_fields:
        return None
    related_fields = {str(f).strip().lower() for f in job.raw_parse.get("related_degree_fields", [])}
    if related_fields & candidate_fields:
        return (
            EligibilityDecision.MANUAL_REVIEW,
            "Degree requirement is closely related but not identical - manual review",
        )
    return EligibilityDecision.REJECTED, "Rejected: Mandatory degree field does not match"


def _check_seniority(job: Job, candidate: Candidate) -> tuple[EligibilityDecision, str] | None:
    if job.raw_parse.get("seniority_level") == "senior_leadership":
        return EligibilityDecision.REJECTED, "Rejected: Senior leadership experience required"
    return None


def _check_compensation(job: Job, candidate: Candidate) -> tuple[EligibilityDecision, str] | None:
    if job.raw_parse.get("unpaid") or job.raw_parse.get("commission_only"):
        return EligibilityDecision.REJECTED, "Rejected: Unpaid or commission-only opportunity"
    return None


def _check_role_category(job: Job, candidate: Candidate) -> tuple[EligibilityDecision, str] | None:
    targets = candidate.target_job_categories or []
    if targets and job.employment_type.value not in targets:
        return (
            EligibilityDecision.MANUAL_REVIEW,
            f"{job.employment_type.value} is outside the active search configuration",
        )
    return None


_CHECKS = [
    _check_job_status,
    _check_employment_type,
    _check_language_requirements,
    _check_location,
    _check_weekly_hours,
    _check_degree_field,
    _check_seniority,
    _check_compensation,
    _check_role_category,
]


def evaluate_eligibility(job: Job, candidate: Candidate, already_applied: bool = False) -> EligibilityResult:
    if already_applied:
        return EligibilityResult(EligibilityDecision.REJECTED, ["Rejected: Position already submitted"])

    reasons: list[str] = []
    worst_decision = EligibilityDecision.ELIGIBLE

    for check in _CHECKS:
        result = check(job, candidate)
        if result is None:
            continue
        decision, reason = result
        reasons.append(reason)
        if decision == EligibilityDecision.REJECTED:
            worst_decision = EligibilityDecision.REJECTED
        elif decision == EligibilityDecision.MANUAL_REVIEW and worst_decision != EligibilityDecision.REJECTED:
            worst_decision = EligibilityDecision.MANUAL_REVIEW

    return EligibilityResult(worst_decision, reasons)
