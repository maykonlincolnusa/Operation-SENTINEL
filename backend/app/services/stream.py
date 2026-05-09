import asyncio
import json
import logging
from collections.abc import AsyncGenerator
from typing import Any

from redis.asyncio import Redis
from redis.exceptions import RedisError

logger = logging.getLogger(__name__)


class StreamPublisher:
    def __init__(self, redis_url: str, channel: str = "sentinel.stream") -> None:
        self.redis_url = redis_url
        self.channel = channel
        self.redis: Redis | None = None

    async def connect(self) -> None:
        try:
            self.redis = Redis.from_url(self.redis_url, decode_responses=True)
            await self.redis.ping()
            logger.info("redis stream publisher connected")
        except RedisError:
            self.redis = None
            logger.exception("redis unavailable; live streaming disabled")

    async def close(self) -> None:
        if self.redis is not None:
            await self.redis.aclose()

    async def publish(self, message: dict[str, Any]) -> None:
        if self.redis is None:
            return
        try:
            await self.redis.publish(self.channel, json.dumps(message, default=str))
        except RedisError:
            logger.exception("failed to publish stream message")

    async def subscribe(self) -> AsyncGenerator[str, None]:
        if self.redis is None:
            while True:
                yield ": heartbeat\n\n"
                await asyncio.sleep(15)
        pubsub = self.redis.pubsub()
        await pubsub.subscribe(self.channel)
        try:
            async for message in pubsub.listen():
                if message["type"] == "message":
                    yield f"data: {message['data']}\n\n"
        finally:
            await pubsub.unsubscribe(self.channel)
            await pubsub.aclose()
