"""
Family history API endpoints
"""

from datetime import datetime
from fastapi import APIRouter, HTTPException, status, Depends, Query
from pydantic import BaseModel, Field
from typing import List, Optional

from src.models.family_history import FamilyHistoryEvent, HistoryEventType
from src.models.family_tree import FamilyTree
from src.models.user import User
from src.api.middleware.auth import get_current_user, check_permission
from src.db.connection import get_db_session

router = APIRouter(prefix="/api/v1/family-history", tags=["Family History"])


class CreateHistoryEventRequest(BaseModel):
    family_tree_id: str = Field(..., description="Family tree ID")
    title: str = Field(..., min_length=1, max_length=255, description="Event title")
    event_type: str = Field(..., description="Event type")
    description: Optional[str] = Field(None, description="Event description")
    event_date: str = Field(..., description="Event date (ISO format)")
    location: Optional[str] = Field(None, max_length=255, description="Event location")
    related_member_ids: Optional[List[str]] = Field(None, description="Related member IDs")
    media_urls: Optional[List[str]] = Field(None, description="Media URLs")


class UpdateHistoryEventRequest(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    event_date: Optional[str] = None
    location: Optional[str] = Field(None, max_length=255)
    related_member_ids: Optional[List[str]] = None
    media_urls: Optional[List[str]] = None


@router.get("/family-tree/{family_tree_id}", response_model=List[dict])
async def get_history_events(
    family_tree_id: str,
    current_user: User = Depends(get_current_user),
    skip: int = 0,
    limit: int = Query(20, ge=1, le=100, description="Pagination limit"),
    event_type: Optional[str] = None,
    year: Optional[int] = None,
):
    """
    Get all history events for a family tree.

    Args:
        family_tree_id: Family tree ID
        skip: Pagination skip
        limit: Pagination limit
        event_type: Filter by event type
        year: Filter by year

    Returns:
        List[dict]: Family tree history events
    """
    has_permission = check_permission(
        current_user=current_user,
        family_tree_id=family_tree_id,
        action="read_family_tree"
    )
    if not has_permission:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to view this family tree"
        )

    try:
        with get_db_session() as db:
            tree = db.query(FamilyTree).filter_by(id=family_tree_id).first()
            if not tree:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Family tree not found"
                )

            query = db.query(FamilyHistoryEvent).filter_by(
                family_tree_id=family_tree_id,
                deleted_at=None
            )

            if event_type:
                query = query.filter(FamilyHistoryEvent.event_type == event_type)
            if year:
                query = query.filter(
                    FamilyHistoryEvent.event_date.between(
                        datetime(year, 1, 1),
                        datetime(year, 12, 31, 23, 59, 59)
                    )
                )

            total_count = query.count()

            query = query.order_by(FamilyHistoryEvent.event_date.desc())
            query = query.offset(skip).limit(limit)

            events = query.all()

        return [
            {
                "id": str(event.id),
                "family_tree_id": str(event.family_tree_id),
                "title": event.title,
                "description": event.description,
                "event_type": event.event_type,
                "event_type_display": event.get_event_type_display(),
                "event_date": event.event_date.isoformat(),
                "event_date_display": event.get_event_date_display(),
                "location": event.location,
                "related_member_ids": [str(m) for m in (event.related_member_ids or [])],
                "media_urls": event.media_urls or [],
                "created_by": str(event.created_by),
                "created_by_name": event.created_by_name,
                "is_upcoming": event.is_upcoming(),
                "days_until": event.days_until_event(),
                "is_birth_or_death": event.is_birth_or_death(),
                "is_celebration": event.is_celebration(),
                "created_at": event.created_at.isoformat(),
                "updated_at": event.updated_at.isoformat(),
            }
            for event in events
        ]

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch history events: {str(e)}"
        )


@router.get("/events/{event_id}", response_model=dict)
async def get_history_event(
    event_id: str,
    current_user: User = Depends(get_current_user),
):
    """
    Get a specific history event by ID.

    Args:
        event_id: Event ID

    Returns:
        dict: Event details
    """
    try:
        with get_db_session() as db:
            event = db.query(FamilyHistoryEvent).filter_by(id=event_id, deleted_at=None).first()

            if not event:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="History event not found"
                )

            has_permission = check_permission(
                current_user=current_user,
                family_tree_id=str(event.family_tree_id),
                action="read_family_tree"
            )
            if not has_permission:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You don't have permission to view this event"
                )

            return {
                "id": str(event.id),
                "family_tree_id": str(event.family_tree_id),
                "title": event.title,
                "description": event.description,
                "event_type": event.event_type,
                "event_type_display": event.get_event_type_display(),
                "event_date": event.event_date.isoformat(),
                "event_date_display": event.get_event_date_display(),
                "location": event.location,
                "related_member_ids": [str(m) for m in (event.related_member_ids or [])],
                "media_urls": event.media_urls or [],
                "created_by": str(event.created_by),
                "created_by_name": event.created_by_name,
                "is_upcoming": event.is_upcoming(),
                "days_until": event.days_until_event(),
                "is_birth_or_death": event.is_birth_or_death(),
                "is_celebration": event.is_celebration(),
                "created_at": event.created_at.isoformat(),
                "updated_at": event.updated_at.isoformat(),
            }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch history event: {str(e)}"
        )


@router.post("/")
async def create_history_event(
    request: CreateHistoryEventRequest,
    current_user: User = Depends(get_current_user),
):
    """
    Create a new family history event.

    Args:
        request: Event data

    Returns:
        dict: Created event
    """
    has_permission = check_permission(
        current_user=current_user,
        family_tree_id=request.family_tree_id,
        action="edit_history"
    )
    if not has_permission:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to edit history in this family tree"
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
                event_type = HistoryEventType(request.event_type.lower())
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid event type: {request.event_type}"
                )

            try:
                event_date = datetime.fromisoformat(request.event_date.replace('Z', '+00:00'))
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid event date format. Use ISO format (e.g., 2024-01-01T12:00:00Z)"
                )

            event = FamilyHistoryEvent(
                family_tree_id=request.family_tree_id,
                title=request.title,
                description=request.description,
                event_type=event_type.value,
                event_date=event_date,
                location=request.location,
                related_member_ids=request.related_member_ids,
                media_urls=request.media_urls,
                created_by=current_user.id,
                created_by_name=current_user.username if hasattr(current_user, 'username') else None,
            )

            db.add(event)
            db.commit()
            db.refresh(event)

        return {
            "id": str(event.id),
            "family_tree_id": str(event.family_tree_id),
            "title": event.title,
            "description": event.description,
            "event_type": event.event_type,
            "event_type_display": event.get_event_type_display(),
            "event_date": event.event_date.isoformat(),
            "event_date_display": event.get_event_date_display(),
            "location": event.location,
            "related_member_ids": [str(m) for m in (event.related_member_ids or [])],
            "media_urls": event.media_urls or [],
            "created_by": str(event.created_by),
            "created_by_name": event.created_by_name,
            "is_upcoming": event.is_upcoming(),
            "days_until": event.days_until_event(),
            "is_birth_or_death": event.is_birth_or_death(),
            "is_celebration": event.is_celebration(),
            "created_at": event.created_at.isoformat(),
            "updated_at": event.updated_at.isoformat(),
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create history event: {str(e)}"
        )


@router.put("/events/{event_id}")
async def update_history_event(
    event_id: str,
    request: UpdateHistoryEventRequest,
    current_user: User = Depends(get_current_user),
):
    """
    Update a history event.

    Args:
        event_id: Event ID
        request: Update data

    Returns:
        dict: Updated event
    """
    try:
        with get_db_session() as db:
            event = db.query(FamilyHistoryEvent).filter_by(id=event_id, deleted_at=None).first()

            if not event:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="History event not found"
                )

            has_permission = check_permission(
                current_user=current_user,
                family_tree_id=str(event.family_tree_id),
                action="edit_history"
            )
            if not has_permission:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You don't have permission to edit this event"
                )

            update_data = request.dict(exclude_unset=True)

            for field, value in update_data.items():
                if hasattr(event, field):
                    if field == 'event_date' and value:
                        value = datetime.fromisoformat(value.replace('Z', '+00:00'))
                    setattr(event, field, value)

            db.commit()
            db.refresh(event)

        return {
            "id": str(event.id),
            "family_tree_id": str(event.family_tree_id),
            "title": event.title,
            "description": event.description,
            "event_type": event.event_type,
            "event_type_display": event.get_event_type_display(),
            "event_date": event.event_date.isoformat(),
            "event_date_display": event.get_event_date_display(),
            "location": event.location,
            "related_member_ids": [str(m) for m in (event.related_member_ids or [])],
            "media_urls": event.media_urls or [],
            "created_by": str(event.created_by),
            "created_by_name": event.created_by_name,
            "is_upcoming": event.is_upcoming(),
            "days_until": event.days_until_event(),
            "is_birth_or_death": event.is_birth_or_death(),
            "is_celebration": event.is_celebration(),
            "created_at": event.created_at.isoformat(),
            "updated_at": event.updated_at.isoformat(),
        }

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid data: {str(e)}"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update history event: {str(e)}"
        )


@router.delete("/events/{event_id}")
async def delete_history_event(
    event_id: str,
    current_user: User = Depends(get_current_user),
):
    """
    Delete a history event (soft delete).

    Args:
        event_id: Event ID

    Returns:
        dict: Success message
    """
    try:
        with get_db_session() as db:
            event = db.query(FamilyHistoryEvent).filter_by(id=event_id, deleted_at=None).first()

            if not event:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="History event not found"
                )

            has_permission = check_permission(
                current_user=current_user,
                family_tree_id=str(event.family_tree_id),
                action="edit_history"
            )
            if not has_permission:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You don't have permission to delete this event"
                )

            event.deleted_at = datetime.now()
            db.commit()

        return {
            "message": "History event deleted successfully"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete history event: {str(e)}"
        )
