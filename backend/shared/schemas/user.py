"""
User schemas for request/response validation.
"""
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional, Dict, Any
from datetime import datetime
from uuid import UUID


class UserBase(BaseModel):
    """Base user schema."""
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    """Schema for user creation."""
    password: str = Field(..., min_length=4)


class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    """Schema for user update."""
    full_name: Optional[str] = None
    preferences: Optional[Dict[str, Any]] = None


class PasswordChange(BaseModel):
    """Schema for password change."""
    current_password: str
    new_password: str = Field(..., min_length=4)


class EmailChange(BaseModel):
    """Schema for email change."""
    new_email: EmailStr
    password: str  # Require password for security


class AdminUserUpdate(BaseModel):
    """Schema for admin user update."""
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    is_active: Optional[bool] = None
    preferences: Optional[Dict[str, Any]] = None


class UserListResponse(BaseModel):
    """Schema for user list response."""
    users: list["UserResponse"]
    total: int
    page: int
    page_size: int


class UserPreferences(BaseModel):
    """Schema for user preferences."""
    theme: Optional[str] = "auto"
    language: Optional[str] = "en"
    default_model: Optional[str] = None
    ui_density: Optional[str] = "comfortable"


class UserResponse(UserBase):
    """Schema for user response."""
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    preferences: Dict[str, Any] = {}
    created_at: datetime
    is_active: bool
    last_login_at: Optional[datetime] = None


class RefreshTokenRequest(BaseModel):
    """Schema for token refresh request."""
    refresh_token: str


class Token(BaseModel):
    """Schema for authentication token."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    """Schema for token payload."""
    sub: str  # subject (user_id)
    exp: int  # expiration time
