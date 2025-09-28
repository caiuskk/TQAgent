"""Utility to load API keys from a .env file into environment variables."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Mapping

DEFAULT_ENV_PATH = Path(__file__).with_name('.env')


def load_env(path: str | os.PathLike[str] | None = None) -> Mapping[str, str]:
    """Read KEY=VALUE pairs from *path* and inject them into os.environ.

    Lines starting with ``#`` are treated as comments; blank lines are ignored.
    Returns a mapping of the keys that were loaded for easy inspection.
    """
    env_path = Path(path) if path is not None else DEFAULT_ENV_PATH
    loaded: dict[str, str] = {}

    if not env_path.exists():
        raise FileNotFoundError(
            f"Environment file not found at {env_path}. Create it from .env.example."
        )

    for raw_line in env_path.read_text().splitlines():
        line = raw_line.strip()
        if not line or line.startswith('#'):
            continue
        if '=' not in line:
            raise ValueError(f"Malformed line in {env_path}: {raw_line!r}")
        key, value = line.split('=', 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ[key] = value
        loaded[key] = value
    return loaded


__all__ = ["load_env"]
