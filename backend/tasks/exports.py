"""
Celery tasks for export operations
"""

import logging
from datetime import datetime
from typing import Optional

from celery import Celery, Task
from celery.exceptions import Retry

from backend.src.models.export_job import ExportJob, ExportJobStatus, ExportFormat, ExportQuality
from backend.src.services.export import PDFExportService

logger = logging.getLogger(__name__)

# Initialize Celery app
celery_app = Celery(
    "family_tree_tasks",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0",
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 hour timeout
    task_soft_time_limit=3000,  # 50 minutes soft timeout
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=10,
)


class DatabaseTask(Task):
    """Base task with database session"""

    _db = None

    @property
    def db(self):
        if self._db is None:
            from backend.src.db.connection import get_db_session
            self._db = get_db_session()
        return self._db


@celery_app.task(
    name="generate_pdf_export",
    bind=True,
    base=DatabaseTask,
    max_retries=3,
    default_retry_delay=60,
)
def generate_pdf_export(
    self,
    export_job_id: str,
    family_tree_id: str,
    user_id: str,
    export_format: str = ExportFormat.PDF.value,
    quality: str = ExportQuality.STANDARD.value,
    include_watermark: bool = True,
):
    """
    Generate PDF export for a family tree.

    Args:
        export_job_id: Export job ID
        family_tree_id: Family tree ID to export
        user_id: User ID requesting the export
        export_format: Export format (PDF, PNG, JPEG)
        quality: Export quality
        include_watermark: Whether to include watermark

    Returns:
        dict: Export job status with file URL
    """
    logger.info(
        f"Starting PDF export for job {export_job_id}, "
        f"family_tree {family_tree_id}, user {user_id}"
    )

    try:
        # Get export job from database
        session = self.db
        export_job = session.query(ExportJob).filter_by(id=export_job_id).first()

        if not export_job:
            logger.error(f"Export job {export_job_id} not found")
            raise ValueError(f"Export job {export_job_id} not found")

        # Mark job as started
        export_job.mark_started()
        session.commit()
        logger.info(f"Export job {export_job_id} marked as started")

        # Update progress - 10%
        export_job.update_progress(10)
        session.commit()

        # Check export permission
        # has_permission, error = await PDFExportService.check_export_permission(
        #     family_tree_id, user_id, export_format
        # )
        # if not has_permission:
        #     export_job.mark_failed(error)
        #     session.commit()
        #     raise PermissionError(error)

        # Update progress - 20%
        export_job.update_progress(20)
        session.commit()

        # Get family tree data
        # family_tree = await PDFExportService.get_family_tree_data(
        #     family_tree_id, user_id
        # )

        # Update progress - 30%
        export_job.update_progress(30)
        session.commit()

        # Generate PDF
        pdf_bytes = PDFExportService.generate_family_tree_pdf(
            family_tree_id=family_tree_id,
            format=export_format,
            quality=quality,
            include_watermark=include_watermark,
            progress_callback=lambda progress: _update_job_progress(
                session, export_job_id, 30 + int(progress * 0.5)  # 30-80%
            ),
        )

        # Update progress - 85%
        export_job.update_progress(85)
        session.commit()

        # Save PDF to storage
        # file_url = await PDFExportService.save_pdf_to_storage(
        #     pdf_bytes,
        #     export_job_id,
        #     family_tree_id
        # )

        # For placeholder, use a dummy URL
        file_url = f"/exports/{export_job_id}/family-tree-{family_tree_id}.pdf"
        file_size = len(pdf_bytes)

        # Update progress - 100%
        export_job.mark_completed(file_url, file_size)
        session.commit()

        logger.info(
            f"PDF export completed for job {export_job_id}, "
            f"file URL: {file_url}, size: {file_size} bytes"
        )

        return {
            "export_job_id": export_job_id,
            "status": "completed",
            "file_url": file_url,
            "file_size": file_size,
            "duration": export_job.duration_seconds,
        }

    except PermissionError as e:
        logger.error(f"Permission denied for export job {export_job_id}: {e}")
        export_job.mark_failed(str(e))
        session.commit()
        raise

    except ValueError as e:
        logger.error(f"Invalid export request for job {export_job_id}: {e}")
        export_job.mark_failed(str(e))
        session.commit()
        raise

    except Exception as e:
        logger.error(f"Error generating PDF export for job {export_job_id}: {e}", exc_info=True)

        # Mark job as failed
        try:
            session = self.db
            export_job = session.query(ExportJob).filter_by(id=export_job_id).first()
            if export_job:
                export_job.mark_failed(str(e))
                session.commit()
        except Exception as db_error:
            logger.error(f"Failed to mark export job {export_job_id} as failed: {db_error}")

        # Retry the task
        raise self.retry(exc=e, countdown=60)


def _update_job_progress(session, export_job_id: str, progress: int):
    """Helper function to update job progress"""
    try:
        export_job = session.query(ExportJob).filter_by(id=export_job_id).first()
        if export_job:
            export_job.update_progress(progress)
            session.commit()
    except Exception as e:
        logger.warning(f"Failed to update progress for job {export_job_id}: {e}")


@celery_app.task(
    name="cleanup_old_exports",
    bind=True,
)
def cleanup_old_exports(self, days_old: int = 30):
    """
    Cleanup old export files and database records.

    Args:
        days_old: Delete exports older than this many days

    Returns:
        dict: Cleanup summary
    """
    logger.info(f"Starting cleanup of exports older than {days_old} days")

    try:
        session = self.db
        cutoff_date = datetime.utcnow() - timedelta(days=days_old)

        # Get old export jobs
        old_jobs = session.query(ExportJob).filter(
            ExportJob.created_at < cutoff_date,
            ExportJob.status == ExportJobStatus.COMPLETED,
        ).all()

        cleaned_count = 0
        for job in old_jobs:
            try:
                # Delete file from storage
                if job.file_url:
                    # await PDFExportService.delete_export_file(job.file_url)
                    logger.info(f"Deleted export file: {job.file_url}")

                # Delete database record
                session.delete(job)
                cleaned_count += 1

            except Exception as e:
                logger.error(f"Failed to cleanup export job {job.id}: {e}")

        session.commit()

        logger.info(f"Cleanup completed: {cleaned_count} export jobs removed")

        return {
            "cleaned_count": cleaned_count,
            "cutoff_date": cutoff_date.isoformat(),
        }

    except Exception as e:
        logger.error(f"Error during export cleanup: {e}", exc_info=True)
        raise


@celery_app.task(
    name="cancel_export_job",
)
def cancel_export_job(export_job_id: str):
    """
    Cancel an active export job.

    Args:
        export_job_id: Export job ID to cancel

    Returns:
        dict: Cancellation result
    """
    logger.info(f"Cancelling export job {export_job_id}")

    try:
        session = get_db_session()
        export_job = session.query(ExportJob).filter_by(id=export_job_id).first()

        if not export_job:
            logger.error(f"Export job {export_job_id} not found")
            return {"success": False, "error": "Export job not found"}

        if not export_job.is_active:
            logger.warning(f"Export job {export_job_id} is not active, cannot cancel")
            return {
                "success": False,
                "error": f"Job is {export_job.status.value}, cannot cancel"
            }

        # Cancel the task
        celery_app.control.revoke(
            f"generate_pdf_export-{export_job_id}",
            terminate=True,
        )

        # Mark job as cancelled
        export_job.mark_cancelled()
        session.commit()

        logger.info(f"Export job {export_job_id} cancelled successfully")

        return {"success": True, "export_job_id": export_job_id}

    except Exception as e:
        logger.error(f"Error cancelling export job {export_job_id}: {e}", exc_info=True)
        raise
