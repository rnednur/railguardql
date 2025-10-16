"""User feedback service."""

import httpx
from typing import List, Optional, Dict, Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.user_feedback import UserFeedback


class FeedbackService:
    """Service for managing user feedback."""

    # Placeholder API endpoint - replace with actual endpoint
    FEEDBACK_API_URL = "https://api.placeholder.example.com/feedback"

    def __init__(self, db: Session):
        self.db = db

    def create_feedback(
        self,
        user_id: UUID,
        feedback_type: str,
        content: str,
        extra_data: Optional[Dict[str, Any]] = None
    ) -> UserFeedback:
        """Create new user feedback."""
        feedback = UserFeedback(
            user_id=user_id,
            feedback_type=feedback_type,
            content=content,
            extra_data=extra_data or {}
        )
        self.db.add(feedback)
        self.db.commit()
        self.db.refresh(feedback)
        return feedback

    def get_feedback(self, feedback_id: UUID) -> Optional[UserFeedback]:
        """Get feedback by ID."""
        return self.db.query(UserFeedback).filter(UserFeedback.id == feedback_id).first()

    def list_user_feedback(
        self,
        user_id: Optional[UUID] = None,
        feedback_type: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> tuple[List[UserFeedback], int]:
        """List user feedback with optional filtering."""
        query = self.db.query(UserFeedback)

        if user_id:
            query = query.filter(UserFeedback.user_id == user_id)

        if feedback_type:
            query = query.filter(UserFeedback.feedback_type == feedback_type)

        total = query.count()
        feedbacks = query.order_by(UserFeedback.created_at.desc()).offset(offset).limit(limit).all()

        return feedbacks, total

    async def fetch_feedback_from_api(
        self,
        user_id: Optional[UUID] = None,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Fetch user feedback from external API (placeholder).

        This is a placeholder implementation. Replace with actual API integration.
        """
        # TODO: Replace with actual API integration
        # For now, return mock data structure

        try:
            async with httpx.AsyncClient() as client:
                params = filters or {}
                if user_id:
                    params['user_id'] = str(user_id)

                # This will fail as it's a placeholder URL
                # When implementing, replace with actual endpoint
                response = await client.get(
                    self.FEEDBACK_API_URL,
                    params=params,
                    timeout=10.0
                )

                if response.status_code == 200:
                    return response.json()
                else:
                    return []

        except Exception as e:
            # Log the error in production
            print(f"Error fetching feedback from API: {e}")
            return []

    async def sync_feedback_from_api(
        self,
        user_id: UUID
    ) -> int:
        """
        Synchronize user feedback from external API to local database.

        Returns number of new feedback items synced.
        """
        external_feedbacks = await self.fetch_feedback_from_api(user_id=user_id)

        synced_count = 0
        for fb_data in external_feedbacks:
            # Check if feedback already exists (you might want to add external_id field)
            # For now, just create new entries
            self.create_feedback(
                user_id=user_id,
                feedback_type=fb_data.get('type', 'external'),
                content=fb_data.get('content', ''),
                extra_data={
                    'source': 'external_api',
                    'original_data': fb_data
                }
            )
            synced_count += 1

        return synced_count

    def get_feedback_context_for_processing(
        self,
        user_id: UUID,
        limit: int = 50
    ) -> List[UserFeedback]:
        """
        Get relevant user feedback to use as context for processing.

        This retrieves recent feedback that can inform the framework's decisions.
        """
        feedbacks, _ = self.list_user_feedback(
            user_id=user_id,
            limit=limit,
            offset=0
        )
        return feedbacks
