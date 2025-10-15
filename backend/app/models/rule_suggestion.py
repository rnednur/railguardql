"""Rule suggestion model."""

import enum

from sqlalchemy import Column, Enum, ForeignKey, Text
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import relationship

from app.models.base import BaseModel
from app.models.rule_definition import RuleType


class SuggestionStatus(str, enum.Enum):
    """Suggestion status enum."""

    PROPOSED = "proposed"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    APPLIED = "applied"


class RuleSuggestion(BaseModel):
    """Rule suggestion model."""

    __tablename__ = "rule_suggestions"

    poll_round_id = Column(UUID(as_uuid=True), ForeignKey("railguardql.poll_rounds.id"), nullable=False)
    rule_type = Column(Enum(RuleType), nullable=False)
    dsl_text = Column(Text, nullable=False)
    rationale = Column(Text, nullable=False)
    coverage_estimate = Column(JSON, nullable=False, default=dict)
    status = Column(Enum(SuggestionStatus), default=SuggestionStatus.PROPOSED, nullable=False)
    applied_rule_id = Column(UUID(as_uuid=True), ForeignKey("railguardql.rule_definitions.id"), nullable=True)

    # Relationships
    poll_round = relationship("PollRound", back_populates="rule_suggestions")
    applied_rule = relationship("RuleDefinition")

    def __repr__(self):
        return f"<RuleSuggestion {self.id} - {self.rule_type}>"
