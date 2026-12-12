"""Application path resolution for source and packaged Windows builds."""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path


def application_root() -> Path:
    """Return the BlurGPT application root.

    During development this is the repository root. When frozen (for example
    by PyInstaller), it is the directory containing the executable. This keeps
    the portable layout predictable and prevents the current working directory
    from changing where BlurGPT stores its files.
    """
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def user_data_root() -> Path:
    """Return the preferred per-user writable data directory.

    On Windows this is ``%APPDATA%\\BlurGPT``. On other platforms it is
    ``~/.local/share/BlurGPT``. Intended for settings, logs, and runtime
    folders when the application root is not writable (for example a
    conventional install under Program Files).
    """
    if sys.platform == "win32":
        base = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
        return Path(base) / "BlurGPT"
    return Path.home() / ".local" / "share" / "BlurGPT"


def data_root() -> Path:
    """Return the root for writable runtime data.

    By default (portable and development builds) this is ``application_root()``
    so existing frozen smoke-test layouts continue to work unchanged.

    Set the environment variable ``BLURGPT_USER_DATA=1`` (or ``true`` / ``yes``)
    to force per-user data directories. Future installer builds will set this
    automatically when the executable directory is not writable.
    """
    flag = os.environ.get("BLURGPT_USER_DATA", "").strip().lower()
    if flag in ("1", "true", "yes", "on"):
        return user_data_root()
    return application_root()


ROOT_DIR = application_root()
DATA_ROOT = data_root()

INPUT_DIR = DATA_ROOT / "input"
PROCESSING_DIR = DATA_ROOT / "processing"
TEMP_DIR = DATA_ROOT / "temp"
OUTPUT_DIR = DATA_ROOT / "output"
ARCHIVE_DIR = DATA_ROOT / "input_archive"
ERROR_DIR = DATA_ROOT / "input_error"
REMOVED_DIR = DATA_ROOT / "input_removed"
LOGS_DIR = DATA_ROOT / "logs"
CONFIG_DIR = DATA_ROOT / "config"
SETTINGS_PATH = CONFIG_DIR / "settings.json"

# Bundled assets stay next to the application (not under user data).
MODEL_DIR = ROOT_DIR / "models"
DEFAULT_MODEL_PATH = MODEL_DIR / "blurGPT.pt"
FFMPEG_DIR = ROOT_DIR / "ffmpeg"
BUNDLED_FFMPEG_PATH = FFMPEG_DIR / ("ffmpeg.exe" if sys.platform == "win32" else "ffmpeg")


def resolve_ffmpeg() -> Path | None:
    """Return the preferred FFmpeg executable, or None if none is available.

    Prefers the portable bundled copy next to the application root, then falls
    back to an FFmpeg found on PATH. This is the single source of truth used by
    preflight, VideoProcessor, and benchmark collection.
    """
    bundled = Path(BUNDLED_FFMPEG_PATH)
    if bundled.is_file():
        return bundled

    system = shutil.which("ffmpeg")
    return Path(system) if system else None
