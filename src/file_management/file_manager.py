"""
FileManager - A unified interface for saving and loading data in various formats.

Supports core formats (JSON, JSONL, text, CSV, pickle) without additional dependencies.
Optional formats (Parquet, YAML, TOML, HuggingFace Datasets) require installing extras.
"""

import os
import datetime
import logging
from typing import Any, Optional
from functools import singledispatchmethod

from .formats.json_handler import JsonHandler, JsonlHandler
from .formats.text_handler import TextHandler
from .formats.csv_handler import CsvHandler
from .formats.pickle_handler import PickleHandler
from .formats.yaml_handler import YamlHandler
from .formats.toml_handler import TomlHandler
from .formats.parquet_handler import ParquetHandler
from .formats.dataset_handler import DatasetHandler
from ._compat import (
    is_pandas_dataframe,
    is_hf_dataset,
)

logger = logging.getLogger(__name__)

# Sentinel value for missing default parameter
_MISSING = object()

# Extension to handler mapping for loading
_EXTENSION_HANDLERS = {
    ".json": JsonHandler,
    ".jsonl": JsonlHandler,
    ".txt": TextHandler,
    ".csv": CsvHandler,
    ".pkl": PickleHandler,
    ".pickle": PickleHandler,
    ".yaml": YamlHandler,
    ".yml": YamlHandler,
    ".toml": TomlHandler,
    ".parquet": ParquetHandler,
}

# Data type string to handler mapping
_TYPE_HANDLERS = {
    "json": JsonHandler,
    "jsonl": JsonlHandler,
    "text": TextHandler,
    "txt": TextHandler,
    "csv": CsvHandler,
    "pickle": PickleHandler,
    "pkl": PickleHandler,
    "yaml": YamlHandler,
    "yml": YamlHandler,
    "toml": TomlHandler,
    "parquet": ParquetHandler,
    "dataset": DatasetHandler,
    "dataframe": ParquetHandler,  # Default format for DataFrames is now Parquet
}


class FileManager:
    """
    Unified file management with automatic format detection and type-based dispatch.

    Core formats (no extra dependencies):
        - JSON (.json) - dictionaries
        - JSONL (.jsonl) - lists of dictionaries
        - Text (.txt) - strings
        - CSV (.csv) - simple lists
        - Pickle (.pkl) - any Python object

    Optional formats (require extras):
        - Parquet (.parquet) - pandas DataFrames [pip install file-management[pandas,parquet]]
        - YAML (.yaml) - dictionaries [pip install file-management[yaml]]
        - TOML (.toml) - dictionaries [pip install file-management[toml]]
        - Dataset - HuggingFace Datasets [pip install file-management[datasets]]

    Example:
        >>> fm = FileManager("/path/to/storage")
        >>> fm.save({"key": "value"}, "config")  # Saves as config.json
        >>> fm.save([{"a": 1}, {"a": 2}], "records")  # Saves as records.jsonl
        >>> data = fm.load("config")  # Auto-detects format
    """

    def __init__(self, base_dir: Optional[str] = None):
        """
        Initialize FileManager with a base directory.

        Args:
            base_dir: Base directory for file operations. If None, creates a "Saved"
                     directory in the current working directory.
        """
        if not base_dir:
            current_dir = os.getcwd()
            base_dir = os.path.join(current_dir, "Saved")
            os.makedirs(base_dir, exist_ok=True)

        self.base_dir = base_dir

    def create_directory_with_timestamp(self, identifier: Optional[str] = "") -> str:
        """
        Create directory with a timestamp including date, hour, and minute.

        Args:
            identifier: Optional suffix to append to the directory name.

        Returns:
            Path to the created directory.
        """
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M")
        if identifier:
            dir_path = os.path.join(self.base_dir, f"{timestamp}_{identifier}")
        else:
            dir_path = os.path.join(self.base_dir, timestamp)
        os.makedirs(dir_path, exist_ok=True)
        return dir_path

    def exists(
        self,
        filename: str,
        dir_path: Optional[str] = None,
        data_type: Optional[str] = None,
    ) -> bool:
        """
        Check if a file exists in the specified directory.

        Args:
            filename: Name of the file (without extension).
            dir_path: Directory to check. Defaults to base_dir.
            data_type: Specific format to check for (e.g., "json", "parquet").

        Returns:
            True if file exists, False otherwise.
        """
        return self.get_path(filename, dir_path, data_type) is not None

    def get_path(
        self,
        filename: str,
        dir_path: Optional[str] = None,
        data_type: Optional[str] = None,
    ) -> Optional[str]:
        """
        Get the full path to a file if it exists.

        Args:
            filename: Name of the file (without extension).
            dir_path: Directory to check. Defaults to base_dir.
            data_type: Specific format to check for (e.g., "json", "parquet").

        Returns:
            Full path to the file if it exists, None otherwise.
        """
        if not dir_path:
            dir_path = self.base_dir

        # Check for HuggingFace dataset (directory-based)
        if data_type == "dataset":
            ds_path = os.path.join(dir_path, filename)
            if os.path.isdir(ds_path) and os.path.exists(
                os.path.join(ds_path, "dataset_info.json")
            ):
                return ds_path
            return None

        # Check for specific type
        if data_type:
            handler = _TYPE_HANDLERS.get(data_type)
            if handler:
                ext = handler.extensions[0]
                file_path = os.path.join(dir_path, f"{filename}.{ext}")
                if os.path.exists(file_path):
                    return file_path
            return None

        # Auto-detect: check all supported extensions
        for ext in [".json", ".jsonl", ".txt", ".csv", ".pkl", ".parquet", ".yaml", ".toml"]:
            file_path = os.path.join(dir_path, f"{filename}{ext}")
            if os.path.exists(file_path):
                return file_path

        # Check for dataset directory
        ds_path = os.path.join(dir_path, filename)
        if os.path.isdir(ds_path) and os.path.exists(os.path.join(ds_path, "dataset_info.json")):
            return ds_path

        return None

    # ----------------------- SAVE -----------------------

    @singledispatchmethod
    def save(
        self,
        data: Any,
        filename: str,
        dir_path: Optional[str] = None,
        format: Optional[str] = None,
    ) -> str:
        """
        Save data to a file with automatic format detection.

        For core types (dict, list, str), format is auto-detected.
        For optional types (DataFrame, Dataset) or explicit format override,
        use the format parameter.

        Args:
            data: Data to save.
            filename: Name for the file (without extension).
            dir_path: Directory to save to. Defaults to base_dir.
            format: Explicit format override (e.g., "yaml", "parquet", "toml").

        Returns:
            Path to the saved file.
        """
        if not dir_path:
            dir_path = self.base_dir
        os.makedirs(dir_path, exist_ok=True)

        # Check for optional types that need explicit handling
        if is_pandas_dataframe(data):
            return self._save_dataframe(data, filename, dir_path, format)
        if is_hf_dataset(data):
            return self._save_dataset(data, filename, dir_path)

        # Fallback to pickle for unknown types
        path = PickleHandler.get_path(filename, dir_path)
        PickleHandler.save(data, path)
        logger.info(f"Saved {type(data).__name__} as pickle: {path}")
        return path

    @save.register
    def _(
        self,
        data: str,
        filename: str,
        dir_path: Optional[str] = None,
        format: Optional[str] = None,
    ) -> str:
        """Save string data as text file."""
        if not dir_path:
            dir_path = self.base_dir
        os.makedirs(dir_path, exist_ok=True)

        path = TextHandler.get_path(filename, dir_path)
        TextHandler.save(data, path)
        logger.info(f"Saved text: {path}")
        return path

    @save.register
    def _(
        self,
        data: dict,
        filename: str,
        dir_path: Optional[str] = None,
        format: Optional[str] = None,
    ) -> str:
        """Save dictionary data. Default JSON, supports YAML/TOML via format param."""
        if not dir_path:
            dir_path = self.base_dir
        os.makedirs(dir_path, exist_ok=True)

        # Handle explicit format override
        if format:
            handler = _TYPE_HANDLERS.get(format)
            if handler and handler in (YamlHandler, TomlHandler, JsonHandler):
                path = handler.get_path(filename, dir_path)
                handler.save(data, path)
                logger.info(f"Saved dict as {format.upper()}: {path}")
                return path

        # Default: JSON
        path = JsonHandler.get_path(filename, dir_path)
        JsonHandler.save(data, path)
        logger.info(f"Saved JSON: {path}")
        return path

    @save.register
    def _(
        self,
        data: list,
        filename: str,
        dir_path: Optional[str] = None,
        format: Optional[str] = None,
    ) -> str:
        """Save list data. Format depends on contents."""
        if not dir_path:
            dir_path = self.base_dir
        os.makedirs(dir_path, exist_ok=True)

        if not data:
            # Empty list -> JSON
            path = JsonHandler.get_path(filename, dir_path)
            JsonHandler.save(data, path)
            logger.info(f"Saved empty list as JSON: {path}")
            return path

        if JsonlHandler.can_handle(data):
            # List of dicts -> JSONL
            path = JsonlHandler.get_path(filename, dir_path)
            JsonlHandler.save(data, path)
            logger.info(f"Saved list of dicts as JSONL: {path}")
            return path

        if CsvHandler.can_handle(data):
            # List of primitives -> CSV
            path = CsvHandler.get_path(filename, dir_path)
            CsvHandler.save(data, path)
            logger.info(f"Saved list as CSV: {path}")
            return path

        # Complex list -> Pickle
        path = PickleHandler.get_path(filename, dir_path)
        PickleHandler.save(data, path)
        logger.info(f"Saved complex list as pickle: {path}")
        return path

    @save.register
    def _(
        self,
        data: set,
        filename: str,
        dir_path: Optional[str] = None,
        format: Optional[str] = None,
    ) -> str:
        """Save set as JSON list."""
        if not dir_path:
            dir_path = self.base_dir
        os.makedirs(dir_path, exist_ok=True)

        list_data = list(data)
        path = JsonHandler.get_path(filename, dir_path)
        JsonHandler.save(list_data, path)
        logger.info(f"Saved set as JSON: {path}")
        return path

    @save.register
    def _(
        self,
        data: tuple,
        filename: str,
        dir_path: Optional[str] = None,
        format: Optional[str] = None,
    ) -> str:
        """Save tuple as JSON list."""
        if not dir_path:
            dir_path = self.base_dir
        os.makedirs(dir_path, exist_ok=True)

        list_data = list(data)
        path = JsonHandler.get_path(filename, dir_path)
        JsonHandler.save(list_data, path)
        logger.info(f"Saved tuple as JSON: {path}")
        return path

    def _save_dataframe(
        self,
        data: Any,
        filename: str,
        dir_path: str,
        format: Optional[str] = None,
    ) -> str:
        """Save pandas DataFrame. Default Parquet, supports CSV via format param."""
        # Determine format (default is now Parquet)
        if format == "csv":
            path = os.path.join(dir_path, f"{filename}.csv")
            data.to_csv(path, index=False)
            logger.info(f"Saved DataFrame as CSV: {path}")
            return path

        # Default: Parquet
        path = ParquetHandler.get_path(filename, dir_path)
        ParquetHandler.save(data, path)
        logger.info(f"Saved DataFrame as Parquet: {path}")
        return path

    def _save_dataset(
        self,
        data: Any,
        filename: str,
        dir_path: str,
    ) -> str:
        """Save HuggingFace Dataset."""
        path = DatasetHandler.get_path(filename, dir_path)
        DatasetHandler.save(data, path)
        logger.info(f"Saved HuggingFace Dataset: {path}")
        return path

    # ----------------------- LOAD -----------------------

    def load(
        self,
        filename: str,
        dir_path: Optional[str] = None,
        data_type: Optional[str] = None,
        default: Any = _MISSING,
    ) -> Any:
        """
        Load data from a file with automatic format detection.

        Args:
            filename: Name of the file (without extension).
            dir_path: Directory to load from. Defaults to base_dir.
            data_type: Explicit format hint (e.g., "json", "dataset", "parquet").
            default: Value to return if file not found. If not provided,
                    raises FileNotFoundError.

        Returns:
            Loaded data.

        Raises:
            FileNotFoundError: If file not found and no default provided.
        """
        if not dir_path:
            dir_path = self.base_dir

        # Handle explicit data_type
        if data_type:
            return self._load_by_type(filename, dir_path, data_type, default)

        # Auto-detect format based on existing files
        for ext, handler in _EXTENSION_HANDLERS.items():
            path = os.path.join(dir_path, f"{filename}{ext}")
            if os.path.exists(path):
                return handler.load(path)

        # Check for dataset directory
        ds_path = os.path.join(dir_path, filename)
        if os.path.isdir(ds_path) and os.path.exists(os.path.join(ds_path, "dataset_info.json")):
            return DatasetHandler.load(ds_path)

        # Not found
        if default is not _MISSING:
            return default
        raise FileNotFoundError(f"No supported file found for '{filename}' in {dir_path}")

    def _load_by_type(
        self,
        filename: str,
        dir_path: str,
        data_type: str,
        default: Any = _MISSING,
    ) -> Any:
        """Load file with explicit type specification."""
        handler = _TYPE_HANDLERS.get(data_type)
        if not handler:
            raise ValueError(f"Unsupported data type: {data_type}")

        # Check if handler is available (for optional dependencies)
        if hasattr(handler, "is_available"):
            if not handler.is_available():
                raise ImportError(
                    f"Handler for {data_type} is not available. "
                    f"Install required dependencies to use this format."
                )

        # Special case for datasets (directory-based)
        if data_type == "dataset":
            ds_path = os.path.join(dir_path, filename)
            if os.path.isdir(ds_path) and os.path.exists(
                os.path.join(ds_path, "dataset_info.json")
            ):
                return DatasetHandler.load(ds_path)
            if default is not _MISSING:
                return default
            raise FileNotFoundError(f"Dataset not found: {ds_path}")

        # Regular file-based types
        ext = handler.extensions[0]
        path = os.path.join(dir_path, f"{filename}.{ext}")
        if os.path.exists(path):
            return handler.load(path)

        if default is not _MISSING:
            return default
        raise FileNotFoundError(f"File not found: {path}")

    # ----------------------- Convenience methods -----------------------

    def save_json(self, data: dict | list, filename: str, dir_path: Optional[str] = None) -> str:
        """Explicitly save as JSON."""
        if not dir_path:
            dir_path = self.base_dir
        os.makedirs(dir_path, exist_ok=True)
        path = JsonHandler.get_path(filename, dir_path)
        JsonHandler.save(data, path)
        return path

    def save_yaml(self, data: dict, filename: str, dir_path: Optional[str] = None) -> str:
        """Explicitly save as YAML (requires pyyaml)."""
        if not dir_path:
            dir_path = self.base_dir
        os.makedirs(dir_path, exist_ok=True)
        path = YamlHandler.get_path(filename, dir_path)
        YamlHandler.save(data, path)
        return path

    def save_toml(self, data: dict, filename: str, dir_path: Optional[str] = None) -> str:
        """Explicitly save as TOML (requires tomli-w)."""
        if not dir_path:
            dir_path = self.base_dir
        os.makedirs(dir_path, exist_ok=True)
        path = TomlHandler.get_path(filename, dir_path)
        TomlHandler.save(data, path)
        return path

    def save_parquet(self, data: Any, filename: str, dir_path: Optional[str] = None) -> str:
        """Explicitly save DataFrame as Parquet (requires pandas + pyarrow)."""
        if not dir_path:
            dir_path = self.base_dir
        os.makedirs(dir_path, exist_ok=True)
        path = ParquetHandler.get_path(filename, dir_path)
        ParquetHandler.save(data, path)
        return path
