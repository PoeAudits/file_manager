"""Tests for Pickle format handler."""

import os
import pickle
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest

from file_management import FileManager
from file_management.formats.pickle_handler import PickleHandler


# Module-level classes for pickle tests (can't pickle local classes)
@dataclass
class PersonData:
    """Test dataclass for pickle tests."""

    name: str
    age: int


@dataclass
class AddressData:
    """Test address dataclass."""

    street: str
    city: str


@dataclass
class PersonWithAddress:
    """Test nested dataclass."""

    name: str
    address: AddressData


class PointClass:
    """Test custom class."""

    def __init__(self, x: float, y: float) -> None:
        self.x = x
        self.y = y

    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, PointClass):
            return False
        return self.x == other.x and self.y == other.y


@pytest.fixture
def temp_dir():
    """Create a temporary directory for testing."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield tmp_dir


@pytest.fixture
def file_manager(temp_dir: str) -> FileManager:
    """Create a FileManager instance with temporary directory."""
    return FileManager(base_dir=temp_dir)


class TestPickleHandlerBasics:
    """Test basic Pickle handler functionality."""

    def test_pickle_handler_extensions(self) -> None:
        """Test that Pickle handler has correct extensions."""
        assert "pkl" in PickleHandler.extensions
        assert "pickle" in PickleHandler.extensions

    def test_pickle_handler_can_handle_anything(self) -> None:
        """Test that Pickle handler can handle any data type."""
        assert PickleHandler.can_handle({"key": "value"}) is True
        assert PickleHandler.can_handle([1, 2, 3]) is True
        assert PickleHandler.can_handle("string") is True
        assert PickleHandler.can_handle(42) is True
        assert PickleHandler.can_handle(None) is True
        assert PickleHandler.can_handle(object()) is True

    def test_pickle_handler_get_path(self, temp_dir: str) -> None:
        """Test Pickle handler path generation."""
        path = PickleHandler.get_path("data", temp_dir)
        assert path == os.path.join(temp_dir, "data.pkl")

    def test_pickle_handler_get_path_with_ext(self, temp_dir: str) -> None:
        """Test Pickle handler path generation with explicit extension."""
        path = PickleHandler.get_path("data", temp_dir, ext="pickle")
        assert path == os.path.join(temp_dir, "data.pickle")

    def test_pickle_requires_no_optional_deps(self) -> None:
        """Test that Pickle handler requires no optional dependencies."""
        assert PickleHandler.requires_optional is False


class TestPickleSaveLoad:
    """Test Pickle save and load operations."""

    def test_save_and_load_dict(self, temp_dir: str) -> None:
        """Test saving and loading a dictionary."""
        data = {"name": "Alice", "age": 30}
        path = os.path.join(temp_dir, "test.pkl")

        PickleHandler.save(data, path)
        loaded = PickleHandler.load(path)

        assert loaded == data

    def test_save_and_load_list(self, temp_dir: str) -> None:
        """Test saving and loading a list."""
        data = [1, 2, 3, 4, 5]
        path = os.path.join(temp_dir, "list.pkl")

        PickleHandler.save(data, path)
        loaded = PickleHandler.load(path)

        assert loaded == data

    def test_save_and_load_string(self, temp_dir: str) -> None:
        """Test saving and loading a string."""
        data = "Hello, World!"
        path = os.path.join(temp_dir, "string.pkl")

        PickleHandler.save(data, path)
        loaded = PickleHandler.load(path)

        assert loaded == data

    def test_save_and_load_integer(self, temp_dir: str) -> None:
        """Test saving and loading an integer."""
        data = 42
        path = os.path.join(temp_dir, "int.pkl")

        PickleHandler.save(data, path)
        loaded = PickleHandler.load(path)

        assert loaded == data

    def test_save_and_load_none(self, temp_dir: str) -> None:
        """Test saving and loading None."""
        data = None
        path = os.path.join(temp_dir, "none.pkl")

        PickleHandler.save(data, path)
        loaded = PickleHandler.load(path)

        assert loaded is None


class TestPickleComplexTypes:
    """Test Pickle with complex Python types."""

    def test_save_and_load_set(self, temp_dir: str) -> None:
        """Test saving and loading a set."""
        data = {1, 2, 3, 4, 5}
        path = os.path.join(temp_dir, "set.pkl")

        PickleHandler.save(data, path)
        loaded = PickleHandler.load(path)

        assert loaded == data
        assert isinstance(loaded, set)

    def test_save_and_load_tuple(self, temp_dir: str) -> None:
        """Test saving and loading a tuple."""
        data = (1, 2, 3, "four", 5.0)
        path = os.path.join(temp_dir, "tuple.pkl")

        PickleHandler.save(data, path)
        loaded = PickleHandler.load(path)

        assert loaded == data
        assert isinstance(loaded, tuple)

    def test_save_and_load_frozenset(self, temp_dir: str) -> None:
        """Test saving and loading a frozenset."""
        data = frozenset([1, 2, 3])
        path = os.path.join(temp_dir, "frozenset.pkl")

        PickleHandler.save(data, path)
        loaded = PickleHandler.load(path)

        assert loaded == data
        assert isinstance(loaded, frozenset)

    def test_save_and_load_bytes(self, temp_dir: str) -> None:
        """Test saving and loading bytes."""
        data = b"binary data \x00\x01\x02"
        path = os.path.join(temp_dir, "bytes.pkl")

        PickleHandler.save(data, path)
        loaded = PickleHandler.load(path)

        assert loaded == data
        assert isinstance(loaded, bytes)

    def test_save_and_load_bytearray(self, temp_dir: str) -> None:
        """Test saving and loading bytearray."""
        data = bytearray(b"mutable bytes")
        path = os.path.join(temp_dir, "bytearray.pkl")

        PickleHandler.save(data, path)
        loaded = PickleHandler.load(path)

        assert loaded == data
        assert isinstance(loaded, bytearray)


class TestPickleCustomClasses:
    """Test Pickle with custom classes and dataclasses."""

    def test_save_and_load_dataclass(self, temp_dir: str) -> None:
        """Test saving and loading a dataclass instance."""
        data = PersonData(name="Alice", age=30)
        path = os.path.join(temp_dir, "person.pkl")

        PickleHandler.save(data, path)
        loaded = PickleHandler.load(path)

        assert loaded.name == "Alice"
        assert loaded.age == 30
        assert isinstance(loaded, PersonData)

    def test_save_and_load_custom_class(self, temp_dir: str) -> None:
        """Test saving and loading a custom class instance."""
        data = PointClass(3.0, 4.0)
        path = os.path.join(temp_dir, "point.pkl")

        PickleHandler.save(data, path)
        loaded = PickleHandler.load(path)

        assert loaded.x == 3.0
        assert loaded.y == 4.0
        assert isinstance(loaded, PointClass)

    def test_save_and_load_nested_custom_classes(self, temp_dir: str) -> None:
        """Test saving and loading nested custom class instances."""
        data = PersonWithAddress(
            name="Alice", address=AddressData(street="123 Main St", city="Boston")
        )
        path = os.path.join(temp_dir, "nested.pkl")

        PickleHandler.save(data, path)
        loaded = PickleHandler.load(path)

        assert loaded.name == "Alice"
        assert loaded.address.street == "123 Main St"
        assert loaded.address.city == "Boston"


class TestPickleWithFileManager:
    """Test Pickle integration with FileManager."""

    def test_pickle_fallback_for_unknown_types(
        self, file_manager: FileManager, temp_dir: str
    ) -> None:
        """Test that FileManager uses pickle for unknown types."""
        data = PersonData(name="Test", age=25)
        file_manager.save(data, "custom")

        # Should save as pickle
        pkl_path = os.path.join(temp_dir, "custom.pkl")
        assert os.path.exists(pkl_path)

    def test_load_pickle_with_explicit_type(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test loading pickle with explicit data_type."""
        data = {"complex": {"nested": [1, 2, 3]}}
        pkl_path = os.path.join(temp_dir, "data.pkl")

        with open(pkl_path, "wb") as f:
            pickle.dump(data, f)

        loaded = file_manager.load("data", data_type="pickle")
        assert loaded == data

    def test_load_pickle_with_pkl_type(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test loading pickle with 'pkl' data_type."""
        data = [1, 2, 3]
        pkl_path = os.path.join(temp_dir, "data.pkl")

        with open(pkl_path, "wb") as f:
            pickle.dump(data, f)

        loaded = file_manager.load("data", data_type="pkl")
        assert loaded == data

    def test_pickle_preserves_complex_lists(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test that complex lists are saved as pickle."""
        # List containing non-primitive types
        data = [[1, 2], [3, 4], {"nested": True}]
        file_manager.save(data, "complex_list")

        # Complex lists should be saved as pickle
        pkl_path = os.path.join(temp_dir, "complex_list.pkl")
        assert os.path.exists(pkl_path)


class TestPickleSpecialCases:
    """Test Pickle special cases and edge cases."""

    def test_empty_containers(self, temp_dir: str) -> None:
        """Test saving empty containers."""
        path = os.path.join(temp_dir, "empty.pkl")

        # Empty dict
        PickleHandler.save({}, path)
        assert PickleHandler.load(path) == {}

        # Empty list
        PickleHandler.save([], path)
        assert PickleHandler.load(path) == []

        # Empty set
        PickleHandler.save(set(), path)
        assert PickleHandler.load(path) == set()

    def test_deeply_nested_structure(self, temp_dir: str) -> None:
        """Test deeply nested structure."""
        data = {"l1": {"l2": {"l3": {"l4": {"l5": {"value": 42}}}}}}
        path = os.path.join(temp_dir, "deep.pkl")

        PickleHandler.save(data, path)
        loaded = PickleHandler.load(path)

        assert loaded == data
        assert loaded["l1"]["l2"]["l3"]["l4"]["l5"]["value"] == 42

    def test_large_data(self, temp_dir: str) -> None:
        """Test saving and loading large data."""
        data = list(range(100000))
        path = os.path.join(temp_dir, "large.pkl")

        PickleHandler.save(data, path)
        loaded = PickleHandler.load(path)

        assert loaded == data
        assert len(loaded) == 100000

    def test_mixed_types_in_list(self, temp_dir: str) -> None:
        """Test list with mixed types."""
        data = [1, "two", 3.0, None, True, [1, 2], {"key": "value"}]
        path = os.path.join(temp_dir, "mixed.pkl")

        PickleHandler.save(data, path)
        loaded = PickleHandler.load(path)

        assert loaded == data

    def test_circular_reference_in_dict(self, temp_dir: str) -> None:
        """Test pickle handles circular references."""
        data: dict = {"key": "value"}
        data["self"] = data  # Circular reference
        path = os.path.join(temp_dir, "circular.pkl")

        PickleHandler.save(data, path)
        loaded = PickleHandler.load(path)

        assert loaded["key"] == "value"
        assert loaded["self"] is loaded  # Same object

    def test_lambda_cannot_be_pickled(self, temp_dir: str) -> None:
        """Test that lambda functions cannot be pickled."""
        path = os.path.join(temp_dir, "lambda.pkl")

        with pytest.raises(Exception):  # pickle.PicklingError or AttributeError
            PickleHandler.save(lambda x: x + 1, path)


class TestPickleDataIntegrity:
    """Test Pickle data integrity."""

    def test_float_precision(self, temp_dir: str) -> None:
        """Test that float precision is preserved."""
        data = {"pi": 3.141592653589793, "e": 2.718281828459045}
        path = os.path.join(temp_dir, "floats.pkl")

        PickleHandler.save(data, path)
        loaded = PickleHandler.load(path)

        assert loaded["pi"] == 3.141592653589793
        assert loaded["e"] == 2.718281828459045

    def test_unicode_strings(self, temp_dir: str) -> None:
        """Test unicode string handling."""
        data = {"chinese": "中文", "emoji": "😀🎉", "mixed": "Hello 世界"}
        path = os.path.join(temp_dir, "unicode.pkl")

        PickleHandler.save(data, path)
        loaded = PickleHandler.load(path)

        assert loaded == data

    def test_boolean_types(self, temp_dir: str) -> None:
        """Test boolean type preservation."""
        data = {"true": True, "false": False}
        path = os.path.join(temp_dir, "bool.pkl")

        PickleHandler.save(data, path)
        loaded = PickleHandler.load(path)

        assert loaded["true"] is True
        assert loaded["false"] is False
        assert type(loaded["true"]) is bool  # Not int
        assert type(loaded["false"]) is bool


class TestPickleFileExists:
    """Test pickle file existence and path handling."""

    def test_exists_with_pkl_extension(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test file existence check for .pkl files."""
        file_manager.save(PersonData(name="Test", age=42), "test_data")

        assert file_manager.exists("test_data") is True

    def test_get_path_for_pickle(self, file_manager: FileManager, temp_dir: str) -> None:
        """Test get_path for pickle files."""
        data = {"key": "value"}
        pkl_path = os.path.join(temp_dir, "data.pkl")

        with open(pkl_path, "wb") as f:
            pickle.dump(data, f)

        path = file_manager.get_path("data")
        assert path is not None
        assert path.endswith(".pkl")
