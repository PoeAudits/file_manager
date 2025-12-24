"""CSV format handler."""

import csv
from typing import Any

from .base import FormatHandler
from .._compat import is_pandas_available, get_pandas


class CsvHandler(FormatHandler):
    """Handler for CSV files."""

    extensions = ["csv"]
    requires_optional = False  # Basic CSV works without pandas

    @classmethod
    def can_handle(cls, data: Any) -> bool:
        """CSV handler can handle simple lists of primitives."""
        if isinstance(data, list) and len(data) > 0:
            return all(isinstance(item, (str, int, float, bool)) for item in data)
        return False

    @classmethod
    def save(cls, data: list, path: str) -> None:
        """Save data as CSV."""

        def write(p: str) -> None:
            with open(p, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["value"])
                for item in data:
                    writer.writerow([item])

        cls.atomic_write(path, write)

    @classmethod
    def load(cls, path: str) -> Any:
        """
        Load CSV file.

        For simple single-column CSV files (created by CsvHandler.save),
        returns a list of values. For other CSV files, returns DataFrame
        if pandas is available, otherwise list of dicts.
        """
        # Check if this is a simple list CSV (single column named "value")
        with open(path, "r", encoding="utf-8") as f:
            first_line = f.readline().strip()
            if first_line == "value":
                # This is a simple list CSV - return as list
                f.seek(0)
                reader = csv.DictReader(f)
                values = []
                for row in reader:
                    val = row["value"]
                    # Try to convert to appropriate type
                    try:
                        # Try int first
                        values.append(int(val))
                    except ValueError:
                        try:
                            # Try float
                            values.append(float(val))
                        except ValueError:
                            # Keep as string
                            if val.lower() == "true":
                                values.append(True)
                            elif val.lower() == "false":
                                values.append(False)
                            else:
                                values.append(val)
                return values

        # Regular CSV file
        if is_pandas_available():
            pd = get_pandas()
            return pd.read_csv(path)
        else:
            # Fallback: return list of dicts
            with open(path, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                return list(reader)
