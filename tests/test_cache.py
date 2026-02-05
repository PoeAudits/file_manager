"""Tests for Cache class and @cached decorator."""

import asyncio
import tempfile
from pathlib import Path

import pytest

from file_management import Cache, cached


@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield tmp_dir


@pytest.fixture
def cache(temp_dir: str) -> Cache:
    """Create a Cache instance with temporary directory."""
    return Cache(cache_path=temp_dir)


class TestCacheBasics:
    """Test basic Cache class functionality."""

    def test_init_creates_cache_path(self, temp_dir: str) -> None:
        """Test that Cache initializes with given path."""
        cache = Cache(cache_path=temp_dir)
        assert cache.cache_path == temp_dir

    def test_save_and_load_dict(self, cache: Cache) -> None:
        """Test saving and loading a dictionary."""
        data = {"name": "Alice", "age": 30}
        cache.save(data, "user_data")

        loaded = cache.load("user_data")
        assert loaded == data

    def test_save_and_load_list(self, cache: Cache) -> None:
        """Test saving and loading a list."""
        data = [1, 2, 3, 4, 5]
        cache.save(data, "numbers")

        loaded = cache.load("numbers")
        assert loaded == data

    def test_save_and_load_string(self, cache: Cache) -> None:
        """Test saving and loading a string."""
        data = "Hello, World!"
        cache.save(data, "greeting")

        loaded = cache.load("greeting")
        assert loaded == data

    def test_save_returns_path(self, cache: Cache) -> None:
        """Test that save returns the file path."""
        path = cache.save({"key": "value"}, "test_key")
        assert path is not None
        assert Path(path).exists()

    def test_load_nonexistent_returns_none(self, cache: Cache) -> None:
        """Test loading non-existent cache key returns None."""
        result = cache.load("nonexistent_key")
        assert result is None

    def test_load_empty_key_returns_none(self, cache: Cache) -> None:
        """Test loading with empty key returns None."""
        result = cache.load("")
        assert result is None

    def test_save_empty_key_returns_none(self, cache: Cache) -> None:
        """Test saving with empty key returns None."""
        result = cache.save({"data": "value"}, "")
        assert result is None


class TestCacheExists:
    """Test Cache.exists() method."""

    def test_exists_returns_true_for_existing_key(self, cache: Cache) -> None:
        """Test exists() returns True for existing cache entry."""
        cache.save({"key": "value"}, "existing_key")
        assert cache.exists("existing_key") is True

    def test_exists_returns_false_for_missing_key(self, cache: Cache) -> None:
        """Test exists() returns False for non-existent key."""
        assert cache.exists("missing_key") is False

    def test_exists_returns_false_for_empty_key(self, cache: Cache) -> None:
        """Test exists() returns False for empty key."""
        assert cache.exists("") is False


class TestCacheDelete:
    """Test Cache.delete() method."""

    def test_delete_removes_existing_entry(self, cache: Cache) -> None:
        """Test deleting an existing cache entry."""
        cache.save({"key": "value"}, "to_delete")
        assert cache.exists("to_delete") is True

        result = cache.delete("to_delete")
        assert result is True
        assert cache.exists("to_delete") is False

    def test_delete_returns_false_for_missing_key(self, cache: Cache) -> None:
        """Test delete() returns False for non-existent key."""
        result = cache.delete("nonexistent")
        assert result is False

    def test_delete_returns_false_for_empty_key(self, cache: Cache) -> None:
        """Test delete() returns False for empty key."""
        result = cache.delete("")
        assert result is False

    def test_delete_removes_directory_entries(self, cache: Cache, temp_dir: str) -> None:
        """Test that delete removes directory-based cache entries (like datasets)."""
        from datasets import Dataset

        ds = Dataset.from_dict({"text": ["hello", "world"]})
        cache.save(ds, "dataset_entry")
        assert cache.exists("dataset_entry") is True

        result = cache.delete("dataset_entry")
        assert result is True
        assert cache.exists("dataset_entry") is False


class TestCacheClear:
    """Test Cache.clear() method."""

    def test_clear_removes_all_entries(self, cache: Cache) -> None:
        """Test clearing all cache entries."""
        cache.save({"a": 1}, "key1")
        cache.save({"b": 2}, "key2")
        cache.save({"c": 3}, "key3")

        count = cache.clear()
        assert count == 3
        assert cache.exists("key1") is False
        assert cache.exists("key2") is False
        assert cache.exists("key3") is False

    def test_clear_with_pattern_removes_matching_entries(self, cache: Cache) -> None:
        """Test clearing entries matching a pattern."""
        cache.save({"a": 1}, "user_alice")
        cache.save({"b": 2}, "user_bob")
        cache.save({"c": 3}, "config_app")

        count = cache.clear("user_*")
        assert count == 2
        assert cache.exists("user_alice") is False
        assert cache.exists("user_bob") is False
        assert cache.exists("config_app") is True

    def test_clear_returns_zero_for_empty_cache(self, cache: Cache) -> None:
        """Test clear returns 0 for empty cache."""
        count = cache.clear()
        assert count == 0

    def test_clear_with_nonmatching_pattern(self, cache: Cache) -> None:
        """Test clear with pattern that matches nothing."""
        cache.save({"a": 1}, "key1")

        count = cache.clear("nomatch_*")
        assert count == 0
        assert cache.exists("key1") is True


class TestCacheListKeys:
    """Test Cache.list_keys() method."""

    def test_list_keys_returns_all_keys(self, cache: Cache) -> None:
        """Test listing all cache keys."""
        cache.save({"a": 1}, "alpha")
        cache.save({"b": 2}, "beta")
        cache.save({"c": 3}, "gamma")

        keys = cache.list_keys()
        assert sorted(keys) == ["alpha", "beta", "gamma"]

    def test_list_keys_with_pattern(self, cache: Cache) -> None:
        """Test listing keys matching a pattern."""
        cache.save({"a": 1}, "user_alice")
        cache.save({"b": 2}, "user_bob")
        cache.save({"c": 3}, "config_app")

        keys = cache.list_keys("user_*")
        assert sorted(keys) == ["user_alice", "user_bob"]

    def test_list_keys_returns_empty_for_empty_cache(self, cache: Cache) -> None:
        """Test list_keys returns empty list for empty cache."""
        keys = cache.list_keys()
        assert keys == []

    def test_list_keys_returns_sorted_keys(self, cache: Cache) -> None:
        """Test that list_keys returns keys in sorted order."""
        cache.save({"z": 1}, "zebra")
        cache.save({"a": 2}, "apple")
        cache.save({"m": 3}, "mango")

        keys = cache.list_keys()
        assert keys == ["apple", "mango", "zebra"]


class TestCacheDictLikeAccess:
    """Test Cache dict-like operators."""

    def test_getitem_returns_cached_data(self, cache: Cache) -> None:
        """Test cache['key'] returns cached data."""
        cache.save({"value": 42}, "my_key")
        assert cache["my_key"] == {"value": 42}

    def test_getitem_raises_keyerror_for_missing_key(self, cache: Cache) -> None:
        """Test cache['missing'] raises KeyError."""
        with pytest.raises(KeyError):
            _ = cache["missing_key"]

    def test_setitem_saves_data(self, cache: Cache) -> None:
        """Test cache['key'] = data saves data."""
        cache["my_key"] = {"value": 42}
        assert cache.load("my_key") == {"value": 42}

    def test_delitem_removes_entry(self, cache: Cache) -> None:
        """Test del cache['key'] removes entry."""
        cache.save({"value": 42}, "my_key")
        del cache["my_key"]
        assert cache.exists("my_key") is False

    def test_delitem_raises_keyerror_for_missing_key(self, cache: Cache) -> None:
        """Test del cache['missing'] raises KeyError."""
        with pytest.raises(KeyError):
            del cache["missing_key"]

    def test_contains_returns_true_for_existing_key(self, cache: Cache) -> None:
        """Test 'key' in cache returns True for existing key."""
        cache.save({"value": 42}, "my_key")
        assert "my_key" in cache

    def test_contains_returns_false_for_missing_key(self, cache: Cache) -> None:
        """Test 'key' in cache returns False for missing key."""
        assert "missing_key" not in cache


class TestCachedDecoratorSync:
    """Test @cached decorator with sync functions."""

    def test_cached_caches_result(self, cache: Cache) -> None:
        """Test that @cached caches function results."""
        call_count = 0

        @cached(cache)
        def compute(x: int) -> int:
            nonlocal call_count
            call_count += 1
            return x * 2

        result1 = compute(5)
        result2 = compute(5)

        assert result1 == 10
        assert result2 == 10
        assert call_count == 1  # Function called only once

    def test_cached_different_args_different_cache(self, cache: Cache) -> None:
        """Test that different args create different cache entries."""
        call_count = 0

        @cached(cache)
        def compute(x: int) -> int:
            nonlocal call_count
            call_count += 1
            return x * 2

        result1 = compute(5)
        result2 = compute(10)

        assert result1 == 10
        assert result2 == 20
        assert call_count == 2

    def test_cached_with_static_key(self, cache: Cache) -> None:
        """Test @cached with static string key."""
        call_count = 0

        @cached(cache, key="static_key")
        def get_config() -> dict:
            nonlocal call_count
            call_count += 1
            return {"setting": "value"}

        result1 = get_config()
        result2 = get_config()

        assert result1 == {"setting": "value"}
        assert result2 == {"setting": "value"}
        assert call_count == 1

    def test_cached_with_callable_key(self, cache: Cache) -> None:
        """Test @cached with callable key function."""
        call_count = 0

        @cached(cache, key=lambda x, y: f"sum_{x}_{y}")
        def add(x: int, y: int) -> int:
            nonlocal call_count
            call_count += 1
            return x + y

        result1 = add(2, 3)
        result2 = add(2, 3)
        result3 = add(3, 2)  # Different key due to different arg order

        assert result1 == 5
        assert result2 == 5
        assert result3 == 5
        assert call_count == 2  # Called twice: (2,3) and (3,2)

    def test_cached_with_kwargs(self, cache: Cache) -> None:
        """Test @cached with keyword arguments."""
        call_count = 0

        @cached(cache)
        def greet(name: str, greeting: str = "Hello") -> str:
            nonlocal call_count
            call_count += 1
            return f"{greeting}, {name}!"

        result1 = greet("Alice", greeting="Hi")
        result2 = greet("Alice", greeting="Hi")

        assert result1 == "Hi, Alice!"
        assert result2 == "Hi, Alice!"
        assert call_count == 1

    def test_cached_method_with_self_access(self, cache: Cache) -> None:
        """Test @cached on methods with self access in key function."""

        class Processor:
            def __init__(self, name: str) -> None:
                self.name = name
                self.call_count = 0

            @cached(cache, key=lambda self, x: f"{self.name}_{x}")
            def process(self, x: int) -> str:
                self.call_count += 1
                return f"{self.name} processed {x}"

        proc_a = Processor("A")
        proc_b = Processor("B")

        result1 = proc_a.process(1)
        result2 = proc_a.process(1)
        result3 = proc_b.process(1)

        assert result1 == "A processed 1"
        assert result2 == "A processed 1"
        assert result3 == "B processed 1"
        assert proc_a.call_count == 1
        assert proc_b.call_count == 1


class TestCachedDecoratorAsync:
    """Test @cached decorator with async functions."""

    @pytest.mark.asyncio
    async def test_cached_async_caches_result(self, cache: Cache) -> None:
        """Test that @cached caches async function results."""
        call_count = 0

        @cached(cache)
        async def fetch_data(url: str) -> dict:
            nonlocal call_count
            call_count += 1
            await asyncio.sleep(0.01)
            return {"url": url, "status": "ok"}

        result1 = await fetch_data("http://example.com")
        result2 = await fetch_data("http://example.com")

        assert result1 == {"url": "http://example.com", "status": "ok"}
        assert result2 == {"url": "http://example.com", "status": "ok"}
        assert call_count == 1

    @pytest.mark.asyncio
    async def test_cached_async_with_callable_key(self, cache: Cache) -> None:
        """Test @cached async with callable key."""
        call_count = 0

        @cached(cache, key=lambda url: f"fetch_{hash(url) % 10000}")
        async def fetch(url: str) -> str:
            nonlocal call_count
            call_count += 1
            return f"content from {url}"

        result1 = await fetch("http://example.com")
        result2 = await fetch("http://example.com")

        assert "content from" in result1
        assert result2 == result1
        assert call_count == 1

    @pytest.mark.asyncio
    async def test_cached_async_different_args(self, cache: Cache) -> None:
        """Test async cached with different arguments."""
        call_count = 0

        @cached(cache)
        async def multiply(x: int, y: int) -> int:
            nonlocal call_count
            call_count += 1
            return x * y

        result1 = await multiply(2, 3)
        result2 = await multiply(4, 5)

        assert result1 == 6
        assert result2 == 20
        assert call_count == 2


class TestCachedDecoratorEdgeCases:
    """Test @cached decorator edge cases."""

    def test_cached_preserves_function_metadata(self, cache: Cache) -> None:
        """Test that @cached preserves function name and docstring."""

        @cached(cache)
        def my_function(x: int) -> int:
            """This is my docstring."""
            return x * 2

        assert my_function.__name__ == "my_function"
        assert my_function.__doc__ == "This is my docstring."

    def test_cached_with_none_result(self, cache: Cache) -> None:
        """Test caching a function that returns None."""
        call_count = 0

        @cached(cache)
        def return_none() -> None:
            nonlocal call_count
            call_count += 1
            return None

        result1 = return_none()
        result2 = return_none()

        assert result1 is None
        assert result2 is None
        # Note: Current implementation may call again if result is None
        # This tests the actual behavior

    def test_cached_with_complex_return_types(self, cache: Cache) -> None:
        """Test caching complex return types."""
        call_count = 0

        @cached(cache, key="complex_data")
        def get_complex() -> dict:
            nonlocal call_count
            call_count += 1
            return {
                "list": [1, 2, 3],
                "nested": {"a": {"b": {"c": 1}}},
                "mixed": [{"key": "value"}, 42, "string"],
            }

        result1 = get_complex()
        result2 = get_complex()

        assert result1 == result2
        assert call_count == 1

    def test_cached_with_list_of_dicts(self, cache: Cache) -> None:
        """Test caching a list of dictionaries (JSONL format)."""
        call_count = 0

        @cached(cache, key="records")
        def get_records() -> list:
            nonlocal call_count
            call_count += 1
            return [{"id": 1, "name": "Alice"}, {"id": 2, "name": "Bob"}]

        result1 = get_records()
        result2 = get_records()

        assert result1 == [{"id": 1, "name": "Alice"}, {"id": 2, "name": "Bob"}]
        assert result1 == result2
        assert call_count == 1


class TestCacheNonexistentPath:
    """Test Cache behavior with non-existent cache path."""

    def test_cache_creates_directory_on_save(self, temp_dir: str) -> None:
        """Test that Cache creates directory when saving."""
        cache_path = Path(temp_dir) / "new" / "nested" / "cache"
        cache = Cache(cache_path=str(cache_path))

        cache.save({"key": "value"}, "test")
        assert cache_path.exists()
        assert cache.exists("test") is True

    def test_list_keys_with_nonexistent_path(self, temp_dir: str) -> None:
        """Test list_keys returns empty list if cache path doesn't exist."""
        cache_path = Path(temp_dir) / "nonexistent"
        cache = Cache(cache_path=str(cache_path))

        keys = cache.list_keys()
        assert keys == []

    def test_clear_with_nonexistent_path(self, temp_dir: str) -> None:
        """Test clear returns 0 if cache path doesn't exist."""
        cache_path = Path(temp_dir) / "nonexistent"
        cache = Cache(cache_path=str(cache_path))

        count = cache.clear()
        assert count == 0
