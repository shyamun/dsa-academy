"""Application bootstrap."""
from __future__ import annotations

import logging
import os
import sys
import time

from config.settings import APP_NAME, APP_ORG, APP_VERSION, default_paths

from .logging_setup import configure_logging, install_exception_hook

log = logging.getLogger(__name__)


def run(argv: list[str]) -> int:
    t0 = time.perf_counter()
    paths = default_paths().ensure()
    configure_logging(paths.logs_dir)
    install_exception_hook()
    os.environ.setdefault("QT_ENABLE_HIGHDPI_SCALING", "1")

    from PySide6.QtCore import Qt
    from PySide6.QtGui import QGuiApplication
    from PySide6.QtWidgets import QApplication

    QGuiApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication(argv)
    from ui.widgets.wheel_guard import install_wheel_guard
    install_wheel_guard(app)            # before any widget exists, so every value widget is guarded
    app.setApplicationName(APP_NAME)
    app.setOrganizationName(APP_ORG)
    app.setApplicationVersion(APP_VERSION)

    from .context import build_context
    ctx = build_context(paths)
    ctx.theme.install(app)
    try:
        from ui.widgets.common import icon
        app.setWindowIcon(icon("mdi6.school-outline", ctx.theme.theme.accent_text))
    except Exception:
        pass

    from ui.main_window import MainWindow
    window = MainWindow(ctx)
    window.show()

    from PySide6.QtCore import QTimer
    from ui.widgets.math_render import prewarm_imports
    # warm the Markdown/Pygments/mathtext imports in the background so the first lesson opens quickly
    QTimer.singleShot(1200, lambda: ctx.tasks.run(prewarm_imports))
    log.info("%s %s started in %.0f ms (Python %s)", APP_NAME, APP_VERSION,
             (time.perf_counter() - t0) * 1000, sys.version.split()[0])
    code = app.exec()
    ctx.shutdown()
    return code
