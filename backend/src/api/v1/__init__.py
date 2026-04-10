"""
API v1 initialization
"""

from backend.src.api.v1.auth import router as auth_router
from backend.src.api.v1.family_trees import router as family_trees_router
from backend.src.api.v1.members import router as members_router
from backend.src.api.v1.exports import router as exports_router
from backend.src.api.v1.family_history import router as family_history_router
from backend.src.api.v1.visualizations import router as visualizations_router
from backend.src.api.v1.join_requests import router as join_requests_router
from backend.src.api.v1.permissions import router as permissions_router
from backend.src.api.health import router as health_router

__all__ = [
    "auth_router",
    "family_trees_router",
    "members_router",
    "exports_router",
    "family_history_router",
    "visualizations_router",
    "join_requests_router",
    "permissions_router",
    "health_router",
]
