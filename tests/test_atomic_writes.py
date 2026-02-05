"""Tests for atomic write functionality across all handlers."""

import os
import tempfile
import threading
import time
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

from file_management import FileManager
from file_management.formats.json_handler import JsonHandler, JsonlHandler
from file_management.formats.text_handler import TextHandler
from file_management.formats.csv_handler import CsvHandler
from file_management.formats.pickle_handler import PickleHandler
from file_management.formats.yaml_handler import YamlHandler
from file_management.formats.toml_handler import TomlHandler


@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield tmp_dir


@pytest.fixture
def file_manager(temp_dir: str) -> FileManager:
    """Create a FileManager instance with temporary directory."""
    return FileManager(base_dir=temp_dir)


class TestAtomicWriteBasics:
    """Test basic atomic write functionality."""

    def test_json_atomic_write_creates_file(self, temp_dir: str) -> None:
        """Test that atomic write creates the target file."""
        path = os.path.join(temp_dir, "test.json")
        JsonHandler.save({"key": "value"}, path)

        assert os.path.exists(path)
        assert JsonHandler.load(path) == {"key": "value"}

    def test_text_atomic_write_creates_file(self, temp_dir: str) -> None:
        """Test that atomic write creates the target file for text."""
        path = os.path.join(temp_dir, "test.txt")
        TextHandler.save("Hello, World!", path)

        assert os.path.exists(path)
        assert TextHandler.load(path) == "Hello, World!"

    def test_pickle_atomic_write_creates_file(self, temp_dir: str) -> None:
        """Test that atomic write creates the target file for pickle."""
        path = os.path.join(temp_dir, "test.pkl")
        PickleHandler.save({"key": "value"}, path)

        assert os.path.exists(path)
        assert PickleHandler.load(path) == {"key": "value"}

    def test_yaml_atomic_write_creates_file(self, temp_dir: str) -> None:
        """Test that atomic write creates the target file for YAML."""
        path = os.path.join(temp_dir, "test.yaml")
        YamlHandler.save({"key": "value"}, path)

        assert os.path.exists(path)
        assert YamlHandler.load(path) == {"key": "value"}

    def test_toml_atomic_write_creates_file(self, temp_dir: str) -> None:
        """Test that atomic write creates the target file for TOML."""
        path = os.path.join(temp_dir, "test.toml")
        TomlHandler.save({"key": "value"}, path)

        assert os.path.exists(path)
        assert TomlHandler.load(path) == {"key": "value"}


class TestAtomicWriteTempFileCleanup:
    """Test that temporary files are cleaned up properly."""

    def test_no_temp_files_left_on_success_json(self, temp_dir: str) -> None:
        """Test no temp files remain after successful JSON write."""
        path = os.path.join(temp_dir, "test.json")
        JsonHandler.save({"key": "value"}, path)

        # Check no .tmp_ or .partial files exist
        files = os.listdir(temp_dir)
        temp_files = [f for f in files if f.startswith(".tmp_") or f.endswith(".partial")]
        assert temp_files == []

    def test_no_temp_files_left_on_success_yaml(self, temp_dir: str) -> None:
        """Test no temp files remain after successful YAML write."""
        path = os.path.join(temp_dir, "test.yaml")
        YamlHandler.save({"key": "value"}, path)

        files = os.listdir(temp_dir)
        temp_files = [f for f in files if f.startswith(".tmp_") or f.endswith(".partial")]
        assert temp_files == []

    def test_no_temp_files_left_on_success_toml(self, temp_dir: str) -> None:
        """Test no temp files remain after successful TOML write."""
        path = os.path.join(temp_dir, "test.toml")
        TomlHandler.save({"key": "value"}, path)

        files = os.listdir(temp_dir)
        temp_files = [f for f in files if f.startswith(".tmp_") or f.endswith(".partial")]
        assert temp_files == []

    def test_no_temp_files_left_on_success_pickle(self, temp_dir: str) -> None:
        """Test no temp files remain after successful pickle write."""
        path = os.path.join(temp_dir, "test.pkl")
        PickleHandler.save({"key": "value"}, path)

        files = os.listdir(temp_dir)
        temp_files = [f for f in files if f.startswith(".tmp_") or f.endswith(".partial")]
        assert temp_files == []

    def test_no_temp_files_left_on_success_text(self, temp_dir: str) -> None:
        """Test no temp files remain after successful text write."""
        path = os.path.join(temp_dir, "test.txt")
        TextHandler.save("Hello", path)

        files = os.listdir(temp_dir)
        temp_files = [f for f in files if f.startswith(".tmp_") or f.endswith(".partial")]
        assert temp_files == []


class TestAtomicWriteOverwrite:
    """Test atomic writes when overwriting existing files."""

    def test_json_overwrite_preserves_data_on_success(self, temp_dir: str) -> None:
        """Test that overwriting JSON preserves new data."""
        path = os.path.join(temp_dir, "test.json")

        JsonHandler.save({"version": 1}, path)
        assert JsonHandler.load(path) == {"version": 1}

        JsonHandler.save({"version": 2}, path)
        assert JsonHandler.load(path) == {"version": 2}

    def test_yaml_overwrite_preserves_data_on_success(self, temp_dir: str) -> None:
        """Test that overwriting YAML preserves new data."""
        path = os.path.join(temp_dir, "test.yaml")

        YamlHandler.save({"version": 1}, path)
        assert YamlHandler.load(path) == {"version": 1}

        YamlHandler.save({"version": 2}, path)
        assert YamlHandler.load(path) == {"version": 2}

    def test_text_overwrite_preserves_data_on_success(self, temp_dir: str) -> None:
        """Test that overwriting text file preserves new data."""
        path = os.path.join(temp_dir, "test.txt")

        TextHandler.save("version 1", path)
        assert TextHandler.load(path) == "version 1"

        TextHandler.save("version 2", path)
        assert TextHandler.load(path) == "version 2"


class TestAtomicWriteFailureRecovery:
    """Test atomic write behavior on failures."""

    def test_original_preserved_on_write_failure_json(self, temp_dir: str) -> None:
        """Test original file preserved when JSON write fails."""
        path = os.path.join(temp_dir, "test.json")

        # Write initial data
        JsonHandler.save({"original": True}, path)
        assert JsonHandler.load(path) == {"original": True}

        # Try to write non-serializable data (should fail)
        class NonSerializable:
            pass

        with pytest.raises(TypeError):
            JsonHandler.save({"bad": NonSerializable()}, path)

        # Original should still be intact
        assert JsonHandler.load(path) == {"original": True}

    def test_temp_file_cleaned_on_failure(self, temp_dir: str) -> None:
        """Test temp files are cleaned up on write failure."""
        path = os.path.join(temp_dir, "test.json")

        class NonSerializable:
            pass

        with pytest.raises(TypeError):
            JsonHandler.save({"bad": NonSerializable()}, path)

        # Check no temp files remain
        files = os.listdir(temp_dir)
        temp_files = [f for f in files if f.startswith(".tmp_") or f.endswith(".partial")]
        assert temp_files == []


class TestAtomicWriteDirectoryCreation:
    """Test atomic write creates directories as needed."""

    def test_creates_parent_directories_json(self, temp_dir: str) -> None:
        """Test that atomic write creates parent directories for JSON."""
        path = os.path.join(temp_dir, "deep", "nested", "path", "test.json")
        JsonHandler.save({"key": "value"}, path)

        assert os.path.exists(path)
        assert JsonHandler.load(path) == {"key": "value"}

    def test_creates_parent_directories_yaml(self, temp_dir: str) -> None:
        """Test that atomic write creates parent directories for YAML."""
        path = os.path.join(temp_dir, "deep", "nested", "path", "test.yaml")
        YamlHandler.save({"key": "value"}, path)

        assert os.path.exists(path)
        assert YamlHandler.load(path) == {"key": "value"}

    def test_creates_parent_directories_toml(self, temp_dir: str) -> None:
        """Test that atomic write creates parent directories for TOML."""
        path = os.path.join(temp_dir, "deep", "nested", "path", "test.toml")
        TomlHandler.save({"key": "value"}, path)

        assert os.path.exists(path)
        assert TomlHandler.load(path) == {"key": "value"}

    def test_creates_parent_directories_pickle(self, temp_dir: str) -> None:
        """Test that atomic write creates parent directories for pickle."""
        path = os.path.join(temp_dir, "deep", "nested", "path", "test.pkl")
        PickleHandler.save({"key": "value"}, path)

        assert os.path.exists(path)
        assert PickleHandler.load(path) == {"key": "value"}


class TestAtomicWriteFileManagerIntegration:
    """Test atomic writes through FileManager."""

    def test_file_manager_json_atomic(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test FileManager save uses atomic writes for JSON."""
        file_manager.save({"key": "value"}, "test")

        # No temp files should remain
        files = os.listdir(temp_dir)
        temp_files = [f for f in files if f.startswith(".tmp_") or f.endswith(".partial")]
        assert temp_files == []

        assert file_manager.load("test") == {"key": "value"}

    def test_file_manager_jsonl_atomic(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test FileManager save uses atomic writes for JSONL."""
        file_manager.save([{"id": 1}, {"id": 2}], "records")

        files = os.listdir(temp_dir)
        temp_files = [f for f in files if f.startswith(".tmp_") or f.endswith(".partial")]
        assert temp_files == []

    def test_file_manager_text_atomic(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test FileManager save uses atomic writes for text."""
        file_manager.save("Hello, World!", "greeting")

        files = os.listdir(temp_dir)
        temp_files = [f for f in files if f.startswith(".tmp_") or f.endswith(".partial")]
        assert temp_files == []

    def test_file_manager_yaml_atomic(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test FileManager save uses atomic writes for YAML."""
        file_manager.save({"key": "value"}, "config", format="yaml")

        files = os.listdir(temp_dir)
        temp_files = [f for f in files if f.startswith(".tmp_") or f.endswith(".partial")]
        assert temp_files == []

    def test_file_manager_toml_atomic(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test FileManager save uses atomic writes for TOML."""
        file_manager.save({"key": "value"}, "config", format="toml")

        files = os.listdir(temp_dir)
        temp_files = [f for f in files if f.startswith(".tmp_") or f.endswith(".partial")]
        assert temp_files == []


class TestAtomicWriteConcurrency:
    """Test atomic writes under concurrent access."""

    def test_concurrent_writes_to_different_files(self, temp_dir: str) -> None:
        """Test concurrent writes to different files don't interfere."""
        results = []
        errors = []

        def write_file(name: str, data: dict) -> None:
            try:
                path = os.path.join(temp_dir, f"{name}.json")
                JsonHandler.save(data, path)
                loaded = JsonHandler.load(path)
                results.append((name, loaded))
            except Exception as e:
                errors.append((name, e))

        threads = []
        for i in range(10):
            t = threading.Thread(target=write_file, args=(f"file_{i}", {"id": i}))
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        assert len(errors) == 0
        assert len(results) == 10

        # Verify all files have correct data
        for name, data in results:
            file_id = int(name.split("_")[1])
            assert data == {"id": file_id}

    def test_sequential_overwrites_preserve_integrity(self, temp_dir: str) -> None:
        """Test sequential overwrites maintain data integrity."""
        path = os.path.join(temp_dir, "counter.json")

        for i in range(100):
            JsonHandler.save({"count": i}, path)
            loaded = JsonHandler.load(path)
            assert loaded == {"count": i}


class TestAtomicWriteEdgeCases:
    """Test atomic write edge cases."""

    def test_write_empty_file_json(self, temp_dir: str) -> None:
        """Test atomic write of empty JSON structures."""
        path = os.path.join(temp_dir, "empty.json")
        JsonHandler.save({}, path)

        assert os.path.exists(path)
        assert JsonHandler.load(path) == {}

    def test_write_empty_file_yaml(self, temp_dir: str) -> None:
        """Test atomic write of empty YAML structures."""
        path = os.path.join(temp_dir, "empty.yaml")
        YamlHandler.save({}, path)

        assert os.path.exists(path)
        # YAML may return None for empty dict
        loaded = YamlHandler.load(path)
        assert loaded == {} or loaded is None

    def test_write_empty_text(self, temp_dir: str) -> None:
        """Test atomic write of empty text."""
        path = os.path.join(temp_dir, "empty.txt")
        TextHandler.save("", path)

        assert os.path.exists(path)
        assert TextHandler.load(path) == ""

    def test_write_large_file(self, temp_dir: str) -> None:
        """Test atomic write of large data."""
        path = os.path.join(temp_dir, "large.json")
        large_data = {"items": list(range(10000))}

        JsonHandler.save(large_data, path)

        # Verify no temp files
        files = os.listdir(temp_dir)
        temp_files = [f for f in files if f.startswith(".tmp_")]
        assert temp_files == []

        loaded = JsonHandler.load(path)
        assert loaded == large_data

    def test_write_unicode_content(self, temp_dir: str) -> None:
        """Test atomic write with unicode content."""
        path = os.path.join(temp_dir, "unicode.json")
        data = {"chinese": "中文", "emoji": "😀", "mixed": "Hello 世界"}

        JsonHandler.save(data, path)

        loaded = JsonHandler.load(path)
        assert loaded == data


class TestJsonlAtomicWrite:
    """Test atomic writes for JSONL format."""

    def test_jsonl_atomic_write(self, temp_dir: str) -> None:
        """Test JSONL atomic write."""
        path = os.path.join(temp_dir, "records.jsonl")
        data = [{"id": 1, "name": "Alice"}, {"id": 2, "name": "Bob"}]

        JsonlHandler.save(data, path)

        assert os.path.exists(path)

        # No temp files
        files = os.listdir(temp_dir)
        temp_files = [f for f in files if f.startswith(".tmp_")]
        assert temp_files == []

        loaded = JsonlHandler.load(path)
        assert loaded == data

    def test_jsonl_overwrite_atomic(self, temp_dir: str) -> None:
        """Test JSONL overwrite is atomic."""
        path = os.path.join(temp_dir, "records.jsonl")

        JsonlHandler.save([{"v": 1}], path)
        assert JsonlHandler.load(path) == [{"v": 1}]

        JsonlHandler.save([{"v": 2}], path)
        assert JsonlHandler.load(path) == [{"v": 2}]

    def test_jsonl_empty_list(self, temp_dir: str) -> None:
        """Test JSONL atomic write with empty list."""
        path = os.path.join(temp_dir, "empty.jsonl")

        JsonlHandler.save([], path)

        assert os.path.exists(path)
        loaded = JsonlHandler.load(path)
        assert loaded == []


class TestCsvAtomicWrite:
    """Test atomic writes for CSV format."""

    def test_csv_atomic_write(self, temp_dir: str) -> None:
        """Test CSV atomic write."""
        path = os.path.join(temp_dir, "numbers.csv")
        data = [1, 2, 3, 4, 5]

        CsvHandler.save(data, path)

        assert os.path.exists(path)

        # No temp files
        files = os.listdir(temp_dir)
        temp_files = [f for f in files if f.startswith(".tmp_")]
        assert temp_files == []

        loaded = CsvHandler.load(path)
        assert loaded == data

    def test_csv_overwrite_atomic(self, temp_dir: str) -> None:
        """Test CSV overwrite is atomic."""
        path = os.path.join(temp_dir, "numbers.csv")

        CsvHandler.save([1, 2], path)
        assert CsvHandler.load(path) == [1, 2]

        CsvHandler.save([3, 4, 5], path)
        assert CsvHandler.load(path) == [3, 4, 5]
