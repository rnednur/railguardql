"""Poll candidate model."""

from sqlalchemy import Column, Enum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, JSON, UUID
from sqlalchemy.orm import relationship
import enum

from app.models.base import BaseModel


class ContextStrategy(str, enum.Enum):
    """Context strategy enum."""

    SCHEMA_FIRST = "schema_first"
    EXAMPLE_FIRST = "example_first"
    RULE_FIRST = "rule_first"


class PollCandidate(BaseModel):
    """Poll candidate model."""

    __tablename__ = "poll_candidates"

    poll_round_id = Column(UUID(as_uuid=True), ForeignKey("railguardql.poll_rounds.id"), nullable=False)
    sql_text = Column(Text, nullable=False)
    context_strategy = Column(Enum(ContextStrategy), nullable=False)
    context_fingerprint = Column(String(64), nullable=False)
    retrieval_ids = Column(ARRAY(UUID(as_uuid=True)))
    rules_fired = Column(ARRAY(UUID(as_uuid=True)))
    diagnostics = Column(JSON, nullable=False, default=dict)
    result_preview = Column(JSON, default=list)

    # Relationships
    poll_round = relationship("PollRound", back_populates="candidates")
    score = relationship("PollScore", back_populates="candidate", uselist=False, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<PollCandidate {self.id} - {self.context_strategy}>"
