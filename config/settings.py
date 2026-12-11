"""Paths, constants and persisted user settings for DSA Academy.

All runtime data (database, logs, caches, backups) lives in
``user_data/`` next to the code unless the ``ACADEMY_DATA_DIR`` environment
variable points somewhere else (the test-suite uses this to run in a temp dir).
"""
from __future__ import annotations

import json
import logging
import os
import tempfile
from dataclasses import asdict, dataclass, fields
from pathlib import Path

APP_NAME = "DSA Academy"
APP_ORG = "DSAAcademy"
APP_VERSION = "0.1.0"

ROOT_DIR = Path(__file__).resolve().parent.parent
CURRICULUM_DIR = ROOT_DIR / "curriculum"

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class AppPaths:
    """Every writable location the application uses."""

    data_dir: Path

    @property
    def db_file(self) -> Path:
        return self.data_dir / "academy.db"

    @property
    def settings_file(self) -> Path:
        return self.data_dir / "settings.json"

    @property
    def logs_dir(self) -> Path:
        return self.data_dir / "logs"

    @property
    def cache_dir(self) -> Path:
        return self.data_dir / "cache"

    @property
    def backups_dir(self) -> Path:
        return self.data_dir / "backups"

    def ensure(self) -> "AppPaths":
        for p in (self.data_dir, self.logs_dir, self.cache_dir, self.backups_dir):
            p.mkdir(parents=True, exist_ok=True)
        return self


def default_paths() -> AppPaths:
    override = os.environ.get("ACADEMY_DATA_DIR")
    return AppPaths(Path(override).resolve() if override else ROOT_DIR / "user_data")


@dataclass
class UserSettings:
    """User-editable preferences, persisted as JSON."""

    theme: str = "dark"                 # "dark" | "light"
    font_size: int = 14                 # base UI font size in px
    reduce_motion: bool = False         # disables page transitions / animations
    sidebar_collapsed: bool = False
    last_section: str = "dashboard"
    sandbox_timeout_s: int = 10         # Python playground execution timeout
    sandbox_memory_mb: int = 768        # Windows job-object memory cap per run
    daily_goal_minutes: int = 45
    # Optional AI tutor ------------------------------------------------------
    tutor_provider: str = "none"        # "none" | "ollama" | "openai_compatible" | "anthropic"
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2"
    api_base_url: str = "https://api.openai.com/v1"
    api_model: str = ""
    api_key_env: str = "ACADEMY_LLM_API_KEY"   # name of the env var holding the key
    tutor_temperature: float = 0.3

    @classmethod
    def from_dict(cls, data: dict) -> "UserSettings":
        known = {f.name for f in fields(cls)}
        clean = {k: v for k, v in data.items() if k in known}
        s = cls(**clean)
        if s.theme not in ("dark", "light"):
            s.theme = "dark"
        s.font_size = int(min(20, max(11, s.font_size)))
        s.sandbox_timeout_s = int(min(120, max(1, s.sandbox_timeout_s)))
        s.sandbox_memory_mb = int(min(8192, max(128, s.sandbox_memory_mb)))
        return s


class SettingsStore:
    """Loads and atomically saves :class:`UserSettings`."""

    def __init__(self, path: Path):
        self.path = path
        self.settings = self._load()

    def _load(self) -> UserSettings:
        if self.path.exists():
            try:
                return UserSettings.from_dict(json.loads(self.path.read_text(encoding="utf-8")))
            except (OSError, ValueError, TypeError) as exc:
                log.warning("Settings file unreadable (%s); using defaults", exc)
        return UserSettings()

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(asdict(self.settings), indent=2)
        fd, tmp = tempfile.mkstemp(dir=self.path.parent, prefix=".settings-", suffix=".json")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(payload)
            os.replace(tmp, self.path)
        except OSError:
            log.exception("Could not save settings")
            try:
                os.unlink(tmp)
            except OSError:
                pass

    def update(self, **changes) -> UserSettings:
        for key, value in changes.items():
            if hasattr(self.settings, key):
                setattr(self.settings, key, value)
        self.save()
        return self.settings
