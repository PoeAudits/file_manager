"""YAML format handler."""

from typing import Any, Callable
import os
import tempfile
import shutil

from .._compat import is_yaml_available, get_yaml


class YamlHandler:
    """Handler for YAML files."""

    extensions = ["yaml", "yml"]
    requires_optional = True

    @classmethod
    def can_handle(cls, data: Any) -> bool:
        """YAML handler can handle dicts (when explicitly requested)."""
        # YAML can handle dicts but we don't auto-detect to YAML
        # It must be explicitly requested via format parameter
        return isinstance(data, dict)

    @classmethod
    def is_available(cls) -> bool:
        """Check if YAML support is available."""
        return is_yaml_available()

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
        """Save data as YAML."""
        yaml = get_yaml()

        def write(p: str) -> None:
            with open(p, "w", encoding="utf-8") as f:
                yaml.dump(data, f, default_flow_style=False, allow_unicode=True)

        cls.atomic_write(path, write)

    @classmethod
    def load(cls, path: str) -> Any:
        """Load YAML file."""
        yaml = get_yaml()
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
