"""YAML format handler."""

from typing import Any

from .base import FormatHandler
from .._compat import is_yaml_available, get_yaml


class YamlHandler(FormatHandler):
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
