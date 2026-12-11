"""The mouse wheel must scroll pages, not silently change dropdowns, spin boxes or sliders under the pointer."""
from __future__ import annotations

import pytest


def _wheel(widget, dy=-120):
    from PySide6.QtCore import QPoint, QPointF, Qt
    from PySide6.QtGui import QWheelEvent
    from PySide6.QtWidgets import QApplication
    ev = QWheelEvent(QPointF(5, 5), QPointF(widget.mapToGlobal(QPoint(5, 5))), QPoint(0, 0), QPoint(0, dy),
                     Qt.MouseButton.NoButton, Qt.KeyboardModifier.NoModifier, Qt.ScrollPhase.NoScrollPhase, False)
    QApplication.sendEvent(widget, ev)
    return ev


@pytest.fixture
def page(qapp):
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QComboBox, QDoubleSpinBox, QScrollArea, QSlider, QSpinBox, QVBoxLayout, QWidget

    from ui.widgets.wheel_guard import install_wheel_guard
    install_wheel_guard(qapp)
    area = QScrollArea()
    area.setWidgetResizable(True)
    content = QWidget()
    lay = QVBoxLayout(content)
    spin, dspin, combo, slider = QSpinBox(), QDoubleSpinBox(), QComboBox(), QSlider(Qt.Orientation.Horizontal)
    spin.setRange(0, 100)
    spin.setValue(50)
    dspin.setRange(0, 10)
    dspin.setValue(5)
    combo.addItems(["a", "b", "c"])
    combo.setCurrentIndex(1)
    slider.setRange(0, 100)
    slider.setValue(50)
    for w in (spin, dspin, combo, slider):
        lay.addWidget(w)
    lay.addSpacing(3000)
    area.setWidget(content)
    area.resize(300, 200)
    area.show()
    qapp.processEvents()
    yield area, {"spin": spin, "dspin": dspin, "combo": combo, "slider": slider}
    area.close()
    area.deleteLater()


def _value(w):
    return w.currentIndex() if hasattr(w, "currentIndex") else w.value()


@pytest.mark.parametrize("name", ["spin", "dspin", "combo", "slider"])
def test_wheel_over_value_widget_scrolls_the_page(page, name):
    area, widgets = page
    w = widgets[name]
    bar = area.verticalScrollBar()
    assert bar.maximum() > 0
    before_value, before_page = _value(w), bar.value()
    _wheel(w)
    assert _value(w) == before_value, f"{name} value changed by the wheel"
    assert bar.value() > before_page, f"page did not scroll when the wheel was over the {name}"


def test_wheel_over_inner_line_edit_scrolls_the_page(page):
    area, widgets = page
    bar = area.verticalScrollBar()
    before_page = bar.value()
    _wheel(widgets["spin"].lineEdit())
    assert widgets["spin"].value() == 50
    assert bar.value() > before_page


def test_value_widgets_do_not_take_focus_from_the_wheel(page):
    from PySide6.QtCore import Qt
    _, widgets = page
    for w in widgets.values():
        assert w.focusPolicy() == Qt.FocusPolicy.StrongFocus


def test_scroll_bars_still_scroll(page):
    area, _ = page
    bar = area.verticalScrollBar()
    before = bar.value()
    _wheel(bar)
    assert bar.value() > before


def test_outside_a_page_only_a_focused_spin_box_uses_the_wheel(qapp):
    from PySide6.QtWidgets import QSpinBox

    from ui.widgets.wheel_guard import install_wheel_guard
    install_wheel_guard(qapp)
    lone = QSpinBox()
    lone.setValue(5)
    lone.show()
    qapp.processEvents()
    lone.clearFocus()
    qapp.processEvents()
    assert not lone.hasFocus()
    ev = _wheel(lone)
    assert lone.value() == 5 and not ev.isAccepted()      # unfocused, nothing to scroll: swallowed
    lone.setFocus()
    qapp.processEvents()
    if not lone.hasFocus():
        lone.close()
        pytest.skip("platform could not give the window keyboard focus")
    _wheel(lone)
    assert lone.value() == 4                               # deliberately focused: the wheel steps the value
    lone.close()


def test_install_is_idempotent(qapp):
    from ui.widgets.wheel_guard import install_wheel_guard
    assert install_wheel_guard(qapp) is install_wheel_guard(qapp)


def _settle(qapp, ms):
    import time
    end = time.monotonic() + ms / 1000
    while time.monotonic() < end:
        qapp.processEvents()


def test_smooth_scroll_glides_only_in_opted_in_windows(qapp):
    """Opted-in windows ease each wheel notch to the same target Qt would jump to; other windows are untouched."""
    from PySide6.QtWidgets import QApplication, QScrollArea, QVBoxLayout, QWidget

    from ui.widgets.smooth_scroll import DURATION_MS, install_smooth_scroll
    install_smooth_scroll(lambda: True, qapp)

    def window(opt_in):
        win = QWidget()
        area = QScrollArea()
        inner = QWidget()
        inner.setMinimumHeight(3000)
        area.setWidget(inner)
        area.setWidgetResizable(True)
        QVBoxLayout(win).addWidget(area)
        win.resize(300, 300)
        if opt_in:
            win.setProperty("smoothScroll", True)
        win.show()
        qapp.processEvents()
        return win, area.verticalScrollBar(), area.viewport()

    plain, plain_bar, plain_vp = window(False)
    _wheel(plain_vp)
    jump = plain_bar.value()
    assert jump > 0                                            # Qt's own immediate scroll

    smooth, bar, vp = window(True)
    _wheel(vp)
    assert bar.value() < jump                                  # still gliding
    _settle(qapp, DURATION_MS + 250)
    assert bar.value() == jump                                 # same destination as Qt's jump
    _wheel(vp, dy=120)
    _wheel(vp, dy=120)                                         # back past the top: clamped at 0
    _settle(qapp, DURATION_MS + 250)
    assert bar.value() == 0
    assert QApplication.wheelScrollLines() >= 1
    for w in (plain, smooth):
        w.close()
        w.deleteLater()
