"""
Authentication middleware for FastAPI
"""

import structlog
from typing import Optional
from fastapi import HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from backend.src.services.auth import verify_token
from backend.src.models.user import User, UserRole

logger = structlog.get_logger(__name__)

# HTTP Bearer scheme
security = HTTPBearer()


async def get_current_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = security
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
    user_id: str = payload.get("sub")
    if user_id is None:
        logger.warning("Token missing subject claim")
        raise credentials_exception

    # TODO: Load user from database
    # For now, return mock user
    # user = await get_user_by_id(user_id)

    logger.debug(f"Authenticated user: {user_id}")
    # return user

    return None  # Placeholder until user loading is implemented


async def require_role(required_role: UserRole):
    """
    Dependency factory to require specific user role.

    Args:
        required_role: Minimum required role

    Returns:
        Callable: FastAPI dependency function
    """
    async def role_checker(
        request: Request,
        current_user: Optional[User] = get_current_user
    ) -> User:
        """
        Check if user has required role.
        """
        if current_user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required"
            )

        # TODO: Check user's role against required_role
        # For now, just check user exists
        if current_user.role < required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required role: {required_role}"
            )

        return current_user

    return role_checker


def check_permission(
    current_user: User,
    family_tree_id: str,
    action: str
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
    # TODO: Implement permission checking logic
    # For now, return True for all authenticated users
    return True
