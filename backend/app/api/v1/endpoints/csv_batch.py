"""CSV batch processing endpoints."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.db.base import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.csv_batch import (
    CSVBatchJobResponse,
    CSVBatchJobListResponse
)
from app.services.csv_processor import CSVProcessorService
from app.tasks.csv_tasks import process_csv_batch

router = APIRouter()


@router.post("/upload", response_model=CSVBatchJobResponse)
async def upload_csv(
    file: UploadFile = File(...),
    include_user_feedback: bool = Form(default=False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Upload a CSV file for batch processing through the framework.

    The CSV file will be processed asynchronously. Use the returned job ID
    to check the status and retrieve results.
    """
    # Validate file type
    if not file.filename.endswith('.csv'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File must be a CSV file"
        )

    # Read file content
    content = await file.read()

    # Initialize service
    csv_service = CSVProcessorService(db)

    try:
        # Parse CSV to get row count and data
        rows = csv_service.parse_csv_file(content)

        if not rows:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="CSV file is empty"
            )

        # Create batch job
        batch_job = csv_service.create_batch_job(
            user_id=current_user.id,
            filename=file.filename,
            total_rows=len(rows)
        )

        # Start async processing
        # TODO: In production, use Celery task:
        # process_csv_batch_task.delay(str(batch_job.id), rows, str(current_user.id), include_user_feedback)

        # For now, call synchronously (should be async in production)
        process_csv_batch(
            str(batch_job.id),
            rows,
            str(current_user.id),
            include_user_feedback
        )

        # Refresh to get updated status
        db.refresh(batch_job)

        return batch_job

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing CSV: {str(e)}"
        )


@router.get("/jobs", response_model=CSVBatchJobListResponse)
def list_batch_jobs(
    limit: int = 100,
    offset: int = 0,
    user_id: Optional[UUID] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    List CSV batch jobs.

    Users can only see their own jobs unless they are admins.
    """
    csv_service = CSVProcessorService(db)

    # Non-admin users can only see their own jobs
    filter_user_id = user_id if current_user.role.value == "admin" else current_user.id

    jobs, total = csv_service.list_batch_jobs(
        user_id=filter_user_id,
        limit=limit,
        offset=offset
    )

    return CSVBatchJobListResponse(jobs=jobs, total=total)


@router.get("/jobs/{job_id}", response_model=CSVBatchJobResponse)
def get_batch_job(
    job_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get details of a specific batch job."""
    csv_service = CSVProcessorService(db)
    batch_job = csv_service.get_batch_job(job_id)

    if not batch_job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Batch job {job_id} not found"
        )

    # Check permissions
    if batch_job.user_id != current_user.id and current_user.role.value != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to access this batch job"
        )

    return batch_job
