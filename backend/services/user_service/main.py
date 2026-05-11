"""
User Service - Handles user management and authentication.
"""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime
from typing import Optional
import uuid

from backend.shared.config.settings import settings
from backend.shared.database import get_db, User, init_db, close_db
from backend.shared.schemas.user import (
    UserCreate, UserLogin, UserResponse, UserUpdate,
    Token, RefreshTokenRequest, UserPreferences, PasswordChange, EmailChange,
    AdminUserUpdate, UserListResponse
)
from backend.shared.utils import (
    get_password_hash, verify_password,
    create_access_token, create_refresh_token, decode_token,
    redis_client, get_logger
)

# Initialize logger
logger = get_logger(__name__)

# Create FastAPI app
app = FastAPI(
    title="User Service",
    description="User management and authentication service",
    version="1.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup():
    """Startup event handler."""
    logger.info("Starting User Service")
    await redis_client.connect()
    await init_db()


@app.on_event("shutdown")
async def shutdown():
    """Shutdown event handler."""
    logger.info("Shutting down User Service")
    await redis_client.disconnect()
    await close_db()


@app.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Register a new user.

    Args:
        user_data: User registration data
        db: Database session

    Returns:
        UserResponse: Created user data

    Raises:
        HTTPException: If email already exists
    """
    # Check if user already exists
    result = await db.execute(select(User).where(User.email == user_data.email))
    existing_user = result.scalar_one_or_none()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Create new user
    hashed_password = get_password_hash(user_data.password)
    new_user = User(
        email=user_data.email,
        password_hash=hashed_password,
        full_name=user_data.full_name,
        preferences={}
    )

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    logger.info("user_registered", user_id=str(new_user.id), email=user_data.email)
    return new_user


@app.post("/login", response_model=Token)
async def login(
    credentials: UserLogin,
    db: AsyncSession = Depends(get_db)
):
    """
    Login user and return JWT tokens.

    Args:
        credentials: User login credentials
        db: Database session

    Returns:
        Token: Access and refresh tokens

    Raises:
        HTTPException: If credentials are invalid
    """
    # Get user by email
    result = await db.execute(select(User).where(User.email == credentials.email))
    user = result.scalar_one_or_none()

    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )

    # Update last login
    user.last_login_at = datetime.utcnow()
    await db.commit()

    # Create tokens
    access_token = create_access_token(data={"sub": str(user.id)})
    refresh_token = create_refresh_token(data={"sub": str(user.id)})

    # Store session in Redis
    await redis_client.set(
        f"session:{user.id}",
        access_token,
        expire=60 * 60 * 24  # 24 hours
    )

    logger.info("user_logged_in", user_id=str(user.id), email=user.email)

    return Token(
        access_token=access_token,
        refresh_token=refresh_token
    )


@app.post("/refresh", response_model=Token)
async def refresh_token(
    body: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Refresh access token using refresh token.

    Args:
        body: Request body containing the refresh token
        db: Database session

    Returns:
        Token: New access and refresh tokens
    """
    payload = decode_token(body.refresh_token)
    user_id = payload.get("sub")

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )

    # Verify user exists
    result = await db.execute(select(User).where(User.id == uuid.UUID(user_id)))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )

    # Create new tokens
    new_access_token = create_access_token(data={"sub": user_id})
    new_refresh_token = create_refresh_token(data={"sub": user_id})

    # Update session in Redis
    await redis_client.set(
        f"session:{user_id}",
        new_access_token,
        expire=60 * 60 * 24
    )

    return Token(
        access_token=new_access_token,
        refresh_token=new_refresh_token
    )


@app.post("/logout")
async def logout(user_id: str):
    """
    Logout user and invalidate session.

    Args:
        user_id: User ID
    """
    await redis_client.delete(f"session:{user_id}")
    logger.info("user_logged_out", user_id=user_id)
    return {"message": "Logged out successfully"}


@app.get("/profile", response_model=UserResponse)
async def get_profile(
    user_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get user profile.

    Args:
        user_id: User ID
        db: Database session

    Returns:
        UserResponse: User profile data
    """
    result = await db.execute(select(User).where(User.id == uuid.UUID(user_id)))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return user


@app.put("/profile", response_model=UserResponse)
async def update_profile(
    user_id: str,
    update_data: UserUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Update user profile.

    Args:
        user_id: User ID
        update_data: Profile update data
        db: Database session

    Returns:
        UserResponse: Updated user profile
    """
    result = await db.execute(select(User).where(User.id == uuid.UUID(user_id)))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Update fields
    if update_data.full_name is not None:
        user.full_name = update_data.full_name
    if update_data.preferences is not None:
        user.preferences = update_data.preferences

    user.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(user)

    logger.info("user_profile_updated", user_id=user_id)
    return user


@app.put("/preferences", response_model=UserResponse)
async def update_preferences(
    user_id: str,
    preferences: UserPreferences,
    db: AsyncSession = Depends(get_db)
):
    """
    Update user preferences.

    Args:
        user_id: User ID
        preferences: User preferences
        db: Database session

    Returns:
        UserResponse: Updated user profile
    """
    result = await db.execute(select(User).where(User.id == uuid.UUID(user_id)))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Update preferences
    user.preferences = preferences.model_dump(exclude_none=True)
    user.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(user)

    logger.info("user_preferences_updated", user_id=user_id)
    return user


@app.post("/change-password")
async def change_password(
    user_id: str,
    password_data: PasswordChange,
    db: AsyncSession = Depends(get_db)
):
    """
    Change user password.

    Args:
        user_id: User ID
        password_data: Password change data
        db: Database session

    Returns:
        Success message
    """
    result = await db.execute(select(User).where(User.id == uuid.UUID(user_id)))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Verify current password
    if not verify_password(password_data.current_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )

    # Update password
    user.password_hash = get_password_hash(password_data.new_password)
    user.updated_at = datetime.utcnow()
    await db.commit()

    logger.info("user_password_changed", user_id=user_id)
    return {"message": "Password changed successfully"}


@app.post("/change-email")
async def change_email(
    user_id: str,
    email_data: EmailChange,
    db: AsyncSession = Depends(get_db)
):
    """
    Change user email.

    Args:
        user_id: User ID
        email_data: Email change data
        db: Database session

    Returns:
        Success message
    """
    result = await db.execute(select(User).where(User.id == uuid.UUID(user_id)))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Verify password
    if not verify_password(email_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password is incorrect"
        )

    # Check if new email already exists
    email_check = await db.execute(select(User).where(User.email == email_data.new_email))
    if email_check.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already in use"
        )

    # Update email
    old_email = user.email
    user.email = email_data.new_email
    user.updated_at = datetime.utcnow()
    await db.commit()

    logger.info("user_email_changed", user_id=user_id, old_email=old_email, new_email=email_data.new_email)
    return {"message": "Email changed successfully"}


@app.get("/users", response_model=UserListResponse)
async def list_users(
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db)
):
    """
    List all users (admin endpoint).

    Args:
        page: Page number
        page_size: Number of users per page
        db: Database session

    Returns:
        UserListResponse: List of users with pagination
    """
    # Calculate offset
    offset = (page - 1) * page_size

    # Get total count
    from sqlalchemy import func
    count_result = await db.execute(select(func.count(User.id)))
    total = count_result.scalar()

    # Get users
    result = await db.execute(
        select(User)
        .order_by(User.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    users = result.scalars().all()

    return UserListResponse(
        users=[UserResponse.model_validate(user) for user in users],
        total=total,
        page=page,
        page_size=page_size
    )


@app.get("/users/{target_user_id}", response_model=UserResponse)
async def get_user_by_id(
    target_user_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get user by ID (admin endpoint).

    Args:
        target_user_id: Target user ID
        db: Database session

    Returns:
        UserResponse: User data
    """
    result = await db.execute(select(User).where(User.id == uuid.UUID(target_user_id)))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return user


@app.put("/users/{target_user_id}", response_model=UserResponse)
async def update_user(
    target_user_id: str,
    update_data: AdminUserUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Update user (admin endpoint).

    Args:
        target_user_id: Target user ID
        update_data: User update data
        db: Database session

    Returns:
        UserResponse: Updated user data
    """
    result = await db.execute(select(User).where(User.id == uuid.UUID(target_user_id)))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Update fields
    if update_data.email is not None:
        # Check if email already exists
        email_check = await db.execute(
            select(User).where(User.email == update_data.email, User.id != uuid.UUID(target_user_id))
        )
        if email_check.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already in use"
            )
        user.email = update_data.email

    if update_data.full_name is not None:
        user.full_name = update_data.full_name

    if update_data.is_active is not None:
        user.is_active = update_data.is_active

    if update_data.preferences is not None:
        user.preferences = update_data.preferences

    user.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(user)

    logger.info("user_updated_by_admin", user_id=target_user_id)
    return user


@app.delete("/users/{target_user_id}")
async def delete_user(
    target_user_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Delete user (admin endpoint).

    Args:
        target_user_id: Target user ID
        db: Database session

    Returns:
        Success message
    """
    result = await db.execute(select(User).where(User.id == uuid.UUID(target_user_id)))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    await db.delete(user)
    await db.commit()

    # Delete session from Redis
    await redis_client.delete(f"session:{target_user_id}")

    logger.info("user_deleted", user_id=target_user_id)
    return {"message": "User deleted successfully"}


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "user-service"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
