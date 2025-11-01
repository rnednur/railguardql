"""CSV batch schemas."""

from datetime import datetime
from typing import List, Optional, Any
from uuid import UUID

from pydantic import BaseModel, Field


class CSVUploadRequest(BaseModel):
    """CSV upload request schema."""

    include_user_feedback: bool = Field(
        default=False,
        description="Whether to include historical user feedback in processing"
    )


class CSVBatchJobResponse(BaseModel):
    """CSV batch job response schema."""

    id: UUID
    user_id: Optional[UUID] = None
    filename: str
    status: str
    total_rows: int
    processed_rows: int
    successful_rows: int
    failed_rows: int
    results: List[Any]
    error_log: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CSVBatchJobListResponse(BaseModel):
    """CSV batch job list response schema."""

    jobs: List[CSVBatchJobResponse]
    total: int
