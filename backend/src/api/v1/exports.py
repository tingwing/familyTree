"""
Export API endpoints
"""

from datetime import datetime
from fastapi import APIRouter, HTTPException, status, Depends, Response
from pydantic import BaseModel, Field
from typing import Optional
import uuid

from src.models.export_job import ExportJob, ExportJobStatus, ExportFormat, ExportQuality
from src.models.family_tree import FamilyTree
from src.models.user import User
from src.api.middleware.auth import get_current_user, check_permission
from src.db.connection import get_db_session

router = APIRouter(prefix="/api/v1/exports", tags=["Exports"])


class ExportRequest(BaseModel):
    family_tree_id: str = Field(..., description="Family tree ID")
    format: str = Field(..., description="Export format (pdf, png, jpeg)")
    quality: str = Field("standard", description="Export quality (low, standard, high, premium)")
    include_watermark: bool = Field(True, description="Include watermark")
    export_type: Optional[str] = Field("family_tree", description="Export type (family_tree, member, relationships)")
    member_id: Optional[str] = Field(None, description="Member ID for member export")


@router.post("/family-tree/export")
async def export_family_tree(
    request: ExportRequest,
    current_user: User = Depends(get_current_user),
):
    """
    Export family tree to PDF/Image.

    Args:
        request: Export parameters

    Returns:
        dict: Export job information
    """
    has_permission = check_permission(
        current_user=current_user,
        family_tree_id=request.family_tree_id,
        action="export"
    )
    if not has_permission:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to export this family tree"
        )

    try:
        with get_db_session() as db:
            tree = db.query(FamilyTree).filter_by(id=request.family_tree_id).first()
            if not tree:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Family tree not found"
                )

            try:
                export_format = ExportFormat(request.format.lower())
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid export format: {request.format}. Supported formats: pdf, png, jpeg"
                )

            try:
                quality = ExportQuality(request.quality.lower())
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid export quality: {request.quality}. Supported qualities: low, standard, high, premium"
                )

            job = ExportJob(
                family_tree_id=request.family_tree_id,
                user_id=current_user.id,
                export_format=export_format,
                quality=quality,
                include_watermark="true" if request.include_watermark else "false",
                status=ExportJobStatus.PENDING,
                progress=0,
            )

            db.add(job)
            db.commit()
            db.refresh(job)

        return {
            "id": str(job.id),
            "family_tree_id": str(job.family_tree_id),
            "user_id": str(job.user_id),
            "export_type": request.export_type,
            "export_format": job.export_format.value,
            "quality": job.quality.value,
            "include_watermark": request.include_watermark,
            "status": job.status.value,
            "progress": job.progress,
            "created_at": job.created_at.isoformat(),
            "message": "Export job created successfully. Use the job ID to check status."
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create export job: {str(e)}"
        )


@router.get("/family-tree/export/status/{export_id}")
async def get_export_status(
    export_id: str,
    current_user: User = Depends(get_current_user),
):
    """
    Get export job status.

    Args:
        export_id: Export job ID

    Returns:
        dict: Export job status
    """
    try:
        with get_db_session() as db:
            job = db.query(ExportJob).filter_by(id=export_id).first()

            if not job:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Export job not found"
                )

            if job.user_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You don't have permission to view this export job"
                )

            estimated_remaining = None
            if job.is_active and job.progress > 0:
                duration = job.duration_seconds
                if duration > 0:
                    remaining = (duration / job.progress) * (100 - job.progress)
                    estimated_remaining = int(remaining)

        return {
            "id": str(job.id),
            "family_tree_id": str(job.family_tree_id),
            "export_format": job.export_format.value,
            "quality": job.quality.value,
            "status": job.status.value,
            "progress": job.progress,
            "file_url": job.file_url,
            "file_size": job.file_size,
            "error_message": job.error_message,
            "estimated_remaining_seconds": estimated_remaining,
            "started_at": job.started_at.isoformat() if job.started_at else None,
            "completed_at": job.completed_at.isoformat() if job.completed_at else None,
            "created_at": job.created_at.isoformat(),
            "updated_at": job.updated_at.isoformat(),
            "is_complete": job.is_complete,
            "is_active": job.is_active,
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch export status: {str(e)}"
        )


@router.get("/family-tree/{family_tree_id}/exports")
async def list_family_tree_exports(
    family_tree_id: str,
    current_user: User = Depends(get_current_user),
):
    """
    List all export jobs for a family tree.

    Args:
        family_tree_id: Family tree ID

    Returns:
        List[dict]: List of export jobs
    """
    has_permission = check_permission(
        current_user=current_user,
        family_tree_id=family_tree_id,
        action="read_family_tree"
    )
    if not has_permission:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to view exports for this family tree"
        )

    try:
        with get_db_session() as db:
            jobs = db.query(ExportJob).filter_by(
                family_tree_id=family_tree_id
            ).order_by(ExportJob.created_at.desc()).limit(20).all()

        return [
            {
                "id": str(job.id),
                "family_tree_id": str(job.family_tree_id),
                "export_format": job.export_format.value,
                "quality": job.quality.value,
                "status": job.status.value,
                "progress": job.progress,
                "file_url": job.file_url,
                "file_size": job.file_size,
                "error_message": job.error_message,
                "created_at": job.created_at.isoformat(),
                "completed_at": job.completed_at.isoformat() if job.completed_at else None,
            }
            for job in jobs
        ]

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch export jobs: {str(e)}"
        )


@router.delete("/family-tree/export/{export_id}")
async def cancel_export_job(
    export_id: str,
    current_user: User = Depends(get_current_user),
):
    """
    Cancel an export job.

    Args:
        export_id: Export job ID

    Returns:
        dict: Success message
    """
    try:
        with get_db_session() as db:
            job = db.query(ExportJob).filter_by(id=export_id).first()

            if not job:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Export job not found"
                )

            if job.user_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You don't have permission to cancel this export job"
                )

            if job.is_complete:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Cannot cancel job in status: {job.status.value}"
                )

            job.mark_cancelled()
            db.commit()

        return {
            "message": "Export job cancelled successfully"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to cancel export job: {str(e)}"
        )
