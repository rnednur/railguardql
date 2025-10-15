"""Rule definition model."""

from sqlalchemy import Column, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import enum

from app.models.base import BaseModel


class RuleType(str, enum.Enum):
    """Rule type enum."""

    SYNONYM = "synonym"
    JOIN_HINT = "join_hint"
    AGG_HINT = "agg_hint"
    DEFAULT_FILTER = "default_filter"
    DISALLOW = "disallow"
    TIME_GRAIN = "time_grain"


class RuleStatus(str, enum.Enum):
    """Rule status enum."""

    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class RuleDefinition(BaseModel):
    """Rule definition model."""

    __tablename__ = "rule_definitions"

    catalog_id = Column(UUID(as_uuid=True), ForeignKey("railguardql.catalogs.id"), nullable=False)
    rule_type = Column(Enum(RuleType), nullable=False)
    dsl_text = Column(Text, nullable=False)
    priority = Column(Integer, default=50, nullable=False)
    status = Column(Enum(RuleStatus), default=RuleStatus.DRAFT, nullable=False)
    description = Column(Text)
    version = Column(Integer, default=1, nullable=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey("railguardql.users.id"), nullable=False)
    updated_by = Column(UUID(as_uuid=True), ForeignKey("railguardql.users.id"), nullable=True)

    # Relationships
    catalog = relationship("Catalog", back_populates="rules")
    creator = relationship("User", foreign_keys=[created_by])
    updater = relationship("User", foreign_keys=[updated_by])

    def __repr__(self):
        return f"<RuleDefinition {self.id} - {self.rule_type}>"
