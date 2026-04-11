"""
Visualization service for data transformation to chart formats
"""

import structlog
from typing import List, Dict, Any, Optional
from collections import defaultdict
from datetime import datetime
from sqlalchemy import select, and_, or_

from src.db.connection import get_db_session
from src.models.family_member import FamilyMember, Gender
from src.models.relationship import FamilyRelationship, RelationshipType
from src.models.family_tree import FamilyTree

logger = structlog.get_logger(__name__)


class VisualizationService:
    """Service for transforming family tree data into visualization formats with database integration."""

    @staticmethod
    def get_hierarchical_data(
        family_tree_id: str,
        user_id: str,
        root_member_id: Optional[str] = None,
        max_generations: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Transform family tree data into hierarchical format with database queries.

        Args:
            family_tree_id: Family tree ID
            user_id: Current user ID
            root_member_id: Optional root member ID (defaults to earliest birth)
            max_generations: Optional max generations to display

        Returns:
            Dict: Hierarchical tree structure with nodes and edges
        """
        with get_db_session() as db:
            result = db.execute(
                select(FamilyTree)
                .where(FamilyTree.id == family_tree_id)
                .where(FamilyTree.deleted_at.is_(None))
            )
            family_tree = result.scalar_one_or_none()

            if not family_tree:
                logger.warning(f"Family tree not found: {family_tree_id}")
                return {"format": "hierarchical", "nodes": [], "edges": [], "metadata": {}}

            result = db.execute(
                select(FamilyMember)
                .where(FamilyMember.family_tree_id == family_tree_id)
                .where(FamilyMember.deleted_at.is_(None))
                .order_by(FamilyMember.generation, FamilyMember.birth_date)
            )
            all_members = result.scalars().all()

            if max_generations:
                all_members = [m for m in all_members if m.generation is None or m.generation <= max_generations]

            result = db.execute(
                select(FamilyRelationship)
                .where(FamilyRelationship.family_tree_id == family_tree_id)
                .where(FamilyRelationship.deleted_at.is_(None))
            )
            all_relationships = result.scalars().all()

            nodes_data, edges_data = VisualizationService._build_hierarchical_tree(
                list(all_members), list(all_relationships), root_member_id
            )

            metadata = {
                "total_nodes": len(nodes_data),
                "max_generation": max((m.generation or 0) for m in all_members) if all_members else 0,
                "min_generation": min((m.generation or 0) for m in all_members) if all_members else 0,
                "family_tree_name": family_tree.name,
                "family_name": family_tree.family_name,
            }

            logger.debug(f"Generated hierarchical data for family tree {family_tree_id}: {len(nodes_data)} nodes, {len(edges_data)} edges")

            return {
                "format": "hierarchical",
                "nodes": nodes_data,
                "edges": edges_data,
                "metadata": metadata
            }

    @staticmethod
    def get_radial_data(
        family_tree_id: str,
        user_id: str,
        center_member_id: Optional[str] = None,
        max_depth: int = 3,
    ) -> Dict[str, Any]:
        """
        Transform family tree data into radial chart format.

        Args:
            family_tree_id: Family tree ID
            user_id: Current user ID
            center_member_id: Optional center member ID
            max_depth: Maximum depth of relatives to show

        Returns:
            Dict: Radial chart structure with center and surrounding members
        """
        with get_db_session() as db:
            result = db.execute(
                select(FamilyTree)
                .where(FamilyTree.id == family_tree_id)
                .where(FamilyTree.deleted_at.is_(None))
            )
            family_tree = result.scalar_one_or_none()

            if not family_tree:
                logger.warning(f"Family tree not found: {family_tree_id}")
                return {"format": "radial", "nodes": [], "edges": [], "metadata": {}}

            result = db.execute(
                select(FamilyMember)
                .where(FamilyMember.family_tree_id == family_tree_id)
                .where(FamilyMember.deleted_at.is_(None))
            )
            all_members = result.scalars().all()

            result = db.execute(
                select(FamilyRelationship)
                .where(FamilyRelationship.family_tree_id == family_tree_id)
                .where(FamilyRelationship.deleted_at.is_(None))
            )
            all_relationships = result.scalars().all()

            center_data, surrounding_data = VisualizationService._build_radial_structure(
                list(all_members), list(all_relationships), center_member_id, max_depth
            )

            metadata = {
                "total_nodes": len(surrounding_data) + 1,
                "max_depth": max_depth,
                "center_member": center_data.get("id"),
                "family_tree_name": family_tree.name,
                "family_name": family_tree.family_name,
            }

            logger.debug(f"Generated radial data for family tree {family_tree_id}: {len(surrounding_data) + 1} nodes")

            return {
                "format": "radial",
                "center": center_data,
                "nodes": surrounding_data,
                "metadata": metadata
            }

    @staticmethod
    def get_vertical_data(
        family_tree_id: str,
        user_id: str,
        max_generations: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Transform family tree data into vertical layout format (generations as rows).

        Args:
            family_tree_id: Family tree ID
            user_id: Current user ID
            max_generations: Optional max generations to display

        Returns:
            Dict: Vertical layout structure with generations as rows
        """
        with get_db_session() as db:
            result = db.execute(
                select(FamilyTree)
                .where(FamilyTree.id == family_tree_id)
                .where(FamilyTree.deleted_at.is_(None))
            )
            family_tree = result.scalar_one_or_none()

            if not family_tree:
                logger.warning(f"Family tree not found: {family_tree_id}")
                return {"format": "vertical", "generations": [], "metadata": {}}

            result = db.execute(
                select(FamilyMember)
                .where(FamilyMember.family_tree_id == family_tree_id)
                .where(FamilyMember.deleted_at.is_(None))
                .order_by(FamilyMember.generation, FamilyMember.birth_date)
            )
            all_members = result.scalars().all()

            if max_generations:
                all_members = [m for m in all_members if m.generation is None or m.generation <= max_generations]

            generations_data = VisualizationService._build_vertical_structure(list(all_members))

            metadata = {
                "total_generations": len(generations_data),
                "total_members": len(all_members),
                "family_tree_name": family_tree.name,
                "family_name": family_tree.family_name,
            }

            logger.debug(f"Generated vertical data for family tree {family_tree_id}: {len(generations_data)} generations")

            return {
                "format": "vertical",
                "generations": generations_data,
                "metadata": metadata
            }

    @staticmethod
    def get_horizontal_data(
        family_tree_id: str,
        user_id: str,
        max_generations: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Transform family tree data into horizontal layout format (generations as columns).

        Args:
            family_tree_id: Family tree ID
            user_id: Current user ID
            max_generations: Optional max generations to display

        Returns:
            Dict: Horizontal layout structure with generations as columns
        """
        with get_db_session() as db:
            result = db.execute(
                select(FamilyTree)
                .where(FamilyTree.id == family_tree_id)
                .where(FamilyTree.deleted_at.is_(None))
            )
            family_tree = result.scalar_one_or_none()

            if not family_tree:
                logger.warning(f"Family tree not found: {family_tree_id}")
                return {"format": "horizontal", "generations": [], "metadata": {}}

            result = db.execute(
                select(FamilyMember)
                .where(FamilyMember.family_tree_id == family_tree_id)
                .where(FamilyMember.deleted_at.is_(None))
                .order_by(FamilyMember.generation, FamilyMember.birth_date)
            )
            all_members = result.scalars().all()

            if max_generations:
                all_members = [m for m in all_members if m.generation is None or m.generation <= max_generations]

            generations_data = VisualizationService._build_horizontal_structure(list(all_members))

            metadata = {
                "total_generations": len(generations_data),
                "total_members": len(all_members),
                "family_tree_name": family_tree.name,
                "family_name": family_tree.family_name,
            }

            logger.debug(f"Generated horizontal data for family tree {family_tree_id}: {len(generations_data)} generations")

            return {
                "format": "horizontal",
                "generations": generations_data,
                "metadata": metadata
            }

    @staticmethod
    def _build_hierarchical_tree(
        members: List[FamilyMember],
        relationships: List[FamilyRelationship],
        root_member_id: Optional[str] = None,
    ) -> tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        Build hierarchical tree structure from members and relationships.

        Args:
            members: List of family members
            relationships: List of relationships
            root_member_id: Optional root member ID

        Returns:
            tuple: (nodes_data, edges_data)
        """
        member_map = {m.id: m for m in members}

        children_map = defaultdict(list)
        parent_map = {}

        for rel in relationships:
            if rel.from_member_id in member_map and rel.to_member_id in member_map:
                children_map[rel.from_member_id].append(rel.to_member_id)
                parent_map[rel.to_member_id] = rel.from_member_id

        if root_member_id:
            root_id = root_member_id
        else:
            all_member_ids = set(m.id for m in members)
            child_ids = set(parent_map.keys())
            root_candidates = all_member_ids - child_ids
            root_id = root_candidates.pop() if root_candidates else members[0].id if members else None

        if not root_id:
            logger.warning("No root member found")
            return [], []

        nodes_data = []
        edges_data = []
        visited = set()

        def build_node(member_id: str, depth: int = 0) -> Optional[Dict[str, Any]]:
            if member_id in visited or member_id not in member_map:
                return None

            visited.add(member_id)
            member = member_map[member_id]

            node = {
                "id": member.id,
                "name": member.name,
                "gender": member.gender,
                "generation": member.generation,
                "birth_date": member.birth_date.isoformat() if member.birth_date else None,
                "death_date": member.death_date.isoformat() if member.death_date else None,
                "bio": member.bio,
                "avatar_url": member.avatar_url,
                "depth": depth,
                "children": []
            }

            if member_id in children_map:
                for child_id in children_map[member_id]:
                    child_node = build_node(child_id, depth + 1)
                    if child_node:
                        node["children"].append(child_node)
                        edges_data.append({
                            "id": f"{member_id}-{child_id}",
                            "source": member_id,
                            "target": child_id,
                            "type": "parent",
                            "label": "父子"
                        })

            return node

        root_node = build_node(root_id)
        if root_node:
            nodes_data.append(root_node)

        return nodes_data, edges_data

    @staticmethod
    def _build_radial_structure(
        members: List[FamilyMember],
        relationships: List[FamilyRelationship],
        center_member_id: Optional[str] = None,
        max_depth: int = 3
    ) -> tuple[Dict[str, Any], List[Dict[str, Any]]]:
        """
        Build radial chart structure with center member and surrounding relatives.

        Args:
            members: List of family members
            relationships: List of relationships
            center_member_id: Optional center member ID
            max_depth: Maximum depth of relatives

        Returns:
            tuple: (center_data, surrounding_data)
        """
        member_map = {m.id: m for m in members}

        if center_member_id and center_member_id in member_map:
            center_member = member_map[center_member_id]
        else:
            center_member = members[0] if members else None

        if not center_member:
            return {}, []

        surrounding_data = []
        visited = {center_member.id}

        def get_related_members(member_id: str, current_depth: int = 1) -> None:
            if current_depth > max_depth or member_id not in member_map:
                return

            for rel in relationships:
                related_id = None
                relation_type = None

                if rel.from_member_id == member_id and rel.to_member_id in member_map:
                    related_id = rel.to_member_id
                    relation_type = rel.relationship_type.value if hasattr(rel.relationship_type, 'value') else rel.relationship_type
                elif rel.to_member_id == member_id and rel.from_member_id in member_map:
                    related_id = rel.from_member_id
                    relation_type = rel.relationship_type.value if hasattr(rel.relationship_type, 'value') else rel.relationship_type

                if related_id and related_id not in visited:
                    member = member_map[related_id]
                    surrounding_data.append({
                        "id": member.id,
                        "name": member.name,
                        "gender": member.gender,
                        "generation": member.generation,
                        "birth_date": member.birth_date.isoformat() if member.birth_date else None,
                        "avatar_url": member.avatar_url,
                        "relationship_type": relation_type,
                        "depth": current_depth
                    })
                    visited.add(related_id)

                    get_related_members(related_id, current_depth + 1)

        get_related_members(center_member.id)

        center_data = {
            "id": center_member.id,
            "name": center_member.name,
            "gender": center_member.gender,
            "generation": center_member.generation,
            "birth_date": center_member.birth_date.isoformat() if center_member.birth_date else None,
            "avatar_url": center_member.avatar_url,
            "is_center": True
        }

        return center_data, surrounding_data

    @staticmethod
    def _build_vertical_structure(
        members: List[FamilyMember],
    ) -> List[List[Dict[str, Any]]]:
        """
        Build vertical structure (generations as rows).

        Args:
            members: List of family members

        Returns:
            List: Generations as rows of members
        """
        generations_map = defaultdict(list)
        for member in members:
            gen = member.generation if member.generation is not None else 0
            generations_map[gen].append(member)

        sorted_generations = sorted(generations_map.items())

        generations_data = []
        for gen_num, gen_members in sorted_generations:
            row_data = [
                {
                    "id": member.id,
                    "name": member.name,
                    "gender": member.gender,
                    "birth_date": member.birth_date.isoformat() if member.birth_date else None,
                    "death_date": member.death_date.isoformat() if member.death_date else None,
                    "avatar_url": member.avatar_url,
                    "occupation": member.occupation,
                    "generation": gen_num
                }
                for member in gen_members
            ]
            generations_data.append(row_data)

        return generations_data

    @staticmethod
    def _build_horizontal_structure(
        members: List[FamilyMember],
    ) -> List[List[Dict[str, Any]]]:
        """
        Build horizontal structure (generations as columns).

        Args:
            members: List of family members

        Returns:
            List: Generations as columns of members
        """
        generations_map = defaultdict(list)
        for member in members:
            gen = member.generation if member.generation is not None else 0
            generations_map[gen].append(member)

        sorted_generations = sorted(generations_map.items())

        generations_data = []
        for gen_num, gen_members in sorted_generations:
            column_data = [
                {
                    "id": member.id,
                    "name": member.name,
                    "gender": member.gender,
                    "birth_date": member.birth_date.isoformat() if member.birth_date else None,
                    "avatar_url": member.avatar_url,
                    "occupation": member.occupation,
                    "generation": gen_num
                }
                for member in gen_members
            ]
            generations_data.append(column_data)

        return generations_data

    @staticmethod
    def build_member_relationships_map(
        members: List[FamilyMember],
        relationships: List[FamilyRelationship],
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Build a map of member IDs to their relationships.

        Args:
            members: List of family members
            relationships: List of relationships

        Returns:
            Dict: Map of member ID to relationships
        """
        member_map = {str(m.id): m for m in members}

        relationship_map = defaultdict(list)

        for rel in relationships:
            if rel.from_member_id not in member_map or rel.to_member_id not in member_map:
                continue

            relationship_map[rel.from_member_id].append({
                "id": rel.id,
                "type": rel.relationship_type.value if hasattr(rel.relationship_type, 'value') else rel.relationship_type,
                "to_member_id": rel.to_member_id,
                "is_verified": rel.is_verified,
                "details": rel.notes,
            })

        return dict(relationship_map)

    @staticmethod
    def calculate_statistics(
        members: List[FamilyMember],
    ) -> Dict[str, Any]:
        """
        Calculate family tree statistics.

        Args:
            members: List of family members

        Returns:
            Dict: Family tree statistics
        """
        total_members = len(members)
        males = sum(1 for m in members if m.gender == Gender.MALE)
        females = sum(1 for m in members if m.gender == Gender.FEMALE)
        living = sum(1 for m in members if not m.death_date)
        deceased = sum(1 for m in members if m.death_date)

        generations: Dict[int, int] = defaultdict(int)
        for member in members:
            if member.generation is not None:
                generations[member.generation] += 1

        return {
            "total_members": total_members,
            "males": males,
            "females": females,
            "living": living,
            "deceased": deceased,
            "generations": len(generations),
            "max_generation": max(generations.keys()) if generations else 0,
            "generation_distribution": dict(generations),
        }
