"""TOML format handler."""

from typing import Any

from .base import FormatHandler
from .._compat import is_tomli_available, is_tomli_w_available, get_tomli, get_tomli_w


class TomlHandler(FormatHandler):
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
