"""User feedback endpoints."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.base import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.feedback import (
    UserFeedbackCreate,
    UserFeedbackResponse,
    UserFeedbackListResponse,
    FeedbackContextResponse
)
from app.services.feedback_service import FeedbackService

router = APIRouter()


@router.post("/", response_model=UserFeedbackResponse)
def create_feedback(
    feedback: UserFeedbackCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create new user feedback."""
    feedback_service = FeedbackService(db)

    try:
        new_feedback = feedback_service.create_feedback(
            user_id=current_user.id,
            feedback_type=feedback.feedback_type,
            content=feedback.content,
            extra_data=feedback.extra_data
        )
        return new_feedback

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating feedback: {str(e)}"
        )


@router.get("/", response_model=UserFeedbackListResponse)
def list_feedback(
    limit: int = 100,
    offset: int = 0,
    user_id: Optional[UUID] = None,
    feedback_type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    List user feedback.

    Users can only see their own feedback unless they are admins.
    """
    feedback_service = FeedbackService(db)

    # Non-admin users can only see their own feedback
    filter_user_id = user_id if current_user.role.value == "admin" else current_user.id

    feedbacks, total = feedback_service.list_user_feedback(
        user_id=filter_user_id,
        feedback_type=feedback_type,
        limit=limit,
        offset=offset
    )

    return UserFeedbackListResponse(feedbacks=feedbacks, total=total)


@router.get("/{feedback_id}", response_model=UserFeedbackResponse)
def get_feedback(
    feedback_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get specific feedback by ID."""
    feedback_service = FeedbackService(db)
    feedback = feedback_service.get_feedback(feedback_id)

    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Feedback {feedback_id} not found"
        )

    # Check permissions
    if feedback.user_id != current_user.id and current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to access this feedback"
        )

    return feedback


@router.post("/sync", response_model=dict)
async def sync_feedback_from_api(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Sync user feedback from external API (placeholder).

    This endpoint pulls feedback from an external API and stores it locally.
    Replace the placeholder API URL in FeedbackService with your actual endpoint.
    """
    feedback_service = FeedbackService(db)

    try:
        synced_count = await feedback_service.sync_feedback_from_api(
            user_id=current_user.id
        )
        return {
            "status": "success",
            "synced_count": synced_count,
            "message": f"Synced {synced_count} feedback items from external API"
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error syncing feedback: {str(e)}"
        )


@router.get("/context/recent", response_model=FeedbackContextResponse)
def get_feedback_context(
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get recent feedback context for processing.

    This endpoint retrieves recent user feedback that can be used
    to inform CSV batch processing or other operations.
    """
    feedback_service = FeedbackService(db)

    feedbacks = feedback_service.get_feedback_context_for_processing(
        user_id=current_user.id,
        limit=limit
    )

    return FeedbackContextResponse(
        feedbacks=feedbacks,
        relevant_count=len(feedbacks),
        summary=f"Retrieved {len(feedbacks)} recent feedback items"
    )
