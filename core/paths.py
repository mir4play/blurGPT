"""Application path resolution for source and packaged Windows builds."""

from __future__ import annotations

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


def data_root() -> Path:
    """Return the root for writable runtime data (settings, logs, jobs, etc.).

    Currently aliases application_root() so portable/frozen builds continue to
    keep all directories next to the executable. For a future conventional
    installer (under Program Files), this will switch to a per-user location
    such as %APPDATA%\\BlurGPT so non-admin users can write settings, logs,
    and temporary job folders without elevating.

    Models and the bundled FFmpeg remain under application_root() because they
    are read-only application resources.
    """
    return application_root()


ROOT_DIR = application_root()
DATA_ROOT = data_root()

# Writable runtime directories (portable today; per-user when installed)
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

# Read-only application resources (stay with the executable / repo)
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
