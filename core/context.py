"""AppContext: the service container passed to every page."""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any, Callable

from config.settings import AppPaths, SettingsStore, UserSettings
from curriculum.curriculum import Curriculum
from database.database import Database
from database.repositories import Repositories

from .event_manager import EventBus
from .theme_manager import ThemeManager
from .workers import TaskRunner

log = logging.getLogger(__name__)


@dataclass
class AppContext:
    paths: AppPaths
    settings_store: SettingsStore
    db: Database
    repos: Repositories
    curriculum: Curriculum
    bus: EventBus
    theme: ThemeManager
    tasks: TaskRunner
    nav: Any = None                 # NavigationController (set by the main window)
    timer: Any = None               # StudyTimer
    search_providers: list[Callable[[str], list]] = field(default_factory=list)
    _cache: dict = field(default_factory=dict)

    @property
    def settings(self) -> UserSettings:
        return self.settings_store.settings

    def toast(self, message: str, kind: str = "info") -> None:
        self.bus.toast_requested.emit(message, kind)

    def navigate(self, section: str, **params) -> None:
        self.bus.navigate_requested.emit(section, params)

    def cached(self, key: str, factory: Callable[[], Any]) -> Any:
        """Lazily build and memoise heavy, immutable content (question bank, model library…)."""
        if key not in self._cache:
            self._cache[key] = factory()
        return self._cache[key]

    def shutdown(self) -> None:
        try:
            if self.timer is not None:
                self.timer.flush()
        except Exception:
            log.exception("Failed to flush study timer")
        self.tasks.cancel_all()
        self.tasks.wait(2000)
        self.settings_store.save()
        self.db.dispose()


def build_context(paths: AppPaths, *, sync_content: bool = True) -> AppContext:
    paths.ensure()
    store = SettingsStore(paths.settings_file)
    db = Database(paths.db_file).initialise()
    repos = Repositories.create(db)
    curriculum = Curriculum()
    repos.curriculum.sync(curriculum)
    ctx = AppContext(paths=paths, settings_store=store, db=db, repos=repos, curriculum=curriculum,
                     bus=EventBus(), theme=ThemeManager(store.settings.theme, store.settings.font_size),
                     tasks=TaskRunner())
    if sync_content:
        from .content_sync import sync_all_content
        sync_all_content(ctx)
    return ctx
