"""
WebSocket Service - Real-time bidirectional communication.
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, List, Optional
import json
import asyncio
import uuid
from datetime import datetime
import httpx
import re

from backend.shared.config.settings import settings
from backend.shared.utils import redis_client, get_logger, decode_token
from backend.shared.utils.mock_ai import mock_ai
from backend.shared.utils.cloud_ai import cloud_ai
from backend.shared.database import get_db, Message, MessageRole, Conversation
from backend.shared.database.base import AsyncSessionLocal
from backend.shared.middleware.user_rate_limit import user_rate_limiter
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

# Initialize logger
logger = get_logger(__name__)


def clean_ai_response(text: str) -> str:
    """
    Clean AI response by removing internal reasoning tags and unwanted content.

    Some models output thinking process in tags like <think>...</think>
    This function strips those and returns only the user-facing content.
    """
    if not text:
        return text

    # Remove <think>...</think> blocks (including multiline)
    text = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL | re.IGNORECASE)

    # Remove <thinking>...</thinking> blocks
    text = re.sub(r'<thinking>.*?</thinking>', '', text, flags=re.DOTALL | re.IGNORECASE)

    # Remove other common reasoning tags
    text = re.sub(r'<reasoning>.*?</reasoning>', '', text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r'<scratchpad>.*?</scratchpad>', '', text, flags=re.DOTALL | re.IGNORECASE)

    # Extract content from <output>...</output> if present
    output_match = re.search(r'<output>(.*?)</output>', text, flags=re.DOTALL | re.IGNORECASE)
    if output_match:
        text = output_match.group(1)

    # Remove any remaining XML-like reasoning tags
    text = re.sub(r'</?(?:think|thinking|reasoning|scratchpad|output)[^>]*>', '', text, flags=re.IGNORECASE)

    # Clean up excessive whitespace
    text = re.sub(r'\n\s*\n\s*\n', '\n\n', text)  # Max 2 newlines
    text = text.strip()

    return text

# Create FastAPI app
app = FastAPI(
    title="WebSocket Service",
    description="Real-time streaming communication service",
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

# Connection manager
class ConnectionManager:
    """Manages WebSocket connections."""

    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, connection_id: str):
        """Accept and store WebSocket connection."""
        await websocket.accept()
        self.active_connections[connection_id] = websocket
        logger.info("websocket_connected", connection_id=connection_id)

    def disconnect(self, connection_id: str):
        """Remove WebSocket connection."""
        if connection_id in self.active_connections:
            del self.active_connections[connection_id]
            logger.info("websocket_disconnected", connection_id=connection_id)

    async def send_message(self, connection_id: str, message: dict):
        """Send message to specific connection."""
        if connection_id in self.active_connections:
            websocket = self.active_connections[connection_id]
            await websocket.send_json(message)

    async def send_text(self, connection_id: str, text: str):
        """Send text to specific connection."""
        if connection_id in self.active_connections:
            websocket = self.active_connections[connection_id]
            await websocket.send_text(text)


manager = ConnectionManager()


# Available models with their strengths (Groq API compatible)
AVAILABLE_MODELS = {
    "llama-3.3-70b-versatile": {
        "name": "Llama 3.3 70B",
        "strengths": ["reasoning", "general", "creative", "analysis"],
        "speed": "medium",
        "quality": "high"
    },
    "llama-3.1-8b-instant": {
        "name": "Llama 3.1 8B Instant",
        "strengths": ["speed", "simple-queries", "general"],
        "speed": "very-fast",
        "quality": "medium"
    },
    "meta-llama/llama-4-maverick-17b-128e-instruct": {
        "name": "Llama 4 Maverick 17B",
        "strengths": ["code", "reasoning", "instruction-following"],
        "speed": "fast",
        "quality": "high"
    },
    "meta-llama/llama-4-scout-17b-16e-instruct": {
        "name": "Llama 4 Scout 17B",
        "strengths": ["creative", "general", "writing"],
        "speed": "fast",
        "quality": "high"
    },
    "qwen/qwen3-32b": {
        "name": "Qwen3 32B",
        "strengths": ["multilingual", "reasoning", "long-context"],
        "speed": "medium",
        "quality": "high"
    },
    "moonshotai/kimi-k2-instruct": {
        "name": "Kimi K2",
        "strengths": ["analysis", "instruction-following", "general"],
        "speed": "medium",
        "quality": "high"
    }
}


@app.on_event("startup")
async def startup():
    """Startup event handler."""
    logger.info("Starting WebSocket Service")
    await redis_client.connect()


@app.on_event("shutdown")
async def shutdown():
    """Shutdown event handler."""
    logger.info("Shutting down WebSocket Service")
    await redis_client.disconnect()


async def get_self_score(model: str, prompt: str, response: str, provider: str) -> dict:
    """
    Ask the model to self-score its own response.

    Args:
        model: Model name
        prompt: Original user prompt
        response: Model's response
        provider: AI provider

    Returns:
        dict with score and reason
    """
    scoring_messages = [
        {
            "role": "user",
            "content": f"""On a scale of 1-10, rate how well the following response answers this question:

Question: {prompt}

Response: {response}

Provide ONLY a JSON response in this exact format (no markdown, no code blocks):
{{"score": <number from 1-10>, "reason": "<brief 1-sentence explanation>"}}"""
        }
    ]

    try:
        full_score_response = ""
        async for chunk in cloud_ai.generate_streaming_response(
            messages=scoring_messages,
            model=model,
            provider=provider
        ):
            if "message" in chunk:
                content = chunk["message"].get("content", "")
                if content:
                    full_score_response += content
            if chunk.get("done", False):
                break

        # Parse the JSON response
        # Extract JSON from response (handle markdown code blocks)
        json_match = re.search(r'\{[^}]*"score"[^}]*\}', full_score_response)
        if json_match:
            score_data = json.loads(json_match.group())
            return {
                "score": int(score_data.get("score", 5)),
                "reason": score_data.get("reason", "Self-evaluation")
            }
        else:
            # Fallback: try to extract just the number
            number_match = re.search(r'(\d+)', full_score_response)
            if number_match:
                return {
                    "score": int(number_match.group(1)),
                    "reason": "Self-evaluation"
                }
            return {"score": 5, "reason": "Unable to parse self-score"}

    except Exception as e:
        logger.error(f"Error getting self-score from {model}: {str(e)}")
        return {"score": 5, "reason": "Scoring error"}


async def stream_single_model(
    user_prompt: str,
    messages: list,
    connection_id: str,
    conversation_id: str,
    model: str,
    is_guest: bool = False
):
    """
    Stream response from a single specified model.

    Args:
        user_prompt: The user's prompt/question
        messages: Full conversation history
        connection_id: WebSocket connection ID
        conversation_id: Conversation UUID
        model: The specific model to use
        is_guest: Whether this is a guest conversation
    """
    logger.info(
        "stream_single_model_start",
        model=model,
        is_guest=is_guest,
        conversation_id=conversation_id
    )

    use_cloud_ai = settings.USE_CLOUD_AI
    provider = settings.CLOUD_AI_PROVIDER

    # Send model info to frontend
    await manager.send_message(connection_id, {
        "type": "model_selected",
        "model": model,
        "model_name": AVAILABLE_MODELS.get(model, {}).get("name", model)
    })

    full_response = ""
    token_count = 0

    try:
        if use_cloud_ai and provider != "mock":
            formatted_messages = [
                {"role": msg["role"], "content": msg["content"]}
                for msg in messages
            ]

            # Stream response from the specified model
            async for chunk in cloud_ai.generate_streaming_response(
                messages=formatted_messages,
                model=model,
                provider=provider
            ):
                if "message" in chunk:
                    content = chunk["message"].get("content", "")
                    if content:
                        full_response += content
                        token_count += 1

                        # Stream token to frontend
                        await manager.send_message(connection_id, {
                            "type": "token",
                            "content": content,
                            "model": model
                        })

                if chunk.get("done", False):
                    break
        else:
            # Mock AI fallback
            full_response = f"Mock response from {model} for: {user_prompt}"
            await manager.send_message(connection_id, {
                "type": "token",
                "content": full_response,
                "model": model
            })

        # Clean the response (remove thinking tags, etc.)
        cleaned_response = clean_ai_response(full_response)

        # Save assistant message to database (if not guest)
        message_id = None
        if not is_guest and cleaned_response:
            async with AsyncSessionLocal() as db:
                assistant_msg = Message(
                    conversation_id=uuid.UUID(conversation_id),
                    role=MessageRole.ASSISTANT,
                    content=cleaned_response,
                    model_used=model,
                    context_data={"tokens": token_count}
                )
                db.add(assistant_msg)
                await db.commit()
                await db.refresh(assistant_msg)
                message_id = str(assistant_msg.id)

        # Send completion message (frontend expects type: "token" with done: true)
        await manager.send_message(connection_id, {
            "type": "token",
            "content": "",
            "message_id": message_id or str(uuid.uuid4()),  # Generate ID for guest mode
            "model": model,
            "model_used": model,
            "done": True,
            "total_tokens": token_count,
            "conversation_id": conversation_id
        })

        logger.info(
            "stream_single_model_complete",
            model=model,
            tokens=token_count,
            conversation_id=conversation_id
        )

    except Exception as e:
        logger.error(
            "stream_single_model_error",
            model=model,
            error=str(e),
            conversation_id=conversation_id
        )
        await manager.send_message(connection_id, {
            "type": "error",
            "error": "generation_failed",
            "message": f"Failed to generate response: {str(e)}",
            "model": model
        })


async def stream_all_models_with_selection(
    user_prompt: str,
    messages: list,
    connection_id: str,
    conversation_id: str,
    is_guest: bool = False
):
    """
    Query ALL 6 models in parallel, have each self-score, select best response.

    Args:
        user_prompt: The user's prompt/question
        messages: Full conversation history
        connection_id: WebSocket connection ID
        conversation_id: Conversation UUID
        is_guest: Whether this is a guest conversation (skip database saves)
    """
    logger.info(
        "stream_all_models_start",
        is_guest=is_guest,
        conversation_id=conversation_id
    )

    # All 6 models
    all_models = list(AVAILABLE_MODELS.keys())
    total_models = len(all_models)

    # Send initial progress
    await manager.send_message(connection_id, {
        "type": "evaluation_progress",
        "total_models": total_models,
        "completed_models": 0,
        "status": "querying"
    })

    # Collect responses from all models
    responses = {}
    completed_count = 0

    async def collect_and_score_response(model: str):
        """Collect full response from a model and get its self-score."""
        nonlocal completed_count

        full_response = ""
        token_count = 0
        use_cloud_ai = settings.USE_CLOUD_AI
        provider = settings.CLOUD_AI_PROVIDER

        try:
            if use_cloud_ai and provider != "mock":
                formatted_messages = [
                    {"role": msg["role"], "content": msg["content"]}
                    for msg in messages
                ]

                # Step 1: Get model response
                async for chunk in cloud_ai.generate_streaming_response(
                    messages=formatted_messages,
                    model=model,
                    provider=provider
                ):
                    if "message" in chunk:
                        content = chunk["message"].get("content", "")
                        if content:
                            full_response += content
                            token_count += 1

                    if chunk.get("done", False):
                        break

                # Clean the response before scoring
                cleaned_response = clean_ai_response(full_response)

                # Step 2: Get self-score (use cleaned response)
                if cleaned_response:
                    score_data = await get_self_score(model, user_prompt, cleaned_response, provider)
                else:
                    score_data = {"score": 0, "reason": "Empty response"}

                responses[model] = {
                    'content': cleaned_response,  # Store cleaned version
                    'token_count': token_count,
                    'model': model,
                    'score': score_data['score'],
                    'reason': score_data['reason']
                }
            else:
                # Mock AI fallback
                responses[model] = {
                    'content': '',
                    'token_count': 0,
                    'model': model,
                    'score': 0,
                    'reason': 'Mock AI - not evaluated'
                }

            # Update progress
            completed_count += 1
            await manager.send_message(connection_id, {
                "type": "evaluation_progress",
                "total_models": total_models,
                "completed_models": completed_count,
                "status": "evaluating"
            })

        except Exception as e:
            logger.error(f"Error collecting response from {model}: {str(e)}")
            responses[model] = {
                'content': '',
                'token_count': 0,
                'model': model,
                'score': 0,
                'reason': 'Error during evaluation'
            }
            completed_count += 1
            await manager.send_message(connection_id, {
                "type": "evaluation_progress",
                "total_models": total_models,
                "completed_models": completed_count,
                "status": "evaluating"
            })

    # Collect all responses in parallel
    await asyncio.gather(*[collect_and_score_response(model) for model in all_models])

    # Filter out empty responses
    valid_responses = {
        model: data for model, data in responses.items()
        if data['content'] and data['score'] > 0
    }

    # Select best response based on self-score
    if valid_responses:
        best_model = max(valid_responses.keys(), key=lambda m: valid_responses[m]['score'])
        best_response = valid_responses[best_model]

        # Prepare alternative responses
        alternatives = [
            {
                "model": model,
                "model_name": AVAILABLE_MODELS[model]["name"],
                "content": data['content'],
                "score": data['score'],
                "reason": data['reason']
            }
            for model, data in valid_responses.items()
            if model != best_model
        ]

        # Log the selection
        logger.info(
            "best_response_selected",
            winner=best_model,
            score=best_response['score'],
            reason=best_response['reason'],
            all_scores={m: valid_responses[m]['score'] for m in valid_responses}
        )

        # Send selection metadata with alternatives
        message_id = str(uuid.uuid4())
        await manager.send_message(connection_id, {
            "type": "model_selection",
            "selected_model": AVAILABLE_MODELS[best_model]["name"],
            "model_key": best_model,
            "score": best_response['score'],
            "reason": best_response['reason'],
            "alternatives": alternatives,
            "message_id": message_id
        })

        # Stream the winning response token by token
        content = best_response['content']
        for i, char in enumerate(content):
            await manager.send_message(connection_id, {
                "type": "token",
                "content": char,
                "message_id": message_id,
                "model_used": best_model,
                "done": False
            })
            # Small delay to simulate streaming
            if i % 10 == 0:
                await asyncio.sleep(0.01)

        # Send done signal
        await manager.send_message(connection_id, {
            "type": "token",
            "content": "",
            "message_id": message_id,
            "model_used": best_model,
            "done": True,
            "total_tokens": best_response['token_count']
        })

        # Save the best response to database (skip for guest users)
        if not is_guest:
            async with AsyncSessionLocal() as db:
                new_message = Message(
                    id=uuid.UUID(message_id),
                    conversation_id=uuid.UUID(conversation_id),
                    role=MessageRole.ASSISTANT,
                    content=content,
                    model_used=best_model,
                    context_data={
                        "self_score": best_response['score'],
                        "score_reason": best_response['reason'],
                        "models_compared": list(valid_responses.keys()),
                        "all_scores": {m: valid_responses[m]['score'] for m in valid_responses},
                        "alternatives": alternatives
                    }
                )
                db.add(new_message)
                await db.commit()

                logger.info(
                    "best_response_saved",
                    message_id=message_id,
                    model=best_model,
                    score=best_response['score']
                )
        else:
            logger.info(
                "guest_response_not_saved",
                message_id=message_id,
                model=best_model,
                score=best_response['score']
            )
    else:
        # All models failed (empty content or zero score). Surface this to
        # the client so the UI doesn't sit in the "thinking" state forever.
        failure_reasons = {
            model: data.get('reason', 'unknown')
            for model, data in responses.items()
        }
        logger.error(
            "all_models_failed",
            conversation_id=conversation_id,
            reasons=failure_reasons
        )
        await manager.send_message(connection_id, {
            "type": "error",
            "error": "all_models_failed",
            "message": "All models failed to produce a response. Please try again or pick a specific model.",
            "details": failure_reasons
        })


async def stream_inference(
    model: str,
    messages: list,
    connection_id: str,
    message_id: str
):
    """
    Stream inference using Cloud AI or Mock AI fallback.

    Args:
        model: Model name
        messages: Conversation messages
        connection_id: WebSocket connection ID
        message_id: Message ID for tracking
    """
    full_response = ""
    token_count = 0
    use_cloud_ai = settings.USE_CLOUD_AI
    provider = settings.CLOUD_AI_PROVIDER
    actual_model_used = model

    try:
        # Determine which AI to use
        if use_cloud_ai and provider != "mock":
            # Try to use Cloud AI
            try:
                logger.info(
                    "cloud_ai_streaming",
                    provider=provider,
                    model=model,
                    message_id=message_id
                )

                # Format messages for cloud AI (remove conversation_id)
                formatted_messages = [
                    {"role": msg["role"], "content": msg["content"]}
                    for msg in messages
                ]

                # Use cloud AI to generate streaming response
                async for chunk in cloud_ai.generate_streaming_response(
                    messages=formatted_messages,
                    model=model,
                    provider=provider
                ):
                    if "message" in chunk:
                        content = chunk["message"].get("content", "")
                        if content:
                            full_response += content
                            token_count += 1

                            # Send token to client
                            await manager.send_message(connection_id, {
                                "type": "token",
                                "content": content,
                                "message_id": message_id,
                                "model_used": model,
                                "done": False
                            })

                    # Check if generation is done
                    if chunk.get("done", False):
                        await manager.send_message(connection_id, {
                            "type": "token",
                            "content": "",
                            "message_id": message_id,
                            "model_used": model,
                            "done": True,
                            "total_tokens": token_count
                        })
                        break

                actual_model_used = model

            except Exception as cloud_error:
                # Cloud AI failed, fall back to Mock AI
                logger.warning(
                    "cloud_ai_failed_fallback_to_mock",
                    error=str(cloud_error),
                    provider=provider
                )
                use_cloud_ai = False
                actual_model_used = f"{model} (Mock AI - Cloud Unavailable)"

        # Use Mock AI if cloud is disabled or failed
        if not use_cloud_ai or provider == "mock":
            logger.info(
                "mock_ai_streaming",
                model=model,
                message_id=message_id
            )

            # Get the last user message for context
            user_message = messages[-1].get("content", "") if messages else "Hello"

            # Use mock AI to generate streaming response
            async for chunk in mock_ai.generate_streaming_tokens(user_message, messages):
                if "message" in chunk:
                    content = chunk["message"].get("content", "")
                    if content:
                        full_response += content
                        token_count += 1

                        # Send token to client
                        await manager.send_message(connection_id, {
                            "type": "token",
                            "content": content,
                            "message_id": message_id,
                            "model_used": f"{model} (Mock AI - Demo Mode)",
                            "done": False
                        })

                # Check if generation is done
                if chunk.get("done", False):
                    await manager.send_message(connection_id, {
                        "type": "token",
                        "content": "",
                        "message_id": message_id,
                        "model_used": f"{model} (Mock AI - Demo Mode)",
                        "done": True,
                        "total_tokens": token_count
                    })
                    break

            actual_model_used = f"{model} (Mock AI)"

        # Save the complete message to database
        async with AsyncSessionLocal() as db:
            new_message = Message(
                id=uuid.UUID(message_id),
                conversation_id=uuid.UUID(messages[0].get("conversation_id")),
                role=MessageRole.ASSISTANT,
                content=full_response,
                model_used=actual_model_used,
                context_data={
                    "tokens_generated": token_count,
                    "provider": provider if use_cloud_ai else "mock",
                    "cloud_ai_enabled": use_cloud_ai
                }
            )
            db.add(new_message)
            await db.commit()

            logger.info(
                "ai_message_saved",
                message_id=message_id,
                tokens=token_count,
                provider=provider if use_cloud_ai else "mock"
            )

    except Exception as e:
        logger.error("ai_streaming_error", error=str(e))
        await manager.send_message(connection_id, {
            "type": "error",
            "error": "generation_failed",
            "message": f"AI generation failed: {str(e)}"
        })


@app.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket, token: Optional[str] = None):
    """
    WebSocket endpoint for real-time chat streaming.

    Args:
        websocket: WebSocket connection
        token: Authentication token (query parameter)
    """
    # Generate connection ID
    connection_id = str(uuid.uuid4())

    # Extract user_id from token if provided
    user_id = None
    if token:
        try:
            payload = decode_token(token)
            user_id = payload.get("sub")
        except Exception as e:
            logger.warning("token_decode_failed", error=str(e))
            # Continue without authentication (guest mode)

    # Accept connection
    await manager.connect(websocket, connection_id)

    # Store connection metadata in Redis
    connection_metadata = {
        "connected_at": datetime.utcnow().isoformat(),
        "user_id": user_id if user_id else "guest"
    }
    await redis_client.set(
        f"ws_connection:{connection_id}",
        json.dumps(connection_metadata),
        expire=3600
    )

    try:
        # Send connection confirmation
        await manager.send_message(connection_id, {
            "type": "connected",
            "connection_id": connection_id
        })

        # Heartbeat task
        async def heartbeat():
            while True:
                await asyncio.sleep(settings.WS_HEARTBEAT_INTERVAL)
                try:
                    await manager.send_message(connection_id, {"type": "ping"})
                except Exception:
                    break

        heartbeat_task = asyncio.create_task(heartbeat())

        # Listen for messages
        while True:
            data = await websocket.receive_text()

            try:
                message = json.loads(data)

                # Handle different message types
                if message.get("type") == "chat":
                    # Extract message data
                    conversation_id = message.get("conversation_id")
                    user_message = message.get("content")
                    user_specified_model = message.get("model", None)

                    logger.info(
                        "chat_message_received",
                        connection_id=connection_id,
                        conversation_id=conversation_id,
                        user_specified_model=user_specified_model,
                        will_use_single_model=bool(user_specified_model)
                    )

                    # Check if this is a guest conversation (guest conversations don't exist in DB)
                    is_guest_conversation = False
                    formatted_messages = []

                    message_id = str(uuid.uuid4())

                    # Determine user_id for rate limiting
                    # For authenticated users, use their actual user_id
                    # For guests, use connection_id as unique identifier
                    rate_limit_user_id = user_id if user_id else f"guest_{connection_id}"
                    is_guest_user = user_id is None

                    # Check rate limit BEFORE processing
                    allowed, rate_limit_message = user_rate_limiter.check_rate_limit(
                        rate_limit_user_id,
                        is_guest=is_guest_user
                    )

                    if not allowed:
                        # Send rate limit error to user
                        await manager.send_message(connection_id, {
                            "type": "error",
                            "error": "rate_limit_exceeded",
                            "message": rate_limit_message,
                            "remaining": user_rate_limiter.get_remaining(
                                rate_limit_user_id,
                                is_guest=is_guest_user
                            )
                        })
                        logger.warning(
                            "rate_limit_exceeded",
                            user_id=rate_limit_user_id,
                            is_guest=is_guest_user,
                            message=rate_limit_message
                        )
                        continue  # Skip processing this message

                    # First, check if conversation exists in database
                    async with AsyncSessionLocal() as db:
                        conv_query = select(Conversation).where(
                            Conversation.id == uuid.UUID(conversation_id)
                        )
                        result = await db.execute(conv_query)
                        conversation = result.scalar_one_or_none()

                    if conversation:
                        # Authenticated user - save to database
                        async with AsyncSessionLocal() as db:
                            user_msg = Message(
                                conversation_id=uuid.UUID(conversation_id),
                                role=MessageRole.USER,
                                content=user_message
                            )
                            db.add(user_msg)

                            # Update conversation timestamp
                            conversation.updated_at = datetime.utcnow()
                            await db.commit()

                            # Get conversation history
                            msg_query = select(Message).where(
                                Message.conversation_id == uuid.UUID(conversation_id)
                            ).order_by(Message.created_at).limit(20)
                            result = await db.execute(msg_query)
                            history = result.scalars().all()

                            # Format messages for inference
                            for msg in history:
                                formatted_messages.append({
                                    "role": msg.role.value,
                                    "content": msg.content,
                                    "conversation_id": conversation_id
                                })
                    else:
                        # Guest user - conversation not in database
                        is_guest_conversation = True
                        logger.info(
                            "guest_conversation_detected",
                            conversation_id=conversation_id
                        )

                    # Add current user message
                    formatted_messages.append({
                        "role": "user",
                        "content": user_message,
                        "conversation_id": conversation_id
                    })

                    # Check if user specified a model (manual mode) or use auto-selection
                    if user_specified_model:
                        # User selected a specific model - use it directly
                        await stream_single_model(
                            user_message,
                            formatted_messages,
                            connection_id,
                            conversation_id,
                            user_specified_model,
                            is_guest_conversation
                        )
                    else:
                        # Auto mode - evaluate all models and select best
                        await stream_all_models_with_selection(
                            user_message,
                            formatted_messages,
                            connection_id,
                            conversation_id,
                            is_guest_conversation
                        )

                elif message.get("type") == "pong":
                    # Heartbeat response
                    pass

                elif message.get("type") == "stop":
                    # Stop generation (would need to implement cancellation)
                    await manager.send_message(connection_id, {
                        "type": "stopped",
                        "message": "Generation stopped"
                    })

            except json.JSONDecodeError:
                await manager.send_message(connection_id, {
                    "type": "error",
                    "error": "invalid_json",
                    "message": "Invalid JSON message"
                })
            except Exception as handler_error:
                logger.error(
                    "chat_handler_error",
                    connection_id=connection_id,
                    error=str(handler_error)
                )
                try:
                    await manager.send_message(connection_id, {
                        "type": "error",
                        "error": "internal_error",
                        "message": f"Server error while processing your message: {str(handler_error)}"
                    })
                except Exception:
                    pass

    except WebSocketDisconnect:
        manager.disconnect(connection_id)
        await redis_client.delete(f"ws_connection:{connection_id}")
        heartbeat_task.cancel()

    except Exception as e:
        logger.error("websocket_error", connection_id=connection_id, error=str(e))
        manager.disconnect(connection_id)
        await redis_client.delete(f"ws_connection:{connection_id}")
        heartbeat_task.cancel()


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "websocket-service",
        "active_connections": len(manager.active_connections)
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8005)
