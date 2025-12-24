"""
File Management Library

A comprehensive, type-safe library for managing file I/O, caching, and data persistence.
Supports multiple formats with optional dependencies for extended functionality.

Core Features (no extra dependencies):
- JSON, JSONL, Text, CSV, Pickle support
- Automatic format detection and conversion
- Built-in caching with decorators
- Atomic file writes for safety

Optional Features (install with extras):
- Parquet support for DataFrames: pip install file-management[parquet]
- YAML support: pip install file-management[yaml]
- TOML support: pip install file-management[toml]
- HuggingFace Datasets: pip install file-management[datasets]
- All extras: pip install file-management[all]

Example Usage:

    from file_management import FileManager, Cache, cached

    # File operations
    fm = FileManager(base_dir="/path/to/storage")
    fm.save({"key": "value"}, "my_data")  # Auto-detects dict → JSON
    data = fm.load("my_data")

    # Explicit format control
    fm.save({"config": "value"}, "config", format="yaml")  # Save as YAML
    fm.save(df, "data", format="parquet")  # Save DataFrame as Parquet

    # Caching
    cache = Cache(cache_path="/path/to/cache")
    cache.save(data, "my_cache_key")
    cached_data = cache.load("my_cache_key")

    # Cache invalidation
    cache.delete("specific_key")
    cache.clear("user_*")  # Clear all keys matching pattern
    cache.list_keys()  # List all cache keys

    # Decorator-based caching (works with standalone functions)
    @cached(cache, key=lambda x, y: f"compute_{x}_{y}")
    def compute(x, y):
        return expensive_operation(x, y)

    # Async support
    @cached(cache, key=lambda url: f"fetch_{hash(url)}")
    async def fetch_data(url):
        return await http_get(url)

    # Method caching
    class Processor:
        @cached(cache, key=lambda self, data: f"{self.name}_{len(data)}")
        def process(self, data):
            return transform(data)
"""

from .file_manager import FileManager
from .cache import Cache, cached, async_cache_step, sync_cache_step

__version__ = "0.1.0"
__author__ = "Thomas"
__license__ = "MIT"

__all__ = [
    "FileManager",
    "Cache",
    "cached",
    # Legacy (deprecated)
    "async_cache_step",
    "sync_cache_step",
]
