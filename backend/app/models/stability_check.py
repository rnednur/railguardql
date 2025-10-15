"""Stability check model."""

from sqlalchemy import Boolean, Column, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import relationship

from app.models.base import BaseModel


class StabilityCheck(BaseModel):
    """Stability check model."""

    __tablename__ = "stability_checks"

    poll_round_id = Column(UUID(as_uuid=True), ForeignKey("railguardql.poll_rounds.id"), nullable=False)
    rerun_count = Column(Integer, default=0, nullable=False)
    stable = Column(Boolean, default=False, nullable=False)
    metrics = Column(JSON, nullable=False, default=dict)

    # Relationships
    poll_round = relationship("PollRound", back_populates="stability_checks")

    def __repr__(self):
        return f"<StabilityCheck {self.poll_round_id} - Stable: {self.stable}>"
