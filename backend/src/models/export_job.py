"""
Export job model
"""

from sqlalchemy import Column, String, DateTime, Integer, Text, Enum as SQLEnum, ForeignKey
from datetime import datetime
import uuid
import enum

from src.db.connection import Base


class ExportJobStatus(str, enum.Enum):
    """Export job status enumeration"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class ExportFormat(str, enum.Enum):
    """Export format enumeration"""
    PDF = "pdf"
    PNG = "png"
    JPEG = "jpeg"


class ExportQuality(str, enum.Enum):
    """Export quality enumeration"""
    LOW = "low"
    STANDARD = "standard"
    HIGH = "high"
    PREMIUM = "premium"


class ExportJob(Base):
    """
    Export job model for tracking PDF and image export tasks.
    """
    __tablename__ = "export_jobs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    family_tree_id = Column(String(36), ForeignKey("family_trees.id"), nullable=False, index=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)

    # Export configuration
    export_format = Column(SQLEnum(ExportFormat), nullable=False, default=ExportFormat.PDF)
    quality = Column(SQLEnum(ExportQuality), nullable=False, default=ExportQuality.STANDARD)
    include_watermark = Column(String(10), nullable=False, default="true")

    # Job status
    status = Column(
        SQLEnum(ExportJobStatus),
        nullable=False,
        default=ExportJobStatus.PENDING,
        index=True
    )
    progress = Column(Integer, nullable=False, default=0)

    # Output
    file_url = Column(Text, nullable=True)
    file_size = Column(Integer, nullable=True)  # File size in bytes

    # Error handling
    error_message = Column(Text, nullable=True)

    # Metadata
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<ExportJob(id={self.id}, status={self.status}, progress={self.progress}%)>"

    def to_dict(self):
        """Convert export job to dictionary"""
        return {
            "id": str(self.id),
            "family_tree_id": str(self.family_tree_id),
            "user_id": str(self.user_id),
            "export_format": self.export_format.value,
            "quality": self.quality.value,
            "include_watermark": self.include_watermark,
            "status": self.status.value,
            "progress": self.progress,
            "file_url": self.file_url,
            "file_size": self.file_size,
            "error_message": self.error_message,
            "started_at": self.started_at.isoformat() if self.started_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    def update_progress(self, progress: int):
        """Update job progress"""
        if 0 <= progress <= 100:
            self.progress = progress
            self.updated_at = datetime.utcnow()

    def mark_started(self):
        """Mark job as started"""
        self.status = ExportJobStatus.PROCESSING
        self.started_at = datetime.utcnow()
        self.progress = 0
        self.updated_at = datetime.utcnow()

    def mark_completed(self, file_url: str, file_size: int = None):
        """Mark job as completed"""
        self.status = ExportJobStatus.COMPLETED
        self.completed_at = datetime.utcnow()
        self.progress = 100
        self.file_url = file_url
        self.file_size = file_size
        self.updated_at = datetime.utcnow()

    def mark_failed(self, error_message: str):
        """Mark job as failed"""
        self.status = ExportJobStatus.FAILED
        self.completed_at = datetime.utcnow()
        self.error_message = error_message
        self.updated_at = datetime.utcnow()

    def mark_cancelled(self):
        """Mark job as cancelled"""
        self.status = ExportJobStatus.CANCELLED
        self.completed_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()

    @property
    def is_complete(self) -> bool:
        """Check if job is complete (completed, failed, or cancelled)"""
        return self.status in [
            ExportJobStatus.COMPLETED,
            ExportJobStatus.FAILED,
            ExportJobStatus.CANCELLED,
        ]

    @property
    def is_active(self) -> bool:
        """Check if job is active (pending or processing)"""
        return self.status in [
            ExportJobStatus.PENDING,
            ExportJobStatus.PROCESSING,
        ]

    @property
    def duration_seconds(self) -> float:
        """Calculate job duration in seconds"""
        if not self.started_at:
            return 0.0
        end_time = self.completed_at or datetime.utcnow()
        return (end_time - self.started_at).total_seconds()
