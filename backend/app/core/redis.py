import json
import logging
from typing import Any

logger = logging.getLogger(__name__)

try:
    import redis.asyncio as aioredis
    _redis_available = True
except ImportError:
    _redis_available = False

redis_client = None


async def get_redis():
    global redis_client
    if not _redis_available:
        return None
    if redis_client is None:
        from app.core.config import settings
        try:
            redis_client = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
            await redis_client.ping()
        except Exception:
            logger.warning("Redis недоступен — кэш отключён, работаем без него")
            redis_client = None
    return redis_client


async def cache_get(key: str) -> Any | None:
    r = await get_redis()
    if not r:
        return None
    try:
        value = await r.get(key)
        return json.loads(value) if value else None
    except Exception:
        return None


async def cache_set(key: str, value: Any, ttl: int = 900) -> None:
    r = await get_redis()
    if not r:
        return
    try:
        await r.setex(key, ttl, json.dumps(value, default=str))
    except Exception:
        pass


async def cache_delete(key: str) -> None:
    r = await get_redis()
    if not r:
        return
    try:
        await r.delete(key)
    except Exception:
        pass


async def cache_delete_pattern(pattern: str) -> None:
    r = await get_redis()
    if not r:
        return
    try:
        keys = await r.keys(pattern)
        if keys:
            await r.delete(*keys)
    except Exception:
        pass
