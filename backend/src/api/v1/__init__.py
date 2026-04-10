"""
API v1 initialization
"""

from backend.src.api.v1.auth import router as auth_router
from backend.src.api.v1.family_trees import router as family_trees_router

__all__ = ["auth_router", "family_trees_router"]
