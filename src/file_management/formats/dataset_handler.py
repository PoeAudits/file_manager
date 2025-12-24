"""HuggingFace Dataset format handler."""

import os
from typing import Any

from .base import FormatHandler
from .._compat import is_datasets_available, get_datasets, is_hf_dataset


class DatasetHandler(FormatHandler):
    """Handler for HuggingFace Datasets."""

    extensions = ["dataset"]  # Datasets are directories, not files
    requires_optional = True

    @classmethod
    def can_handle(cls, data: Any) -> bool:
        """Dataset handler can handle HuggingFace Datasets."""
        return is_hf_dataset(data)

    @classmethod
    def is_available(cls) -> bool:
        """Check if Dataset support is available."""
        return is_datasets_available()

    @classmethod
    def get_path(cls, filename: str, dir_path: str, ext: str | None = None) -> str:
        """Get the directory path for a dataset (no extension)."""
        return os.path.join(dir_path, filename)

    @classmethod
    def save(cls, data: Any, path: str) -> None:
        """Save HuggingFace Dataset to disk."""
        get_datasets()  # Ensure datasets is available
        os.makedirs(path, exist_ok=True)
        data.save_to_disk(path)

    @classmethod
    def load(cls, path: str) -> Any:
        """Load HuggingFace Dataset from disk."""
        datasets = get_datasets()
        return datasets.load_from_disk(path)

    @classmethod
    def exists(cls, path: str) -> bool:
        """Check if a dataset exists at the given path."""
        # Datasets are directories with specific structure
        return os.path.isdir(path) and os.path.exists(os.path.join(path, "dataset_info.json"))
