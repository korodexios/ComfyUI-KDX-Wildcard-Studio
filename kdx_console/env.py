"""The one place where KDX Wildcard Studio reads environment variables (all of them are optional settings)."""

import os


def read_env(name: str, default: str = "") -> str:
    """The stripped value of an environment variable."""
    return os.environ.get(name, default).strip()
