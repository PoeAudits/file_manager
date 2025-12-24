"""
Compatibility module for optional dependencies.

This module provides lazy loading and availability checks for optional dependencies.
Each optional dependency is only imported when actually needed, and helpful error
messages are provided when a feature requires an uninstalled package.
"""

import sys
from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:
    import pandas as pd
    import pyarrow
    from datasets import Dataset
    import yaml
    import tomli
    import tomli_w

# Cached availability flags
_PANDAS_AVAILABLE: bool | None = None
_DATASETS_AVAILABLE: bool | None = None
_YAML_AVAILABLE: bool | None = None
_TOMLI_AVAILABLE: bool | None = None
_TOMLI_W_AVAILABLE: bool | None = None
_PYARROW_AVAILABLE: bool | None = None


class MissingDependencyError(ImportError):
    """Raised when an optional dependency is required but not installed."""

    def __init__(self, package: str, feature: str, extras_name: str | None = None):
        extras_hint = f"[{extras_name}]" if extras_name else ""
        message = (
            f"The '{package}' package is required for {feature}. "
            f"Install it with: pip install file-management{extras_hint} "
            f"or: pip install {package}"
        )
        super().__init__(message)
        self.package = package
        self.feature = feature


def is_pandas_available() -> bool:
    """Check if pandas is available."""
    global _PANDAS_AVAILABLE
    if _PANDAS_AVAILABLE is None:
        try:
            import pandas  # noqa: F401

            _PANDAS_AVAILABLE = True
        except ImportError:
            _PANDAS_AVAILABLE = False
    return _PANDAS_AVAILABLE


def is_datasets_available() -> bool:
    """Check if HuggingFace datasets is available."""
    global _DATASETS_AVAILABLE
    if _DATASETS_AVAILABLE is None:
        try:
            import datasets  # noqa: F401

            _DATASETS_AVAILABLE = True
        except ImportError:
            _DATASETS_AVAILABLE = False
    return _DATASETS_AVAILABLE


def is_yaml_available() -> bool:
    """Check if PyYAML is available."""
    global _YAML_AVAILABLE
    if _YAML_AVAILABLE is None:
        try:
            import yaml  # noqa: F401

            _YAML_AVAILABLE = True
        except ImportError:
            _YAML_AVAILABLE = False
    return _YAML_AVAILABLE


def is_tomli_available() -> bool:
    """Check if tomli (or tomllib for Python 3.11+) is available."""
    global _TOMLI_AVAILABLE
    if _TOMLI_AVAILABLE is None:
        if sys.version_info >= (3, 11):
            _TOMLI_AVAILABLE = True  # tomllib is built-in
        else:
            try:
                import tomli  # noqa: F401

                _TOMLI_AVAILABLE = True
            except ImportError:
                _TOMLI_AVAILABLE = False
    return _TOMLI_AVAILABLE


def is_tomli_w_available() -> bool:
    """Check if tomli_w is available for writing TOML."""
    global _TOMLI_W_AVAILABLE
    if _TOMLI_W_AVAILABLE is None:
        try:
            import tomli_w  # noqa: F401

            _TOMLI_W_AVAILABLE = True
        except ImportError:
            _TOMLI_W_AVAILABLE = False
    return _TOMLI_W_AVAILABLE


def is_pyarrow_available() -> bool:
    """Check if pyarrow is available for Parquet support."""
    global _PYARROW_AVAILABLE
    if _PYARROW_AVAILABLE is None:
        try:
            import pyarrow  # noqa: F401

            _PYARROW_AVAILABLE = True
        except ImportError:
            _PYARROW_AVAILABLE = False
    return _PYARROW_AVAILABLE


def get_pandas() -> Any:
    """Get pandas module, raising helpful error if not installed."""
    if not is_pandas_available():
        raise MissingDependencyError("pandas", "DataFrame operations", "pandas")
    import pandas

    return pandas


def get_datasets() -> Any:
    """Get datasets module, raising helpful error if not installed."""
    if not is_datasets_available():
        raise MissingDependencyError("datasets", "HuggingFace Dataset operations", "datasets")
    import datasets

    return datasets


def get_yaml() -> Any:
    """Get yaml module, raising helpful error if not installed."""
    if not is_yaml_available():
        raise MissingDependencyError("pyyaml", "YAML file operations", "yaml")
    import yaml

    return yaml


def get_tomli() -> Any:
    """Get tomli/tomllib module for reading TOML."""
    if not is_tomli_available():
        raise MissingDependencyError("tomli", "TOML file reading", "toml")
    if sys.version_info >= (3, 11):
        import tomllib

        return tomllib
    else:
        import tomli

        return tomli


def get_tomli_w() -> Any:
    """Get tomli_w module for writing TOML."""
    if not is_tomli_w_available():
        raise MissingDependencyError("tomli-w", "TOML file writing", "toml")
    import tomli_w

    return tomli_w


def get_pyarrow() -> Any:
    """Get pyarrow module, raising helpful error if not installed."""
    if not is_pyarrow_available():
        raise MissingDependencyError("pyarrow", "Parquet file operations", "parquet")
    import pyarrow

    return pyarrow


def is_pandas_dataframe(obj: Any) -> bool:
    """Check if object is a pandas DataFrame without importing pandas."""
    if not is_pandas_available():
        return False
    import pandas as pd

    return isinstance(obj, pd.DataFrame)


def is_hf_dataset(obj: Any) -> bool:
    """Check if object is a HuggingFace Dataset without importing datasets."""
    if not is_datasets_available():
        return False
    from datasets import Dataset

    return isinstance(obj, Dataset)
