from datetime import datetime

from sqlalchemy import JSON, DateTime, Enum, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.enums import EmploymentType, JobStatus, SourceTier
from app.models.mixins import TimestampMixin


class Job(TimestampMixin, Base):
    __tablename__ = "jobs"
    __table_args__ = (UniqueConstraint("source", "external_id", name="uq_job_source_external_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)

    source: Mapped[str] = mapped_column(String(64), nullable=False)
    source_tier: Mapped[SourceTier] = mapped_column(Enum(SourceTier), default=SourceTier.MANUAL)
    external_id: Mapped[str | None] = mapped_column(String(255))

    # Aggregator URL where the job was first discovered.
    discovered_url: Mapped[str | None] = mapped_column(String(1024))
    # Preferred application source: the original company vacancy, once resolved.
    original_url: Mapped[str | None] = mapped_column(String(1024))

    company: Mapped[str] = mapped_column(String(255), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    location: Mapped[str | None] = mapped_column(String(255))

    employment_type: Mapped[EmploymentType] = mapped_column(
        Enum(EmploymentType), default=EmploymentType.UNCLASSIFIED, nullable=False
    )

    language_requirements: Mapped[list] = mapped_column(JSON, default=list)
    required_skills: Mapped[list] = mapped_column(JSON, default=list)
    preferred_skills: Mapped[list] = mapped_column(JSON, default=list)
    weekly_hours: Mapped[str | None] = mapped_column(String(64))

    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    application_deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    status: Mapped[JobStatus] = mapped_column(Enum(JobStatus), default=JobStatus.UNKNOWN)

    # Raw parser output retained for audit/debugging of the Job Parser Agent.
    raw_parse: Mapped[dict] = mapped_column(JSON, default=dict)
