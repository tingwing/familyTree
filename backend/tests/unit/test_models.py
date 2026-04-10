"""
Unit tests for data models
"""

import pytest
from datetime import datetime, date
from sqlalchemy.orm import Session

from backend.src.models.family_tree import FamilyTree, PrivacyLevel
from backend.src.models.family_member import FamilyMember, Gender
from backend.src.models.family_history import FamilyHistoryEvent, HistoryEventType
from backend.src.models.relationship import FamilyRelationship, RelationshipType
from backend.src.models.join_request import JoinRequest, JoinRequestStatus
from backend.src.models.user_family_tree_role import UserFamilyTreeRole, UserRole


class TestFamilyTreeModel:
    """Test FamilyTree model"""

    def test_family_tree_creation(self):
        """Test family tree creation"""
        tree = FamilyTree(
            name="张氏族谱",
            family_name="张",
            description="这是一个测试族谱",
            privacy_level="private",
            owner_id="test-user-id",
            allow_search=False,
            allow_join_requests=True,
            member_count=0,
        )

        assert tree.name == "张氏族谱"
        assert tree.family_name == "张"
        assert tree.privacy_level == "private"
        assert tree.allow_search is False
        assert tree.allow_join_requests is True

    def test_family_tree_privacy_levels(self):
        """Test privacy level enum"""
        assert PrivacyLevel.PRIVATE.value == "private"
        assert PrivacyLevel.FAMILY_ONLY.value == "family_only"
        assert PrivacyLevel.PUBLIC.value == "public"

    def test_family_tree_is_public(self):
        """Test is_public method"""
        private_tree = FamilyTree(
            name="私有族谱",
            family_name="张",
            privacy_level="private",
            owner_id="test-user-id",
            member_count=0,
        )

        public_tree = FamilyTree(
            name="公开族谱",
            family_name="李",
            privacy_level="public",
            owner_id="test-user-id",
            member_count=0,
        )

        assert public_tree.is_public() is True
        assert private_tree.is_public() is False

    def test_family_tree_can_join_via_request(self):
        """Test can_join_via_request method"""
        open_tree = FamilyTree(
            name="开放族谱",
            family_name="张",
            privacy_level="family_only",
            allow_join_requests=True,
            owner_id="test-user-id",
            member_count=0,
        )

        closed_tree = FamilyTree(
            name="封闭族谱",
            family_name="张",
            privacy_level="private",
            allow_join_requests=False,
            owner_id="test-user-id",
            member_count=0,
        )

        assert open_tree.can_join_via_request() is True
        assert closed_tree.can_join_via_request() is False


class TestFamilyMemberModel:
    """Test FamilyMember model"""

    def test_family_member_creation(self):
        """Test family member creation"""
        member = FamilyMember(
            family_tree_id="test-tree-id",
            first_name="三",
            last_name="张",
            name="张三",
            gender="male",
            generation=1,
        )

        assert member.first_name == "三"
        assert member.last_name == "张"
        assert member.name == "张三"
        assert member.gender == "male"
        assert member.generation == 1

    def test_gender_enum(self):
        """Test gender enum values"""
        assert Gender.MALE.value == "male"
        assert Gender.FEMALE.value == "female"
        assert Gender.OTHER.value == "other"
        assert Gender.UNKNOWN.value == "unknown"

    def test_member_age(self):
        """Test age calculation"""
        # Living member
        living_member = FamilyMember(
            family_tree_id="test-tree-id",
            first_name="小明",
            last_name="张",
            name="张小明",
            birth_date=date(1990, 1, 1),
        )

        # Age should be calculated from birth date
        # Note: This test assumes the current date logic in the model
        age = living_member.age()
        assert age is not None
        assert age > 0

        # Deceased member
        deceased_member = FamilyMember(
            family_tree_id="test-tree-id",
            first_name="老张",
            last_name="张",
            name="张老张",
            birth_date=date(1950, 1, 1),
            death_date=date(2020, 1, 1),
        )

        age_at_death = deceased_member.age()
        assert age_at_death is not None
        assert age_at_death > 0

    def test_member_is_deceased(self):
        """Test is_deceased method"""
        living_member = FamilyMember(
            family_tree_id="test-tree-id",
            first_name="活人",
            last_name="张",
            name="张活人",
            birth_date=date(1990, 1, 1),
        )

        deceased_member = FamilyMember(
            family_tree_id="test-tree-id",
            first_name="故人",
            last_name="张",
            name="张故人",
            birth_date=date(1950, 1, 1),
            death_date=date(2020, 1, 1),
        )

        assert deceased_member.is_deceased() is True
        assert living_member.is_deceased() is False

    def test_member_display_name(self):
        """Test display_name method"""
        member_with_nickname = FamilyMember(
            family_tree_id="test-tree-id",
            first_name="三",
            last_name="张",
            name="张三",
            nickname="阿三",
        )

        member_without_nickname = FamilyMember(
            family_tree_id="test-tree-id",
            first_name="四",
            last_name="张",
            name="张四",
            nickname=None,
        )

        assert member_with_nickname.display_name() == "阿三"
        assert member_without_nickname.display_name() == "张四"


class TestFamilyHistoryEventModel:
    """Test FamilyHistoryEvent model"""

    def test_history_event_creation(self):
        """Test history event creation"""
        event = FamilyHistoryEvent(
            family_tree_id="test-tree-id",
            title="家族聚会",
            event_type="milestone",
            description="2026年春节家族聚会",
            event_date=datetime(2026, 1, 1),
            created_by="test-user-id",
            created_by_name="张三",
        )

        assert event.title == "家族聚会"
        assert event.event_type == "milestone"
        assert event.created_by_name == "张三"

    def test_history_event_types(self):
        """Test history event type enum"""
        assert HistoryEventType.BIRTH.value == "birth"
        assert HistoryEventType.DEATH.value == "death"
        assert HistoryEventType.MARRIAGE.value == "marriage"
        assert HistoryEventType.MILESTONE.value == "milestone"
        assert HistoryEventType.MEMORY.value == "memory"

    def test_event_is_upcoming(self):
        """Test is_upcoming method"""
        past_event = FamilyHistoryEvent(
            family_tree_id="test-tree-id",
            title="过去的事件",
            event_type="milestone",
            event_date=datetime(2020, 1, 1),
            created_by="test-user-id",
        )

        future_event = FamilyHistoryEvent(
            family_tree_id="test-tree-id",
            title="未来的事件",
            event_type="anniversary",
            event_date=datetime(2030, 1, 1),
            created_by="test-user-id",
        )

        assert future_event.is_upcoming() is True
        assert past_event.is_upcoming() is False

    def test_event_get_display_name(self):
        """Test get_event_type_display method"""
        birth_event = FamilyHistoryEvent(
            family_tree_id="test-tree-id",
            title="出生",
            event_type="birth",
            event_date=datetime.now(),
            created_by="test-user-id",
        )

        death_event = FamilyHistoryEvent(
            family_tree_id="test-tree-id",
            title="逝世",
            event_type="death",
            event_date=datetime.now(),
            created_by="test-user-id",
        )

        assert birth_event.get_event_type_display() == "出生"
        assert death_event.get_event_type_display() == "逝世"


class TestRelationshipModel:
    """Test FamilyRelationship model"""

    def test_relationship_creation(self):
        """Test relationship creation"""
        relationship = FamilyRelationship(
            family_tree_id="test-tree-id",
            from_member_id="member-1-id",
            to_member_id="member-2-id",
            relationship_type="father",
            relationship_details="长子",
            is_verified=False,
        )

        assert relationship.from_member_id == "member-1-id"
        assert relationship.to_member_id == "member-2-id"
        assert relationship.relationship_type == "father"
        assert relationship.is_verified is False

    def test_relationship_types(self):
        """Test relationship type enum"""
        assert RelationshipType.FATHER.value == "father"
        assert RelationshipType.MOTHER.value == "mother"
        assert RelationshipType.SPOUSE.value == "spouse"
        assert RelationshipType.CHILD.value == "child"
        assert RelationshipType.SIBLING.value == "sibling"

    def test_relationship_type_checkers(self):
        """Test relationship type checker methods"""
        parent_child_rel = FamilyRelationship(
            family_tree_id="test-tree-id",
            from_member_id="parent-id",
            to_member_id="child-id",
            relationship_type="father",
        )

        spouse_rel = FamilyRelationship(
            family_tree_id="test-tree-id",
            from_member_id="husband-id",
            to_member_id="wife-id",
            relationship_type="spouse",
        )

        sibling_rel = FamilyRelationship(
            family_tree_id="test-tree-id",
            from_member_id="brother-id",
            to_member_id="sister-id",
            relationship_type="sibling",
        )

        assert parent_child_rel.is_parent_child_relationship() is True
        assert parent_child_rel.is_spouse_relationship() is False
        assert parent_child_rel.is_sibling_relationship() is False

        assert spouse_rel.is_parent_child_relationship() is False
        assert spouse_rel.is_spouse_relationship() is True
        assert spouse_rel.is_sibling_relationship() is False

        assert sibling_rel.is_parent_child_relationship() is False
        assert sibling_rel.is_spouse_relationship() is False
        assert sibling_rel.is_sibling_relationship() is True


class TestJoinRequestModel:
    """Test JoinRequest model"""

    def test_join_request_creation(self):
        """Test join request creation"""
        request = JoinRequest(
            family_tree_id="test-tree-id",
            user_id="test-user-id",
            relationship_description="我是张三的儿子",
            message="希望能加入这个家族",
            status="pending",
        )

        assert request.family_tree_id == "test-tree-id"
        assert request.user_id == "test-user-id"
        assert request.relationship_description == "我是张三的儿子"
        assert request.status == "pending"

    def test_join_request_status_types(self):
        """Test join request status enum"""
        assert JoinRequestStatus.PENDING.value == "pending"
        assert JoinRequestStatus.APPROVED.value == "approved"
        assert JoinRequestStatus.REJECTED.value == "rejected"
        assert JoinRequestStatus.CANCELLED.value == "cancelled"

    def test_join_request_status_checkers(self):
        """Test join request status checker methods"""
        pending_request = JoinRequest(
            family_tree_id="test-tree-id",
            user_id="test-user-id",
            relationship_description="测试",
            status="pending",
        )

        approved_request = JoinRequest(
            family_tree_id="test-tree-id",
            user_id="test-user-id",
            relationship_description="测试",
            status="approved",
        )

        rejected_request = JoinRequest(
            family_tree_id="test-tree-id",
            user_id="test-user-id",
            relationship_description="测试",
            status="rejected",
        )

        assert pending_request.is_pending() is True
        assert pending_request.is_approved() is False
        assert pending_request.is_rejected() is False
        assert pending_request.can_be_reviewed() is True

        assert approved_request.is_pending() is False
        assert approved_request.is_approved() is True
        assert approved_request.is_rejected() is False
        assert approved_request.can_be_reviewed() is False

        assert rejected_request.is_pending() is False
        assert rejected_request.is_approved() is False
        assert rejected_request.is_rejected() is True
        assert rejected_request.can_be_reviewed() is False


class TestUserFamilyTreeRoleModel:
    """Test UserFamilyTreeRole model"""

    def test_role_creation(self):
        """Test role creation"""
        role = UserFamilyTreeRole(
            user_id="test-user-id",
            family_tree_id="test-tree-id",
            role="viewer",
            assigned_by="admin-user-id",
        )

        assert role.user_id == "test-user-id"
        assert role.family_tree_id == "test-tree-id"
        assert role.role == "viewer"
        assert role.assigned_by == "admin-user-id"

    def test_user_role_enum(self):
        """Test user role enum"""
        assert UserRole.OWNER.value == "owner"
        assert UserRole.ADMIN.value == "admin"
        assert UserRole.EDITOR.value == "editor"
        assert UserRole.VIEWER.value == "viewer"
        assert UserRole.GUEST.value == "guest"

    def test_role_permission_checkers(self):
        """Test role permission checker properties"""
        owner_role = UserFamilyTreeRole(
            user_id="test-user-id",
            family_tree_id="test-tree-id",
            role="owner",
        )

        admin_role = UserFamilyTreeRole(
            user_id="test-user-id",
            family_tree_id="test-tree-id",
            role="admin",
        )

        editor_role = UserFamilyTreeRole(
            user_id="test-user-id",
            family_tree_id="test-tree-id",
            role="editor",
        )

        viewer_role = UserFamilyTreeRole(
            user_id="test-user-id",
            family_tree_id="test-tree-id",
            role="viewer",
        )

        guest_role = UserFamilyTreeRole(
            user_id="test-user-id",
            family_tree_id="test-tree-id",
            role="guest",
        )

        # Owner has all permissions
        assert owner_role.can_edit is True
        assert owner_role.can_delete is True
        assert owner_role.can_manage_permissions is True
        assert owner_role.can_approve_join_requests is True
        assert owner_role.can_export is True

        # Admin has most permissions except delete
        assert admin_role.can_edit is True
        assert admin_role.can_delete is True
        assert admin_role.can_manage_permissions is True
        assert admin_role.can_approve_join_requests is True
        assert admin_role.can_export is True

        # Editor can edit but not delete
        assert editor_role.can_edit is True
        assert editor_role.can_delete is False
        assert editor_role.can_manage_permissions is False
        assert editor_role.can_approve_join_requests is False
        assert editor_role.can_export is True

        # Viewer can only view and export
        assert viewer_role.can_edit is False
        assert viewer_role.can_delete is False
        assert viewer_role.can_manage_permissions is False
        assert viewer_role.can_approve_join_requests is False
        assert viewer_role.can_export is True

        # Guest has limited permissions
        assert guest_role.can_edit is False
        assert guest_role.can_delete is False
        assert guest_role.can_manage_permissions is False
        assert guest_role.can_approve_join_requests is False
        assert guest_role.can_export is True
