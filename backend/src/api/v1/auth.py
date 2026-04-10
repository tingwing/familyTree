"""
Authentication API endpoints
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr, Field

from backend.src.services.auth import hash_password, verify_password, create_access_token
from backend.src.models.user import User
from backend.src.api.middleware.auth import get_current_user
from backend.src.db.connection import get_db_session

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


class LoginRequest(BaseModel):
    email: EmailStr = Field(..., description="User email")
    password: str = Field(..., min_length=1, description="User password")


class RegisterRequest(BaseModel):
    email: EmailStr = Field(..., description="User email")
    username: str = Field(..., min_length=3, max_length=50, description="Username")
    password: str = Field(..., min_length=8, max_length=100, description="Password")
    first_name: str = Field(..., min_length=1, max_length=50, description="First name")
    last_name: str = Field(..., min_length=1, max_length=50, description="Last name")


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


class ChangePasswordRequest(BaseModel):
    old_password: str = Field(..., min_length=1, description="Current password")
    new_password: str = Field(..., min_length=8, max_length=100, description="New password")


@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    """
    Authenticate user and return access token.

    Args:
        request: Login credentials

    Returns:
        TokenResponse: Access token and user information
    """
    try:
        # Query database
        with get_db_session() as db:
            # Find user by email
            user = db.query(User).filter_by(email=request.email).first()

            # Verify password
            if not user or not verify_password(request.password, user.password_hash):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid email or password"
                )

            # Check if user is active
            if not user.is_active:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Account is inactive"
                )

            # Create access token
            token = create_access_token(data={"sub": str(user.id)})

            return TokenResponse(
                access_token=token,
                user={
                    "id": str(user.id),
                    "email": user.email,
                    "username": user.username,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "subscription_tier": user.subscription_tier,
                    "is_active": user.is_active,
                }
            )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Login failed: {str(e)}"
        )


@router.post("/register")
async def register(request: RegisterRequest):
    """
    Register a new user account.

    Args:
        request: Registration data

    Returns:
        dict: Success message and user information
    """
    try:
        # Query database
        with get_db_session() as db:
            # Check if email already exists
            existing_email = db.query(User).filter_by(email=request.email).first()
            if existing_email:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already registered"
                )

            # Check if username already exists
            existing_username = db.query(User).filter_by(username=request.username).first()
            if existing_username:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Username already taken"
                )

            # Hash password
            password_hash = hash_password(request.password)

            # Create user
            user = User(
                email=request.email,
                username=request.username,
                password_hash=password_hash,
                first_name=request.first_name,
                last_name=request.last_name,
                is_active=True,
                subscription_tier="free",
            )

            db.add(user)
            db.commit()
            db.refresh(user)

            # Create access token
            token = create_access_token(data={"sub": str(user.id)})

            return {
                "message": "User registered successfully",
                "access_token": token,
                "user": {
                    "id": str(user.id),
                    "email": user.email,
                    "username": user.username,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "subscription_tier": user.subscription_tier,
                }
            }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )


@router.get("/me")
async def get_current_user_info():
    """
    Get current authenticated user information.

    Returns:
        dict: User information
    """
    try:
        # Get current user from authentication
        current_user = get_current_user()
        if not current_user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required"
            )

        return {
            "id": str(current_user.id),
            "email": current_user.email,
            "username": current_user.username,
            "first_name": current_user.first_name,
            "last_name": current_user.last_name,
            "subscription_tier": current_user.subscription_tier,
            "is_active": current_user.is_active,
            "created_at": current_user.created_at.isoformat() if current_user.created_at else None,
            "updated_at": current_user.updated_at.isoformat() if current_user.updated_at else None,
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get user info: {str(e)}"
        )


@router.post("/logout")
async def logout():
    """
    Logout current user (invalidate token).

    Returns:
        dict: Success message

    Note: In a JWT-based system, tokens cannot be invalidated server-side
    without a token blacklist. This endpoint is for client-side cleanup.
    """
    return {
        "message": "Logged out successfully",
        "note": "Please clear the token from client storage"
    }


@router.post("/change-password")
async def change_password(request: ChangePasswordRequest):
    """
    Change user password.

    Args:
        request: Password change data

    Returns:
        dict: Success message
    """
    try:
        # Get current user from authentication
        current_user = get_current_user()
        if not current_user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Authentication required"
            )

        # Query database
        with get_db_session() as db:
            # Reload user to get latest data
            user = db.query(User).filter_by(id=current_user.id).first()

            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )

            # Verify old password
            if not verify_password(request.old_password, user.password_hash):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Current password is incorrect"
                )

            # Hash new password
            new_password_hash = hash_password(request.new_password)

            # Update password
            user.password_hash = new_password_hash
            db.commit()

        return {
            "message": "Password changed successfully",
            "note": "Please login again with your new password"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to change password: {str(e)}"
        )
