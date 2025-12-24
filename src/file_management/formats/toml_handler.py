"""TOML format handler."""

from typing import Any, Callable
import os
import tempfile
import shutil

from .._compat import is_tomli_available, is_tomli_w_available, get_tomli, get_tomli_w


class TomlHandler:
    """Handler for TOML files."""

    extensions = ["toml"]
    requires_optional = True

    @classmethod
    def can_handle(cls, data: Any) -> bool:
        """TOML handler can handle dicts (when explicitly requested)."""
        return isinstance(data, dict)

    @classmethod
    def is_available_for_read(cls) -> bool:
        """Check if TOML reading is available."""
        return is_tomli_available()

    @classmethod
    def is_available_for_write(cls) -> bool:
        """Check if TOML writing is available."""
        return is_tomli_w_available()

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
        """Save data as TOML."""
        tomli_w = get_tomli_w()

        def write(p: str) -> None:
            with open(p, "wb") as f:
                tomli_w.dump(data, f)

        cls.atomic_write(path, write)

    @classmethod
    def load(cls, path: str) -> Any:
        """Load TOML file."""
        tomllib = get_tomli()
        with open(path, "rb") as f:
            return tomllib.load(f)
