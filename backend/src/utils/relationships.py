"""
Relationship validation utilities
"""

import structlog
from datetime import datetime, date
from typing import List, Optional

from backend.src.models.relationship import RelationshipType, FamilyRelationship
from backend.src.models.family_member import FamilyMember

logger = structlog.get_logger(__name__)


def validate_relationship(
    from_member: FamilyMember,
    to_member: FamilyMember,
    relationship_type: RelationshipType,
) -> tuple[bool, Optional[str]]:
    """
    Validate a family relationship for logical consistency.

    Args:
        from_member: Source family member
        to_member: Target family member
        relationship_type: Type of relationship

    Returns:
        tuple[bool, Optional[str]]: (is_valid, error_message)
    """
    # Prevent self-relationships
    if from_member.id == to_member.id:
        return False, "Cannot create relationship with self"

    # Validate parent-child relationships
    if relationship_type in [RelationshipType.FATHER, RelationshipType.MOTHER]:
        if from_member.birth_date and to_member.birth_date:
            # Parent must be older than child
            if from_member.birth_date > to_member.birth_date:
                return False, "Parent must be older than child"

    # Validate spouse relationships
    if relationship_type == RelationshipType.SPOUSE:
        if not _can_be_spouses(from_member, to_member):
            return False, "Cannot create spouse relationship (age or existing spouse)"

    # Validate death dates
    if relationship_type != RelationshipType.CHILD:
        # Non-child relationships: both must be alive at relationship time
        if from_member.death_date and to_member.birth_date:
            if from_member.death_date < to_member.birth_date:
                return False, f"{relationship_type.value} cannot exist (one deceased)"

    return True, None


def _can_be_spouses(member1: FamilyMember, member2: FamilyMember) -> bool:
    """
    Check if two members can be spouses.

    Args:
        member1: First member
        member2: Second member

    Returns:
        bool: True if they can be spouses
    """
    # TODO: Check for existing spouses in database
    # For now, just check age (both should be adults)
    age1 = member1.age()
    age2 = member2.age()

    if age1 is None or age2 is None:
        # If birth dates unknown, allow
        return True

    # Minimum age for marriage
    MIN_MARRIAGE_AGE = 18
    if age1 < MIN_MARRIAGE_AGE or age2 < MIN_MARRIAGE_AGE:
        return False

    return True


def detect_cycles(
    member_id: str,
    relationships: List[FamilyRelationship]
) -> bool:
    """
    Detect if adding a relationship would create a cycle.

    Args:
        member_id: ID of member to check
        relationships: Existing relationships

    Returns:
        bool: True if cycle detected, False otherwise
    """
    # Use DFS to detect cycles
    visited = set()
    current = member_id

    while current not in visited:
        visited.add(current)

        # Find relationships where current is 'from' or 'to'
        related_rels = [
            r for r in relationships
            if r.from_member_id == current or r.to_member_id == current
        ]

        if not related_rels:
            break

        # Move to next member
        current = related_rels[0].to_member_id if related_rels[0].from_member_id == current else related_rels[0].from_member_id

    # If we've seen more than the original member, there's a cycle
    return len(visited) > 1


def validate_generation_gap(
    parent: FamilyMember,
    child: FamilyMember,
) -> tuple[bool, Optional[str]]:
    """
    Validate that generation gap between parent and child is reasonable.

    Args:
        parent: Parent member
        child: Child member

    Returns:
        tuple[bool, Optional[str]]: (is_valid, error_message)
    """
    if parent.generation is None or child.generation is None:
        return True, None

    # Child should be at least 1 generation higher
    if child.generation <= parent.generation:
        return False, "Child generation must be greater than parent generation"

    # Reasonable generation gap (e.g., max 5 generations)
    MAX_GENERATION_GAP = 5
    if child.generation - parent.generation > MAX_GENERATION_GAP:
        return False, f"Generation gap too large (max {MAX_GENERATION_GAP})"

    return True, None
