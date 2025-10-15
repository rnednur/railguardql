"""Poll round model."""

from sqlalchemy import Column, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, JSON, UUID
from sqlalchemy.orm import relationship
import enum

from app.models.base import BaseModel


class PollStatus(str, enum.Enum):
    """Poll status enum."""

    GENERATING = "generating"
    SCORED = "scored"
    DECIDED = "decided"
    STABLE = "stable"
    FAILED = "failed"


class PollRound(BaseModel):
    """Poll round model."""

    __tablename__ = "poll_rounds"

    catalog_id = Column(UUID(as_uuid=True), ForeignKey("railguardql.catalogs.id"), nullable=False)
    question = Column(Text, nullable=False)
    playbook_version = Column(Integer, default=1, nullable=False)
    ruleset_version = Column(Integer, default=1, nullable=False)
    diversity_config = Column(JSON, nullable=False)
    seeds = Column(ARRAY(Integer))
    status = Column(Enum(PollStatus), default=PollStatus.GENERATING, nullable=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey("railguardql.users.id"), nullable=False)

    # Relationships
    catalog = relationship("Catalog", back_populates="poll_rounds")
    creator = relationship("User")
    candidates = relationship("PollCandidate", back_populates="poll_round", cascade="all, delete-orphan")
    decision = relationship("PollDecision", back_populates="poll_round", uselist=False, cascade="all, delete-orphan")
    rule_suggestions = relationship("RuleSuggestion", back_populates="poll_round", cascade="all, delete-orphan")
    stability_checks = relationship("StabilityCheck", back_populates="poll_round", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<PollRound {self.id} - {self.status}>"
