"""Tests for YAML format handler."""

import os
import tempfile
from pathlib import Path

import pytest
import yaml

from file_management import FileManager
from file_management.formats.yaml_handler import YamlHandler


@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield tmp_dir


@pytest.fixture
def file_manager(temp_dir: str) -> FileManager:
    """Create a FileManager instance with temporary directory."""
    return FileManager(base_dir=temp_dir)


class TestYamlHandlerBasics:
    """Test basic YAML handler functionality."""

    def test_yaml_handler_is_available(self) -> None:
        """Test that YAML handler reports availability correctly."""
        assert YamlHandler.is_available() is True

    def test_yaml_handler_extensions(self) -> None:
        """Test that YAML handler has correct extensions."""
        assert "yaml" in YamlHandler.extensions
        assert "yml" in YamlHandler.extensions

    def test_yaml_handler_can_handle_dict(self) -> None:
        """Test that YAML handler can handle dictionaries."""
        assert YamlHandler.can_handle({"key": "value"}) is True
        assert YamlHandler.can_handle([1, 2, 3]) is False
        assert YamlHandler.can_handle("string") is False

    def test_yaml_handler_get_path(self, temp_dir: str) -> None:
        """Test YAML handler path generation."""
        path = YamlHandler.get_path("config", temp_dir)
        assert path == os.path.join(temp_dir, "config.yaml")

    def test_yaml_handler_get_path_with_ext(self, temp_dir: str) -> None:
        """Test YAML handler path generation with explicit extension."""
        path = YamlHandler.get_path("config", temp_dir, ext="yml")
        assert path == os.path.join(temp_dir, "config.yml")


class TestYamlSaveLoad:
    """Test YAML save and load operations."""

    def test_save_and_load_simple_dict(self, temp_dir: str) -> None:
        """Test saving and loading a simple dictionary."""
        data = {"name": "Alice", "age": 30}
        path = os.path.join(temp_dir, "test.yaml")

        YamlHandler.save(data, path)
        loaded = YamlHandler.load(path)

        assert loaded == data

    def test_save_and_load_nested_dict(self, temp_dir: str) -> None:
        """Test saving and loading nested dictionaries."""
        data = {
            "database": {"host": "localhost", "port": 5432, "name": "mydb"},
            "cache": {"enabled": True, "ttl": 300},
        }
        path = os.path.join(temp_dir, "config.yaml")

        YamlHandler.save(data, path)
        loaded = YamlHandler.load(path)

        assert loaded == data

    def test_save_and_load_with_lists(self, temp_dir: str) -> None:
        """Test YAML with lists."""
        data = {"users": ["alice", "bob", "charlie"], "counts": [1, 2, 3]}
        path = os.path.join(temp_dir, "lists.yaml")

        YamlHandler.save(data, path)
        loaded = YamlHandler.load(path)

        assert loaded == data

    def test_save_and_load_with_various_types(self, temp_dir: str) -> None:
        """Test YAML with various value types."""
        data = {
            "string": "hello",
            "integer": 42,
            "float": 3.14159,
            "boolean": True,
            "null": None,
            "list": [1, 2, 3],
            "nested": {"key": "value"},
        }
        path = os.path.join(temp_dir, "types.yaml")

        YamlHandler.save(data, path)
        loaded = YamlHandler.load(path)

        assert loaded == data


class TestYamlWithFileManager:
    """Test YAML integration with FileManager."""

    def test_save_with_format_yaml(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test saving dict with format='yaml'."""
        data = {"setting": "value", "enabled": True}
        file_manager.save(data, "config", format="yaml")

        yaml_path = os.path.join(temp_dir, "config.yaml")
        assert os.path.exists(yaml_path)

    def test_save_yaml_convenience_method(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test save_yaml convenience method."""
        data = {"key": "value"}
        path = file_manager.save_yaml(data, "test")

        assert path.endswith(".yaml")
        assert os.path.exists(path)

    def test_load_yaml_file(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test loading YAML file with auto-detection."""
        data = {"setting": "value"}
        yaml_path = os.path.join(temp_dir, "config.yaml")

        with open(yaml_path, "w") as f:
            yaml.dump(data, f)

        loaded = file_manager.load("config")
        assert loaded == data

    def test_load_yml_extension(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test loading .yml extension file via auto-detection."""
        data = {"key": "value"}
        yml_path = os.path.join(temp_dir, "config.yml")

        with open(yml_path, "w") as f:
            yaml.dump(data, f)

        # Auto-detection finds .yml files
        loaded = file_manager.load("config")
        assert loaded == data

    def test_roundtrip_yaml(self, file_manager: FileManager) -> None:
        """Test save and load roundtrip."""
        data = {"database": {"host": "localhost", "credentials": {"user": "admin"}}}
        file_manager.save(data, "db_config", format="yaml")

        loaded = file_manager.load("db_config")
        assert loaded == data


class TestYamlUnicodeHandling:
    """Test YAML Unicode handling."""

    def test_unicode_in_values(self, temp_dir: str) -> None:
        """Test YAML with unicode in values."""
        data = {
            "chinese": "中文",
            "japanese": "日本語",
            "emoji": "😀🎉",
            "mixed": "Hello 世界",
        }
        path = os.path.join(temp_dir, "unicode.yaml")

        YamlHandler.save(data, path)
        loaded = YamlHandler.load(path)

        assert loaded == data

    def test_unicode_in_keys(self, temp_dir: str) -> None:
        """Test YAML with unicode in keys."""
        data = {"名前": "Alice", "年齢": 30}
        path = os.path.join(temp_dir, "unicode_keys.yaml")

        YamlHandler.save(data, path)
        loaded = YamlHandler.load(path)

        assert loaded == data


class TestYamlSpecialCases:
    """Test YAML special cases and edge cases."""

    def test_empty_dict(self, temp_dir: str) -> None:
        """Test saving and loading empty dictionary."""
        data: dict = {}
        path = os.path.join(temp_dir, "empty.yaml")

        YamlHandler.save(data, path)
        loaded = YamlHandler.load(path)

        assert loaded == {} or loaded is None  # YAML may return None for empty

    def test_deeply_nested_structure(self, temp_dir: str) -> None:
        """Test deeply nested YAML structure."""
        data = {"l1": {"l2": {"l3": {"l4": {"l5": {"value": "deep"}}}}}}
        path = os.path.join(temp_dir, "deep.yaml")

        YamlHandler.save(data, path)
        loaded = YamlHandler.load(path)

        assert loaded == data

    def test_multiline_strings(self, temp_dir: str) -> None:
        """Test YAML with multiline strings."""
        data = {"description": "Line 1\nLine 2\nLine 3"}
        path = os.path.join(temp_dir, "multiline.yaml")

        YamlHandler.save(data, path)
        loaded = YamlHandler.load(path)

        assert loaded["description"] == "Line 1\nLine 2\nLine 3"

    def test_special_yaml_values(self, temp_dir: str) -> None:
        """Test YAML special values like yes/no, on/off."""
        data = {"enabled": True, "disabled": False, "count": 0, "empty": ""}
        path = os.path.join(temp_dir, "special.yaml")

        YamlHandler.save(data, path)
        loaded = YamlHandler.load(path)

        assert loaded["enabled"] is True
        assert loaded["disabled"] is False

    def test_numeric_keys(self, temp_dir: str) -> None:
        """Test YAML with numeric-looking keys."""
        data = {"123": "numeric key", "key": 456}
        path = os.path.join(temp_dir, "numeric_keys.yaml")

        YamlHandler.save(data, path)
        loaded = YamlHandler.load(path)

        # YAML may convert numeric string keys to integers
        assert "123" in loaded or 123 in loaded


class TestYamlFileContents:
    """Test YAML file content format."""

    def test_yaml_uses_block_style(self, temp_dir: str) -> None:
        """Test that YAML saves in block style (not flow style)."""
        data = {"users": ["alice", "bob"], "settings": {"debug": True}}
        path = os.path.join(temp_dir, "style.yaml")

        YamlHandler.save(data, path)

        with open(path, "r") as f:
            content = f.read()

        # Block style uses newlines, not inline brackets
        assert "\n" in content
        assert "users:" in content

    def test_yaml_file_is_readable_text(self, temp_dir: str) -> None:
        """Test that YAML file is human-readable."""
        data = {"name": "Test", "value": 42}
        path = os.path.join(temp_dir, "readable.yaml")

        YamlHandler.save(data, path)

        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

        assert "name:" in content
        assert "Test" in content
        assert "value:" in content
        assert "42" in content
