"""
Inference Service - AI model inference with Ollama integration.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import AsyncGenerator, Optional, Dict, Any
import httpx
import json
from datetime import datetime

from backend.shared.config.settings import settings
from backend.shared.utils import get_logger, redis_client

# Initialize logger
logger = get_logger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Inference Service",
    description="AI model inference service with Ollama backend",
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
    logger.info("Starting Inference Service")
    await redis_client.connect()


@app.on_event("shutdown")
async def shutdown():
    """Shutdown event handler."""
    logger.info("Shutting down Inference Service")
    await redis_client.disconnect()


async def generate_stream(
    model: str,
    messages: list,
    temperature: float = 0.7,
    max_tokens: Optional[int] = None
) -> AsyncGenerator[str, None]:
    """
    Generate streaming response from Ollama.

    Args:
        model: Model name
        messages: Conversation messages
        temperature: Sampling temperature
        max_tokens: Maximum tokens to generate

    Yields:
        str: Generated tokens
    """
    # Prepare request payload
    payload = {
        "model": model,
        "messages": messages,
        "stream": True,
        "options": {
            "temperature": temperature,
        }
    }

    if max_tokens:
        payload["options"]["num_predict"] = max_tokens

    # Make streaming request to Ollama
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream(
                "POST",
                f"{settings.OLLAMA_BASE_URL}/api/chat",
                json=payload,
            ) as response:
                if response.status_code != 200:
                    error_text = await response.aread()
                    logger.error(
                        "ollama_request_failed",
                        status_code=response.status_code,
                        error=error_text.decode()
                    )
                    raise HTTPException(
                        status_code=response.status_code,
                        detail=f"Ollama request failed: {error_text.decode()}"
                    )

                async for line in response.aiter_lines():
                    if line.strip():
                        try:
                            chunk = json.loads(line)
                            if "message" in chunk:
                                content = chunk["message"].get("content", "")
                                if content:
                                    yield content
                        except json.JSONDecodeError as e:
                            logger.warning("json_decode_error", line=line, error=str(e))
                            continue

    except httpx.RequestError as e:
        logger.error("ollama_connection_error", error=str(e))
        raise HTTPException(
            status_code=503,
            detail=f"Failed to connect to Ollama: {str(e)}"
        )


async def generate_complete(
    model: str,
    messages: list,
    temperature: float = 0.7,
    max_tokens: Optional[int] = None
) -> Dict[str, Any]:
    """
    Generate complete (non-streaming) response from Ollama.

    Args:
        model: Model name
        messages: Conversation messages
        temperature: Sampling temperature
        max_tokens: Maximum tokens to generate

    Returns:
        dict: Complete response
    """
    # Prepare request payload
    payload = {
        "model": model,
        "messages": messages,
        "stream": False,
        "options": {
            "temperature": temperature,
        }
    }

    if max_tokens:
        payload["options"]["num_predict"] = max_tokens

    # Make request to Ollama
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{settings.OLLAMA_BASE_URL}/api/chat",
                json=payload,
            )

            if response.status_code != 200:
                logger.error(
                    "ollama_request_failed",
                    status_code=response.status_code,
                    error=response.text
                )
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"Ollama request failed: {response.text}"
                )

            return response.json()

    except httpx.RequestError as e:
        logger.error("ollama_connection_error", error=str(e))
        raise HTTPException(
            status_code=503,
            detail=f"Failed to connect to Ollama: {str(e)}"
        )


@app.post("/generate")
async def generate(
    model: str,
    messages: list,
    stream: bool = False,
    temperature: float = 0.7,
    max_tokens: Optional[int] = None
):
    """
    Generate AI response.

    Args:
        model: Model name
        messages: Conversation messages
        stream: Whether to stream the response
        temperature: Sampling temperature
        max_tokens: Maximum tokens to generate

    Returns:
        Response from the model
    """
    logger.info(
        "inference_requested",
        model=model,
        stream=stream,
        message_count=len(messages)
    )

    if stream:
        # Return streaming response (handled by WebSocket service)
        raise HTTPException(
            status_code=400,
            detail="Streaming must be handled via WebSocket"
        )
    else:
        # Return complete response
        start_time = datetime.utcnow()
        response = await generate_complete(model, messages, temperature, max_tokens)
        end_time = datetime.utcnow()

        # Log metrics
        response_time = (end_time - start_time).total_seconds()
        logger.info(
            "inference_completed",
            model=model,
            response_time=response_time
        )

        return response


@app.get("/models")
async def list_available_models():
    """
    List available models from Ollama.

    Returns:
        list: Available models
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{settings.OLLAMA_BASE_URL}/api/tags")

            if response.status_code != 200:
                raise HTTPException(
                    status_code=response.status_code,
                    detail="Failed to fetch models from Ollama"
                )

            data = response.json()
            return data.get("models", [])

    except httpx.RequestError as e:
        logger.error("ollama_connection_error", error=str(e))
        raise HTTPException(
            status_code=503,
            detail=f"Failed to connect to Ollama: {str(e)}"
        )


@app.post("/models/pull")
async def pull_model(model_name: str):
    """
    Pull a model from Ollama library.

    Args:
        model_name: Name of the model to pull

    Returns:
        dict: Status message
    """
    try:
        async with httpx.AsyncClient(timeout=600.0) as client:
            response = await client.post(
                f"{settings.OLLAMA_BASE_URL}/api/pull",
                json={"name": model_name}
            )

            if response.status_code != 200:
                raise HTTPException(
                    status_code=response.status_code,
                    detail=f"Failed to pull model: {response.text}"
                )

            return {"message": f"Model {model_name} pulled successfully"}

    except httpx.RequestError as e:
        logger.error("ollama_connection_error", error=str(e))
        raise HTTPException(
            status_code=503,
            detail=f"Failed to connect to Ollama: {str(e)}"
        )


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    # Check Ollama connection
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{settings.OLLAMA_BASE_URL}/api/tags")
            ollama_healthy = response.status_code == 200
    except Exception:
        ollama_healthy = False

    return {
        "status": "healthy" if ollama_healthy else "degraded",
        "service": "inference-service",
        "ollama_connected": ollama_healthy
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8004)
