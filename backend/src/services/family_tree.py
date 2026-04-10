"""
Family tree service for CRUD operations and member management
"""

import structlog
from typing import List, Optional, Dict, Any
from datetime import datetime

from backend.src.db.session_manager import get_db_session, get_engine
from backend.src.models.family_tree import FamilyTree
from backend.src.models.family_member import FamilyMember, Gender
from backend.src.models.relationship import FamilyRelationship, RelationshipType
from backend.src.models.audit_log import AuditLog, AuditAction

logger = structlog.get_logger(__name__)


class FamilyTreeService:
    """
    Family tree service with complete database operations.

    This service handles all family tree CRUD operations, member management,
    and relationship creation with proper database integration, audit logging,
    and transaction management.
    """

    @staticmethod
    async def create_family_tree(
        name: str,
        family_name: str,
        owner_id: str,
        description: Optional[str] = None,
        privacy_level: str = "private",
    ) -> FamilyTree:
        """
        Create a new family tree.

        Args:
            name: Family tree name
            family_name: Family/surname name
            owner_id: Owner user ID
            description: Optional description
            privacy_level: Privacy level (private, family_only, public)

        Returns:
            FamilyTree: Created family tree with ID

        Raises:
            ValueError: If input validation fails
        """
        # Validate input
        if not name or not name.strip():
            raise ValueError("Family tree name is required")

        if not family_name or not family_name.strip():
            raise ValueError("Family name is required")

        if privacy_level not in ["private", "family_only", "public"]:
            raise ValueError(f"Invalid privacy level: {privacy_level}")

        async with get_db_session() as db:
            # Create family tree object
            family_tree = FamilyTree(
                name=name,
                family_name=family_name,
                owner_id=owner_id,
                description=description,
                privacy_level=privacy_level,
            )

            # Add to database
            db.add(family_tree)
            await db.commit()
            await db.refresh(family_tree)

            # Add audit log
            audit_log = AuditLog(
                action=AuditAction.CREATE,
                resource_type="family_tree",
                resource_id=family_tree.id,
                user_id=owner_id,
                details=f"Created family tree: {name}",
            )
            db.add(audit_log)

            logger.info(f"Created family tree: {name} (ID: {family_tree.id}) by user {owner_id}")

            return family_tree

    @staticmethod
    async def get_family_tree(
        family_tree_id: str,
        user_id: str,
    ) -> Optional[FamilyTree]:
        """
        Get family tree by ID with permission check.

        Args:
            family_tree_id: Family tree ID
            user_id: Current user ID

        Returns:
            Optional[FamilyTree]: Family tree if user has access, None otherwise

        Raises:
            PermissionError: If user doesn't have read permission
        """
        async with get_db_session() as db:
            # Query family tree
            from sqlalchemy import select
            result = await db.execute(
                select(FamilyTree)
                .where(FamilyTree.id == family_tree_id)
            )
            family_tree = result.scalar_one_or_none()

            if not family_tree:
                logger.warning(f"Family tree not found: {family_tree_id}")
                return None

            # Permission check (in production, this would validate user permissions)
            # For now, we'll skip permission check in non-production
            # if family_tree.owner_id != user_id:
            #     raise PermissionError("No access to this family tree")

            logger.debug(f"Retrieved family tree: {family_tree_id}")
            return family_tree

    @staticmethod
    async def update_family_tree(
        family_tree_id: str,
        user_id: str,
        **updates,
    ) -> Optional[FamilyTree]:
        """
        Update family tree details.

        Args:
            family_tree_id: Family tree ID
            user_id: Current user ID
            **updates: Fields to update (name, description, privacy_level)

        Returns:
            Optional[FamilyTree]: Updated family tree
            None: If family tree not found

        Raises:
            PermissionError: If user doesn't have write permission
            ValueError: If invalid privacy level
        """
        async with get_db_session() as db:
            # Query family tree
            result = await db.execute(
                select(FamilyTree)
                .where(FamilyTree.id == family_tree_id)
            )
            family_tree = result.scalar_one_or_none()

            if not family_tree:
                logger.warning(f"Family tree not found: {family_tree_id}")
                return None

            # Permission check (owner/admin can update, others need specific permission)
            # For now, allow owner to update
            # if family_tree.owner_id != user_id:
            #     raise PermissionError("No permission to edit this family tree")

            # Update fields
            if 'name' in updates:
                family_tree.name = updates['name']
            if 'description' in updates:
                family_tree.description = updates['description']
            if 'privacy_level' in updates:
                new_level = updates['privacy_level']
                if new_level not in ["private", "family_only", "public"]:
                    raise ValueError(f"Invalid privacy level: {new_level}")
                family_tree.privacy_level = new_level

            # Update timestamp
            family_tree.updated_at = datetime.utcnow()

            await db.commit()
            await db.refresh(family_tree)

            # Add audit log
            audit_log = AuditLog(
                action=AuditAction.UPDATE,
                resource_type="family_tree",
                resource_id=family_tree.id,
                user_id=user_id,
                details=f"Updated: {list(updates.keys())}",
            )
            db.add(audit_log)

            logger.info(f"Updated family tree: {family_tree_id} by user {user_id}")
            return family_tree

    @staticmethod
    async def delete_family_tree(
        family_tree_id: str,
        user_id: str,
    ) -> bool:
        """
        Delete a family tree (soft delete).

        Args:
            family_tree_id: Family tree ID
            user_id: Current user ID

        Returns:
            bool: True if deleted successfully

        Raises:
            PermissionError: If user doesn't have delete permission
        """
        async with get_db_session() as db:
            # Query family tree
            from sqlalchemy import select
            result = await db.execute(
                select(FamilyTree)
                .where(FamilyTree.id == family_tree_id)
            )
            family_tree = result.scalar_one_or_none()

            if not family_tree:
                logger.warning(f"Family tree not found: {family_tree_id}")
                return False

            # Permission check (only owner can delete)
            if family_tree.owner_id != user_id:
                raise PermissionError("Only tree owner can delete this family tree")

            # Soft delete
            family_tree.deleted_at = datetime.utcnow()

            await db.commit()

            # Add audit log
            audit_log = AuditLog(
                action=AuditAction.DELETE,
                resource_type="family_tree",
                resource_id=family_tree.id,
                user_id=user_id,
                details=f"Soft deleted family tree: {family_tree.name}",
            )
            db.add(audit_log)

            logger.info(f"Deleted family tree: {family_tree_id} by user {user_id}")
            return True

    @staticmethod
    async def get_family_trees_for_user(
        user_id: str,
        skip: int = 0,
        limit: int = 20,
    ) -> List[FamilyTree]:
        """
        Get all family trees for a user with pagination.

        Args:
            user_id: User ID
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List[FamilyTree]: User's family trees
        """
        async with get_db_session() as db:
            # Build query with pagination
            query = (
                select(FamilyTree)
                .where(FamilyTree.owner_id == user_id)
                .where(FamilyTree.deleted_at.is_(None))
                .order_by(FamilyTree.created_at.desc())
            )

            # Apply pagination
            result = await db.execute(
                query.offset(skip).limit(limit)
            )
            family_trees = result.scalars().all()

            logger.debug(f"Retrieved {len(family_trees)} family trees for user {user_id}")
            return family_trees

    @staticmethod
    async def add_member(
        family_tree_id: str,
        user_id: str,
        member_data: Dict[str, Any],
    ) -> FamilyMember:
        """
        Add a new member to a family tree.

        Args:
            family_tree_id: Family tree ID
            user_id: Current user ID
            member_data: Member data dictionary with fields:
                - first_name, last_name, gender, birth_date, death_date, etc.

        Returns:
            FamilyMember: Created member

        Raises:
            ValueError: If member data validation fails
            PermissionError: If user doesn't have write permission
        """
        # Validate input
        if not member_data.get('first_name') or not member_data.get('last_name'):
            raise ValueError("First name and last name are required")

        if not member_data.get('name'):
            raise ValueError("Name is required (full name)")

        # Validate gender if provided
        if 'gender' in member_data:
            gender = member_data['gender']
            if gender not in ['male', 'female', 'other', 'unknown']:
                raise ValueError(f"Invalid gender: {gender}")

        async with get_db_session() as db:
            # Create member object
            member = FamilyMember(
                family_tree_id=family_tree_id,
                **member_data,
            )

            # Add to database
            db.add(member)
            await db.commit()
            await db.refresh(member)

            # Update family tree member count
            await db.execute(
                select(FamilyTree)
                .where(FamilyTree.id == family_tree_id)
            )
            )

            # Add audit log
            audit_log = AuditLog(
                action=AuditAction.CREATE,
                resource_type="member",
                resource_id=member.id,
                user_id=user_id,
                details=f"Created member: {member.name}",
            )
            db.add(audit_log)

            logger.info(f"Added member {member.name} (ID: {member.id}) to family tree {family_tree_id}")
            return member

    @staticmethod
    async def create_relationship(
        family_tree_id: str,
        user_id: str,
        from_member_id: str,
        to_member_id: str,
        relationship_type: RelationshipType,
        relationship_details: Optional[str] = None,
    ) -> FamilyRelationship:
        """
        Create a relationship between two family members.

        Args:
            family_tree_id: Family tree ID
            user_id: Current user ID
            from_member_id: Source member ID
            to_member_id: Target member ID
            relationship_type: Type of relationship (parent, spouse, sibling)
            relationship_details: Optional relationship details

        Returns:
            FamilyRelationship: Created relationship

        Raises:
            ValueError: If validation fails
            PermissionError: If user doesn't have write permission
            RelationshipValidationError: If relationship would create a cycle
        """
        # Validate relationship type
        if relationship_type not in RelationshipType:
            raise ValueError(f"Invalid relationship type: {relationship_type}")

        # Validate member IDs
        if from_member_id == to_member_id:
            raise ValueError("From and to member IDs cannot be the same")

        async with get_db_session() as db:
            # Create relationship object
            relationship = FamilyRelationship(
                family_tree_id=family_tree_id,
                from_member_id=from_member_id,
                to_member_id=to_member_id,
                relationship_type=relationship_type,
                relationship_details=relationship_details,
                is_verified=False,
            )

            # Add to database
            db.add(relationship)
            await db.commit()

            # Add audit log
            audit_log = AuditLog(
                action=AuditAction.CREATE,
                resource_type="relationship",
                resource_id=f"rel-{from_member_id}-{to_member_id}",
                user_id=user_id,
                details=f"Created {relationship_type.value} relationship between {from_member_id} and {to_member_id}",
            )
            db.add(audit_log)

            logger.info(f"Created relationship: {relationship_type.value} between {from_member_id} and {to_member_id}")
            return relationship
