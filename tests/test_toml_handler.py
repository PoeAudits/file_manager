"""Tests for TOML format handler."""

import os
import sys
import tempfile
from pathlib import Path

import pytest

from file_management import FileManager
from file_management.formats.toml_handler import TomlHandler


# Import the appropriate toml libraries
if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib

import tomli_w


@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield tmp_dir


@pytest.fixture
def file_manager(temp_dir: str) -> FileManager:
    """Create a FileManager instance with temporary directory."""
    return FileManager(base_dir=temp_dir)


class TestTomlHandlerBasics:
    """Test basic TOML handler functionality."""

    def test_toml_handler_extensions(self) -> None:
        """Test that TOML handler has correct extensions."""
        assert "toml" in TomlHandler.extensions

    def test_toml_handler_can_handle_dict(self) -> None:
        """Test that TOML handler can handle dictionaries."""
        assert TomlHandler.can_handle({"key": "value"}) is True
        assert TomlHandler.can_handle([1, 2, 3]) is False
        assert TomlHandler.can_handle("string") is False

    def test_toml_handler_get_path(self, temp_dir: str) -> None:
        """Test TOML handler path generation."""
        path = TomlHandler.get_path("config", temp_dir)
        assert path == os.path.join(temp_dir, "config.toml")

    def test_toml_is_available_for_read(self) -> None:
        """Test TOML read availability."""
        assert TomlHandler.is_available_for_read() is True

    def test_toml_is_available_for_write(self) -> None:
        """Test TOML write availability."""
        assert TomlHandler.is_available_for_write() is True


class TestTomlSaveLoad:
    """Test TOML save and load operations."""

    def test_save_and_load_simple_dict(self, temp_dir: str) -> None:
        """Test saving and loading a simple dictionary."""
        data = {"name": "Alice", "age": 30}
        path = os.path.join(temp_dir, "test.toml")

        TomlHandler.save(data, path)
        loaded = TomlHandler.load(path)

        assert loaded == data

    def test_save_and_load_nested_dict(self, temp_dir: str) -> None:
        """Test saving and loading nested dictionaries."""
        data = {
            "database": {"host": "localhost", "port": 5432, "name": "mydb"},
            "cache": {"enabled": True, "ttl": 300},
        }
        path = os.path.join(temp_dir, "config.toml")

        TomlHandler.save(data, path)
        loaded = TomlHandler.load(path)

        assert loaded == data

    def test_save_and_load_with_lists(self, temp_dir: str) -> None:
        """Test TOML with lists."""
        data = {"users": ["alice", "bob", "charlie"], "counts": [1, 2, 3]}
        path = os.path.join(temp_dir, "lists.toml")

        TomlHandler.save(data, path)
        loaded = TomlHandler.load(path)

        assert loaded == data

    def test_save_and_load_with_various_types(self, temp_dir: str) -> None:
        """Test TOML with various value types."""
        data = {
            "string": "hello",
            "integer": 42,
            "float": 3.14159,
            "boolean": True,
            "list": [1, 2, 3],
            "nested": {"key": "value"},
        }
        path = os.path.join(temp_dir, "types.toml")

        TomlHandler.save(data, path)
        loaded = TomlHandler.load(path)

        assert loaded == data


class TestTomlWithFileManager:
    """Test TOML integration with FileManager."""

    def test_save_with_format_toml(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test saving dict with format='toml'."""
        data = {"setting": "value", "enabled": True}
        file_manager.save(data, "config", format="toml")

        toml_path = os.path.join(temp_dir, "config.toml")
        assert os.path.exists(toml_path)

    def test_save_toml_convenience_method(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test save_toml convenience method."""
        data = {"key": "value"}
        path = file_manager.save_toml(data, "test")

        assert path.endswith(".toml")
        assert os.path.exists(path)

    def test_load_toml_file(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test loading TOML file with auto-detection."""
        data = {"setting": "value"}
        toml_path = os.path.join(temp_dir, "config.toml")

        with open(toml_path, "wb") as f:
            tomli_w.dump(data, f)

        loaded = file_manager.load("config")
        assert loaded == data

    def test_roundtrip_toml(self, file_manager: FileManager) -> None:
        """Test save and load roundtrip."""
        data = {"database": {"host": "localhost", "port": 5432}}
        file_manager.save(data, "db_config", format="toml")

        loaded = file_manager.load("db_config")
        assert loaded == data


class TestTomlSpecialCases:
    """Test TOML special cases and edge cases."""

    def test_empty_dict(self, temp_dir: str) -> None:
        """Test saving and loading empty dictionary."""
        data: dict = {}
        path = os.path.join(temp_dir, "empty.toml")

        TomlHandler.save(data, path)
        loaded = TomlHandler.load(path)

        assert loaded == {}

    def test_deeply_nested_structure(self, temp_dir: str) -> None:
        """Test deeply nested TOML structure."""
        data = {"l1": {"l2": {"l3": {"l4": {"l5": {"value": "deep"}}}}}}
        path = os.path.join(temp_dir, "deep.toml")

        TomlHandler.save(data, path)
        loaded = TomlHandler.load(path)

        assert loaded == data

    def test_array_of_tables(self, temp_dir: str) -> None:
        """Test TOML array of tables."""
        data = {
            "servers": [
                {"name": "alpha", "ip": "10.0.0.1"},
                {"name": "beta", "ip": "10.0.0.2"},
            ]
        }
        path = os.path.join(temp_dir, "servers.toml")

        TomlHandler.save(data, path)
        loaded = TomlHandler.load(path)

        assert loaded == data

    def test_inline_table(self, temp_dir: str) -> None:
        """Test TOML inline table support."""
        data = {"point": {"x": 1, "y": 2}}
        path = os.path.join(temp_dir, "inline.toml")

        TomlHandler.save(data, path)
        loaded = TomlHandler.load(path)

        assert loaded == data


class TestTomlDataTypes:
    """Test TOML data type handling."""

    def test_integer_types(self, temp_dir: str) -> None:
        """Test integer handling in TOML."""
        data = {"small": 42, "large": 1000000, "negative": -100, "zero": 0}
        path = os.path.join(temp_dir, "integers.toml")

        TomlHandler.save(data, path)
        loaded = TomlHandler.load(path)

        assert loaded == data

    def test_float_types(self, temp_dir: str) -> None:
        """Test float handling in TOML."""
        data = {"pi": 3.14159, "negative": -2.5, "scientific": 1e10}
        path = os.path.join(temp_dir, "floats.toml")

        TomlHandler.save(data, path)
        loaded = TomlHandler.load(path)

        assert loaded["pi"] == pytest.approx(3.14159)
        assert loaded["negative"] == pytest.approx(-2.5)

    def test_boolean_types(self, temp_dir: str) -> None:
        """Test boolean handling in TOML."""
        data = {"enabled": True, "disabled": False}
        path = os.path.join(temp_dir, "booleans.toml")

        TomlHandler.save(data, path)
        loaded = TomlHandler.load(path)

        assert loaded["enabled"] is True
        assert loaded["disabled"] is False

    def test_string_types(self, temp_dir: str) -> None:
        """Test string handling in TOML."""
        data = {"simple": "hello", "with_quotes": 'say "hello"', "empty": ""}
        path = os.path.join(temp_dir, "strings.toml")

        TomlHandler.save(data, path)
        loaded = TomlHandler.load(path)

        assert loaded == data

    def test_multiline_string(self, temp_dir: str) -> None:
        """Test multiline string in TOML."""
        data = {"description": "Line 1\nLine 2\nLine 3"}
        path = os.path.join(temp_dir, "multiline.toml")

        TomlHandler.save(data, path)
        loaded = TomlHandler.load(path)

        assert loaded["description"] == "Line 1\nLine 2\nLine 3"


class TestTomlUnicodeHandling:
    """Test TOML Unicode handling."""

    def test_unicode_in_values(self, temp_dir: str) -> None:
        """Test TOML with unicode in values."""
        data = {
            "chinese": "中文",
            "japanese": "日本語",
            "emoji": "🎉",
            "mixed": "Hello 世界",
        }
        path = os.path.join(temp_dir, "unicode.toml")

        TomlHandler.save(data, path)
        loaded = TomlHandler.load(path)

        assert loaded == data


class TestTomlFileContents:
    """Test TOML file content format."""

    def test_toml_file_is_readable_text(self, temp_dir: str) -> None:
        """Test that TOML file is human-readable."""
        data = {"name": "Test", "value": 42}
        path = os.path.join(temp_dir, "readable.toml")

        TomlHandler.save(data, path)

        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

        assert 'name = "Test"' in content
        assert "value = 42" in content

    def test_toml_tables_format(self, temp_dir: str) -> None:
        """Test that nested dicts become TOML tables."""
        data = {"database": {"host": "localhost", "port": 5432}}
        path = os.path.join(temp_dir, "tables.toml")

        TomlHandler.save(data, path)

        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

        assert "[database]" in content
        assert 'host = "localhost"' in content


class TestTomlEdgeCases:
    """Test TOML edge cases."""

    def test_mixed_array_types_as_dicts(self, temp_dir: str) -> None:
        """Test TOML with array of dicts."""
        data = {"items": [{"id": 1, "name": "one"}, {"id": 2, "name": "two"}]}
        path = os.path.join(temp_dir, "mixed.toml")

        TomlHandler.save(data, path)
        loaded = TomlHandler.load(path)

        assert loaded == data

    def test_complex_nested_structure(self, temp_dir: str) -> None:
        """Test complex nested structure."""
        data = {
            "title": "TOML Example",
            "owner": {"name": "Tom", "organization": "GitHub"},
            "database": {"server": "192.168.1.1", "ports": [8001, 8002]},
            "servers": {
                "alpha": {"ip": "10.0.0.1", "dc": "east"},
                "beta": {"ip": "10.0.0.2", "dc": "west"},
            },
        }
        path = os.path.join(temp_dir, "complex.toml")

        TomlHandler.save(data, path)
        loaded = TomlHandler.load(path)

        assert loaded == data
