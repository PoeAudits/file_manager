# File Management Library

A comprehensive, type-safe Python library for managing file I/O, caching, and data persistence with support for multiple formats.

## Features

- **Core formats** (no extra dependencies): JSON, JSONL, Text, CSV, Pickle
- **Optional formats**: Parquet, YAML, TOML, HuggingFace Datasets
- **Automatic format detection** based on data type
- **Atomic file writes** for safety
- **Flexible caching** with decorators
- **Type-safe** with singledispatch


## Quick Start

```python
from file_management import FileManager, Cache, cached

# File operations
fm = FileManager("/path/to/storage")
fm.save({"key": "value"}, "config")     # Auto-saves as config.json
data = fm.load("config")                 # Auto-detects format

# Caching
cache = Cache("/path/to/cache")

@cached(cache, key=lambda x, y: f"compute_{x}_{y}")
def expensive_computation(x, y):
    return x ** y

result = expensive_computation(2, 10)  # Computed and cached
result = expensive_computation(2, 10)  # Loaded from cache
```

## License

MIT
