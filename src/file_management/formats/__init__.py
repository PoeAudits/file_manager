"""
Format handlers for different file types.

This module provides a registry of format handlers that can be extended
to support additional file formats.
"""

from .base import FormatHandler, FormatRegistry
from .json_handler import JsonHandler, JsonlHandler
from .text_handler import TextHandler
from .csv_handler import CsvHandler
from .pickle_handler import PickleHandler
from .yaml_handler import YamlHandler
from .toml_handler import TomlHandler
from .parquet_handler import ParquetHandler
from .dataset_handler import DatasetHandler

__all__ = [
    "FormatHandler",
    "FormatRegistry",
    "JsonHandler",
    "JsonlHandler",
    "TextHandler",
    "CsvHandler",
    "PickleHandler",
    "YamlHandler",
    "TomlHandler",
    "ParquetHandler",
    "DatasetHandler",
]
