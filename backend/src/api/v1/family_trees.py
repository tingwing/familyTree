"""
Family tree API endpoints
"""

from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, Field
from typing import List, Optional

from backend.src.models.family_tree import FamilyTree, PrivacyLevel
from backend.src.services.family_tree import FamilyTreeService
from backend.src.api.middleware.auth import get_current_user, check_permission

router = APIRouter(prefix="/api/v1/family-trees", tags=["Family Trees"])


class CreateFamilyTreeRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Family tree name")
    family_name: str = Field(..., min_length=1, max_length=100, description="Family name")
    description: Optional[str] = Field(None, max_length=1000, description="Description of the family tree")
    privacy_level: str = Field(default="private", description="Privacy level")


class UpdateFamilyTreeRequest(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255, description="Family tree name")
    description: Optional[str] = Field(None, max_length=1000, description="Description of the family tree")
    family_name: Optional[str] = Field(None, min_length=1, max_length=100, description="Family name")
    privacy_level: Optional[str] = Field(None, description="Privacy level")


@router.get("/", response_model=List[dict])
async def get_family_trees(
    skip: int = 0,
    limit: int = 20,
    search: Optional[str] = None,
    family_name: Optional[str] = None,
    privacy_level: Optional[str] = None,
):
    """
    Get all family trees for current user with optional search and filters.

    Args:
        skip: Pagination skip
        limit: Pagination limit
        search: Search query (searches in name and description)
        family_name: Filter by family name
        privacy_level: Filter by privacy level

    Returns:
        List[dict]: List of family trees
    """
    # Get current user from authentication
    current_user = get_current_user()
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )

    try:
        # Query database
        with get_db_session() as db:
            query = db.query(FamilyTree).filter_by(
                FamilyTree.deleted_at == None  # Soft delete filter
            )

            # Apply filters
            if search:
                search_pattern = f"%{search}%"
                query = query.filter(
                    (FamilyTree.name.ilike(search_pattern) |
                     FamilyTree.description.ilike(search_pattern))
                )
            if family_name:
                query = query.filter(FamilyTree.family_name == family_name)
            if privacy_level:
                query = query.filter(FamilyTree.privacy_level == privacy_level)

            # Count total
            total_count = query.count()

            # Apply pagination
            query = query.offset(skip).limit(limit)

            # Execute query
            family_trees = query.all()

        return [
            {
                "id": str(tree.id),
                "name": tree.name,
                "family_name": tree.family_name,
                "description": tree.description,
                "privacy_level": tree.privacy_level.value,
                "member_count": 0,  # TODO: Add actual member count
                "created_at": tree.created_at.isoformat(),
                "updated_at": tree.updated_at.isoformat(),
            }
            for tree in family_trees
        ]

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch family trees: {str(e)}"
        )


@router.get("/{family_tree_id}", response_model=dict)
async def get_family_tree(family_tree_id: str):
    """
    Get family tree by ID.

    Args:
        family_tree_id: Family tree ID

    Returns:
        dict: Family tree details
    """
    # Get current user from authentication
    current_user = get_current_user()
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )

    # Check read permission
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
        # Query database
        with get_db_session() as db:
            tree = db.query(FamilyTree).filter_by(id=family_tree_id).first()

            if not tree:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Family tree not found"
                )

            return {
                "id": str(tree.id),
                "name": tree.name,
                "family_name": tree.family_name,
                "description": tree.description,
                "privacy_level": tree.privacy_level.value,
                "member_count": 0,  # TODO: Add actual member count
                "created_at": tree.created_at.isoformat(),
                "updated_at": tree.updated_at.isoformat(),
            }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch family tree: {str(e)}"
        )


@router.post("/")
async def create_family_tree(request: CreateFamilyTreeRequest):
    """
    Create a new family tree.

    Args:
        request: Family tree creation data

    Returns:
        dict: Created family tree
    """
    # Get current user from authentication
    current_user = get_current_user()
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )

    try:
        # Create family tree
        with get_db_session() as db:
            tree = FamilyTree(
                name=request.name,
                family_name=request.family_name,
                description=request.description,
                privacy_level=PrivacyLevel(request.privacy_level),
                owner_id=current_user.id,
            )

            db.add(tree)
            db.commit()
            db.refresh(tree)

        return {
            "id": str(tree.id),
            "name": tree.name,
            "family_name": tree.family_name,
            "description": tree.description,
            "privacy_level": tree.privacy_level.value,
            "member_count": 0,
            "created_at": tree.created_at.isoformat(),
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create family tree: {str(e)}"
        )


@router.put("/{family_tree_id}")
async def update_family_tree(
    family_tree_id: str,
    request: UpdateFamilyTreeRequest,
):
    """
    Update family tree details.

    Args:
        family_tree_id: Family tree ID
        request: Update data

    Returns:
        dict: Updated family tree
    """
    # Get current user from authentication
    current_user = get_current_user()
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )

    # Check update permission
    has_permission = check_permission(
        current_user=current_user,
        family_tree_id=family_tree_id,
        action="edit_family_tree"
    )
    if not has_permission:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to edit this family tree"
        )

    try:
        # Query database
        with get_db_session() as db:
            tree = db.query(FamilyTree).filter_by(id=family_tree_id).first()

            if not tree:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Family tree not found"
                )

            # Update fields
            update_data = request.dict(exclude_unset=True)

            for field, value in update_data.items():
                if hasattr(tree, field):
                    setattr(tree, field, value)

            tree.updated_at = "NOW()"  # TODO: Use proper datetime

            db.commit()
            db.refresh(tree)

        return {
            "id": str(tree.id),
            "name": tree.name,
            "family_name": tree.family_name,
            "description": tree.description,
            "privacy_level": tree.privacy_level.value,
            "member_count": 0,  # TODO: Add actual member count
            "updated_at": tree.updated_at.isoformat(),
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update family tree: {str(e)}"
        )


@router.delete("/{family_tree_id}")
async def delete_family_tree(family_tree_id: str):
    """
    Delete a family tree (soft delete).

    Args:
        family_tree_id: Family tree ID

    Returns:
        dict: Success message
    """
    # Get current user from authentication
    current_user = get_current_user()
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )

    # Check delete permission
    has_permission = check_permission(
        current_user=current_user,
        family_tree_id=family_tree_id,
        action="delete_family_tree"
    )
    if not has_permission:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to delete this family tree"
        )

    try:
        # Query database
        with get_db_session() as db:
            tree = db.query(FamilyTree).filter_by(id=family_tree_id).first()

            if not tree:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Family tree not found"
                )

            # Soft delete
            tree.deleted_at = "NOW()"  # TODO: Use proper datetime

            db.commit()

        return {
            "message": "Family tree deleted successfully"
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete family tree: {str(e)}"
        )
