"""User feedback model."""

from sqlalchemy import Column, String, Text, JSON, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.models.base import BaseModel


class UserFeedback(BaseModel):
    """User feedback model for tracking user input and suggestions."""

    __tablename__ = "user_feedback"

    user_id = Column(UUID(as_uuid=True), ForeignKey("railguardql.users.id"), nullable=False)
    feedback_type = Column(String(50), nullable=False)  # e.g., 'suggestion', 'correction', 'rating'
    content = Column(Text, nullable=False)
    extra_data = Column(JSON, default={})  # Additional context like source, category, etc.

    # Relationships
    user = relationship("User", backref="feedbacks")

    def __repr__(self):
        return f"<UserFeedback {self.id} by {self.user_id}>"
