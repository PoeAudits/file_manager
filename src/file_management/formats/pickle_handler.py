"""Pickle format handler."""

import pickle
from typing import Any

from .base import FormatHandler


class PickleHandler(FormatHandler):
    """Handler for pickle files."""

    extensions = ["pkl", "pickle"]
    requires_optional = False

    @classmethod
    def can_handle(cls, data: Any) -> bool:
        """Pickle handler can handle any Python object (fallback)."""
        # This is the fallback handler, so it can handle anything
        return True

    @classmethod
    def save(cls, data: Any, path: str) -> None:
        """Save data as pickle."""

        def write(p: str) -> None:
            with open(p, "wb") as f:
                pickle.dump(data, f)

        cls.atomic_write(path, write)

    @classmethod
    def load(cls, path: str) -> Any:
        """Load pickle file."""
        with open(path, "rb") as f:
            return pickle.load(f)
