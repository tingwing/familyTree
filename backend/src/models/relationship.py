"""
FamilyRelationship model and related schemas
"""

import uuid
from datetime import datetime, date
from typing import Optional
from sqlalchemy import Column, Date, DateTime, String, func, Enum as SQLEnum, Text, Boolean, ForeignKey
from sqlalchemy.orm import relationship

from src.db.connection import Base
import enum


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

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    # Foreign keys
    family_tree_id = Column(String(36), ForeignKey("family_trees.id"), nullable=False, index=True)
    created_by = Column(String(36), ForeignKey("users.id"), nullable=False)

    # Relationship fields
    from_member_id = Column(String(36), ForeignKey("family_members.id"), nullable=False)
    to_member_id = Column(String(36), ForeignKey("family_members.id"), nullable=False)
    spouse_id = Column(String(36), ForeignKey("family_members.id"), nullable=True)
    relationship_type = Column(String(20), nullable=False)

    # Metadata
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    notes = Column(Text, nullable=True)
    is_verified = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.utcnow())
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.utcnow(), onupdate=lambda: datetime.utcnow())
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    from_tree = relationship("FamilyMember", foreign_keys=[from_member_id])
    to_tree = relationship("FamilyMember", foreign_keys=[to_member_id])
    spouse = relationship("FamilyMember", foreign_keys=[spouse_id])
    created_by_user = relationship("User", foreign_keys=[created_by])
