"""Tests for error handling and edge cases."""

import json
import os
import stat
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

from file_management import FileManager


@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield tmp_dir


@pytest.fixture
def file_manager(temp_dir: str) -> FileManager:
    """Create a FileManager instance with temporary directory."""
    return FileManager(base_dir=temp_dir)


class TestLoadErrorHandling:
    """Test error handling for load operations."""

    def test_load_nonexistent_file_raises_filenotfounderror(
        self, file_manager: FileManager
    ) -> None:
        """Test that loading non-existent file raises FileNotFoundError."""
        with pytest.raises(FileNotFoundError) as exc_info:
            file_manager.load("nonexistent_file")

        assert "nonexistent_file" in str(exc_info.value)

    def test_load_with_default_returns_default_on_missing(self, file_manager: FileManager) -> None:
        """Test that default parameter is returned when file missing."""
        result = file_manager.load("missing", default={"fallback": True})
        assert result == {"fallback": True}

    def test_load_with_default_none_returns_none(self, file_manager: FileManager) -> None:
        """Test that default=None returns None on missing file."""
        result = file_manager.load("missing", default=None)
        assert result is None

    def test_load_with_default_empty_dict(self, file_manager: FileManager) -> None:
        """Test that default={} returns empty dict on missing file."""
        result = file_manager.load("missing", default={})
        assert result == {}

    def test_load_with_default_empty_list(self, file_manager: FileManager) -> None:
        """Test that default=[] returns empty list on missing file."""
        result = file_manager.load("missing", default=[])
        assert result == []

    def test_load_invalid_data_type_raises_valueerror(self, file_manager: FileManager) -> None:
        """Test that invalid data_type raises ValueError."""
        with pytest.raises(ValueError) as exc_info:
            file_manager.load("test", data_type="invalid_format")

        assert "Unsupported data type" in str(exc_info.value)

    def test_load_with_wrong_explicit_type(self, file_manager: FileManager) -> None:
        """Test loading with wrong explicit type when file doesn't exist."""
        file_manager.save({"key": "value"}, "test_file")

        # File exists as .json but we're looking for .csv
        with pytest.raises(FileNotFoundError):
            file_manager.load("test_file", data_type="csv")


class TestSaveErrorHandling:
    """Test error handling for save operations."""

    def test_save_creates_nested_directories(
        self, file_manager: FileManager, temp_dir: str
    ) -> None:
        """Test that save creates nested directories automatically."""
        nested_path = os.path.join(temp_dir, "deep", "nested", "path")
        file_manager.save({"key": "value"}, "test", dir_path=nested_path)

        assert os.path.exists(nested_path)
        assert os.path.exists(os.path.join(nested_path, "test.json"))

    def test_save_overwrites_existing_file(self, file_manager: FileManager) -> None:
        """Test that save overwrites existing file."""
        file_manager.save({"version": 1}, "config")
        file_manager.save({"version": 2}, "config")

        loaded = file_manager.load("config")
        assert loaded == {"version": 2}


class TestCorruptedFileHandling:
    """Test handling of corrupted or malformed files."""

    def test_load_corrupted_json(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test loading corrupted JSON file raises JSONDecodeError."""
        # Create a corrupted JSON file
        corrupt_path = os.path.join(temp_dir, "corrupt.json")
        with open(corrupt_path, "w") as f:
            f.write("{ invalid json content }")

        with pytest.raises(json.JSONDecodeError):
            file_manager.load("corrupt")

    def test_load_corrupted_jsonl(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test loading corrupted JSONL file."""
        corrupt_path = os.path.join(temp_dir, "corrupt.jsonl")
        with open(corrupt_path, "w") as f:
            f.write('{"valid": true}\n')
            f.write("not valid json\n")
            f.write('{"also_valid": true}\n')

        with pytest.raises(json.JSONDecodeError):
            file_manager.load("corrupt")

    def test_load_empty_json_file(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test loading empty JSON file."""
        empty_path = os.path.join(temp_dir, "empty.json")
        with open(empty_path, "w") as f:
            f.write("")

        with pytest.raises(json.JSONDecodeError):
            file_manager.load("empty")

    def test_load_empty_jsonl_file(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test loading empty JSONL file returns empty list."""
        empty_path = os.path.join(temp_dir, "empty.jsonl")
        with open(empty_path, "w") as f:
            f.write("")

        result = file_manager.load("empty")
        assert result == []

    def test_load_jsonl_with_blank_lines(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test loading JSONL file with blank lines."""
        path = os.path.join(temp_dir, "blanks.jsonl")
        with open(path, "w") as f:
            f.write('{"id": 1}\n')
            f.write("\n")
            f.write('{"id": 2}\n')
            f.write("   \n")  # Whitespace-only line
            f.write('{"id": 3}\n')

        result = file_manager.load("blanks")
        assert result == [{"id": 1}, {"id": 2}, {"id": 3}]


class TestSpecialCharacterHandling:
    """Test handling of special characters in filenames and data."""

    def test_save_load_with_unicode_data(self, file_manager: FileManager) -> None:
        """Test saving and loading data with unicode characters."""
        data = {
            "chinese": "中文",
            "japanese": "日本語",
            "emoji": "😀🎉",
            "arabic": "العربية",
            "russian": "Русский",
        }
        file_manager.save(data, "unicode_test")

        loaded = file_manager.load("unicode_test")
        assert loaded == data

    def test_save_load_text_with_unicode(self, file_manager: FileManager) -> None:
        """Test saving and loading text with unicode."""
        text = "Hello 世界! Привет мир! مرحبا بالعالم"
        file_manager.save(text, "unicode_text")

        loaded = file_manager.load("unicode_text")
        assert loaded == text

    def test_filename_with_dots(self, file_manager: FileManager) -> None:
        """Test filename containing dots."""
        data = {"key": "value"}
        file_manager.save(data, "file.with.dots")

        # Should save as file.with.dots.json
        loaded = file_manager.load("file.with.dots")
        assert loaded == data

    def test_filename_with_hyphens_underscores(self, file_manager: FileManager) -> None:
        """Test filename with hyphens and underscores."""
        data = {"key": "value"}
        file_manager.save(data, "my-file_name-v2")

        loaded = file_manager.load("my-file_name-v2")
        assert loaded == data


class TestEdgeCaseDataTypes:
    """Test edge cases with various data types."""

    def test_save_load_deeply_nested_dict(self, file_manager: FileManager) -> None:
        """Test deeply nested dictionary structures."""
        data = {"level1": {"level2": {"level3": {"level4": {"level5": {"value": 42}}}}}}
        file_manager.save(data, "nested")

        loaded = file_manager.load("nested")
        assert loaded == data
        assert loaded["level1"]["level2"]["level3"]["level4"]["level5"]["value"] == 42

    def test_save_load_large_list(self, file_manager: FileManager) -> None:
        """Test saving and loading a large list."""
        data = list(range(10000))
        file_manager.save(data, "large_list")

        loaded = file_manager.load("large_list")
        assert loaded == data
        assert len(loaded) == 10000

    def test_save_load_dict_with_various_value_types(self, file_manager: FileManager) -> None:
        """Test dictionary with various value types."""
        data = {
            "string": "hello",
            "integer": 42,
            "float": 3.14159,
            "boolean_true": True,
            "boolean_false": False,
            "null": None,
            "list": [1, 2, 3],
            "nested_dict": {"a": "b"},
        }
        file_manager.save(data, "mixed_types")

        loaded = file_manager.load("mixed_types")
        assert loaded == data

    def test_save_load_list_of_mixed_types(self, file_manager: FileManager) -> None:
        """Test list with mixed primitive types."""
        data = [1, 2.5, "three", True, None, -42]
        file_manager.save(data, "mixed_list")

        loaded = file_manager.load("mixed_list")
        assert loaded == data

    def test_save_empty_dict(self, file_manager: FileManager) -> None:
        """Test saving and loading empty dictionary."""
        data: dict = {}
        file_manager.save(data, "empty_dict")

        loaded = file_manager.load("empty_dict")
        assert loaded == {}

    def test_save_empty_string(self, file_manager: FileManager) -> None:
        """Test saving and loading empty string."""
        data = ""
        file_manager.save(data, "empty_string")

        loaded = file_manager.load("empty_string")
        assert loaded == ""

    def test_save_whitespace_only_string(self, file_manager: FileManager) -> None:
        """Test saving and loading whitespace-only string."""
        data = "   \n\t  "
        file_manager.save(data, "whitespace")

        loaded = file_manager.load("whitespace")
        assert loaded == data

    def test_save_string_with_newlines(self, file_manager: FileManager) -> None:
        """Test saving and loading string with newlines."""
        data = "line1\nline2\nline3\n"
        file_manager.save(data, "multiline")

        loaded = file_manager.load("multiline")
        assert loaded == data

    def test_save_list_with_empty_dicts(self, file_manager: FileManager) -> None:
        """Test saving list containing empty dicts (JSONL)."""
        data = [{}, {"a": 1}, {}]
        file_manager.save(data, "empty_dicts")

        loaded = file_manager.load("empty_dicts")
        assert loaded == data

    def test_save_nested_empty_structures(self, file_manager: FileManager) -> None:
        """Test nested empty structures."""
        data = {"empty_list": [], "empty_dict": {}, "nested": {"also_empty": []}}
        file_manager.save(data, "nested_empty")

        loaded = file_manager.load("nested_empty")
        assert loaded == data


class TestExistsMethodEdgeCases:
    """Test edge cases for exists() method."""

    def test_exists_after_delete(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test exists returns False after file deletion."""
        file_manager.save({"key": "value"}, "to_delete")
        assert file_manager.exists("to_delete") is True

        os.remove(os.path.join(temp_dir, "to_delete.json"))
        assert file_manager.exists("to_delete") is False

    def test_exists_with_extension_in_filename(self, file_manager: FileManager) -> None:
        """Test exists with extension included in filename."""
        file_manager.save({"key": "value"}, "test.json")

        # This creates test.json.json - behavior may vary
        # Testing actual behavior
        assert file_manager.exists("test.json") is True

    def test_exists_checks_multiple_extensions(
        self, file_manager: FileManager, temp_dir: str
    ) -> None:
        """Test that exists() checks multiple extensions."""
        # Create files with different extensions
        Path(temp_dir, "file1.json").write_text("{}")
        Path(temp_dir, "file2.txt").write_text("text")
        Path(temp_dir, "file3.csv").write_text("1,2,3")

        assert file_manager.exists("file1") is True
        assert file_manager.exists("file2") is True
        assert file_manager.exists("file3") is True
        assert file_manager.exists("file4") is False


class TestGetPathMethod:
    """Test get_path() method edge cases."""

    def test_get_path_returns_none_for_missing_file(self, file_manager: FileManager) -> None:
        """Test get_path returns None for non-existent file."""
        result = file_manager.get_path("nonexistent")
        assert result is None

    def test_get_path_returns_correct_extension(self, file_manager: FileManager) -> None:
        """Test get_path returns path with correct extension."""
        file_manager.save({"key": "value"}, "test_file")

        path = file_manager.get_path("test_file")
        assert path is not None
        assert path.endswith(".json")

    def test_get_path_with_explicit_type(self, file_manager: FileManager) -> None:
        """Test get_path with explicit data_type."""
        file_manager.save({"key": "value"}, "test_file")

        path = file_manager.get_path("test_file", data_type="json")
        assert path is not None
        assert path.endswith(".json")

    def test_get_path_with_wrong_type_returns_none(self, file_manager: FileManager) -> None:
        """Test get_path returns None when type doesn't match."""
        file_manager.save({"key": "value"}, "test_file")

        # File exists as .json but we're looking for .csv
        path = file_manager.get_path("test_file", data_type="csv")
        assert path is None


class TestFormatOverride:
    """Test explicit format override behavior."""

    def test_save_dict_as_yaml(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test saving dict with YAML format override."""
        data = {"key": "value", "number": 42}
        file_manager.save(data, "config", format="yaml")

        yaml_path = os.path.join(temp_dir, "config.yaml")
        assert os.path.exists(yaml_path)

    def test_save_dict_as_toml(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test saving dict with TOML format override."""
        data = {"key": "value", "number": 42}
        file_manager.save(data, "config", format="toml")

        toml_path = os.path.join(temp_dir, "config.toml")
        assert os.path.exists(toml_path)

    def test_save_dict_as_json_explicit(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test saving dict with explicit JSON format."""
        data = {"key": "value"}
        file_manager.save(data, "config", format="json")

        json_path = os.path.join(temp_dir, "config.json")
        assert os.path.exists(json_path)


class TestConvenienceMethods:
    """Test explicit save methods."""

    def test_save_json_method(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test save_json convenience method."""
        data = {"key": "value"}
        path = file_manager.save_json(data, "test_json")

        assert path.endswith(".json")
        assert os.path.exists(path)

        loaded = file_manager.load("test_json")
        assert loaded == data

    def test_save_json_with_list(self, file_manager: FileManager) -> None:
        """Test save_json with list data."""
        data = [1, 2, 3, 4, 5]
        path = file_manager.save_json(data, "test_list")

        assert path.endswith(".json")
        loaded = file_manager.load("test_list")
        assert loaded == data

    def test_save_yaml_method(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test save_yaml convenience method."""
        data = {"setting": "value", "enabled": True}
        path = file_manager.save_yaml(data, "test_yaml")

        assert path.endswith(".yaml")
        assert os.path.exists(path)

    def test_save_toml_method(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test save_toml convenience method."""
        data = {"setting": "value", "count": 42}
        path = file_manager.save_toml(data, "test_toml")

        assert path.endswith(".toml")
        assert os.path.exists(path)

    def test_save_parquet_method(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test save_parquet convenience method."""
        import pandas as pd

        df = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
        path = file_manager.save_parquet(df, "test_parquet")

        assert path.endswith(".parquet")
        assert os.path.exists(path)


class TestTimestampDirectoryEdgeCases:
    """Test timestamp directory creation edge cases."""

    def test_multiple_timestamp_directories_same_minute(self, file_manager: FileManager) -> None:
        """Test creating multiple timestamp directories in same minute."""
        dir1 = file_manager.create_directory_with_timestamp("run1")
        dir2 = file_manager.create_directory_with_timestamp("run2")

        assert os.path.exists(dir1)
        assert os.path.exists(dir2)
        assert dir1 != dir2
        assert "run1" in dir1
        assert "run2" in dir2

    def test_timestamp_directory_with_empty_identifier(self, file_manager: FileManager) -> None:
        """Test timestamp directory with empty string identifier."""
        dir_path = file_manager.create_directory_with_timestamp("")
        assert os.path.exists(dir_path)

    def test_timestamp_directory_with_special_chars(self, file_manager: FileManager) -> None:
        """Test timestamp directory with special characters in identifier."""
        dir_path = file_manager.create_directory_with_timestamp("test-run_v2")
        assert os.path.exists(dir_path)
        assert "test-run_v2" in dir_path


class TestListAutoDetection:
    """Test list format auto-detection logic."""

    def test_list_of_dicts_saves_as_jsonl(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test list of dicts is saved as JSONL."""
        data = [{"id": 1}, {"id": 2}]
        file_manager.save(data, "records")

        assert os.path.exists(os.path.join(temp_dir, "records.jsonl"))

    def test_list_of_primitives_saves_as_csv(
        self, file_manager: FileManager, temp_dir: str
    ) -> None:
        """Test list of primitives is saved as CSV."""
        data = [1, 2, 3, 4, 5]
        file_manager.save(data, "numbers")

        assert os.path.exists(os.path.join(temp_dir, "numbers.csv"))

    def test_empty_list_saves_as_json(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test empty list is saved as JSON."""
        data: list = []
        file_manager.save(data, "empty")

        assert os.path.exists(os.path.join(temp_dir, "empty.json"))

    def test_list_of_strings_saves_as_csv(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test list of strings is saved as CSV."""
        data = ["apple", "banana", "cherry"]
        file_manager.save(data, "fruits")

        assert os.path.exists(os.path.join(temp_dir, "fruits.csv"))
