"""Celery tasks for CSV batch processing."""

from typing import List, Dict, Any
from uuid import UUID

from app.models.csv_batch_job import BatchJobStatus
from app.services.csv_processor import CSVProcessorService
from app.services.feedback_service import FeedbackService
from app.db.base import SessionLocal


def process_csv_batch(
    job_id: str,
    rows: List[Dict[str, Any]],
    user_id: str,
    include_user_feedback: bool = False
):
    """
    Process CSV batch job asynchronously.

    This is a placeholder Celery task. In production, this would be decorated with @celery.task
    """
    db = SessionLocal()
    try:
        csv_service = CSVProcessorService(db)
        feedback_service = FeedbackService(db)

        job_uuid = UUID(job_id)
        user_uuid = UUID(user_id)

        # Update job status to processing
        csv_service.update_batch_job_status(
            job_uuid,
            BatchJobStatus.PROCESSING
        )

        # Get user feedback context if requested
        feedback_context = []
        if include_user_feedback:
            feedback_context = feedback_service.get_feedback_context_for_processing(
                user_id=user_uuid,
                limit=50
            )

        # Process each row
        results = []
        successful = 0
        failed = 0
        errors = []

        for idx, row in enumerate(rows):
            try:
                result = csv_service.process_row_with_framework(
                    row=row,
                    user_feedback_context=feedback_context if include_user_feedback else None
                )
                results.append({
                    "row_index": idx,
                    "status": "success",
                    "result": result
                })
                successful += 1
            except Exception as e:
                results.append({
                    "row_index": idx,
                    "status": "failed",
                    "error": str(e)
                })
                errors.append(f"Row {idx}: {str(e)}")
                failed += 1

        # Update job with final status
        final_status = BatchJobStatus.COMPLETED if failed == 0 else (
            BatchJobStatus.PARTIAL if successful > 0 else BatchJobStatus.FAILED
        )

        csv_service.update_batch_job_status(
            job_uuid,
            status=final_status,
            processed_rows=len(rows),
            successful_rows=successful,
            failed_rows=failed,
            results=results,
            error_log="\n".join(errors) if errors else None
        )

    except Exception as e:
        # Mark job as failed
        csv_service.update_batch_job_status(
            job_uuid,
            status=BatchJobStatus.FAILED,
            error_log=str(e)
        )
    finally:
        db.close()


# TODO: In production, integrate with Celery:
# from celery import Celery
# celery_app = Celery('tasks', broker='redis://localhost:6379/0')
#
# @celery_app.task
# def process_csv_batch_task(job_id: str, rows: List[Dict[str, Any]], ...):
#     return process_csv_batch(job_id, rows, ...)
