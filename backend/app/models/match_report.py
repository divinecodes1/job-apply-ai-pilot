from sqlalchemy import JSON, Enum, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.enums import EligibilityDecision
from app.models.mixins import TimestampMixin


class MatchReport(TimestampMixin, Base):
    __tablename__ = "match_reports"

    id: Mapped[int] = mapped_column(primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("jobs.id"), nullable=False)
    candidate_id: Mapped[int] = mapped_column(ForeignKey("candidates.id"), nullable=False)

    total_score: Mapped[float] = mapped_column(nullable=False)
    # {"required_skills": 27.0, "experience": 15.0, ...} - weights per README section 9
    score_breakdown: Mapped[dict] = mapped_column(JSON, default=dict)

    strong_matches: Mapped[list] = mapped_column(JSON, default=list)
    transferable_skills: Mapped[list] = mapped_column(JSON, default=list)
    missing_skills: Mapped[list] = mapped_column(JSON, default=list)

    eligibility_decision: Mapped[EligibilityDecision] = mapped_column(
        Enum(EligibilityDecision), default=EligibilityDecision.MANUAL_REVIEW, nullable=False
    )
    eligibility_reasons: Mapped[list] = mapped_column(JSON, default=list)

    # Human-readable explanation - a score must never be shown without one (README section 9).
    explanation: Mapped[str] = mapped_column(Text, default="")
