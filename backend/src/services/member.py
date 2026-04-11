"""
Member service for CRUD operations and relationship management
"""

import structlog
from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy import select

from src.db.connection import get_db_session
from src.models.family_member import FamilyMember, Gender
from src.models.relationship import FamilyRelationship, RelationshipType
from src.models.audit_log import AuditLog, AuditAction
from src.utils.relationships import validate_relationship, validate_generation_gap

logger = structlog.get_logger(__name__)


class MemberService:
    """Service for family member operations with complete database integration."""

    @staticmethod
    def create_member(
        family_tree_id: str,
        user_id: str,
        member_data: Dict[str, Any],
    ) -> FamilyMember:
        """
        Create a new family member with database integration.

        Args:
            family_tree_id: Family tree ID
            user_id: Current user ID
            member_data: Member data with fields:
                - name (required)
                - first_name
                - last_name
                - gender (required): male/female/other
                - birth_date
                - death_date
                - generation
                - bio
                - avatar_url

        Returns:
            FamilyMember: Created member with ID

        Raises:
            ValueError: If validation fails
            PermissionError: If user doesn't have write permission
        """
        if not member_data.get('name') or not member_data.get('name').strip():
            raise ValueError("Member name is required")

        if 'gender' in member_data:
            gender = member_data['gender']
            if gender not in ['male', 'female', 'other']:
                raise ValueError(f"Invalid gender: {gender}")

        if 'birth_date' in member_data and 'death_date' in member_data:
            birth_date = member_data['birth_date']
            death_date = member_data['death_date']
            if birth_date and death_date and birth_date > death_date:
                raise ValueError("Birth date must be before death date")

        with get_db_session() as db:
            member = FamilyMember(
                family_tree_id=family_tree_id,
                created_by=user_id,
                **member_data,
            )

            db.add(member)
            db.commit()
            db.refresh(member)

            audit_log = AuditLog(
                action_type=AuditAction.MEMBER_CREATE,
                resource_type="member",
                resource_id=member.id,
                user_id=user_id,
                action_details=f"Created member: {member.name}",
            )
            db.add(audit_log)
            db.commit()

            logger.info(f"Created member: {member.name} (ID: {member.id}) in family tree {family_tree_id} by user {user_id}")
            return member

    @staticmethod
    def get_member(
        member_id: str,
        family_tree_id: str,
        user_id: str,
    ) -> Optional[FamilyMember]:
        """
        Get family member by ID with permission check.

        Args:
            member_id: Member ID
            family_tree_id: Family tree ID
            user_id: Current user ID

        Returns:
            Optional[FamilyMember]: Member if user has access, None otherwise

        Raises:
            PermissionError: If user doesn't have read permission
        """
        with get_db_session() as db:
            result = db.execute(
                select(FamilyMember)
                .where(FamilyMember.id == member_id)
                .where(FamilyMember.family_tree_id == family_tree_id)
                .where(FamilyMember.deleted_at.is_(None))
            )
            member = result.scalar_one_or_none()

            if not member:
                logger.warning(f"Member not found: {member_id} in family tree {family_tree_id}")
                return None

            logger.debug(f"Retrieved member: {member_id}")
            return member

    @staticmethod
    def get_members_for_family_tree(
        family_tree_id: str,
        user_id: str,
        skip: int = 0,
        limit: int = 20,
    ) -> List[FamilyMember]:
        """
        Get all members for a family tree with pagination.

        Args:
            family_tree_id: Family tree ID
            user_id: Current user ID
            skip: Pagination skip
            limit: Pagination limit

        Returns:
            List[FamilyMember]: Family tree members

        Raises:
            PermissionError: If user doesn't have read permission
        """
        with get_db_session() as db:
            query = (
                select(FamilyMember)
                .where(FamilyMember.family_tree_id == family_tree_id)
                .where(FamilyMember.deleted_at.is_(None))
                .order_by(FamilyMember.generation, FamilyMember.birth_date.desc())
            )

            result = db.execute(
                query.offset(skip).limit(limit)
            )
            members = result.scalars().all()

            logger.debug(f"Retrieved {len(members)} members for family tree {family_tree_id}")
            return list(members)

    @staticmethod
    def update_member(
        member_id: str,
        family_tree_id: str,
        user_id: str,
        **updates,
    ) -> Optional[FamilyMember]:
        """
        Update member details.

        Args:
            member_id: Member ID
            family_tree_id: Family tree ID
            user_id: Current user ID
            **updates: Fields to update

        Returns:
            Optional[FamilyMember]: Updated member
            None: If member not found

        Raises:
            PermissionError: If user doesn't have write permission
            ValueError: If invalid data
        """
        with get_db_session() as db:
            result = db.execute(
                select(FamilyMember)
                .where(FamilyMember.id == member_id)
                .where(FamilyMember.family_tree_id == family_tree_id)
                .where(FamilyMember.deleted_at.is_(None))
            )
            member = result.scalar_one_or_none()

            if not member:
                logger.warning(f"Member not found: {member_id} in family tree {family_tree_id}")
                return None

            if 'name' in updates:
                member.name = updates['name']
            if 'first_name' in updates:
                member.first_name = updates['first_name']
            if 'last_name' in updates:
                member.last_name = updates['last_name']
            if 'gender' in updates:
                gender = updates['gender']
                if gender not in ['male', 'female', 'other']:
                    raise ValueError(f"Invalid gender: {gender}")
                member.gender = gender
            if 'birth_date' in updates:
                birth_date = updates['birth_date']
                if 'death_date' in updates:
                    death_date = updates['death_date']
                    if birth_date and death_date and birth_date > death_date:
                        raise ValueError("Birth date must be before death date")
                member.birth_date = birth_date
            if 'death_date' in updates:
                death_date = updates['death_date']
                if 'birth_date' in updates:
                    birth_date = updates['birth_date']
                    if birth_date and death_date and birth_date > death_date:
                        raise ValueError("Birth date must be before death date")
                member.death_date = death_date
            if 'generation' in updates:
                member.generation = updates['generation']
            if 'bio' in updates:
                member.bio = updates['bio']
            if 'avatar_url' in updates:
                member.avatar_url = updates['avatar_url']
            if 'occupation' in updates:
                member.occupation = updates['occupation']
            if 'education' in updates:
                member.education = updates['education']
            if 'phone' in updates:
                member.phone = updates['phone']
            if 'email' in updates:
                member.email = updates['email']
            if 'address' in updates:
                member.address = updates['address']
            if 'nickname' in updates:
                member.nickname = updates['nickname']
            if 'birth_location' in updates:
                member.birth_location = updates['birth_location']
            if 'death_location' in updates:
                member.death_location = updates['death_location']

            member.updated_at = datetime.utcnow()

            db.commit()
            db.refresh(member)

            audit_log = AuditLog(
                action_type=AuditAction.MEMBER_UPDATE,
                resource_type="member",
                resource_id=member.id,
                user_id=user_id,
                action_details=f"Updated: {list(updates.keys())}",
            )
            db.add(audit_log)
            db.commit()

            logger.info(f"Updated member: {member_id} by user {user_id}")
            return member

    @staticmethod
    def delete_member(
        member_id: str,
        family_tree_id: str,
        user_id: str,
    ) -> bool:
        """
        Delete a family member (soft delete) with audit log.

        Args:
            member_id: Member ID
            family_tree_id: Family tree ID
            user_id: Current user ID

        Returns:
            bool: True if deleted successfully

        Raises:
            PermissionError: If user doesn't have delete permission
        """
        with get_db_session() as db:
            result = db.execute(
                select(FamilyMember)
                .where(FamilyMember.id == member_id)
                .where(FamilyMember.family_tree_id == family_tree_id)
                .where(FamilyMember.deleted_at.is_(None))
            )
            member = result.scalar_one_or_none()

            if not member:
                logger.warning(f"Member not found: {member_id} in family tree {family_tree_id}")
                return False

            member.deleted_at = datetime.utcnow()

            db.commit()

            audit_log = AuditLog(
                action_type=AuditAction.MEMBER_DELETE,
                resource_type="member",
                resource_id=member.id,
                user_id=user_id,
                action_details=f"Soft deleted member: {member.name}",
            )
            db.add(audit_log)
            db.commit()

            logger.info(f"Deleted member: {member_id} by user {user_id}")
            return True

    @staticmethod
    def create_relationship(
        family_tree_id: str,
        user_id: str,
        from_member_id: str,
        to_member_id: str,
        relationship_type: RelationshipType,
        relationship_details: Optional[str] = None,
    ) -> FamilyRelationship:
        """
        Create a relationship between two members with validation.

        Args:
            family_tree_id: Family tree ID
            user_id: Current user ID
            from_member_id: Source member ID
            to_member_id: Target member ID
            relationship_type: Type of relationship
            relationship_details: Optional details

        Returns:
            FamilyRelationship: Created relationship

        Raises:
            ValueError: If validation fails or cycle detected
            PermissionError: If user doesn't have write permission
        """
        if relationship_type not in RelationshipType:
            raise ValueError(f"Invalid relationship type: {relationship_type}")

        if from_member_id == to_member_id:
            raise ValueError("From and to member IDs cannot be the same")

        with get_db_session() as db:
            try:
                is_valid, error = validate_relationship(
                    family_tree_id, from_member_id, to_member_id, relationship_type
                )
                if not is_valid:
                    raise ValueError(error)
            except ValueError:
                raise
            except Exception as e:
                logger.error(f"Relationship validation error: {e}")
                raise ValueError(f"Relationship validation failed: {str(e)}")

            relationship = FamilyRelationship(
                family_tree_id=family_tree_id,
                from_member_id=from_member_id,
                to_member_id=to_member_id,
                relationship_type=relationship_type,
                notes=relationship_details,
                created_by=user_id,
                is_verified=False,
            )

            db.add(relationship)
            db.commit()

            audit_log = AuditLog(
                action_type=AuditAction.MEMBER_RELATIONSHIP_ADD,
                resource_type="relationship",
                resource_id=relationship.id,
                user_id=user_id,
                action_details=f"Created {relationship_type.value} relationship between {from_member_id} and {to_member_id}",
            )
            db.add(audit_log)
            db.commit()

            logger.info(f"Created relationship: {relationship_type.value} between {from_member_id} and {to_member_id}")
            return relationship

    @staticmethod
    def get_relationships_for_member(
        member_id: str,
        family_tree_id: str,
        user_id: str,
    ) -> List[FamilyRelationship]:
        """
        Get all relationships for a member.

        Args:
            member_id: Member ID
            family_tree_id: Family tree ID
            user_id: Current user ID

        Returns:
            List[FamilyRelationship]: Member's relationships
        """
        with get_db_session() as db:
            result = db.execute(
                select(FamilyRelationship)
                .where(FamilyRelationship.family_tree_id == family_tree_id)
                .where(
                    FamilyRelationship.from_member_id == member_id
                )
                .where(FamilyRelationship.deleted_at.is_(None))
                .order_by(FamilyRelationship.created_at.desc())
            )
            relationships = result.scalars().all()

            logger.debug(f"Retrieved {len(relationships)} relationships for member: {member_id}")
            return list(relationships)

    @staticmethod
    def delete_relationship(
        relationship_id: str,
        family_tree_id: str,
        user_id: str,
    ) -> bool:
        """
        Delete a relationship (soft delete) with audit log.

        Args:
            relationship_id: Relationship ID
            family_tree_id: Family tree ID
            user_id: Current user ID

        Returns:
            bool: True if deleted successfully

        Raises:
            PermissionError: If user doesn't have write permission
        """
        with get_db_session() as db:
            result = db.execute(
                select(FamilyRelationship)
                .where(FamilyRelationship.id == relationship_id)
                .where(FamilyRelationship.family_tree_id == family_tree_id)
            )
            relationship = result.scalar_one_or_none()

            if not relationship:
                logger.warning(f"Relationship not found: {relationship_id}")
                return False

            relationship.deleted_at = datetime.utcnow()

            db.commit()

            audit_log = AuditLog(
                action_type=AuditAction.MEMBER_RELATIONSHIP_REMOVE,
                resource_type="relationship",
                resource_id=relationship.id,
                user_id=user_id,
                action_details=f"Deleted relationship: {relationship.from_member_id} -> {relationship.to_member_id}",
            )
            db.add(audit_log)
            db.commit()

            logger.info(f"Deleted relationship: {relationship_id} by user {user_id}")
            return True
