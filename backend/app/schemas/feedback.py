"""User feedback schemas."""

from datetime import datetime
from typing import List, Optional, Dict, Any
from uuid import UUID

from pydantic import BaseModel, Field


class UserFeedbackCreate(BaseModel):
    """User feedback creation schema."""

    feedback_type: str = Field(..., description="Type of feedback (suggestion, correction, rating)")
    content: str = Field(..., description="Feedback content")
    extra_data: Optional[Dict[str, Any]] = Field(default={}, description="Additional metadata")


class UserFeedbackResponse(BaseModel):
    """User feedback response schema."""

    id: UUID
    user_id: Optional[UUID] = None
    feedback_type: str
    content: str
    extra_data: Dict[str, Any]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserFeedbackListResponse(BaseModel):
    """User feedback list response schema."""

    feedbacks: List[UserFeedbackResponse]
    total: int


class FeedbackContextResponse(BaseModel):
    """Response for feedback context retrieval."""

    feedbacks: List[UserFeedbackResponse]
    summary: Optional[str] = None
    relevant_count: int
