"""CSV batch job model."""

from sqlalchemy import Column, String, Text, JSON, Integer, ForeignKey, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import enum

from app.models.base import BaseModel


class BatchJobStatus(str, enum.Enum):
    """Batch job status enum."""

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    PARTIAL = "partial"


class CSVBatchJob(BaseModel):
    """CSV batch job for tracking bulk processing operations."""

    __tablename__ = "csv_batch_jobs"

    user_id = Column(UUID(as_uuid=True), ForeignKey("railguardql.users.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    status = Column(Enum(BatchJobStatus), default=BatchJobStatus.PENDING, nullable=False)
    total_rows = Column(Integer, default=0)
    processed_rows = Column(Integer, default=0)
    successful_rows = Column(Integer, default=0)
    failed_rows = Column(Integer, default=0)
    results = Column(JSON, default=[])  # Store results for each row
    error_log = Column(Text, nullable=True)

    # Relationships
    user = relationship("User", backref="csv_batch_jobs")

    def __repr__(self):
        return f"<CSVBatchJob {self.id} - {self.status}>"
