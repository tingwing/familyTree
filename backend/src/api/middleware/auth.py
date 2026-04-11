"""
Authentication middleware for FastAPI
"""

import structlog
from typing import Optional, List
from fastapi import HTTPException, Request, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from src.services.auth import verify_token
from src.services.permissions import PermissionService
from src.models.user import User, UserRole
from src.db.connection import get_db_session

logger = structlog.get_logger(__name__)

# HTTP Bearer scheme
security = HTTPBearer(auto_error=False)

def get_current_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> Optional[User]:
    """
    Get current authenticated user from request.

    Args:
        request: FastAPI request object
        credentials: HTTP Authorization credentials

    Returns:
        User: Authenticated user object

    Raises:
        HTTPException: If authentication fails
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None:
        logger.warning("No credentials provided")
        raise credentials_exception

    token = credentials.credentials

    # Verify token
    payload = verify_token(token)
    if payload is None:
        logger.warning(f"Invalid token provided: {token[:20]}...")
        raise credentials_exception

    # Get user ID from payload
    user_id = payload.get("sub")

    if not user_id:
        logger.warning("Invalid token payload: missing 'sub' field")
        raise credentials_exception

    try:
        with get_db_session() as db:
            user = db.query(User).filter(
                User.id == str(user_id),
                User.deleted_at.is_(None)
            ).first()

            if not user:
                logger.warning(f"User not found: {user_id}")
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="User not found"
                )

            logger.debug(f"Authenticated user: {user_id}")
            return user
    except Exception as e:
        logger.error(f"Error loading user: {e}")
        raise credentials_exception

def require_role(required_roles: List[UserRole]):
    """
    Dependency factory to require specific user roles.

    Args:
        required_roles: List of minimum required roles

    Returns:
        Callable: FastAPI dependency function
    """
    async def role_checker(
        current_user: User = Depends(get_current_user),
    ) -> User:
        """
        Check if user has required role.

        Args:
            current_user: Current authenticated user
        """
        if current_user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required"
            )

        # Check user's subscription tier
        if current_user.subscription_tier == "free":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="This feature requires a paid subscription"
            )

        # Check user's role (for now, check if user exists)
        # In production, check against specific role requirements
        if not current_user:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required role: {required_roles[0].value if required_roles else 'admin'}"
            )

        return current_user

    return role_checker

def check_permission(
    current_user: Optional[User],
    family_tree_id: str,
    action: str,
) -> bool:
    """
    Check if user has permission to perform action on family tree.

    Args:
        current_user: Current authenticated user
        family_tree_id: ID of family tree
        action: Action to perform (e.g., "read", "write", "delete")

    Returns:
        bool: True if user has permission, False otherwise
    """
    if current_user is None:
        return False

    # Permission levels (hierarchical)
    permission_levels = {
        UserRole.OWNER: 5,  # All permissions
        UserRole.ADMIN: 4,  # Everything except delete tree
        UserRole.EDITOR: 3,  # Add, edit, read
        UserRole.VIEWER: 2,  # Read only
        UserRole.GUEST: 1,  # Limited read
    }

    # Map actions to required permission levels
    action_requirements = {
        # Family tree operations
        "create_family_tree": 5,  # OWNER only
        "edit_family_tree": 5,  # OWNER only
        "delete_family_tree": 5,  # OWNER only

        # Member operations
        "add_member": 4,  # ADMIN and EDITOR
        "edit_member": 4,  # ADMIN and EDITOR
        "delete_member": 3,  # OWNER and ADMIN

        # Relationship operations
        "add_relationship": 4,  # ADMIN and EDITOR
        "edit_relationship": 4,  # ADMIN and EDITOR
        "delete_relationship": 3,  # OWNER and ADMIN

        # Visualization operations
        "read_family_tree": 2,  # VIEWER and GUEST
        "export": 4,  # ADMIN and EDITOR

        # History operations
        "read_history": 2,  # VIEWER and GUEST
        "edit_history": 4,  # ADMIN and EDITOR

        # Permission management
        "manage_permissions": 5,  # OWNER only
        "view_permissions": 2,  # VIEWER and GUEST

        # Join request management
        "manage_join_requests": 5,  # OWNER only
        "submit_join_request": 2,  # VIEWER and GUEST
    }

    required_level = action_requirements.get(action, 2)  # Default to viewer level

    user_level = permission_levels.get(current_user.subscription_tier, 2)  # Default to guest

    return user_level >= required_level

async def require_permission(
    family_tree_id: str,
    action: str,
):
    """
    Dependency factory to require specific permission on family tree.

    Args:
        family_tree_id: ID of family tree
        action: Action to perform

    Returns:
        Callable: FastAPI dependency function
    """
    async def permission_checker(
        current_user: User = Depends(get_current_user),
    ) -> User:
        """
        Check if user has permission to perform action on family tree.
        """
        # Check permission using PermissionService
        with get_db_session() as db:
            can_perform, error_message = PermissionService.can_perform_action(
                db, str(current_user.id), family_tree_id, action
            )

            if not can_perform:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=error_message or "Insufficient permissions"
                )

        return current_user

    return permission_checker
