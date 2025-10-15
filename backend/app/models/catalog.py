"""Catalog model."""

from sqlalchemy import Column, Enum, String, Text
from sqlalchemy.dialects.postgresql import JSON, UUID
from sqlalchemy.orm import relationship
import enum

from app.models.base import BaseModel


class SQLDialect(str, enum.Enum):
    """SQL dialect enum."""

    POSTGRESQL = "postgresql"
    MYSQL = "mysql"
    SNOWFLAKE = "snowflake"
    BIGQUERY = "bigquery"
    SQLITE = "sqlite"


class Catalog(BaseModel):
    """Catalog model for database schemas."""

    __tablename__ = "catalogs"

    name = Column(String(255), nullable=False)
    description = Column(Text)
    dialect = Column(Enum(SQLDialect), nullable=False)
    schema_json = Column(JSON, nullable=False)
    connection_string = Column(Text)  # Encrypted
    created_by = Column(UUID(as_uuid=True), nullable=True)

    # Relationships
    poll_rounds = relationship("PollRound", back_populates="catalog")
    rules = relationship("RuleDefinition", back_populates="catalog")

    def __repr__(self):
        return f"<Catalog {self.name}>"
