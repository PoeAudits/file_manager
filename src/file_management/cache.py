"""
Cache module for file-based caching with decorators.

Provides:
- Cache class for manual cache operations
- @cached decorator for automatic function/method caching
- Legacy decorators (deprecated): @async_cache_step, @sync_cache_step
"""

from typing import Any, Callable, Optional, Union
from functools import wraps
import asyncio
import hashlib
import fnmatch
import inspect
import os
import logging
import warnings

from .file_manager import FileManager

logger = logging.getLogger(__name__)


class Cache:
    """
    File-based cache with simple key-value storage.

    Example:
        >>> cache = Cache("/path/to/cache")
        >>> cache.save({"data": "value"}, "my_key")
        >>> data = cache.load("my_key")
        >>> cache.exists("my_key")
        True
        >>> cache.delete("my_key")
        True
        >>> cache.clear()  # Clear all cache
    """

    def __init__(self, cache_path: str):
        """
        Initialize cache with a directory path.

        Args:
            cache_path: Directory to store cached files.
        """
        self.cache_path = cache_path
        self._file_manager = FileManager(cache_path)

    def load(self, cache_key: str) -> Any:
        """
        Load cached data.

        Args:
            cache_key: Key to load.

        Returns:
            Cached data, or None if not found.
        """
        if not cache_key:
            logger.info("No cache key provided")
            return None

        if self._file_manager.exists(cache_key):
            data = self._file_manager.load(cache_key)
            logger.info(f"Loaded cached data for '{cache_key}'")
            return data
        else:
            logger.info(f"No cached data found for '{cache_key}'")
            return None

    def save(self, data: Any, cache_key: str) -> Optional[str]:
        """
        Save data to cache.

        Args:
            data: Data to cache.
            cache_key: Key to save under.

        Returns:
            Path to saved file, or None if no key provided.
        """
        if not cache_key:
            logger.info("No cache key provided")
            return None

        logger.info(f"Saving cached data for '{cache_key}'")
        return self._file_manager.save(data, cache_key)

    def exists(self, cache_key: str) -> bool:
        """
        Check if a cache entry exists.

        Args:
            cache_key: Key to check.

        Returns:
            True if cached, False otherwise.
        """
        if not cache_key:
            return False
        result = self._file_manager.exists(cache_key)
        if result:
            logger.debug(f"Cache hit for '{cache_key}'")
        return result

    def delete(self, cache_key: str) -> bool:
        """
        Delete a specific cache entry.

        Args:
            cache_key: Key to delete.

        Returns:
            True if entry existed and was deleted, False otherwise.
        """
        if not cache_key:
            return False

        path = self._file_manager.get_path(cache_key)
        if path and os.path.exists(path):
            if os.path.isdir(path):
                import shutil

                shutil.rmtree(path)
            else:
                os.remove(path)
            logger.info(f"Deleted cache entry: '{cache_key}'")
            return True
        return False

    def clear(self, pattern: Optional[str] = None) -> int:
        """
        Clear cache entries.

        Args:
            pattern: Optional glob pattern (e.g., "user_*").
                    If None, clears ALL cache entries.

        Returns:
            Number of entries cleared.
        """
        if not os.path.exists(self.cache_path):
            return 0

        count = 0
        for entry in os.listdir(self.cache_path):
            # Extract key from filename (remove extension)
            key = os.path.splitext(entry)[0]

            if pattern is None or fnmatch.fnmatch(key, pattern):
                entry_path = os.path.join(self.cache_path, entry)
                try:
                    if os.path.isdir(entry_path):
                        import shutil

                        shutil.rmtree(entry_path)
                    else:
                        os.remove(entry_path)
                    count += 1
                    logger.debug(f"Cleared cache entry: {entry}")
                except OSError as e:
                    logger.warning(f"Failed to clear cache entry {entry}: {e}")

        logger.info(
            f"Cleared {count} cache entries" + (f" matching '{pattern}'" if pattern else "")
        )
        return count

    def list_keys(self, pattern: Optional[str] = None) -> list[str]:
        """
        List all cache keys.

        Args:
            pattern: Optional glob pattern to filter keys.

        Returns:
            List of cache keys.
        """
        if not os.path.exists(self.cache_path):
            return []

        keys = []
        for entry in os.listdir(self.cache_path):
            # Extract key from filename (remove extension)
            key = os.path.splitext(entry)[0]

            if pattern is None or fnmatch.fnmatch(key, pattern):
                keys.append(key)

        return sorted(keys)

    def __contains__(self, cache_key: str) -> bool:
        """Support 'in' operator: 'key' in cache."""
        return self.exists(cache_key)

    def __getitem__(self, cache_key: str) -> Any:
        """Support dict-like access: cache['key']."""
        data = self.load(cache_key)
        if data is None and not self.exists(cache_key):
            raise KeyError(cache_key)
        return data

    def __setitem__(self, cache_key: str, data: Any) -> None:
        """Support dict-like assignment: cache['key'] = data."""
        self.save(data, cache_key)

    def __delitem__(self, cache_key: str) -> None:
        """Support dict-like deletion: del cache['key']."""
        if not self.delete(cache_key):
            raise KeyError(cache_key)


def cached(
    cache: Cache,
    key: Union[str, Callable[..., str], None] = None,
) -> Callable:
    """
    Decorator for caching function/method results.

    Works with both sync and async functions. Supports standalone functions
    and class methods.

    Args:
        cache: Cache instance to use for storage.
        key: Cache key strategy:
            - str: Static cache key (same key for all calls)
            - Callable: Function receiving same args as decorated function,
                       returns cache key string
            - None: Auto-generate key from function name + args hash

    Example:
        >>> cache = Cache("/path/to/cache")
        >>>
        >>> # Auto-generated key
        >>> @cached(cache)
        >>> def compute(x, y):
        ...     return expensive_operation(x, y)
        >>>
        >>> # Custom key function
        >>> @cached(cache, key=lambda url: f"fetch_{hash(url)}")
        >>> async def fetch_data(url):
        ...     return await http_get(url)
        >>>
        >>> # Static key
        >>> @cached(cache, key="app_config")
        >>> def get_config():
        ...     return load_config()
        >>>
        >>> # Method with self access
        >>> class Processor:
        ...     def __init__(self, name):
        ...         self.name = name
        ...
        ...     @cached(cache, key=lambda self, data: f"{self.name}_{len(data)}")
        ...     def process(self, data):
        ...         return transform(data)
    """

    def decorator(func: Callable) -> Callable:
        is_async = inspect.iscoroutinefunction(func)

        def make_key(*args, **kwargs) -> str:
            if key is None:
                # Auto-generate from function name + args hash
                key_data = f"{func.__module__}.{func.__qualname__}"
                if args or kwargs:
                    # Create stable hash of arguments
                    args_repr = repr((args, sorted(kwargs.items())))
                    args_hash = hashlib.md5(args_repr.encode()).hexdigest()[:12]
                    key_data = f"{key_data}_{args_hash}"
                return key_data
            elif callable(key):
                return key(*args, **kwargs)
            else:
                return key

        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            cache_key = make_key(*args, **kwargs)
            if cache.exists(cache_key):
                logger.debug(f"Cache hit for {func.__name__}: {cache_key}")
                return cache.load(cache_key)

            logger.debug(f"Cache miss for {func.__name__}: {cache_key}")
            result = await func(*args, **kwargs)
            cache.save(result, cache_key)
            return result

        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            cache_key = make_key(*args, **kwargs)
            if cache.exists(cache_key):
                logger.debug(f"Cache hit for {func.__name__}: {cache_key}")
                return cache.load(cache_key)

            logger.debug(f"Cache miss for {func.__name__}: {cache_key}")
            result = func(*args, **kwargs)
            cache.save(result, cache_key)
            return result

        return async_wrapper if is_async else sync_wrapper

    return decorator


# ----------------------- Legacy decorators (deprecated) -----------------------


def async_cache_step(tag: str):
    """
    DEPRECATED: Use @cached decorator instead.

    Legacy decorator for async methods with self.cache and self.cache_key.
    """
    warnings.warn(
        "async_cache_step is deprecated. Use @cached decorator instead.",
        DeprecationWarning,
        stacklevel=2,
    )

    def decorator(func):
        @wraps(func)
        async def wrapper(self, *args, **kwargs):
            key = f"{self.cache_key}_{tag}" if getattr(self, "cache_key", None) else None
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
    """
    DEPRECATED: Use @cached decorator instead.

    Legacy decorator for sync methods with self.cache and self.cache_key.
    """
    warnings.warn(
        "sync_cache_step is deprecated. Use @cached decorator instead.",
        DeprecationWarning,
        stacklevel=2,
    )

    def decorator(func):
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            key = f"{self.cache_key}_{tag}" if getattr(self, "cache_key", None) else None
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
