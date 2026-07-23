from sqlalchemy import JSON, Boolean, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.mixins import TimestampMixin


class AuditEvent(TimestampMixin, Base):
    """Immutable log of every agent action for compliance and debugging.
    Written by the Orchestrator on every agent hand-off, decision, and
    user-approval gate crossing."""

    __tablename__ = "audit_events"

    id: Mapped[int] = mapped_column(primary_key=True)
    application_id: Mapped[int | None] = mapped_column(ForeignKey("applications.id"))

    agent_name: Mapped[str] = mapped_column(String(128), nullable=False)
    action: Mapped[str] = mapped_column(String(255), nullable=False)
    input_source: Mapped[str | None] = mapped_column(String(512))
    decision: Mapped[str] = mapped_column(Text, default="")

    user_approved: Mapped[bool | None] = mapped_column(Boolean)
    screenshot_path: Mapped[str | None] = mapped_column(String(1024))
    submission_result: Mapped[dict] = mapped_column(JSON, default=dict)
