"""JSON and JSONL format handlers."""

import json
from typing import Any

from .base import FormatHandler


class JsonHandler(FormatHandler):
    """Handler for JSON files."""

    extensions = ["json"]
    requires_optional = False

    @classmethod
    def can_handle(cls, data: Any) -> bool:
        """JSON handler can handle dicts."""
        return isinstance(data, dict)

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


class JsonlHandler(FormatHandler):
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
