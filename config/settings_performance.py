
"""Isolated settings for local performance testing only."""

from pathlib import Path

from .settings import *  # noqa: F403, F401

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": Path(__file__).resolve().parent.parent / "db.performance.sqlite3",
    }
}
