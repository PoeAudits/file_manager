from typing import Any, Optional
from .file_manager import FileManager
from functools import wraps
import logging

logger = logging.getLogger(__name__)


def async_cache_step(tag: str):
    def decorator(func):
        @wraps(func)
        async def wrapper(self, *args, **kwargs):
            key = (
                f"{self.cache_key}_{tag}" if getattr(self, "cache_key", None) else None
            )
            if not key:
                logger.warning("No cache key provided")
                return await func(self, *args, **kwargs)
            if getattr(self, "cache", None) and key and self.cache.exists(key):
                return self.cache.load(key)
            result = await func(self, *args, **kwargs)
            if getattr(self, "cache", None) and key:
                self.cache.save(result, key)
            return result

        return wrapper

    return decorator


def sync_cache_step(tag: str):
    def decorator(func):
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            key = (
                f"{self.cache_key}_{tag}" if getattr(self, "cache_key", None) else None
            )
            if not key:
                logger.warning("No cache key provided")
                return func(self, *args, **kwargs)
            if getattr(self, "cache", None) and key and self.cache.exists(key):
                return self.cache.load(key)
            result = func(self, *args, **kwargs)
            if getattr(self, "cache", None) and key:
                self.cache.save(result, key)
            return result

        return wrapper

    return decorator


class Cache:
    def __init__(self, cache_path: str):
        self.cache_path = cache_path
        self.cache = FileManager(cache_path)

    def load(self, cache_key: Optional[str]) -> Any:
        if cache_key:
            if self.cache.exists(cache_key):
                cache_obj = self.cache.load(cache_key)
                logger.info("Loaded %d messages from cache", len(cache_obj))
                return cache_obj
            else:
                logger.info("No cached data found for %s", cache_key)
                return None
        else:
            logger.info("No cache key provided")
            return None

    def save(self, data: Any, cache_key: Optional[str]) -> None:
        if cache_key:
            logger.info("Saving cached data...")
            self.cache.save(data, cache_key)
        else:
            logger.info("No cache key provided")

    def exists(self, cache_key: Optional[str]) -> bool:
        if not cache_key:
            return False
        result = self.cache.exists(cache_key)
        if result:
            logger.info("Cached data found for %s", cache_key)
            return True
        else:
            return False
