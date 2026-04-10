"""
Authentication API endpoints
"""

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr

from backend.src.services.auth import hash_password, verify_password, create_access_token
from backend.src.models.user import User

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RegisterRequest(BaseModel):
    email: EmailStr
    username: str
    password: str
    first_name: str
    last_name: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    """
    Authenticate user and return access token.
    """
    # TODO: Implement user lookup and password verification
    # user = await authenticate_user(request.email, request.password)
    #
    # if not user or not verify_password(request.password, user.password_hash):
    #     raise HTTPException(
    #         status_code=status.HTTP_401_UNAUTHORIZED,
    #         detail="Invalid email or password"
    #     )
    #
    # token = create_access_token(data={"sub": str(user.id)})
    #
    # return TokenResponse(
    #     access_token=token,
    #     user={
    #         "id": str(user.id),
    #         "email": user.email,
    #         "username": user.username,
    #         "role": user.subscription_tier,
    #     }
    # )

    # Placeholder return
    return TokenResponse(
        access_token="placeholder-token",
        user={
            "id": "placeholder-id",
            "email": request.email,
            "username": request.username,
            "role": "owner",
        }
    )


@router.post("/register")
async def register(request: RegisterRequest):
    """
    Register a new user account.
    """
    # TODO: Implement user registration
    # Check if user exists
    # Hash password
    # Create user record
    # Return access token

    return {"message": "User registered successfully"}


@router.get("/me")
async def get_current_user_info():
    """
    Get current authenticated user information.
    """
    # TODO: Implement with authentication middleware
    return {
        "id": "placeholder-id",
        "email": "user@example.com",
        "username": "user123",
        "subscription_tier": "free",
    }


@router.post("/logout")
async def logout():
    """
    Logout current user (invalidate token).
    """
    # TODO: Implement token invalidation
    return {"message": "Logged out successfully"}
