"""Text file format handler."""

from typing import Any

from .base import FormatHandler


class TextHandler(FormatHandler):
    """Handler for plain text files."""

    extensions = ["txt"]
    requires_optional = False

    @classmethod
    def can_handle(cls, data: Any) -> bool:
        """Text handler can handle strings."""
        return isinstance(data, str)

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
