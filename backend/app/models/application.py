from datetime import datetime

from sqlalchemy import JSON, DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.enums import ApplicationStage
from app.models.mixins import TimestampMixin


class Application(TimestampMixin, Base):
    __tablename__ = "applications"

    id: Mapped[int] = mapped_column(primary_key=True)
    job_id: Mapped[int] = mapped_column(ForeignKey("jobs.id"), nullable=False)
    candidate_id: Mapped[int] = mapped_column(ForeignKey("candidates.id"), nullable=False)
    match_report_id: Mapped[int | None] = mapped_column(ForeignKey("match_reports.id"))

    stage: Mapped[ApplicationStage] = mapped_column(
        Enum(ApplicationStage), default=ApplicationStage.DISCOVERED, nullable=False
    )

    # Document Version ids submitted with this application.
    submitted_document_ids: Mapped[list] = mapped_column(JSON, default=list)
    # {question_key: answer_text}
    screening_answers: Mapped[dict] = mapped_column(JSON, default=dict)

    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    recruiter_name: Mapped[str | None] = mapped_column(String(255))
    recruiter_email: Mapped[str | None] = mapped_column(String(255))
    follow_up_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    notes: Mapped[str] = mapped_column(Text, default="")
    outcome: Mapped[str | None] = mapped_column(String(64))
