"""
FamilyHistoryEvent model and related schemas
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import (
    Column,
    DateTime,
    String,
    Text,
    func,
    ForeignKey,
)
import uuid
import enum

from src.db.connection import Base


class HistoryEventType(str, enum.Enum):
    """Types of family history events"""
    BIRTH = "birth"
    DEATH = "death"
    MARRIAGE = "marriage"
    MILESTONE = "milestone"
    MEMORY = "memory"
    ANNIVERSARY = "anniversary"
    REUNION = "reunion"
    ACHIEVEMENT = "achievement"
    OTHER = "other"


class FamilyHistoryEvent(Base):
    """FamilyHistoryEvent model representing historical events in a family tree."""

    __tablename__ = "family_history_events"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    family_tree_id = Column(String(36), ForeignKey("family_trees.id"), nullable=False, index=True)

    # Event details
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    event_type = Column(String(50), nullable=False, index=True)
    event_date = Column(DateTime(timezone=True), nullable=False, index=True)
    location = Column(String(255), nullable=True)

    # Related members
    related_member_ids = Column(Text, nullable=True)  # JSON string of member IDs

    # Media attachments
    media_urls = Column(Text, nullable=True)  # JSON string of URLs

    # Creator information
    created_by = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    created_by_name = Column(String(255), nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Soft delete
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    def __repr__(self) -> str:
        return (f"<FamilyHistoryEvent(id={self.id}, "
                f"family_tree_id={self.family_tree_id}, "
                f"title={self.title}, "
                f"event_type={self.event_type}, "
                f"event_date={self.event_date})>")

    def get_event_date_display(self) -> str:
        """Get formatted event date for display"""
        if not self.event_date:
            return ""
        return self.event_date.strftime("%Y年%m月%d日")

    def get_event_type_display(self) -> str:
        """Get localized event type display name"""
        type_mapping = {
            "birth": "出生",
            "death": "逝世",
            "marriage": "结婚",
            "milestone": "里程碑",
            "memory": "回忆",
            "anniversary": "纪念日",
            "reunion": "聚会",
            "achievement": "成就",
            "other": "其他",
        }
        return type_mapping.get(self.event_type, self.event_type)

    def is_upcoming(self) -> bool:
        """Check if this is an upcoming event"""
        return self.event_date and self.event_date > datetime.now()

    def days_until_event(self) -> Optional[int]:
        """Get days until the event (for recurring events like anniversaries)"""
        if not self.event_date:
            return None
        delta = self.event_date - datetime.now()
        return delta.days

    def is_birth_or_death(self) -> bool:
        """Check if this is a birth or death event"""
        return self.event_type in [HistoryEventType.BIRTH, HistoryEventType.DEATH]

    def is_celebration(self) -> bool:
        """Check if this is a celebration event"""
        return self.event_type in [
            HistoryEventType.MARRIAGE,
            HistoryEventType.ANNIVERSARY,
            HistoryEventType.REUNION,
            HistoryEventType.ACHIEVEMENT,
        ]
