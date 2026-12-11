"""Engine/session management. The database is created automatically on first launch."""
from __future__ import annotations

import logging
import shutil
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Iterator

from sqlalchemy import create_engine, event, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from .models import AppMeta, Base, SCHEMA_VERSION, User

log = logging.getLogger(__name__)


def _set_sqlite_pragmas(dbapi_conn, _record) -> None:
    cur = dbapi_conn.cursor()
    cur.execute("PRAGMA journal_mode=WAL")
    cur.execute("PRAGMA synchronous=NORMAL")
    cur.execute("PRAGMA foreign_keys=ON")
    cur.execute("PRAGMA busy_timeout=15000")
    cur.close()


class Database:
    def __init__(self, path: Path | str):
        self.path = Path(path) if str(path) != ":memory:" else None
        url = "sqlite:///:memory:" if self.path is None else f"sqlite:///{self.path.as_posix()}"
        self.engine: Engine = create_engine(
            url, connect_args={"check_same_thread": False, "timeout": 15})
        event.listen(self.engine, "connect", _set_sqlite_pragmas)
        self._session_factory = sessionmaker(self.engine, expire_on_commit=False)
        self.user_id = 1

    # ------------------------------------------------------------------ setup
    def initialise(self) -> "Database":
        if self.path is not None:
            self.path.parent.mkdir(parents=True, exist_ok=True)
        Base.metadata.create_all(self.engine)
        with self.session() as s:
            user = s.scalars(select(User).order_by(User.id)).first()
            if user is None:
                user = User(name="Learner")
                s.add(user)
                s.flush()
            self.user_id = user.id
            meta = s.get(AppMeta, "schema_version")
            if meta is None:
                s.add(AppMeta(key="schema_version", value=str(SCHEMA_VERSION)))
        return self

    @contextmanager
    def session(self) -> Iterator[Session]:
        s = self._session_factory()
        try:
            yield s
            s.commit()
        except Exception:
            s.rollback()
            raise
        finally:
            s.close()

    # ------------------------------------------------------------------- meta
    def get_meta(self, key: str, default: str = "") -> str:
        with self.session() as s:
            row = s.get(AppMeta, key)
            return row.value if row else default

    def set_meta(self, key: str, value: str) -> None:
        with self.session() as s:
            row = s.get(AppMeta, key)
            if row:
                row.value = value
            else:
                s.add(AppMeta(key=key, value=value))

    # ----------------------------------------------------------------- backup
    def backup_to(self, target_dir: Path) -> Path:
        """Consistent online backup using SQLite's backup API."""
        if self.path is None:
            raise RuntimeError("In-memory database cannot be backed up")
        target_dir.mkdir(parents=True, exist_ok=True)
        target = target_dir / f"academy-{datetime.now():%Y%m%d-%H%M%S}.db"
        src = sqlite3.connect(self.path)
        try:
            dst = sqlite3.connect(target)
            with dst:
                src.backup(dst)
            dst.close()
        finally:
            src.close()
        return target

    def dispose(self) -> None:
        self.engine.dispose()


def copy_file_db(src: Path, dst: Path) -> None:
    shutil.copy2(src, dst)
