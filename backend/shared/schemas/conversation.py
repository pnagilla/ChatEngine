"""
Conversation schemas for request/response validation.
"""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID


class ConversationBase(BaseModel):
    """Base conversation schema."""
    title: str = Field(default="New Conversation", max_length=255)


class ConversationCreate(ConversationBase):
    """Schema for conversation creation."""
    metadata: Optional[Dict[str, Any]] = {}


class ConversationUpdate(BaseModel):
    """Schema for conversation update."""
    title: Optional[str] = Field(None, max_length=255)
    metadata: Optional[Dict[str, Any]] = None
    is_archived: Optional[bool] = None


class ConversationResponse(ConversationBase):
    """Schema for conversation response."""
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime
    metadata: Dict[str, Any] = Field(default={}, alias="context_data")
    is_archived: bool


class ConversationWithMessages(ConversationResponse):
    """Schema for conversation with messages."""
    messages: List["MessageResponse"] = []


class MessageBase(BaseModel):
    """Base message schema."""
    content: str
    role: str


class MessageCreate(MessageBase):
    """Schema for message creation."""
    model: Optional[str] = "auto"
    attachments: List[Dict[str, Any]] = []
    parent_message_id: Optional[UUID] = None


class MessageUpdate(BaseModel):
    """Schema for message update."""
    content: str


class MessageResponse(MessageBase):
    """Schema for message response."""
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    id: UUID
    conversation_id: UUID
    model_used: Optional[str] = None
    parent_message_id: Optional[UUID] = None
    attachments: List[Dict[str, Any]] = []
    metadata: Dict[str, Any] = Field(default={}, alias="context_data")
    created_at: datetime
    edited_at: Optional[datetime] = None


class StreamToken(BaseModel):
    """Schema for streaming token."""
    model_config = ConfigDict(protected_namespaces=()) 
    
    type: str = "token"
    content: str
    message_id: Optional[UUID] = None
    model_used: Optional[str] = None
    done: bool = False


class StreamError(BaseModel):
    """Schema for streaming error."""
    type: str = "error"
    error: str
    message: str
