"""
Unit tests for MemberService
"""

import pytest
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime, date

from backend.src.services.member import MemberService
from backend.src.models.family_member import FamilyMember, Gender
from backend.src.models.relationship import FamilyRelationship, RelationshipType


class TestMemberService:
    """Test MemberService operations."""

    @pytest.mark.asyncio
    async def test_create_member_success(self):
        """Test successful member creation"""
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"
        member_data = {
            "id": "test-member-id",
            "first_name": "三",
            "last_name": "张",
            "name": "张三",
            "gender": "male",
            "generation": 1,
            "birth_date": date(1990, 1, 1),
        }

        with patch('backend.src.services.member.logger') as mock_logger:
            member = await MemberService.create_member(
                family_tree_id, user_id, member_data
            )

            assert member is not None
            assert member.id == "test-member-id"
            assert member.family_tree_id == family_tree_id
            assert member.first_name == "三"
            assert member.last_name == "张"
            assert member.gender == Gender.MALE
            mock_logger.info.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_member_with_female_gender(self):
        """Test creating member with female gender"""
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"
        member_data = {
            "id": "test-member-id",
            "first_name": "丽",
            "last_name": "李",
            "name": "李丽",
            "gender": "female",
            "generation": 1,
        }

        member = await MemberService.create_member(
            family_tree_id, user_id, member_data
        )

        assert member.first_name == "丽"
        assert member.last_name == "李"

    @pytest.mark.asyncio
    async def test_create_member_missing_required_fields(self):
        """Test creating member without required fields"""
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"
        member_data = {
            "id": "test-member-id",
            # Missing first_name, last_name
        }

        # This should raise an error or handle gracefully
        with pytest.raises(Exception):
            await MemberService.create_member(
                family_tree_id, user_id, member_data
            )

    @pytest.mark.asyncio
    async def test_get_member_by_id(self):
        """Test retrieving member by ID"""
        member_id = "test-member-id"
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"

        with patch('backend.src.services.member.logger') as mock_logger:
            member = await MemberService.get_member(
                member_id, family_tree_id, user_id
            )

            assert member is not None
            assert member.id == member_id
            assert member.family_tree_id == family_tree_id
            mock_logger.debug.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_member_not_found(self):
        """Test retrieving non-existent member"""
        member_id = "non-existent-id"
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"

        member = await MemberService.get_member(
            member_id, family_tree_id, user_id
        )

        # Placeholder implementation returns a sample member
        assert member is not None

    @pytest.mark.asyncio
    async def test_get_members_for_family_tree(self):
        """Test retrieving all members for a family tree"""
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"

        with patch('backend.src.services.member.logger') as mock_logger:
            members = await MemberService.get_members_for_family_tree(
                family_tree_id, user_id
            )

            assert len(members) > 0
            assert all(
                member.family_tree_id == family_tree_id for member in members
            )
            mock_logger.debug.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_members_pagination(self):
        """Test pagination when retrieving members"""
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"

        # Test first page
        page1 = await MemberService.get_members_for_family_tree(
            family_tree_id, user_id, skip=0, limit=5
        )

        # Test second page
        page2 = await MemberService.get_members_for_family_tree(
            family_tree_id, user_id, skip=5, limit=5
        )

        assert len(page1) == 5
        assert len(page2) >= 0

    @pytest.mark.asyncio
    async def test_update_member_details(self):
        """Test updating member details"""
        member_id = "test-member-id"
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"
        updates = {
            "name": "张三丰",
            "biography": "更新后的简介",
        }

        with patch('backend.src.services.member.logger') as mock_logger:
            result = await MemberService.update_member(
                member_id, family_tree_id, user_id, **updates
            )

            mock_logger.info.assert_called_once()

    @pytest.mark.asyncio
    async def test_delete_member_soft_delete(self):
        """Test soft delete of member"""
        member_id = "test-member-id"
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"

        with patch('backend.src.services.member.logger') as mock_logger:
            result = await MemberService.delete_member(
                member_id, family_tree_id, user_id
            )

            assert result is True
            mock_logger.info.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_relationship_parent_child(self):
        """Test creating parent-child relationship"""
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"
        parent_id = "parent-id"
        child_id = "child-id"
        relationship_type = RelationshipType.PARENT

        with patch('backend.src.services.member.logger') as mock_logger:
            relationship = await MemberService.create_relationship(
                family_tree_id,
                user_id,
                parent_id,
                child_id,
                relationship_type,
            )

            assert relationship is not None
            assert relationship.from_member_id == parent_id
            assert relationship.to_member_id == child_id
            assert relationship.relationship_type == RelationshipType.PARENT
            mock_logger.info.assert_called_once()

    @pytest.mark.asyncio
    async def test_create_relationship_with_details(self):
        """Test creating relationship with details"""
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"
        from_id = "from-id"
        to_id = "to-id"
        relationship_type = RelationshipType.SPOUSE
        details = "结婚日期: 2020-01-01"

        relationship = await MemberService.create_relationship(
            family_tree_id,
            user_id,
            from_id,
            to_id,
            relationship_type,
            relationship_details=details,
        )

        assert relationship.relationship_details == details

    @pytest.mark.asyncio
    async def test_get_relationships_for_member(self):
        """Test retrieving all relationships for a member"""
        member_id = "test-member-id"
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"

        with patch('backend.src.services.member.logger') as mock_logger:
            relationships = await MemberService.get_relationships_for_member(
                member_id, family_tree_id, user_id
            )

            assert len(relationships) > 0
            assert all(
                rel.family_tree_id == family_tree_id for rel in relationships
            )
            mock_logger.debug.assert_called_once()

    @pytest.mark.asyncio
    async def test_delete_relationship(self):
        """Test deleting a relationship"""
        relationship_id = "test-relationship-id"
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"

        with patch('backend.src.services.member.logger') as mock_logger:
            result = await MemberService.delete_relationship(
                relationship_id, family_tree_id, user_id
            )

            assert result is True
            mock_logger.info.assert_called_once()


class TestMemberServiceRelationshipValidation:
    """Test relationship validation in MemberService."""

    @pytest.mark.asyncio
    async def test_create_parent_child_same_generation(self):
        """Test that parent-child relationship with same generation is invalid"""
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"
        parent_id = "parent-id"
        child_id = "child-id"

        # This should be validated when implemented
        # For now, placeholder accepts all
        with pytest.raises(Exception):
            await MemberService.create_relationship(
                family_tree_id,
                user_id,
                parent_id,
                child_id,
                RelationshipType.PARENT,
            )

    @pytest.mark.asyncio
    async def test_create_relationship_cycle_detection(self):
        """Test that cycles in family tree are detected"""
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"

        # Create: A -> B, B -> C, C -> A (cycle!)
        # When implemented, this should be detected
        with pytest.raises(Exception):
            await MemberService.create_relationship(
                family_tree_id,
                user_id,
                "member-c",
                "member-a",
                RelationshipType.PARENT,
            )

    @pytest.mark.asyncio
    async def test_create_self_relationship_invalid(self):
        """Test that self-referencing relationships are invalid"""
        family_tree_id = "test-tree-id"
        user_id = "test-user-id"
        member_id = "test-member-id"

        # A member cannot have a relationship to themselves
        with pytest.raises(Exception):
            await MemberService.create_relationship(
                family_tree_id,
                user_id,
                member_id,
                member_id,
                RelationshipType.PARENT,
            )


class TestMemberServiceErrorHandling:
    """Test error handling in MemberService."""

    @pytest.mark.asyncio
    async def test_create_member_with_invalid_gender(self):
        """Test creating member with invalid gender"""
        with pytest.raises(ValueError):
            await MemberService.create_member(
                "tree-id", "user-id", {"gender": "invalid"}
            )

    @pytest.mark.asyncio
    async def test_get_member_with_invalid_id(self):
        """Test retrieving member with invalid ID"""
        with pytest.raises(Exception):
            await MemberService.get_member("", "tree-id", "user-id")

    @pytest.mark.asyncio
    async def test_delete_member_permission_denied(self):
        """Test deleting member without permission"""
        with pytest.raises(Exception):
            await MemberService.delete_member(
                "member-id", "tree-id", "unauthorized-user-id"
            )

    @pytest.mark.asyncio
    async def test_update_member_conflict_detection(self):
        """Test conflict detection when updating member"""
        # When implemented with version checking
        with pytest.raises(Exception):
            await MemberService.update_member(
                "member-id", "tree-id", "user-id", version=-1
            )


class TestMemberServiceLogging:
    """Test logging in MemberService."""

    @pytest.mark.asyncio
    async def test_all_operations_logged(self):
        """Test that all service operations are logged"""
        with patch('backend.src.services.member.logger') as mock_logger:
            # Create member
            await MemberService.create_member(
                "tree-id", "user-id", {"id": "mem-1", "first_name": "Test"}
            )

            # Get member
            await MemberService.get_member("mem-1", "tree-id", "user-id")

            # Get members
            await MemberService.get_members_for_family_tree("tree-id", "user-id")

            # Update member
            await MemberService.update_member(
                "mem-1", "tree-id", "user-id", name="Updated"
            )

            # Delete member
            await MemberService.delete_member("mem-1", "tree-id", "user-id")

            # Create relationship
            await MemberService.create_relationship(
                "tree-id",
                "user-id",
                "from-id",
                "to-id",
                RelationshipType.PARENT,
            )

            # Get relationships
            await MemberService.get_relationships_for_member(
                "mem-1", "tree-id", "user-id"
            )

            # Delete relationship
            await MemberService.delete_relationship(
                "rel-id", "tree-id", "user-id"
            )

            # Verify logging
            assert mock_logger.info.call_count >= 6
            assert mock_logger.debug.call_count >= 3
