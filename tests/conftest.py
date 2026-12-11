"""Shared fixtures. Run from the app folder:  .venv\\Scripts\\python.exe -m pytest   (add -m "not slow" for a quick run)."""
from __future__ import annotations

import os
import sys
import warnings
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("MPLBACKEND", "Agg")
warnings.filterwarnings("ignore", category=DeprecationWarning)


@pytest.fixture(scope="session")
def qapp():
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    yield app


@pytest.fixture
def repos(tmp_path):
    from database.database import Database
    from database.repositories import Repositories
    db = Database(tmp_path / "test.db").initialise()
    return Repositories.create(db)


@pytest.fixture
def ctx(tmp_path, monkeypatch, qapp):
    monkeypatch.setenv("ACADEMY_DATA_DIR", str(tmp_path / "user_data"))
    from config.settings import default_paths
    from core.context import build_context
    c = build_context(default_paths())
    c.theme.install(qapp)
    yield c
    c.shutdown()


@pytest.fixture(scope="session")
def curriculum():
    from curriculum.curriculum import Curriculum
    return Curriculum()
