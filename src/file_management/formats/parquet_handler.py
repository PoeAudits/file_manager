"""Parquet format handler for DataFrames."""

from typing import Any, Callable
import os
import tempfile
import shutil

from .._compat import (
    is_pandas_available,
    is_pyarrow_available,
    get_pandas,
    get_pyarrow,
    is_pandas_dataframe,
)


class ParquetHandler:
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
    def get_path(cls, filename: str, dir_path: str, ext: str | None = None) -> str:
        """Get the full path for a file."""
        extension = ext or cls.extensions[0]
        return os.path.join(dir_path, f"{filename}.{extension}")

    @classmethod
    def atomic_write(cls, path: str, write_func: Callable[[str], None]) -> None:
        """
        Write to a temp file, then atomically rename to target path.

        This prevents corrupt files from partial writes.

        Args:
            path: Target file path
            write_func: Function that takes a path and writes to it
        """
        dir_path = os.path.dirname(path) or "."
        os.makedirs(dir_path, exist_ok=True)

        fd, tmp_path = tempfile.mkstemp(dir=dir_path, prefix=".tmp_", suffix=".partial")
        try:
            os.close(fd)
            write_func(tmp_path)
            shutil.move(tmp_path, path)
        except Exception:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            raise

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
