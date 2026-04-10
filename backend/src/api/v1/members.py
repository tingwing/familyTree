"""
Member API endpoints
"""

from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, EmailStr, Field
from typing import List, Optional

from backend.src.models.family_member import FamilyMember
from backend.src.services.member import MemberService

router = APIRouter(prefix="/api/v1/members", tags=["Members"])


class CreateMemberRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    lastName: str = Field(..., min_length=1, max_length=100)
    gender: Optional[str] = None
    birthDate: Optional[str] = None
    generation: Optional[int] = None
    nickname: Optional[str] = None
    phone: Optional[str] = Field(None, max_length=20)
    email: Optional[EmailStr] = None
    bio: Optional[str] = None


class UpdateMemberRequest(BaseModel):
    name: Optional[str] = None
    lastName: Optional[str] = None
    gender: Optional[str] = None
    birthDate: Optional[str] = None
    generation: Optional[int] = None
    nickname: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    bio: Optional[str] = None


class CreateRelationshipRequest(BaseModel):
    from_member_id: str
    to_member_id: str
    relationship_type: str
    relationship_details: Optional[str] = None


@router.get("/family-tree/{family_tree_id}")
async def get_members_for_family_tree(
    family_tree_id: str,
    skip: int = 0,
    limit: int = 20,
):
    """
    Get all members for a family tree.
    """
    # TODO: Implement with permission check
    # user_id = get_current_user_id()
    # members = await MemberService.get_members_for_family_tree(
    #     family_tree_id, user_id, skip, limit
    # )

    # Placeholder return
    return [
        {
            "id": f"member-{i}",
            "family_tree_id": family_tree_id,
            "name": f"Member {i}",
            "first_name": "张",
            "last_name": f"{i}",
            "gender": i % 2 == 0 and "male" or "female",
            "generation": i // 5 + 1,
            "birth_date": "2024-01-01T00:00:00Z",
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-01T00:00:00Z",
        }
        for i in range(1, 11)
    ]


@router.get("/{member_id}")
async def get_member(member_id: str):
    """
    Get family member by ID.
    """
    # TODO: Implement with permission check
    # user_id = get_current_user_id()
    # member = await MemberService.get_member(member_id, family_tree_id, user_id)

    # Placeholder return
    return {
        "id": member_id,
        "family_tree_id": "placeholder-tree-id",
        "name": "Sample Member",
        "first_name": "张",
        "last_name": "三",
        "gender": "male",
        "generation": 1,
        "birth_date": "1980-01-01T00:00:00Z",
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": "2024-01-01T00:00:00Z",
    }


@router.post("/")
async def create_member(request: CreateMemberRequest):
    """
    Create a new family member.
    """
    # TODO: Implement with authentication, validation, and audit log
    # user_id = get_current_user_id()
    # member = await MemberService.create_member(
    #     family_tree_id,
    #     user_id,
    #     member_data=request.dict()
    # )

    return {
        "id": "new-member-id",
        "family_tree_id": "placeholder-tree-id",
        "name": f"{request.name} {request.lastName}",
        "first_name": request.name,
        "last_name": request.lastName,
        "gender": request.gender or "other",
        "generation": request.generation or 1,
        "birth_date": request.birthDate,
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": "2024-01-01T00:00:00Z",
    }


@router.put("/{member_id}")
async def update_member(member_id: str, request: UpdateMemberRequest):
    """
    Update family member details.
    """
    # TODO: Implement with permission check and audit log
    # user_id = get_current_user_id()
    # member = await MemberService.update_member(member_id, family_tree_id, user_id, **request.dict(exclude_unset=True))

    return {"message": "Member updated successfully"}


@router.delete("/{member_id}")
async def delete_member(member_id: str):
    """
    Delete a family member (soft delete).
    """
    # TODO: Implement with permission check and audit log
    # user_id = get_current_user_id()
    # await MemberService.delete_member(member_id, family_tree_id, user_id)

    return {"message": "Member deleted successfully"}


@router.post("/relationships")
async def create_relationship(request: CreateRelationshipRequest):
    """
    Create a relationship between two members.
    """
    # TODO: Implement with validation, cycle detection, and audit log
    # user_id = get_current_user_id()
    # family_tree_id = request.family_tree_id or get_current_family_tree_id()
    # relationship = await MemberService.create_relationship(
    #     family_tree_id, user_id,
    #     request.from_member_id,
    #     request.to_member_id,
    #     request.relationship_type,
    #     request.relationship_details
    # )

    return {
        "id": "new-relationship-id",
        "family_tree_id": "placeholder-tree-id",
        "from_member_id": request.from_member_id,
        "to_member_id": request.to_member_id,
        "relationship_type": request.relationship_type,
        "is_verified": False,
        "created_at": "2024-01-01T00:00:00Z",
    }


@router.get("/{member_id}/relationships")
async def get_member_relationships(member_id: str):
    """
    Get all relationships for a member.
    """
    # TODO: Implement with permission check
    # user_id = get_current_user_id()
    # relationships = await MemberService.get_relationships_for_member(member_id, family_tree_id, user_id)

    # Placeholder return
    return [
        {
            "id": f"rel-{i}",
            "family_tree_id": "placeholder-tree-id",
            "from_member_id": member_id,
            "to_member_id": f"relative-{i}",
            "relationship_type": "father" if i % 4 == 1 else "mother",
            "is_verified": True,
            "relationship_details": "详细说明" if i % 2 == 0 else None,
        }
        for i in range(1, 4)
    ]


@router.delete("/relationships/{relationship_id}")
async def delete_relationship(relationship_id: str):
    """
    Delete a relationship (soft delete).
    """
    # TODO: Implement with permission check
    # user_id = get_current_user_id()
    # await MemberService.delete_relationship(relationship_id, family_tree_id, user_id)

    return {"message": "Relationship deleted successfully"}
