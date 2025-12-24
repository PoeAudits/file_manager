"""JSON and JSONL format handlers."""

import json
import os
import tempfile
import shutil
from typing import Any, Callable


class JsonHandler:
    """Handler for JSON files."""

    extensions = ["json"]
    requires_optional = False

    @classmethod
    def can_handle(cls, data: Any) -> bool:
        """JSON handler can handle dicts."""
        return isinstance(data, dict)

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
        """Save data as JSON."""

        def write(p: str) -> None:
            with open(p, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)

        cls.atomic_write(path, write)

    @classmethod
    def load(cls, path: str) -> Any:
        """Load JSON file."""
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)


class JsonlHandler:
    """Handler for JSONL (JSON Lines) files."""

    extensions = ["jsonl"]
    requires_optional = False

    @classmethod
    def can_handle(cls, data: Any) -> bool:
        """JSONL handler can handle lists of dicts."""
        return (
            isinstance(data, list)
            and len(data) > 0
            and all(isinstance(item, dict) for item in data)
        )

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
    def save(cls, data: list[dict], path: str) -> None:
        """Save data as JSONL."""

        def write(p: str) -> None:
            with open(p, "w", encoding="utf-8") as f:
                for record in data:
                    f.write(json.dumps(record, ensure_ascii=False))
                    f.write("\n")

        cls.atomic_write(path, write)

    @classmethod
    def load(cls, path: str) -> list[dict]:
        """Load JSONL file."""
        records = []
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    records.append(json.loads(line))
        return records
