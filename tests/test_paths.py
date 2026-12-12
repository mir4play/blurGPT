"""Non-GPU tests for path resolution helpers."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

from core.paths import application_root, data_root, user_data_root


def test_data_root_defaults_to_application_root(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("BLURGPT_USER_DATA", raising=False)
    assert data_root() == application_root()


def test_data_root_respects_user_data_flag(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("BLURGPT_USER_DATA", "1")
    assert data_root() == user_data_root()


def test_user_data_root_windows(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setenv("APPDATA", r"C:\Users\Test\AppData\Roaming")
    assert user_data_root() == Path(r"C:\Users\Test\AppData\Roaming\BlurGPT")


def test_user_data_root_posix(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "platform", "linux")
    home = Path("/home/test")
    monkeypatch.setattr(Path, "home", lambda: home)
    assert user_data_root() == home / ".local" / "share" / "BlurGPT"
