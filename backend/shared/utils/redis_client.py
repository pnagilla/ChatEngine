"""
Redis client utilities for caching and pub/sub.
"""
import json
from typing import Optional, Any
import redis.asyncio as aioredis
from redis.asyncio import Redis

from backend.shared.config.settings import settings


class RedisClient:
    """Redis client wrapper for async operations."""

    def __init__(self):
        self._redis: Optional[Redis] = None

    async def connect(self) -> None:
        """Connect to Redis."""
        self._redis = await aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )

    async def disconnect(self) -> None:
        """Disconnect from Redis."""
        if self._redis:
            await self._redis.close()

    @property
    def client(self) -> Redis:
        """Get Redis client instance."""
        if not self._redis:
            raise RuntimeError("Redis client not connected")
        return self._redis

    async def get(self, key: str) -> Optional[str]:
        """
        Get value from Redis.

        Args:
            key: Redis key

        Returns:
            Optional[str]: Value or None if not found
        """
        return await self.client.get(key)

    async def set(
        self, key: str, value: Any, expire: Optional[int] = None
    ) -> None:
        """
        Set value in Redis.

        Args:
            key: Redis key
            value: Value to store
            expire: Expiration time in seconds
        """
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        await self.client.set(key, value, ex=expire)

    async def delete(self, key: str) -> None:
        """
        Delete key from Redis.

        Args:
            key: Redis key
        """
        await self.client.delete(key)

    async def exists(self, key: str) -> bool:
        """
        Check if key exists in Redis.

        Args:
            key: Redis key

        Returns:
            bool: True if key exists, False otherwise
        """
        return await self.client.exists(key) > 0

    async def incr(self, key: str, amount: int = 1) -> int:
        """
        Increment value in Redis.

        Args:
            key: Redis key
            amount: Amount to increment

        Returns:
            int: New value
        """
        return await self.client.incrby(key, amount)

    async def expire(self, key: str, seconds: int) -> None:
        """
        Set expiration time for key.

        Args:
            key: Redis key
            seconds: Expiration time in seconds
        """
        await self.client.expire(key, seconds)

    async def publish(self, channel: str, message: Any) -> None:
        """
        Publish message to channel.

        Args:
            channel: Channel name
            message: Message to publish
        """
        if isinstance(message, (dict, list)):
            message = json.dumps(message)
        await self.client.publish(channel, message)

    async def subscribe(self, channel: str):
        """
        Subscribe to channel.

        Args:
            channel: Channel name

        Returns:
            Async iterator for messages
        """
        pubsub = self.client.pubsub()
        await pubsub.subscribe(channel)
        return pubsub


# Global Redis client instance
redis_client = RedisClient()


async def get_redis() -> RedisClient:
    """Dependency for getting Redis client."""
    return redis_client
