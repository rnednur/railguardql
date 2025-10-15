"""Poll decision model."""

from sqlalchemy import Column, ForeignKey, Text
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import relationship

from app.models.base import BaseModel


class PollDecision(BaseModel):
    """Poll decision model."""

    __tablename__ = "poll_decisions"

    poll_round_id = Column(UUID(as_uuid=True), ForeignKey("railguardql.poll_rounds.id"), nullable=False, unique=True)
    winner_candidate_id = Column(UUID(as_uuid=True), ForeignKey("railguardql.poll_candidates.id"), nullable=False)
    explanation = Column(JSON, nullable=False, default=list)
    user_selected_candidate_id = Column(UUID(as_uuid=True), ForeignKey("railguardql.poll_candidates.id"), nullable=True)
    user_comment = Column(Text, nullable=True)
    edited_sql = Column(Text, nullable=True)
    created_by = Column(UUID(as_uuid=True), ForeignKey("railguardql.users.id"), nullable=False)

    # Relationships
    poll_round = relationship("PollRound", back_populates="decision")
    winner_candidate = relationship("PollCandidate", foreign_keys=[winner_candidate_id])
    user_selected_candidate = relationship("PollCandidate", foreign_keys=[user_selected_candidate_id])
    creator = relationship("User")

    def __repr__(self):
        return f"<PollDecision {self.poll_round_id}>"
