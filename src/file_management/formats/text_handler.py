"""Text file format handler."""

import os
import tempfile
import shutil
from typing import Any, Callable


class TextHandler:
    """Handler for plain text files."""

    extensions = ["txt"]
    requires_optional = False

    @classmethod
    def can_handle(cls, data: Any) -> bool:
        """Text handler can handle strings."""
        return isinstance(data, str)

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
    def save(cls, data: str, path: str) -> None:
        """Save data as text file."""

        def write(p: str) -> None:
            with open(p, "w", encoding="utf-8") as f:
                f.write(data)

        cls.atomic_write(path, write)

    @classmethod
    def load(cls, path: str) -> str:
        """Load text file."""
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
