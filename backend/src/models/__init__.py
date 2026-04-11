"""Database models initialization - import all models so Base.metadata is populated"""

from src.db.connection import Base
from src.models.user import User
from src.models.family_tree import FamilyTree
from src.models.family_member import FamilyMember
from src.models.relationship import FamilyRelationship
from src.models.join_request import JoinRequest
from src.models.notification import Notification
from src.models.audit_log import AuditLog
from src.models.export_job import ExportJob
from src.models.family_history import FamilyHistoryEvent
from src.models.user_family_tree_role import UserFamilyTreeRole

__all__ = [
    "Base",
    "User",
    "FamilyTree",
    "FamilyMember",
    "FamilyRelationship",
    "JoinRequest",
    "Notification",
    "AuditLog",
    "ExportJob",
    "FamilyHistoryEvent",
    "UserFamilyTreeRole",
]
