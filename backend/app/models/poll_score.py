"""Poll score model."""

from sqlalchemy import Column, Float, ForeignKey, Integer, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.models.base import BaseModel


class PollScore(BaseModel):
    """Poll score model."""

    __tablename__ = "poll_scores"

    candidate_id = Column(UUID(as_uuid=True), ForeignKey("railguardql.poll_candidates.id"), nullable=False, unique=True)
    exec_success = Column(Float, default=0.0, nullable=False)
    non_empty = Column(Float, default=0.0, nullable=False)
    rule_adherence = Column(Float, default=0.0, nullable=False)
    schema_validity = Column(Float, default=0.0, nullable=False)
    consistency = Column(Float, default=0.0, nullable=False)
    example_affinity = Column(Float, default=0.0, nullable=False)
    plau_score = Column(Float, default=0.0, nullable=False)
    judge_rank = Column(Integer, nullable=True)
    judge_rationale = Column(Text, nullable=True)
    total_score = Column(Float, default=0.0, nullable=False)

    # Relationships
    candidate = relationship("PollCandidate", back_populates="score")

    def __repr__(self):
        return f"<PollScore {self.candidate_id} - {self.total_score}>"
