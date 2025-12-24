"""
Base classes for format handlers.
"""

from typing import Any, Callable, Protocol, runtime_checkable


@runtime_checkable
class FormatHandler(Protocol):
    """Protocol for format handlers."""

    # File extension(s) this handler supports (without dot)
    extensions: list[str]

    # Whether this handler requires optional dependencies
    requires_optional: bool

    @classmethod
    def can_handle(cls, data: Any) -> bool:
        """Check if this handler can save the given data type."""
        ...

    @classmethod
    def save(cls, data: Any, path: str) -> None:
        """Save data to the given path."""
        ...

    @classmethod
    def load(cls, path: str) -> Any:
        """Load data from the given path."""
        ...

    @classmethod
    def is_available(cls) -> bool:
        """Check if this handler's dependencies are available. Default is True."""
        return True

    @classmethod
    def get_path(cls, filename: str, dir_path: str, ext: str | None = None) -> str:
        """Get the full path for a file."""
        ...

    @classmethod
    def atomic_write(cls, path: str, write_func: Callable[[str], None]) -> None:
        """Write to a temp file, then atomically rename to target path."""
        ...


class FormatRegistry:
    """Registry of format handlers."""

    _handlers: dict[str, type[FormatHandler]] = {}
    _extension_map: dict[str, type[FormatHandler]] = {}

    @classmethod
    def register(cls, name: str, handler: type[FormatHandler]) -> None:
        """Register a format handler."""
        cls._handlers[name] = handler
        for ext in handler.extensions:
            cls._extension_map[ext] = handler

    @classmethod
    def get_handler(cls, name: str) -> type[FormatHandler] | None:
        """Get a handler by name."""
        return cls._handlers.get(name)

    @classmethod
    def get_handler_for_extension(cls, ext: str) -> type[FormatHandler] | None:
        """Get a handler for a file extension."""
        # Remove leading dot if present
        ext = ext.lstrip(".")
        return cls._extension_map.get(ext)

    @classmethod
    def get_handler_for_data(cls, data: Any) -> type[FormatHandler] | None:
        """Find a handler that can save this data type."""
        for handler in cls._handlers.values():
            if handler.can_handle(data):
                return handler
        return None

    @classmethod
    def list_handlers(cls) -> list[str]:
        """List all registered handler names."""
        return list(cls._handlers.keys())

    @classmethod
    def list_extensions(cls) -> list[str]:
        """List all supported file extensions."""
        return list(cls._extension_map.keys())
