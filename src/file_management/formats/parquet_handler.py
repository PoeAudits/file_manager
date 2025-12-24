"""Parquet format handler for DataFrames."""

from typing import Any

from .base import FormatHandler
from .._compat import (
    is_pandas_available,
    is_pyarrow_available,
    get_pandas,
    get_pyarrow,
    is_pandas_dataframe,
)


class ParquetHandler(FormatHandler):
    """Handler for Parquet files (pandas DataFrames)."""

    extensions = ["parquet"]
    requires_optional = True

    @classmethod
    def can_handle(cls, data: Any) -> bool:
        """Parquet handler can handle pandas DataFrames."""
        return is_pandas_dataframe(data)

    @classmethod
    def is_available(cls) -> bool:
        """Check if Parquet support is available."""
        return is_pandas_available() and is_pyarrow_available()

    @classmethod
    def save(cls, data: Any, path: str) -> None:
        """Save DataFrame as Parquet."""
        # Ensure dependencies are available (will raise helpful error if not)
        get_pandas()
        get_pyarrow()

        def write(p: str) -> None:
            data.to_parquet(p, index=False)

        cls.atomic_write(path, write)

    @classmethod
    def load(cls, path: str) -> Any:
        """Load Parquet file as DataFrame."""
        pd = get_pandas()
        get_pyarrow()  # Ensure pyarrow is available
        return pd.read_parquet(path)
