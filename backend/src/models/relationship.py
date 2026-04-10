"""
FamilyRelationship model and related schemas
"""

from datetime import datetime
from typing import Optional
from sqlalchemy import (
    Column,
    DateTime,
    Enum as SQLEnum,
    String,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import enum

from backend.src.db.connection import Base


class RelationshipType(str, enum.Enum):
    """Types of family relationships"""
    FATHER = "father"
    MOTHER = "mother"
    SPOUSE = "spouse"
    CHILD = "child"
    SIBLING = "sibling"


class FamilyRelationship(Base):
    """FamilyRelationship model representing relationships between family members."""

    __tablename__ = "family_relationships"

    id = Column(UUID(as_uuid=True), primary_key=True, default=func.uuid_generate_v4())
    family_tree_id = Column(UUID(as_uuid=True), nullable=False, index=True)

    # Relationship endpoints
    from_member_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    to_member_id = Column(UUID(as_uuid=True), nullable=False, index=True)

    # Relationship type and details
    relationship_type = Column(SQLEnum(RelationshipType), nullable=False)
    relationship_details = Column(String(255), nullable=True)  # e.g., "eldest son", "adopted"

    # Validation status
    is_verified = Column(Boolean, default=False, nullable=False)  # For manual verification
    verified_by = Column(String(255), nullable=True)  # Who verified this relationship
    verified_at = Column(DateTime(timezone=True), nullable=True)

    # Notes
    notes = Column(String(1000), nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Soft delete
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    from_member = relationship(
        "FamilyMember",
        foreign_keys=[from_member_id],
        backref="outgoing_relationships"
    )
    to_member = relationship(
        "FamilyMember",
        foreign_keys=[to_member_id],
        backref="incoming_relationships"
    )

    def __repr__(self) -> str:
        return (f"<FamilyRelationship(id={self.id}, "
                f"from_member_id={self.from_member_id}, "
                f"to_member_id={self.to_member_id}, "
                f"type={self.relationship_type})>")

    def is_parent_child_relationship(self) -> bool:
        """Check if this is a parent-child relationship"""
        return self.relationship_type in [RelationshipType.FATHER, RelationshipType.MOTHER, RelationshipType.CHILD]

    def is_spouse_relationship(self) -> bool:
        """Check if this is a spouse relationship"""
        return self.relationship_type == RelationshipType.SPOUSE

    def is_sibling_relationship(self) -> bool:
        """Check if this is a sibling relationship"""
        return self.relationship_type == RelationshipType.SIBLING
