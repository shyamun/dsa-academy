"""GUI smoke tests: every section and topic page opens, lesson code reaches the playground, transitions clean up."""
import logging

import pytest


@pytest.mark.gui
def test_every_section_opens_without_error(ctx, qapp):
    from core.navigation import SECTIONS as NAV
    from ui.base_page import ErrorPage
    from ui.main_window import MainWindow
    w = MainWindow(ctx)
    w.resize(1400, 900)
    w.show()
    qapp.processEvents()
    broken = []
    for s in NAV:
        w.nav.navigate(s.id)
        for _ in range(5):
            qapp.processEvents()
        if isinstance(w.nav.pages.get(s.id), ErrorPage):
            broken.append(s.id)
    ctx.theme.toggle()
    qapp.processEvents()
    ctx.theme.toggle()
    qapp.processEvents()
    assert len(NAV) == 10 and not broken, broken
    w.close()


@pytest.mark.gui
def test_every_topic_page_opens(ctx, qapp, caplog):
    """Each topic opens as a lesson or as its overview page without logging an error."""
    from ui.main_window import MainWindow
    w = MainWindow(ctx)
    w.resize(1200, 800)
    w.show()
    with caplog.at_level(logging.ERROR):
        for t in ctx.curriculum.ordered_topics:
            w.nav.navigate("learn", {"topic": t.id})
            qapp.processEvents()
    assert not [r.getMessage() for r in caplog.records if r.levelno >= logging.ERROR]
    w.close()


@pytest.mark.gui
def test_open_in_playground_links_send_code_not_title(ctx, qapp):
    """A lesson's 'Open in Python Playground' link must put the code in the editor and 'From lesson' in the title."""
    from PySide6.QtCore import QUrl
    from ui.main_window import MainWindow
    from ui.widgets.markdown_view import MarkdownView
    w = MainWindow(ctx)
    w.nav.navigate("python")
    qapp.processEvents()
    view = MarkdownView(ctx)
    view.set_markdown("```python\nprint('hello from a lesson')\n```\n")
    view._on_anchor(QUrl("play:0"))
    python_page = w.nav.pages["python"]
    assert python_page.editor.toPlainText().strip() == "print('hello from a lesson')"
    assert python_page.title.text() == "From lesson"
    default = float(ctx.settings.sandbox_timeout_s)
    assert python_page._limits()["timeout_s"] == default                 # no lesson hint

    view.run_time_hint_s = default + 30                                  # a lesson with runtime: in its front matter
    view._on_anchor(QUrl("play:0"))
    assert python_page._limits()["timeout_s"] == default + 30
    assert "time limit is raised" in python_page.status.text()
    python_page.load_code("From history", "print(2)")                    # other code: back to the default
    assert python_page._limits()["timeout_s"] == default
    plain = MarkdownView(ctx)                                            # a view without a hint resets it too
    plain.set_markdown("```python\nprint(3)\n```\n")
    view._on_anchor(QUrl("play:0"))
    plain._on_anchor(QUrl("play:0"))
    assert python_page._limits()["timeout_s"] == default
    w.close()


@pytest.mark.gui
def test_page_transitions_clean_up_after_rapid_navigation(ctx, qapp):
    """Fast clicking through sections must leave exactly the last page visible and no transition overlay behind."""
    import time
    from PySide6.QtWidgets import QLabel
    from ui.main_window import MainWindow
    w = MainWindow(ctx)
    w.resize(1200, 800)
    w.show()
    qapp.processEvents()
    reduce = ctx.settings.reduce_motion
    ctx.settings.reduce_motion = False
    try:
        for sid in ("dashboard", "learn", "python", "quizzes", "dashboard"):
            w.nav.navigate(sid)
            qapp.processEvents()
        assert w.nav.stack.currentWidget() is w.nav.pages["dashboard"]
        end = time.monotonic() + 0.6
        while time.monotonic() < end:
            qapp.processEvents()
        overlays = [c for c in w.nav.stack.children() if isinstance(c, QLabel) and c.isVisible()
                    and c not in w.nav.pages.values()]
        assert not overlays and w.nav._overlay is None
    finally:
        ctx.settings.reduce_motion = reduce
        w.close()
