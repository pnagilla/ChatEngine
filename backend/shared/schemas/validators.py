"""
Input validation schemas for ChatEngine
Prevents SQL injection, XSS, and invalid data
"""

from pydantic import BaseModel, EmailStr, Field, validator
import bleach
import re
from typing import Optional


class SecureUserRegister(BaseModel):
    """Secure user registration with validation"""

    email: EmailStr  # Validates email format
    password: str = Field(..., min_length=8, max_length=128)
    name: str = Field(..., min_length=1, max_length=100)

    @validator('name')
    def sanitize_name(cls, v):
        """Remove HTML tags from name"""
        if not v or not v.strip():
            raise ValueError('Name cannot be empty')
        # Remove all HTML tags
        clean_name = bleach.clean(v, tags=[], strip=True)
        # Only allow alphanumeric, spaces, and basic punctuation
        if not re.match(r'^[a-zA-Z0-9\s\-_.]+$', clean_name):
            raise ValueError('Name contains invalid characters')
        return clean_name.strip()

    @validator('password')
    def validate_password_strength(cls, v):
        """Enforce strong password requirements"""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not re.search(r'[0-9]', v):
            raise ValueError('Password must contain at least one number')
        # Check for common weak passwords
        weak_passwords = ['password', '12345678', 'qwerty', 'abc123']
        if v.lower() in weak_passwords:
            raise ValueError('Password is too common')
        return v


class SecureMessageCreate(BaseModel):
    """Secure message creation with sanitization"""

    content: str = Field(..., min_length=1, max_length=10000)
    conversation_id: str

    @validator('content')
    def sanitize_content(cls, v):
        """Sanitize message content - allow markdown but strip dangerous HTML"""
        if not v or not v.strip():
            raise ValueError('Message content cannot be empty')

        # Allow basic markdown tags but strip scripts
        allowed_tags = ['p', 'br', 'strong', 'em', 'code', 'pre', 'ul', 'ol', 'li']
        allowed_attrs = {}

        clean_content = bleach.clean(
            v,
            tags=allowed_tags,
            attributes=allowed_attrs,
            strip=True
        )

        return clean_content.strip()

    @validator('conversation_id')
    def validate_conversation_id(cls, v):
        """Validate conversation ID format (UUID)"""
        uuid_pattern = r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
        if not re.match(uuid_pattern, v, re.IGNORECASE):
            raise ValueError('Invalid conversation ID format')
        return v


class SecureConversationCreate(BaseModel):
    """Secure conversation creation"""

    title: Optional[str] = Field(default="New Chat", max_length=200)

    @validator('title')
    def sanitize_title(cls, v):
        """Sanitize conversation title"""
        if not v:
            return "New Chat"

        # Remove HTML tags
        clean_title = bleach.clean(v, tags=[], strip=True)

        # Only allow safe characters
        if not re.match(r'^[a-zA-Z0-9\s\-_.,!?()]+$', clean_title):
            raise ValueError('Title contains invalid characters')

        return clean_title.strip()[:200]


class SecureLoginRequest(BaseModel):
    """Secure login request"""

    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)

    @validator('password')
    def validate_password_length(cls, v):
        """Basic password validation for login"""
        if len(v) > 128:
            raise ValueError('Password too long')
        return v


# Export all validators
__all__ = [
    'SecureUserRegister',
    'SecureMessageCreate',
    'SecureConversationCreate',
    'SecureLoginRequest'
]
