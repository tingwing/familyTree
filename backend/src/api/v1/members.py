"""
Member API endpoints
"""

from datetime import datetime
from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional

from backend.src.models.family_member import FamilyMember, Gender
from backend.src.models.family_tree import FamilyTree
from backend.src.models.relationship import FamilyRelationship, RelationshipType
from backend.src.api.middleware.auth import get_current_user, check_permission
from backend.src.db.connection import get_db_session

router = APIRouter(prefix="/api/v1/members", tags=["Members"])


class CreateMemberRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Full name")
    first_name: str = Field(..., min_length=1, max_length=100, description="First name")
    last_name: str = Field(..., min_length=1, max_length=100, description="Last name")
    middle_name: Optional[str] = Field(None, max_length=100, description="Middle name")
    gender: Optional[str] = Field(None, description="Gender (male, female, other, unknown)")
    birth_date: Optional[str] = Field(None, description="Birth date (ISO format)")
    death_date: Optional[str] = Field(None, description="Death date (ISO format)")
    birth_location: Optional[str] = Field(None, max_length=255, description="Birth location")
    death_location: Optional[str] = Field(None, max_length=255, description="Death location")
    generation: Optional[int] = Field(None, description="Generation level")
    nickname: Optional[str] = Field(None, max_length=100, description="Nickname")
    avatar_url: Optional[str] = Field(None, max_length=500, description="Avatar URL")
    bio: Optional[str] = Field(None, description="Biography")
    occupation: Optional[str] = Field(None, max_length=100, description="Occupation")
    education: Optional[str] = Field(None, max_length=255, description="Education")
    phone: Optional[str] = Field(None, max_length=20, description="Phone number")
    email: Optional[EmailStr] = None
    address: Optional[str] = Field(None, max_length=500, description="Address")


class UpdateMemberRequest(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    middle_name: Optional[str] = Field(None, max_length=100)
    gender: Optional[str] = None
    birth_date: Optional[str] = None
    death_date: Optional[str] = None
    birth_location: Optional[str] = Field(None, max_length=255)
    death_location: Optional[str] = Field(None, max_length=255)
    generation: Optional[int] = None
    nickname: Optional[str] = Field(None, max_length=100)
    avatar_url: Optional[str] = Field(None, max_length=500)
    bio: Optional[str] = None
    occupation: Optional[str] = Field(None, max_length=100)
    education: Optional[str] = Field(None, max_length=255)
    phone: Optional[str] = Field(None, max_length=20)
    email: Optional[EmailStr] = None
    address: Optional[str] = Field(None, max_length=500)


class CreateRelationshipRequest(BaseModel):
    family_tree_id: str = Field(..., description="Family tree ID")
    from_member_id: str = Field(..., description="From member ID")
    to_member_id: str = Field(..., description="To member ID")
    relationship_type: str = Field(..., description="Relationship type")
    relationship_details: Optional[str] = Field(None, max_length=255, description="Relationship details")
    notes: Optional[str] = Field(None, max_length=1000, description="Additional notes")


@router.get("/family-tree/{family_tree_id}", response_model=List[dict])
async def get_members_for_family_tree(
    family_tree_id: str,
    skip: int = 0,
    limit: int = 20,
    search: Optional[str] = None,
    generation: Optional[int] = None,
    gender: Optional[str] = None,
):
    """
    Get all members for a family tree with optional filters.

    Args:
        family_tree_id: Family tree ID
        skip: Pagination skip
        limit: Pagination limit
        search: Search query (searches in name, nickname)
        generation: Filter by generation
        gender: Filter by gender

    Returns:
        List[dict]: List of family members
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
            # Verify family tree exists
            tree = db.query(FamilyTree).filter_by(id=family_tree_id).first()
            if not tree:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Family tree not found"
                )

            # Build query
            query = db.query(FamilyMember).filter_by(
                family_tree_id=family_tree_id,
                deleted_at=None
            )

            # Apply filters
            if search:
                search_pattern = f"%{search}%"
                query = query.filter(
                    (FamilyMember.name.ilike(search_pattern) |
                     FamilyMember.nickname.ilike(search_pattern))
                )
            if generation:
                query = query.filter(FamilyMember.generation == generation)
            if gender:
                query = query.filter(FamilyMember.gender == gender)

            # Count total
            total_count = query.count()

            # Apply pagination
            query = query.order_by(FamilyMember.generation, FamilyMember.birth_date)
            query = query.offset(skip).limit(limit)

            # Execute query
            members = query.all()

        return [
            {
                "id": str(member.id),
                "family_tree_id": str(member.family_tree_id),
                "name": member.name,
                "first_name": member.first_name,
                "last_name": member.last_name,
                "middle_name": member.middle_name,
                "gender": member.gender.value if member.gender else None,
                "generation": member.generation,
                "birth_date": member.birth_date.isoformat() if member.birth_date else None,
                "death_date": member.death_date.isoformat() if member.death_date else None,
                "birth_location": member.birth_location,
                "death_location": member.death_location,
                "nickname": member.nickname,
                "avatar_url": member.avatar_url,
                "bio": member.bio,
                "occupation": member.occupation,
                "education": member.education,
                "phone": member.phone,
                "email": member.email,
                "address": member.address,
                "age": member.age(),
                "is_deceased": member.is_deceased(),
                "display_name": member.display_name(),
                "created_at": member.created_at.isoformat(),
                "updated_at": member.updated_at.isoformat(),
            }
            for member in members
        ]

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch members: {str(e)}"
        )


@router.get("/{member_id}", response_model=dict)
async def get_member(member_id: str):
    """
    Get family member by ID.

    Args:
        member_id: Member ID

    Returns:
        dict: Member details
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
            member = db.query(FamilyMember).filter_by(id=member_id, deleted_at=None).first()

            if not member:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Member not found"
                )

            # Check read permission
            has_permission = check_permission(
                current_user=current_user,
                family_tree_id=str(member.family_tree_id),
                action="read_family_tree"
            )
            if not has_permission:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You don't have permission to view this member"
                )

            return {
                "id": str(member.id),
                "family_tree_id": str(member.family_tree_id),
                "name": member.name,
                "first_name": member.first_name,
                "last_name": member.last_name,
                "middle_name": member.middle_name,
                "gender": member.gender.value if member.gender else None,
                "generation": member.generation,
                "birth_date": member.birth_date.isoformat() if member.birth_date else None,
                "death_date": member.death_date.isoformat() if member.death_date else None,
                "birth_location": member.birth_location,
                "death_location": member.death_location,
                "nickname": member.nickname,
                "avatar_url": member.avatar_url,
                "bio": member.bio,
                "occupation": member.occupation,
                "education": member.education,
                "phone": member.phone,
                "email": member.email,
                "address": member.address,
                "age": member.age(),
                "is_deceased": member.is_deceased(),
                "display_name": member.display_name(),
                "created_at": member.created_at.isoformat(),
                "updated_at": member.updated_at.isoformat(),
            }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch member: {str(e)}"
        )


@router.post("/")
async def create_member(request: CreateMemberRequest, family_tree_id: str):
    """
    Create a new family member.

    Args:
        request: Member creation data
        family_tree_id: Family tree ID

    Returns:
        dict: Created member
    """
    # Get current user from authentication
    current_user = get_current_user()
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )

    # Check add member permission
    has_permission = check_permission(
        current_user=current_user,
        family_tree_id=family_tree_id,
        action="add_member"
    )
    if not has_permission:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to add members to this family tree"
        )

    try:
        # Query database
        with get_db_session() as db:
            # Verify family tree exists
            tree = db.query(FamilyTree).filter_by(id=family_tree_id).first()
            if not tree:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Family tree not found"
                )

            # Parse dates
            birth_date = None
            death_date = None
            if request.birth_date:
                birth_date = datetime.fromisoformat(request.birth_date.replace('Z', '+00:00')).date()
            if request.death_date:
                death_date = datetime.fromisoformat(request.death_date.replace('Z', '+00:00')).date()

            # Create member
            member = FamilyMember(
                family_tree_id=family_tree_id,
                name=request.name,
                first_name=request.first_name,
                last_name=request.last_name,
                middle_name=request.middle_name,
                gender=Gender(request.gender) if request.gender else None,
                birth_date=birth_date,
                death_date=death_date,
                birth_location=request.birth_location,
                death_location=request.death_location,
                generation=request.generation,
                nickname=request.nickname,
                avatar_url=request.avatar_url,
                bio=request.bio,
                occupation=request.occupation,
                education=request.education,
                phone=request.phone,
                email=request.email,
                address=request.address,
            )

            db.add(member)
            db.commit()
            db.refresh(member)

            # Update family tree member count
            tree.member_count += 1
            db.commit()

        return {
            "id": str(member.id),
            "family_tree_id": str(member.family_tree_id),
            "name": member.name,
            "first_name": member.first_name,
            "last_name": member.last_name,
            "middle_name": member.middle_name,
            "gender": member.gender.value if member.gender else None,
            "generation": member.generation,
            "birth_date": member.birth_date.isoformat() if member.birth_date else None,
            "death_date": member.death_date.isoformat() if member.death_date else None,
            "birth_location": member.birth_location,
            "death_location": member.death_location,
            "nickname": member.nickname,
            "avatar_url": member.avatar_url,
            "bio": member.bio,
            "occupation": member.occupation,
            "education": member.education,
            "phone": member.phone,
            "email": member.email,
            "address": member.address,
            "age": member.age(),
            "is_deceased": member.is_deceased(),
            "display_name": member.display_name(),
            "created_at": member.created_at.isoformat(),
            "updated_at": member.updated_at.isoformat(),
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
            detail=f"Failed to create member: {str(e)}"
        )


@router.put("/{member_id}")
async def update_member(member_id: str, request: UpdateMemberRequest):
    """
    Update family member details.

    Args:
        member_id: Member ID
        request: Update data

    Returns:
        dict: Updated member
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
            member = db.query(FamilyMember).filter_by(id=member_id, deleted_at=None).first()

            if not member:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Member not found"
                )

            # Check edit permission
            has_permission = check_permission(
                current_user=current_user,
                family_tree_id=str(member.family_tree_id),
                action="edit_member"
            )
            if not has_permission:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You don't have permission to edit this member"
                )

            # Update fields
            update_data = request.dict(exclude_unset=True)

            for field, value in update_data.items():
                if hasattr(member, field):
                    # Handle date fields
                    if field in ['birth_date', 'death_date'] and value:
                        value = datetime.fromisoformat(value.replace('Z', '+00:00')).date()
                    # Handle gender field
                    if field == 'gender' and value:
                        value = Gender(value)
                    setattr(member, field, value)

            db.commit()
            db.refresh(member)

        return {
            "id": str(member.id),
            "family_tree_id": str(member.family_tree_id),
            "name": member.name,
            "first_name": member.first_name,
            "last_name": member.last_name,
            "middle_name": member.middle_name,
            "gender": member.gender.value if member.gender else None,
            "generation": member.generation,
            "birth_date": member.birth_date.isoformat() if member.birth_date else None,
            "death_date": member.death_date.isoformat() if member.death_date else None,
            "birth_location": member.birth_location,
            "death_location": member.death_location,
            "nickname": member.nickname,
            "avatar_url": member.avatar_url,
            "bio": member.bio,
            "occupation": member.occupation,
            "education": member.education,
            "phone": member.phone,
            "email": member.email,
            "address": member.address,
            "age": member.age(),
            "is_deceased": member.is_deceased(),
            "display_name": member.display_name(),
            "created_at": member.created_at.isoformat(),
            "updated_at": member.updated_at.isoformat(),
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
            detail=f"Failed to update member: {str(e)}"
        )


@router.delete("/{member_id}")
async def delete_member(member_id: str):
    """
    Delete a family member (soft delete).

    Args:
        member_id: Member ID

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

    try:
        # Query database
        with get_db_session() as db:
            member = db.query(FamilyMember).filter_by(id=member_id, deleted_at=None).first()

            if not member:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Member not found"
                )

            # Check delete permission
            has_permission = check_permission(
                current_user=current_user,
                family_tree_id=str(member.family_tree_id),
                action="delete_member"
            )
            if not has_permission:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You don't have permission to delete this member"
                )

            # Soft delete
            member.deleted_at = datetime.now()

            # Soft delete all relationships
            db.query(FamilyRelationship).filter(
                (FamilyRelationship.from_member_id == member_id) |
                (FamilyRelationship.to_member_id == member_id),
                FamilyRelationship.deleted_at == None
            ).update({"deleted_at": datetime.now()})

            # Update family tree member count
            tree = db.query(FamilyTree).filter_by(id=member.family_tree_id).first()
            if tree and tree.member_count > 0:
                tree.member_count -= 1

            db.commit()

        return {
            "message": "Member deleted successfully"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete member: {str(e)}"
        )


@router.post("/relationships")
async def create_relationship(request: CreateRelationshipRequest):
    """
    Create a relationship between two members.

    Args:
        request: Relationship creation data

    Returns:
        dict: Created relationship
    """
    # Get current user from authentication
    current_user = get_current_user()
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )

    # Check add relationship permission
    has_permission = check_permission(
        current_user=current_user,
        family_tree_id=request.family_tree_id,
        action="add_relationship"
    )
    if not has_permission:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to add relationships to this family tree"
        )

    try:
        # Query database
        with get_db_session() as db:
            # Verify both members exist
            from_member = db.query(FamilyMember).filter_by(
                id=request.from_member_id,
                family_tree_id=request.family_tree_id,
                deleted_at=None
            ).first()
            to_member = db.query(FamilyMember).filter_by(
                id=request.to_member_id,
                family_tree_id=request.family_tree_id,
                deleted_at=None
            ).first()

            if not from_member:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="From member not found"
                )
            if not to_member:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="To member not found"
                )

            # Validate relationship type
            try:
                relationship_type = RelationshipType(request.relationship_type)
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid relationship type: {request.relationship_type}"
                )

            # Create relationship
            relationship = FamilyRelationship(
                family_tree_id=request.family_tree_id,
                from_member_id=request.from_member_id,
                to_member_id=request.to_member_id,
                relationship_type=relationship_type,
                relationship_details=request.relationship_details,
                notes=request.notes,
            )

            db.add(relationship)
            db.commit()
            db.refresh(relationship)

        return {
            "id": str(relationship.id),
            "family_tree_id": str(relationship.family_tree_id),
            "from_member_id": str(relationship.from_member_id),
            "to_member_id": str(relationship.to_member_id),
            "relationship_type": relationship.relationship_type.value,
            "relationship_details": relationship.relationship_details,
            "is_verified": relationship.is_verified,
            "verified_by": relationship.verified_by,
            "verified_at": relationship.verified_at.isoformat() if relationship.verified_at else None,
            "notes": relationship.notes,
            "created_at": relationship.created_at.isoformat(),
            "updated_at": relationship.updated_at.isoformat(),
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create relationship: {str(e)}"
        )


@router.get("/{member_id}/relationships", response_model=List[dict])
async def get_member_relationships(member_id: str):
    """
    Get all relationships for a member.

    Args:
        member_id: Member ID

    Returns:
        List[dict]: List of relationships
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
            # Verify member exists
            member = db.query(FamilyMember).filter_by(id=member_id, deleted_at=None).first()
            if not member:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Member not found"
                )

            # Check read permission
            has_permission = check_permission(
                current_user=current_user,
                family_tree_id=str(member.family_tree_id),
                action="read_family_tree"
            )
            if not has_permission:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You don't have permission to view this family tree"
                )

            # Get all relationships (both incoming and outgoing)
            outgoing = db.query(FamilyRelationship).filter_by(
                from_member_id=member_id,
                deleted_at=None
            ).all()

            incoming = db.query(FamilyRelationship).filter_by(
                to_member_id=member_id,
                deleted_at=None
            ).all()

            relationships = outgoing + incoming

        return [
            {
                "id": str(rel.id),
                "family_tree_id": str(rel.family_tree_id),
                "from_member_id": str(rel.from_member_id),
                "to_member_id": str(rel.to_member_id),
                "relationship_type": rel.relationship_type.value,
                "relationship_details": rel.relationship_details,
                "is_verified": rel.is_verified,
                "verified_by": rel.verified_by,
                "verified_at": rel.verified_at.isoformat() if rel.verified_at else None,
                "notes": rel.notes,
                "created_at": rel.created_at.isoformat(),
                "updated_at": rel.updated_at.isoformat(),
            }
            for rel in relationships
        ]

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch relationships: {str(e)}"
        )


@router.delete("/relationships/{relationship_id}")
async def delete_relationship(relationship_id: str):
    """
    Delete a relationship (soft delete).

    Args:
        relationship_id: Relationship ID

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

    try:
        # Query database
        with get_db_session() as db:
            relationship = db.query(FamilyRelationship).filter_by(
                id=relationship_id,
                deleted_at=None
            ).first()

            if not relationship:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Relationship not found"
                )

            # Check delete permission
            has_permission = check_permission(
                current_user=current_user,
                family_tree_id=str(relationship.family_tree_id),
                action="delete_relationship"
            )
            if not has_permission:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You don't have permission to delete this relationship"
                )

            # Soft delete
            relationship.deleted_at = datetime.now()
            db.commit()

        return {
            "message": "Relationship deleted successfully"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete relationship: {str(e)}"
        )
