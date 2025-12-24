"""
File Management Library

A comprehensive, type-safe library for managing file I/O, caching, and data persistence.
Supports multiple formats: JSON, JSONL, CSV, pickle, HuggingFace Datasets, and more.

Key Features:
- Polymorphic file operations using @singledispatchmethod
- Automatic format detection and conversion
- Built-in caching with decorators
- Support for multiple data types (dict, list, DataFrame, Dataset, etc.)
- Timestamp-based directory organization

Example Usage:

    from file_management import FileManager, Cache

    # File operations
    fm = FileManager(base_dir="/path/to/storage")
    fm.save({"key": "value"}, "my_data")  # Auto-detects dict → JSON
    data = fm.load("my_data")

    # Caching
    cache = Cache(cache_path="/path/to/cache")
    cache.save(data, "my_cache_key")
    cached_data = cache.load("my_cache_key")

    # With decorators
    from file_management import async_cache_step, sync_cache_step

    class MyProcessor:
        def __init__(self):
            self.cache = Cache("/path/to/cache")
            self.cache_key = "processor_state"

        @async_cache_step("process_step")
        async def process(self, data):
            # This result is automatically cached
            return await expensive_operation(data)

        @sync_cache_step("analyze_step")
        def analyze(self, data):
            # This result is automatically cached
            return compute_statistics(data)
"""

from .file_manager import FileManager
from .cache import Cache, async_cache_step, sync_cache_step

__version__ = "0.1.0"
__author__ = "Thomas"
__license__ = "MIT"

__all__ = [
    "FileManager",
    "Cache",
    "async_cache_step",
    "sync_cache_step",
]
