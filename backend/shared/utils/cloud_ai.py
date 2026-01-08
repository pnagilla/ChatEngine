"""
Cloud AI Integration - Groq, OpenAI, and Anthropic support.
"""
import asyncio
from typing import AsyncGenerator, Dict, List, Optional
import httpx
from backend.shared.config.settings import settings
from backend.shared.utils import get_logger

logger = get_logger(__name__)


class CloudAI:
    """Unified interface for cloud AI providers."""

    @classmethod
    async def generate_streaming_response(
        cls,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        provider: Optional[str] = None
    ) -> AsyncGenerator[Dict, None]:
        """
        Generate streaming response from cloud AI provider.

        Args:
            messages: List of message dicts with 'role' and 'content'
            model: Model name (provider-specific)
            provider: Provider name (groq, openai, anthropic)

        Yields:
            Dict with 'message' and 'done' keys (Ollama-compatible format)
        """
        provider = provider or settings.CLOUD_AI_PROVIDER

        if provider == "groq":
            async for chunk in cls._groq_streaming(messages, model):
                yield chunk
        elif provider == "openai":
            async for chunk in cls._openai_streaming(messages, model):
                yield chunk
        elif provider == "anthropic":
            async for chunk in cls._anthropic_streaming(messages, model):
                yield chunk
        else:
            raise ValueError(f"Unsupported provider: {provider}")

    @classmethod
    async def _groq_streaming(
        cls,
        messages: List[Dict[str, str]],
        model: Optional[str] = None
    ) -> AsyncGenerator[Dict, None]:
        """Stream response from Groq API."""
        if not settings.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY not configured")

        # Map model names to Groq-specific names
        model_mapping = {
            "llama3.3-70b": "llama-3.3-70b-versatile",
            "llama3.1-70b": "llama-3.1-70b-versatile",
            "llama3.1-8b": "llama-3.1-8b-instant",
            "mixtral-8x7b": "mixtral-8x7b-32768",
            "gemma2-9b": "gemma2-9b-it",
        }

        model = model or settings.GROQ_DEFAULT_MODEL
        # Use mapped model name if available, otherwise use the provided model name
        model = model_mapping.get(model, model)

        url = "https://api.groq.com/openai/v1/chat/completions"

        headers = {
            "Authorization": f"Bearer {settings.GROQ_API_KEY}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": model,
            "messages": messages,
            "stream": True,
            "temperature": 0.7,
            "max_tokens": 2048,
        }

        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                async with client.stream("POST", url, json=payload, headers=headers) as response:
                    response.raise_for_status()

                    async for line in response.aiter_lines():
                        if not line or line.strip() == "":
                            continue

                        if line.startswith("data: "):
                            data = line[6:]  # Remove "data: " prefix

                            if data == "[DONE]":
                                yield {
                                    "message": {"role": "assistant", "content": ""},
                                    "done": True
                                }
                                break

                            try:
                                import json
                                chunk_data = json.loads(data)

                                if "choices" in chunk_data and len(chunk_data["choices"]) > 0:
                                    delta = chunk_data["choices"][0].get("delta", {})
                                    content = delta.get("content", "")

                                    if content:
                                        yield {
                                            "message": {"role": "assistant", "content": content},
                                            "done": False
                                        }
                            except json.JSONDecodeError:
                                continue

        except Exception as e:
            logger.error("groq_streaming_error", error=str(e))
            raise

    @classmethod
    async def _openai_streaming(
        cls,
        messages: List[Dict[str, str]],
        model: Optional[str] = None
    ) -> AsyncGenerator[Dict, None]:
        """Stream response from OpenAI API."""
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not configured")

        model = model or settings.OPENAI_DEFAULT_MODEL
        url = "https://api.openai.com/v1/chat/completions"

        headers = {
            "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": model,
            "messages": messages,
            "stream": True,
            "temperature": 0.7,
            "max_tokens": 2048,
        }

        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                async with client.stream("POST", url, json=payload, headers=headers) as response:
                    response.raise_for_status()

                    async for line in response.aiter_lines():
                        if not line or line.strip() == "":
                            continue

                        if line.startswith("data: "):
                            data = line[6:]

                            if data == "[DONE]":
                                yield {
                                    "message": {"role": "assistant", "content": ""},
                                    "done": True
                                }
                                break

                            try:
                                import json
                                chunk_data = json.loads(data)

                                if "choices" in chunk_data and len(chunk_data["choices"]) > 0:
                                    delta = chunk_data["choices"][0].get("delta", {})
                                    content = delta.get("content", "")

                                    if content:
                                        yield {
                                            "message": {"role": "assistant", "content": content},
                                            "done": False
                                        }
                            except json.JSONDecodeError:
                                continue

        except Exception as e:
            logger.error("openai_streaming_error", error=str(e))
            raise

    @classmethod
    async def _anthropic_streaming(
        cls,
        messages: List[Dict[str, str]],
        model: Optional[str] = None
    ) -> AsyncGenerator[Dict, None]:
        """Stream response from Anthropic API."""
        if not settings.ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY not configured")

        model = model or settings.ANTHROPIC_DEFAULT_MODEL
        url = "https://api.anthropic.com/v1/messages"

        headers = {
            "x-api-key": settings.ANTHROPIC_API_KEY,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }

        # Anthropic requires system message separately
        system_message = None
        anthropic_messages = []

        for msg in messages:
            if msg["role"] == "system":
                system_message = msg["content"]
            else:
                anthropic_messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })

        payload = {
            "model": model,
            "messages": anthropic_messages,
            "stream": True,
            "max_tokens": 2048,
        }

        if system_message:
            payload["system"] = system_message

        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                async with client.stream("POST", url, json=payload, headers=headers) as response:
                    response.raise_for_status()

                    async for line in response.aiter_lines():
                        if not line or line.strip() == "":
                            continue

                        if line.startswith("data: "):
                            data = line[6:]

                            try:
                                import json
                                chunk_data = json.loads(data)

                                if chunk_data.get("type") == "content_block_delta":
                                    content = chunk_data.get("delta", {}).get("text", "")
                                    if content:
                                        yield {
                                            "message": {"role": "assistant", "content": content},
                                            "done": False
                                        }
                                elif chunk_data.get("type") == "message_stop":
                                    yield {
                                        "message": {"role": "assistant", "content": ""},
                                        "done": True
                                    }
                                    break
                            except json.JSONDecodeError:
                                continue

        except Exception as e:
            logger.error("anthropic_streaming_error", error=str(e))
            raise


# Singleton instance
cloud_ai = CloudAI()
