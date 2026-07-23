from sqlalchemy import JSON, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import TimestampMixin


class Candidate(TimestampMixin, Base):
    """The candidate knowledge base: verified facts and user-approved claims
    used for eligibility filtering, match scoring, and document generation.

    Restricted fields (passport, full address, DOB, health, financial,
    diversity, legal declarations) are intentionally NOT modeled here -
    they must never be auto-collected or auto-exposed by the platform.
    """

    __tablename__ = "candidates"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True, nullable=False)

    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    headline: Mapped[str | None] = mapped_column(String(255))

    # Each list item is tagged with a verification status:
    # "verified_fact" | "user_approved_claim"
    education: Mapped[list] = mapped_column(JSON, default=list)
    experience: Mapped[list] = mapped_column(JSON, default=list)
    skills: Mapped[list] = mapped_column(JSON, default=list)
    projects: Mapped[list] = mapped_column(JSON, default=list)
    certifications: Mapped[list] = mapped_column(JSON, default=list)
    languages: Mapped[list] = mapped_column(JSON, default=list)

    work_authorization: Mapped[dict] = mapped_column(JSON, default=dict)

    weekly_availability_hours: Mapped[int | None] = mapped_column()
    preferred_start_date: Mapped[str | None] = mapped_column(String(32))
    preferred_locations: Mapped[list] = mapped_column(JSON, default=list)
    remote_preference: Mapped[str | None] = mapped_column(String(32))  # remote | hybrid | onsite | any
    relocation_willingness: Mapped[bool] = mapped_column(default=False)
    target_job_categories: Mapped[list] = mapped_column(JSON, default=list)
    salary_expectation: Mapped[str | None] = mapped_column(String(64))

    portfolio_url: Mapped[str | None] = mapped_column(String(512))
    github_url: Mapped[str | None] = mapped_column(String(512))
    linkedin_url: Mapped[str | None] = mapped_column(String(512))

    # Screening-answer library: {question_key: {"answer": str, "reuse_policy": str}}
    # reuse_policy: "approved_for_reuse" | "this_application_only" | "always_ask" | "never_automatic"
    approved_answers: Mapped[dict] = mapped_column(JSON, default=dict)

    user: Mapped["User"] = relationship(back_populates="candidate")
