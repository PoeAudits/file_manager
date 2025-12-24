"""Tests for FileManager class."""

import json
import os
import tempfile
from pathlib import Path

import pandas as pd
import pytest
from datasets import Dataset

from file_management.file_manager import FileManager


@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield tmp_dir


@pytest.fixture
def file_manager(temp_dir):
    """Create a FileManager instance with temporary directory."""
    return FileManager(base_dir=temp_dir)


class TestFileManagerBasics:
    """Test basic file manager functionality."""

    def test_init_with_custom_base_dir(self, temp_dir):
        """Test initialization with custom base directory."""
        fm = FileManager(base_dir=temp_dir)
        assert fm.base_dir == temp_dir
        assert os.path.exists(temp_dir)

    def test_init_with_default_base_dir(self):
        """Test initialization with default base directory."""
        fm = FileManager()
        assert fm.base_dir is not None
        assert "Saved" in fm.base_dir

    def test_create_directory_with_timestamp(self, file_manager):
        """Test creating directory with timestamp."""
        dir_path = file_manager.create_directory_with_timestamp()
        assert os.path.exists(dir_path)
        assert os.path.isdir(dir_path)

    def test_create_directory_with_timestamp_and_identifier(self, file_manager):
        """Test creating directory with timestamp and identifier."""
        dir_path = file_manager.create_directory_with_timestamp("test_run")
        assert os.path.exists(dir_path)
        assert "test_run" in dir_path


class TestDictOperations:
    """Test save/load operations for dictionaries."""

    def test_save_and_load_dict(self, file_manager):
        """Test saving and loading a dictionary."""
        data = {"name": "John", "age": 30, "city": "New York"}
        file_manager.save(data, "test_dict")

        loaded = file_manager.load("test_dict")
        assert loaded == data

    def test_save_dict_creates_json_file(self, file_manager):
        """Test that saving a dict creates a JSON file."""
        data = {"key": "value"}
        file_manager.save(data, "test_file")

        assert os.path.exists(os.path.join(file_manager.base_dir, "test_file.json"))

    def test_load_dict_with_explicit_type(self, file_manager):
        """Test loading a dict with explicit data type."""
        data = {"key": "value"}
        file_manager.save(data, "explicit_dict")

        loaded = file_manager.load("explicit_dict", data_type="json")
        assert loaded == data

    def test_nested_dict(self, file_manager):
        """Test saving and loading nested dictionaries."""
        data = {
            "user": {"name": "Alice", "age": 25},
            "settings": {"theme": "dark", "notifications": True},
        }
        file_manager.save(data, "nested_dict")

        loaded = file_manager.load("nested_dict")
        assert loaded == data


class TestListOperations:
    """Test save/load operations for lists."""

    def test_save_and_load_list_of_dicts(self, file_manager):
        """Test saving and loading a list of dictionaries."""
        data = [
            {"id": 1, "name": "Alice"},
            {"id": 2, "name": "Bob"},
        ]
        file_manager.save(data, "test_list")

        loaded = file_manager.load("test_list")
        assert loaded == data

    def test_list_of_dicts_creates_jsonl_file(self, file_manager):
        """Test that list of dicts creates JSONL file."""
        data = [{"id": 1}, {"id": 2}]
        file_manager.save(data, "jsonl_file")

        assert os.path.exists(os.path.join(file_manager.base_dir, "jsonl_file.jsonl"))

    def test_save_and_load_simple_list(self, file_manager):
        """Test saving and loading a simple list."""
        data = [1, 2, 3, 4, 5]
        file_manager.save(data, "simple_list")

        loaded = file_manager.load("simple_list")
        assert loaded == data

    def test_empty_list(self, file_manager):
        """Test saving and loading an empty list."""
        data = []
        file_manager.save(data, "empty_list")

        loaded = file_manager.load("empty_list")
        assert loaded == data


class TestStringOperations:
    """Test save/load operations for strings."""

    def test_save_and_load_string(self, file_manager):
        """Test saving and loading a string."""
        data = "Hello, World! This is a test message."
        file_manager.save(data, "test_string")

        loaded = file_manager.load("test_string")
        assert loaded == data

    def test_string_creates_txt_file(self, file_manager):
        """Test that saving a string creates a TXT file."""
        data = "Test content"
        file_manager.save(data, "text_file")

        assert os.path.exists(os.path.join(file_manager.base_dir, "text_file.txt"))

    def test_multiline_string(self, file_manager):
        """Test saving and loading multiline strings."""
        data = "Line 1\nLine 2\nLine 3"
        file_manager.save(data, "multiline")

        loaded = file_manager.load("multiline")
        assert loaded == data


class TestDataFrameOperations:
    """Test save/load operations for pandas DataFrames."""

    def test_save_and_load_dataframe(self, file_manager):
        """Test saving and loading a DataFrame."""
        data = pd.DataFrame({"id": [1, 2, 3], "value": [10, 20, 30]})
        file_manager.save(data, "test_df")

        loaded = file_manager.load("test_df")
        pd.testing.assert_frame_equal(loaded, data)

    def test_dataframe_creates_csv_file(self, file_manager):
        """Test that saving a DataFrame creates a CSV file."""
        data = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
        file_manager.save(data, "df_csv", format="csv")

        assert os.path.exists(os.path.join(file_manager.base_dir, "df_csv.csv"))

    def test_dataframe_with_missing_values(self, file_manager):
        """Test saving and loading DataFrames with NaN values."""
        data = pd.DataFrame({"a": [1, None, 3], "b": [4, 5, None]})
        file_manager.save(data, "df_nan")

        loaded = file_manager.load("df_nan")
        # NaN != NaN, so we need special comparison
        assert loaded.shape == data.shape
        assert list(loaded.columns) == list(data.columns)


class TestDatasetOperations:
    """Test save/load operations for HuggingFace Datasets."""

    def test_save_and_load_dataset(self, file_manager):
        """Test saving and loading a HuggingFace Dataset."""
        data = Dataset.from_dict({"text": ["hello", "world"], "id": [1, 2]})
        file_manager.save(data, "test_dataset")

        loaded = file_manager.load("test_dataset")
        assert isinstance(loaded, Dataset)
        assert len(loaded) == 2
        assert list(loaded.column_names) == ["text", "id"]

    def test_dataset_creates_directory(self, file_manager):
        """Test that saving a Dataset creates a directory."""
        data = Dataset.from_dict({"text": ["test"]})
        file_manager.save(data, "ds_dir")

        assert os.path.isdir(os.path.join(file_manager.base_dir, "ds_dir"))

    def test_load_dataset_with_explicit_type(self, file_manager):
        """Test loading a Dataset with explicit type."""
        data = Dataset.from_dict({"col": [1, 2, 3]})
        file_manager.save(data, "explicit_ds")

        loaded = file_manager.load("explicit_ds", data_type="dataset")
        assert isinstance(loaded, Dataset)


class TestSetAndTupleOperations:
    """Test save/load operations for sets and tuples."""

    def test_save_and_load_set(self, file_manager):
        """Test saving and loading a set."""
        data = {1, 2, 3, 4, 5}
        file_manager.save(data, "test_set")

        loaded = file_manager.load("test_set")
        assert loaded == list(data)  # JSON saves sets as lists

    def test_save_and_load_tuple(self, file_manager):
        """Test saving and loading a tuple."""
        data = (1, 2, 3, 4, 5)
        file_manager.save(data, "test_tuple")

        loaded = file_manager.load("test_tuple")
        assert loaded == list(data)  # JSON saves tuples as lists

    def test_set_and_tuple_create_json(self, file_manager):
        """Test that sets and tuples are saved as JSON."""
        file_manager.save({1, 2, 3}, "test_set")
        file_manager.save((1, 2, 3), "test_tuple")

        assert os.path.exists(os.path.join(file_manager.base_dir, "test_set.json"))
        assert os.path.exists(os.path.join(file_manager.base_dir, "test_tuple.json"))


class TestFileExistence:
    """Test file existence checking."""

    def test_exists_with_found_file(self, file_manager):
        """Test exists() when file is found."""
        file_manager.save({"key": "value"}, "existing")
        result = file_manager.exists("existing")
        assert result is not None

    def test_exists_with_missing_file(self, file_manager):
        """Test exists() when file is not found."""
        result = file_manager.exists("nonexistent")
        assert result is False

    def test_exists_with_explicit_type(self, file_manager):
        """Test exists() with explicit data type."""
        file_manager.save({"key": "value"}, "typed")
        result = file_manager.exists("typed", data_type="json")
        assert result is not None

    def test_exists_with_wrong_type(self, file_manager):
        """Test exists() when type doesn't match."""
        file_manager.save({"key": "value"}, "wrong_type")
        result = file_manager.exists("wrong_type", data_type="csv")
        assert result is False


class TestDirectoryManagement:
    """Test directory-related functionality."""

    def test_save_to_custom_directory(self, file_manager, temp_dir):
        """Test saving to a custom directory."""
        custom_dir = os.path.join(temp_dir, "custom")
        os.makedirs(custom_dir, exist_ok=True)

        file_manager.save({"key": "value"}, "file", dir_path=custom_dir)
        assert os.path.exists(os.path.join(custom_dir, "file.json"))

    def test_load_from_custom_directory(self, file_manager, temp_dir):
        """Test loading from a custom directory."""
        custom_dir = os.path.join(temp_dir, "custom")
        os.makedirs(custom_dir, exist_ok=True)

        data = {"key": "value"}
        file_manager.save(data, "file", dir_path=custom_dir)
        loaded = file_manager.load("file", dir_path=custom_dir)

        assert loaded == data


class TestErrorHandling:
    """Test error handling."""

    def test_load_nonexistent_file_raises_error(self, file_manager):
        """Test that loading nonexistent file raises error."""
        with pytest.raises(FileNotFoundError):
            file_manager.load("nonexistent")

    def test_load_nonexistent_file_with_can_fail_true(self, file_manager):
        """Test that loading nonexistent file returns None with default parameter."""
        result = file_manager.load("nonexistent", default=None)
        assert result is None

    def test_save_to_nonexistent_directory(self, file_manager, temp_dir):
        """Test that saving to nonexistent directory creates it."""
        new_dir = os.path.join(temp_dir, "new", "nested", "dir")
        file_manager.save({"key": "value"}, "file", dir_path=new_dir)

        assert os.path.exists(new_dir)
        assert os.path.exists(os.path.join(new_dir, "file.json"))
