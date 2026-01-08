"""
Conversation Service - Manages conversations and messages.
"""
from fastapi import FastAPI, Depends, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, desc
from sqlalchemy.orm import selectinload
from datetime import datetime
from typing import List, Optional
import uuid
import json

from backend.shared.config.settings import settings
from backend.shared.database import get_db, Conversation, Message, MessageRole, init_db, close_db
from backend.shared.schemas.conversation import (
    ConversationCreate, ConversationUpdate, ConversationResponse,
    ConversationWithMessages, MessageCreate, MessageUpdate, MessageResponse
)
from backend.shared.utils import redis_client, get_logger

# Initialize logger
logger = get_logger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Conversation Service",
    description="Conversation and message management service",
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
    logger.info("Starting Conversation Service")
    await redis_client.connect()
    await init_db()


@app.on_event("shutdown")
async def shutdown():
    """Shutdown event handler."""
    logger.info("Shutting down Conversation Service")
    await redis_client.disconnect()
    await close_db()


@app.post("/conversations", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
async def create_conversation(
    user_id: str,
    conversation_data: ConversationCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new conversation.

    Args:
        user_id: User ID
        conversation_data: Conversation creation data
        db: Database session

    Returns:
        ConversationResponse: Created conversation
    """
    new_conversation = Conversation(
        user_id=uuid.UUID(user_id),
        title=conversation_data.title,
        context_data=conversation_data.metadata or {}
    )

    db.add(new_conversation)
    await db.commit()
    await db.refresh(new_conversation)

    logger.info(
        "conversation_created",
        conversation_id=str(new_conversation.id),
        user_id=user_id
    )

    return new_conversation


@app.get("/conversations", response_model=List[ConversationResponse])
async def list_conversations(
    user_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    archived: Optional[bool] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    List user conversations.

    Args:
        user_id: User ID
        skip: Number of conversations to skip
        limit: Maximum number of conversations to return
        archived: Filter by archived status
        db: Database session

    Returns:
        List[ConversationResponse]: List of conversations
    """
    # Build query
    query = select(Conversation).where(Conversation.user_id == uuid.UUID(user_id))

    if archived is not None:
        query = query.where(Conversation.is_archived == archived)

    query = query.order_by(desc(Conversation.updated_at)).offset(skip).limit(limit)

    # Execute query
    result = await db.execute(query)
    conversations = result.scalars().all()

    return conversations


@app.get("/conversations/{conversation_id}", response_model=ConversationWithMessages)
async def get_conversation(
    conversation_id: str,
    user_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get conversation with messages.

    Args:
        conversation_id: Conversation ID
        user_id: User ID
        db: Database session

    Returns:
        ConversationWithMessages: Conversation with messages

    Raises:
        HTTPException: If conversation not found
    """
    # Check cache first
    cache_key = f"conversation_cache:{conversation_id}"
    cached_data = await redis_client.get(cache_key)

    if cached_data:
        logger.debug("conversation_cache_hit", conversation_id=conversation_id)
        return ConversationWithMessages(**json.loads(cached_data))

    # Query database
    query = select(Conversation).where(
        and_(
            Conversation.id == uuid.UUID(conversation_id),
            Conversation.user_id == uuid.UUID(user_id)
        )
    ).options(selectinload(Conversation.messages))

    result = await db.execute(query)
    conversation = result.scalar_one_or_none()

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    # Convert to response model
    conversation_data = ConversationWithMessages.model_validate(conversation)

    # Cache the conversation
    await redis_client.set(
        cache_key,
        conversation_data.model_dump_json(),
        expire=1800  # 30 minutes
    )

    return conversation_data


@app.put("/conversations/{conversation_id}", response_model=ConversationResponse)
async def update_conversation(
    conversation_id: str,
    user_id: str,
    update_data: ConversationUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Update conversation metadata.

    Args:
        conversation_id: Conversation ID
        user_id: User ID
        update_data: Update data
        db: Database session

    Returns:
        ConversationResponse: Updated conversation
    """
    query = select(Conversation).where(
        and_(
            Conversation.id == uuid.UUID(conversation_id),
            Conversation.user_id == uuid.UUID(user_id)
        )
    )

    result = await db.execute(query)
    conversation = result.scalar_one_or_none()

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    # Update fields
    if update_data.title is not None:
        conversation.title = update_data.title
    if update_data.metadata is not None:
        conversation.context_data = update_data.metadata
    if update_data.is_archived is not None:
        conversation.is_archived = update_data.is_archived

    conversation.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(conversation)

    # Invalidate cache
    await redis_client.delete(f"conversation_cache:{conversation_id}")

    logger.info("conversation_updated", conversation_id=conversation_id)
    return conversation


@app.delete("/conversations/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(
    conversation_id: str,
    user_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a conversation and all its messages.

    Args:
        conversation_id: Conversation ID
        user_id: User ID
        db: Database session
    """
    query = select(Conversation).where(
        and_(
            Conversation.id == uuid.UUID(conversation_id),
            Conversation.user_id == uuid.UUID(user_id)
        )
    )

    result = await db.execute(query)
    conversation = result.scalar_one_or_none()

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    await db.delete(conversation)
    await db.commit()

    # Invalidate cache
    await redis_client.delete(f"conversation_cache:{conversation_id}")

    logger.info("conversation_deleted", conversation_id=conversation_id)


@app.post("/conversations/{conversation_id}/messages", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def create_message(
    conversation_id: str,
    user_id: str,
    message_data: MessageCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new message in a conversation.

    Args:
        conversation_id: Conversation ID
        user_id: User ID
        message_data: Message creation data
        db: Database session

    Returns:
        MessageResponse: Created message
    """
    # Verify conversation exists and belongs to user
    conv_query = select(Conversation).where(
        and_(
            Conversation.id == uuid.UUID(conversation_id),
            Conversation.user_id == uuid.UUID(user_id)
        )
    )
    result = await db.execute(conv_query)
    conversation = result.scalar_one_or_none()

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    # Create message
    new_message = Message(
        conversation_id=uuid.UUID(conversation_id),
        role=MessageRole(message_data.role),
        content=message_data.content,
        parent_message_id=message_data.parent_message_id,
        attachments=message_data.attachments or []
    )

    db.add(new_message)

    # Update conversation timestamp
    conversation.updated_at = datetime.utcnow()

    await db.commit()
    await db.refresh(new_message)

    # Invalidate conversation cache
    await redis_client.delete(f"conversation_cache:{conversation_id}")

    logger.info(
        "message_created",
        message_id=str(new_message.id),
        conversation_id=conversation_id
    )

    return new_message


@app.get("/conversations/{conversation_id}/messages", response_model=List[MessageResponse])
async def get_messages(
    conversation_id: str,
    user_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db)
):
    """
    Get messages for a conversation.

    Args:
        conversation_id: Conversation ID
        user_id: User ID
        skip: Number of messages to skip
        limit: Maximum number of messages to return
        db: Database session

    Returns:
        List[MessageResponse]: List of messages
    """
    # Verify conversation belongs to user
    conv_query = select(Conversation).where(
        and_(
            Conversation.id == uuid.UUID(conversation_id),
            Conversation.user_id == uuid.UUID(user_id)
        )
    )
    result = await db.execute(conv_query)
    conversation = result.scalar_one_or_none()

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    # Get messages
    query = select(Message).where(
        Message.conversation_id == uuid.UUID(conversation_id)
    ).order_by(Message.created_at).offset(skip).limit(limit)

    result = await db.execute(query)
    messages = result.scalars().all()

    return messages


@app.put("/messages/{message_id}", response_model=MessageResponse)
async def update_message(
    message_id: str,
    user_id: str,
    update_data: MessageUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Edit a message.

    Args:
        message_id: Message ID
        user_id: User ID
        update_data: Update data
        db: Database session

    Returns:
        MessageResponse: Updated message
    """
    # Get message and verify ownership through conversation
    query = select(Message).options(selectinload(Message.conversation)).where(
        Message.id == uuid.UUID(message_id)
    )

    result = await db.execute(query)
    message = result.scalar_one_or_none()

    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )

    if message.conversation.user_id != uuid.UUID(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to edit this message"
        )

    # Update message
    message.content = update_data.content
    message.edited_at = datetime.utcnow()

    await db.commit()
    await db.refresh(message)

    # Invalidate cache
    await redis_client.delete(f"conversation_cache:{message.conversation_id}")

    logger.info("message_updated", message_id=message_id)
    return message


@app.delete("/messages/{message_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_message(
    message_id: str,
    user_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a message.

    Args:
        message_id: Message ID
        user_id: User ID
        db: Database session
    """
    # Get message and verify ownership
    query = select(Message).options(selectinload(Message.conversation)).where(
        Message.id == uuid.UUID(message_id)
    )

    result = await db.execute(query)
    message = result.scalar_one_or_none()

    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )

    if message.conversation.user_id != uuid.UUID(user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this message"
        )

    conversation_id = message.conversation_id
    await db.delete(message)
    await db.commit()

    # Invalidate cache
    await redis_client.delete(f"conversation_cache:{conversation_id}")

    logger.info("message_deleted", message_id=message_id)


@app.post("/conversations/{conversation_id}/export")
async def export_conversation(
    conversation_id: str,
    user_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Export conversation to JSON.

    Args:
        conversation_id: Conversation ID
        user_id: User ID
        db: Database session

    Returns:
        dict: Conversation data in JSON format
    """
    conversation = await get_conversation(conversation_id, user_id, db)
    return conversation.model_dump()


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "conversation-service"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
