from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_candidate
from app.core.database import get_db
from app.models.application import Application
from app.models.candidate import Candidate
from app.schemas.screening import ScreeningAnswer, ScreeningAnswerRequest, ScreeningAnswerResponse
from app.services.audit import record_audit_event

router = APIRouter(prefix="/api/screening-answers", tags=["screening answers"])


def _answer_question(candidate: Candidate, question: str) -> ScreeningAnswer:
    lowered = question.lower()
    if "available" in lowered or "hours" in lowered:
        value = (
            f"I am available for {candidate.weekly_availability_hours} hours per week."
            if candidate.weekly_availability_hours
            else "My weekly availability needs manual confirmation before submission."
        )
        return ScreeningAnswer(
            question=question,
            answer=value,
            source="candidate.weekly_availability_hours",
            requires_review=True,
        )
    if "authorization" in lowered or "work permit" in lowered or "visa" in lowered:
        return ScreeningAnswer(
            question=question,
            answer=str(candidate.work_authorization or "Work authorization must be reviewed manually."),
            source="candidate.work_authorization",
            requires_review=True,
        )
    if "salary" in lowered:
        return ScreeningAnswer(
            question=question,
            answer=candidate.salary_expectation or "Salary expectations require manual review.",
            source="candidate.salary_expectation",
            requires_review=True,
        )
    if "skill" in lowered or "experience" in lowered:
        skills = [
            str(item.get("name") or item.get("skill")) if isinstance(item, dict) else str(item)
            for item in (candidate.skills or [])
        ]
        return ScreeningAnswer(
            question=question,
            answer=f"My relevant skills include {', '.join(skills[:8])}." if skills else "Relevant skills need review.",
            source="candidate.skills",
            requires_review=True,
        )
    return ScreeningAnswer(
        question=question,
        answer="This answer requires manual review because no approved reusable fact matched the question.",
        source="manual_review",
        requires_review=True,
    )


@router.post("/generate", response_model=ScreeningAnswerResponse)
def generate_screening_answers(
    payload: ScreeningAnswerRequest,
    candidate: Candidate = Depends(get_current_candidate),
    db: Session = Depends(get_db),
) -> ScreeningAnswerResponse:
    application = db.get(Application, payload.application_id)
    if application is None or application.candidate_id != candidate.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")

    answers = [_answer_question(candidate, question) for question in payload.questions]
    application.screening_answers = {answer.question: answer.model_dump() for answer in answers}
    db.commit()
    db.refresh(application)
    record_audit_event(
        db,
        application_id=application.id,
        agent_name="Screening Answer Agent",
        action="screening_answers_generated",
        input_source=f"application:{application.id}",
        decision=f"Generated {len(answers)} answers; all require human review",
        user_approved=False,
    )
    return ScreeningAnswerResponse(application_id=application.id, answers=answers)
