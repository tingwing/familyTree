"""
Visualization API endpoints
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional, List

from backend.src.models.family_tree import FamilyTree
from backend.src.models.family_member import FamilyMember
from backend.src.models.relationship import FamilyRelationship, RelationshipType
from backend.src.api.middleware.auth import get_current_user, check_permission
from backend.src.db.connection import get_db_session

router = APIRouter(prefix="/api/v1/family-trees", tags=["Visualizations"])


@router.get("/{family_tree_id}/visualization/hierarchical")
async def get_hierarchical_visualization(
    family_tree_id: str,
    root_member_id: Optional[str] = None,
    max_depth: int = Field(5, ge=1, le=10, description="Maximum depth of tree to return"),
):
    """
    Get hierarchical tree visualization data.

    Args:
        family_tree_id: Family tree ID
        root_member_id: Optional root member ID
        max_depth: Maximum depth of tree to return

    Returns:
        dict: Hierarchical tree data with nodes and edges
    """
    # Get current user from authentication
    current_user = get_current_user()
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )

    # Check read permission
    has_permission = check_permission(
        current_user=current_user,
        family_tree_id=family_tree_id,
        action="read_family_tree"
    )
    if not has_permission:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to view this family tree"
        )

    try:
        # Query database
        with get_db_session() as db:
            # Verify family tree exists
            tree = db.query(FamilyTree).filter_by(id=family_tree_id).first()
            if not tree:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Family tree not found"
                )

            # Determine root member
            root = None
            if root_member_id:
                root = db.query(FamilyMember).filter_by(
                    id=root_member_id,
                    family_tree_id=family_tree_id,
                    deleted_at=None
                ).first()
            else:
                # Find member with lowest generation
                root = db.query(FamilyMember).filter_by(
                    family_tree_id=family_tree_id,
                    deleted_at=None
                ).order_by(FamilyMember.generation, FamilyMember.birth_date).first()

            if not root:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="No members found in family tree"
                )

            # Get all members
            members = db.query(FamilyMember).filter_by(
                family_tree_id=family_tree_id,
                deleted_at=None
            ).all()

            # Get all relationships
            relationships = db.query(FamilyRelationship).filter_by(
                family_tree_id=family_tree_id,
                deleted_at=None
            ).all()

            # Build node tree
            nodes = []
            edges = []
            member_map = {str(m.id): m for m in members}

            # Add root node
            nodes.append({
                "id": str(root.id),
                "name": root.name,
                "first_name": root.first_name,
                "last_name": root.last_name,
                "gender": root.gender.value if root.gender else None,
                "generation": root.generation,
                "birth_date": root.birth_date.isoformat() if root.birth_date else None,
                "display_name": root.display_name(),
                "depth": 0,
            })

            # Add all other nodes
            for member in members:
                if member.id != root.id:
                    nodes.append({
                        "id": str(member.id),
                        "name": member.name,
                        "first_name": member.first_name,
                        "last_name": member.last_name,
                        "gender": member.gender.value if member.gender else None,
                        "generation": member.generation,
                        "birth_date": member.birth_date.isoformat() if member.birth_date else None,
                        "display_name": member.display_name(),
                        "depth": None,  # Calculate later
                    })

            # Add edges
            for rel in relationships:
                if rel.from_member_id in member_map and rel.to_member_id in member_map:
                    edges.append({
                        "from": str(rel.from_member_id),
                        "to": str(rel.to_member_id),
                        "relationship_type": rel.relationship_type.value,
                        "is_verified": rel.is_verified,
                    })

            # Calculate depths for nodes
            depths = {str(root.id): 0}
            queue = [str(root.id)]
            max_generation = root.generation if root.generation else 0
            min_generation = root.generation if root.generation else 0

            while queue and len(depths) < len(members):
                current = queue.pop(0)
                current_depth = depths[current]
                current_member = member_map.get(current)

                if current_member:
                    # Find children
                    for rel in relationships:
                        if str(rel.from_member_id) == current and rel.relationship_type in [RelationshipType.FATHER, RelationshipType.MOTHER]:
                            child_id = str(rel.to_member_id)
                            if child_id not in depths and current_depth + 1 <= max_depth:
                                depths[child_id] = current_depth + 1
                                queue.append(child_id)
                                # Update generation stats
                                child_member = member_map.get(child_id)
                                if child_member:
                                    if child_member.generation:
                                        max_generation = max(max_generation, child_member.generation)
                                        min_generation = min(min_generation, child_member.generation)

            # Update node depths
            for node in nodes:
                node["depth"] = depths.get(node["id"], None)

            # Count children
            children_count = {}
            for edge in edges:
                parent = edge["from"]
                children_count[parent] = children_count.get(parent, 0) + 1

            for node in nodes:
                node["children_count"] = children_count.get(node["id"], 0)

        return {
            "format": "hierarchical",
            "root_member_id": str(root.id),
            "nodes": nodes,
            "edges": edges,
            "metadata": {
                "total_nodes": len(nodes),
                "total_edges": len(edges),
                "max_generation": max_generation,
                "min_generation": min_generation,
                "max_depth": max_depths.values() if depths else 0,
            },
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate hierarchical visualization: {str(e)}"
        )


@router.get("/{family_tree_id}/visualization/radial")
async def get_radial_visualization(
    family_tree_id: str,
    root_member_id: Optional[str] = None,
    max_depth: int = Field(5, ge=1, le=10, description="Maximum depth of tree to return"),
):
    """
    Get radial tree visualization data.

    Args:
        family_tree_id: Family tree ID
        root_member_id: Optional root member ID
        max_depth: Maximum depth of tree to return

    Returns:
        dict: Radial tree data with nodes arranged circularly
    """
    # Get current user from authentication
    current_user = get_current_user()
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )

    # Check read permission
    has_permission = check_permission(
        current_user=current_user,
        family_tree_id=family_tree_id,
        action="read_family_tree"
    )
    if not has_permission:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to view this family tree"
        )

    try:
        # Query database
        with get_db_session() as db:
            # Verify family tree exists
            tree = db.query(FamilyTree).filter_by(id=family_tree_id).first()
            if not tree:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Family tree not found"
                )

            # Get hierarchical data first
            hierarchical_data = await get_hierarchical_visualization(
                family_tree_id, root_member_id, max_depth
            )

            # Convert to radial layout
            center_x, center_y = 400, 300
            base_radius = 80
            nodes = []
            edges = hierarchical_data["edges"]

            # Position root at center
            root_id = hierarchical_data["root_member_id"]
            root_node = next(n for n in hierarchical_data["nodes"] if n["id"] == root_id)
            root_node.update({
                "x": center_x,
                "y": center_y,
                "radius": 0,
                "angle": 0,
            })
            nodes.append(root_node)

            # Position other nodes radially
            node_by_depth = {}
            for node in hierarchical_data["nodes"]:
                if node["id"] != root_id:
                    depth = node["depth"] or 0
                    if depth > 0:
                        node_by_depth.setdefault(depth, []).append(node)

            # Calculate positions for each depth
            for depth, depth_nodes in node_by_depth.items():
                count = len(depth_nodes)
                radius = base_radius * depth
                angle_step = 2 * 3.14159 / count if count > 0 else 0

                for i, node in enumerate(depth_nodes):
                    angle = angle_step * i
                    node.update({
                        "x": center_x + radius * (1 if i == 0 else 1),
                        "y": center_y + radius * (0 if i == 0 else 1 if i % 2 == 0 else -1),
                        "radius": radius,
                        "angle": angle,
                    })
                    nodes.append(node)

        return {
            "format": "radial",
            "center_node": root_id,
            "nodes": nodes,
            "edges": edges,
            "metadata": {
                "total_nodes": len(nodes),
                "total_edges": len(edges),
                "max_radius": base_radius * max(node_by_depth.keys()) if node_by_depth else 0,
            },
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate radial visualization: {str(e)}"
        )


@router.get("/{family_tree_id}/visualization/vertical")
async def get_vertical_visualization(
    family_tree_id: str,
    root_member_id: Optional[str] = None,
    max_depth: int = Field(5, ge=1, le=10, description="Maximum depth of tree to return"),
):
    """
    Get traditional vertical layout visualization data.

    Args:
        family_tree_id: Family tree ID
        root_member_id: Optional root member ID
        max_depth: Maximum depth of tree to return

    Returns:
        dict: Vertical layout data with generations stacked vertically
    """
    # Get current user from authentication
    current_user = get_current_user()
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )

    # Check read permission
    has_permission = check_permission(
        current_user=current_user,
        family_tree_id=family_tree_id,
        action="read_family_tree"
    )
    if not has_permission:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to view this family tree"
        )

    try:
        # Query database
        with get_db_session() as db:
            # Get hierarchical data first
            hierarchical_data = await get_hierarchical_visualization(
                family_tree_id, root_member_id, max_depth
            )

            # Organize by generation
            generation_map = {}
            for node in hierarchical_data["nodes"]:
                gen = node["generation"] or 0
                generation_map.setdefault(gen, []).append(node)

            # Calculate vertical positions
            base_y = 100
            y_step = 150
            canvas_width = 800
            center_x = canvas_width / 2

            generations = []
            edges = hierarchical_data["edges"]

            for gen in sorted(generation_map.keys()):
                gen_nodes = generation_map[gen]
                count = len(gen_nodes)
                x_step = canvas_width / (count + 1)

                members = []
                for i, node in enumerate(gen_nodes):
                    x = x_step * (i + 1)
                    node.update({
                        "x": x,
                        "y": base_y + gen * y_step,
                    })
                    members.append({
                        "id": node["id"],
                        "name": node["name"],
                        "gender": node["gender"],
                        "x": x,
                        "y": base_y + gen * y_step,
                    })

                generations.append({
                    "level": gen,
                    "y_position": base_y + gen * y_step,
                    "members": members,
                })

        return {
            "format": "vertical",
            "generations": generations,
            "edges": edges,
            "metadata": {
                "total_generations": len(generations),
                "total_members": sum(len(g["members"]) for g in generations),
                "total_edges": len(edges),
            },
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate vertical visualization: {str(e)}"
        )


@router.get("/{family_tree_id}/visualization/horizontal")
async def get_horizontal_visualization(
    family_tree_id: str,
    root_member_id: Optional[str] = None,
    max_depth: int = Field(5, ge=1, le=10, description="Maximum depth of tree to return"),
):
    """
    Get traditional horizontal layout visualization data.

    Args:
        family_tree_id: Family tree ID
        root_member_id: Optional root member ID
        max_depth: Maximum depth of tree to return

    Returns:
        dict: Horizontal layout data with generations stacked horizontally
    """
    # Get current user from authentication
    current_user = get_current_user()
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )

    # Check read permission
    has_permission = check_permission(
        current_user=current_user,
        family_tree_id=family_tree_id,
        action="read_family_tree"
    )
    if not has_permission:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to view this family tree"
        )

    try:
        # Query database
        with get_db_session() as db:
            # Get hierarchical data first
            hierarchical_data = await get_hierarchical_visualization(
                family_tree_id, root_member_id, max_depth
            )

            # Organize by generation
            generation_map = {}
            for node in hierarchical_data["nodes"]:
                gen = node["generation"] or 0
                generation_map.setdefault(gen, []).append(node)

            # Calculate horizontal positions
            base_x = 100
            x_step = 200
            canvas_height = 600
            center_y = canvas_height / 2

            generations = []
            edges = hierarchical_data["edges"]

            for gen in sorted(generation_map.keys()):
                gen_nodes = generation_map[gen]
                count = len(gen_nodes)
                y_step = canvas_height / (count + 1)

                members = []
                for i, node in enumerate(gen_nodes):
                    y = y_step * (i + 1)
                    node.update({
                        "x": base_x + gen * x_step,
                        "y": y,
                    })
                    members.append({
                        "id": node["id"],
                        "name": node["name"],
                        "gender": node["gender"],
                        "x": base_x + gen * x_step,
                        "y": y,
                    })

                generations.append({
                    "level": gen,
                    "x_position": base_x + gen * x_step,
                    "members": members,
                })

        return {
            "format": "horizontal",
            "generations": generations,
            "edges": edges,
            "metadata": {
                "total_generations": len(generations),
                "total_members": sum(len(g["members"]) for g in generations),
                "total_edges": len(edges),
            },
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate horizontal visualization: {str(e)}"
        )


@router.get("/{family_tree_id}/visualization/statistics")
async def get_visualization_statistics(family_tree_id: str):
    """
    Get visualization statistics for a family tree.

    Args:
        family_tree_id: Family tree ID

    Returns:
        dict: Statistics including generation distribution, gender distribution, etc.
    """
    # Get current user from authentication
    current_user = get_current_user()
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )

    # Check read permission
    has_permission = check_permission(
        current_user=current_user,
        family_tree_id=family_tree_id,
        action="read_family_tree"
    )
    if not has_permission:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to view this family tree"
        )

    try:
        # Query database
        with get_db_session() as db:
            # Verify family tree exists
            tree = db.query(FamilyTree).filter_by(id=family_tree_id).first()
            if not tree:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Family tree not found"
                )

            # Get all members
            members = db.query(FamilyMember).filter_by(
                family_tree_id=family_tree_id,
                deleted_at=None
            ).all()

            # Get all relationships
            relationships = db.query(FamilyRelationship).filter_by(
                family_tree_id=family_tree_id,
                deleted_at=None
            ).all()

            # Calculate statistics
            total_members = len(members)

            if total_members == 0:
                return {
                    "total_members": 0,
                    "total_generations": 0,
                    "gender_distribution": {},
                    "generation_distribution": {},
                    "relationship_types": {},
                    "oldest_member": None,
                    "youngest_member": None,
                }

            # Gender distribution
            gender_dist = {}
            for member in members:
                if member.gender:
                    gender = member.gender.value
                    gender_dist[gender] = gender_dist.get(gender, 0) + 1

            # Generation distribution
            gen_dist = {}
            generations_set = set()
            for member in members:
                gen = member.generation
                if gen:
                    generations_set.add(gen)
                    gen_dist[str(gen)] = gen_dist.get(str(gen), 0) + 1

            total_generations = len(generations_set)

            # Relationship type distribution
            rel_type_dist = {}
            for rel in relationships:
                rel_type = rel.relationship_type.value
                rel_type_dist[rel_type] = rel_type_dist.get(rel_type, 0) + 1

            # Find oldest and youngest members
            oldest = None
            youngest = None

            for member in members:
                if member.birth_date:
                    if oldest is None or member.birth_date < oldest.birth_date:
                        oldest = member
                    if youngest is None or member.birth_date > youngest.birth_date:
                        youngest = member

        return {
            "total_members": total_members,
            "total_generations": total_generations,
            "gender_distribution": gender_dist,
            "generation_distribution": gen_dist,
            "relationship_types": rel_type_dist,
            "oldest_member": {
                "id": str(oldest.id),
                "name": oldest.name,
                "birth_year": oldest.birth_date.year if oldest and oldest.birth_date else None,
                "generation": oldest.generation if oldest else None,
            } if oldest else None,
            "youngest_member": {
                "id": str(youngest.id),
                "name": youngest.name,
                "birth_year": youngest.birth_date.year if youngest and youngest.birth_date else None,
                "generation": youngest.generation if youngest else None,
            } if youngest else None,
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch visualization statistics: {str(e)}"
        )
