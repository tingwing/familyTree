"""
FamilyMember model and related schemas
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Enum as SQLEnum,
    Integer,
    String,
    Text,
    func,
    ForeignKey,
)
from sqlalchemy.orm import relationship
import uuid
import enum

from src.db.connection import Base


class Gender(str, enum.Enum):
    """Gender options for family members"""
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"
    UNKNOWN = "unknown"


class FamilyMember(Base):
    """FamilyMember model representing a family tree member."""

    __tablename__ = "family_members"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    family_tree_id = Column(String(36), ForeignKey("family_trees.id"), nullable=False, index=True)
    created_by = Column(String(36), ForeignKey("users.id"), nullable=True, index=True)

    # Personal information
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    middle_name = Column(String(100), nullable=True)
    name = Column(String(255), nullable=False)  # Full name for display
    gender = Column(SQLEnum(Gender), nullable=True)
    birth_date = Column(Date, nullable=True)
    death_date = Column(Date, nullable=True)
    birth_location = Column(String(255), nullable=True)
    death_location = Column(String(255), nullable=True)

    # Additional information
    nickname = Column(String(100), nullable=True)
    avatar_url = Column(String(500), nullable=True)
    bio = Column(Text, nullable=True)
    occupation = Column(String(100), nullable=True)
    education = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    email = Column(String(255), nullable=True)
    address = Column(String(500), nullable=True)

    # Generation tracking for hierarchy
    generation = Column(Integer, nullable=True, index=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Soft delete
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    # Note: family_tree relationship commented out to avoid circular import issues
    # family_tree = relationship("FamilyTree", backref="members")
    created_by_user = relationship("User", foreign_keys=[created_by])

    def __repr__(self) -> str:
        return f"<FamilyMember(id={self.id}, name={self.name}, family_tree_id={self.family_tree_id})>"

    def age(self) -> Optional[int]:
        """Calculate member's age if alive"""
        if not self.birth_date:
            return None
        if self.death_date:
            # Age at death
            return self._calculate_age(self.birth_date, self.death_date)
        # Current age
        return self._calculate_age(self.birth_date, datetime.now().date())

    @staticmethod
    def _calculate_age(birth_date: datetime.date, reference_date: datetime.date) -> int:
        """Calculate age between two dates"""
        years = reference_date.year - birth_date.year
        if (reference_date.month, reference_date.day) < (birth_date.month, birth_date.day):
            years -= 1
        return years

    def is_deceased(self) -> bool:
        """Check if member is deceased"""
        return self.death_date is not None

    def display_name(self) -> str:
        """Get display name (nickname if available, otherwise full name)"""
        if self.nickname:
            return self.nickname
        return f"{self.first_name} {self.middle_name or ''} {self.last_name}".strip()
