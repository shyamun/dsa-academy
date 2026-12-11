"""Code editor: line numbers, current-line highlight, auto-indent, comment toggle, syntax colouring.

QScintilla has no official PySide6 binding, so this is a QPlainTextEdit-based
editor with a fast regex highlighter that keeps multi-line string state.
"""
from __future__ import annotations

import keyword
import re

from PySide6.QtCore import QRect, QRegularExpression, QSize, Qt, Signal
from PySide6.QtGui import (QColor, QFont, QKeySequence, QPainter, QSyntaxHighlighter, QTextCharFormat, QTextCursor,
                           QTextFormat)
from PySide6.QtWidgets import QPlainTextEdit, QTextEdit, QWidget

PY_BUILTINS = ("print len range enumerate zip map filter sorted reversed sum min max abs round int float str bool "
               "list dict set tuple frozenset type isinstance issubclass super object open input iter next any all "
               "id hash repr format getattr setattr hasattr delattr vars dir callable staticmethod classmethod "
               "property divmod pow chr ord bin hex oct slice bytes bytearray memoryview complex globals locals "
               "Exception ValueError TypeError KeyError IndexError ZeroDivisionError StopIteration RuntimeError "
               "AttributeError NameError ImportError FileNotFoundError NotImplementedError AssertionError").split()
SQL_KEYWORDS = ("select from where group by having order limit offset join inner left right full outer cross on "
                "as and or not in is null like between case when then else end distinct union all intersect except "
                "with recursive insert into values update set delete create table view index drop alter primary "
                "key foreign references unique default exists over partition rows range preceding following "
                "current row unbounded asc desc begin commit rollback transaction explain query plan pragma if "
                "integer text real numeric blob date cast coalesce nullif").split()
SQL_FUNCS = ("count sum avg min max round abs length lower upper substr trim replace strftime date datetime julianday "
             "row_number rank dense_rank ntile lag lead first_value last_value nth_value cume_dist percent_rank "
             "ifnull instr printf total group_concat").split()


def _fmt(color: str, bold: bool = False, italic: bool = False) -> QTextCharFormat:
    f = QTextCharFormat()
    f.setForeground(QColor(color))
    if bold:
        f.setFontWeight(QFont.Weight.DemiBold)
    if italic:
        f.setFontItalic(True)
    return f


class PythonHighlighter(QSyntaxHighlighter):
    def __init__(self, document, syntax: dict):
        super().__init__(document)
        self.set_colors(syntax)

    def set_colors(self, s: dict) -> None:
        kw = r"\b(" + "|".join(keyword.kwlist + ["match", "case"]) + r")\b"
        bi = r"\b(" + "|".join(PY_BUILTINS) + r")\b"
        self.rules = [
            (QRegularExpression(r"\b[A-Za-z_][A-Za-z0-9_]*(?=\s*\()"), _fmt(s["function"])),
            (QRegularExpression(kw), _fmt(s["keyword"], bold=True)),
            (QRegularExpression(bi), _fmt(s["builtin"])),
            (QRegularExpression(r"\b(self|cls)\b"), _fmt(s["self"], italic=True)),
            (QRegularExpression(r"\b(True|False|None)\b"), _fmt(s["keyword"])),
            (QRegularExpression(r"(?<=\bclass\s)[A-Za-z_]\w*"), _fmt(s["class"], bold=True)),
            (QRegularExpression(r"(?<=\bdef\s)[A-Za-z_]\w*"), _fmt(s["function"], bold=True)),
            (QRegularExpression(r"^\s*@[\w.]+"), _fmt(s["decorator"])),
            (QRegularExpression(r"\b[0-9]+(\.[0-9]+)?([eE][-+]?[0-9]+)?j?\b|\b0[xXoObB][0-9a-fA-F_]+\b"),
             _fmt(s["number"])),
            (QRegularExpression(r"[rRbBfFuU]{0,2}\"[^\"\\\n]*(\\.[^\"\\\n]*)*\""), _fmt(s["string"])),
            (QRegularExpression(r"[rRbBfFuU]{0,2}'[^'\\\n]*(\\.[^'\\\n]*)*'"), _fmt(s["string"])),
            (QRegularExpression(r"#[^\n]*"), _fmt(s["comment"], italic=True)),
        ]
        self.tri = [(QRegularExpression('"""'), 1), (QRegularExpression("'''"), 2)]
        self.string_fmt = _fmt(s["string"])
        self.rehighlight()

    def highlightBlock(self, text: str) -> None:  # noqa: N802
        for pattern, fmt in self.rules:
            it = pattern.globalMatch(text)
            while it.hasNext():
                m = it.next()
                self.setFormat(m.capturedStart(), m.capturedLength(), fmt)
        self.setCurrentBlockState(0)
        for delim, state in self.tri:
            if self._multiline(text, delim, state):
                break

    def _multiline(self, text: str, delim: QRegularExpression, state: int) -> bool:
        if self.previousBlockState() == state:
            start, add = 0, 0
        else:
            m = delim.match(text)
            start = m.capturedStart() if m.hasMatch() else -1
            add = 3
        while start >= 0:
            m = delim.match(text, start + add)
            end = m.capturedStart() if m.hasMatch() else -1
            if end >= add:
                length = end - start + add + 3
                self.setCurrentBlockState(0)
            else:
                self.setCurrentBlockState(state)
                length = len(text) - start + add
            self.setFormat(start, length, self.string_fmt)
            m2 = delim.match(text, start + length)
            start = m2.capturedStart() if m2.hasMatch() else -1
            add = 3
        return self.currentBlockState() == state


class SqlHighlighter(QSyntaxHighlighter):
    def __init__(self, document, syntax: dict):
        super().__init__(document)
        self.set_colors(syntax)

    def set_colors(self, s: dict) -> None:
        opt = QRegularExpression.PatternOption.CaseInsensitiveOption
        self.rules = [
            (QRegularExpression(r"\b(" + "|".join(SQL_KEYWORDS) + r")\b", opt), _fmt(s["keyword"], bold=True)),
            (QRegularExpression(r"\b(" + "|".join(SQL_FUNCS) + r")(?=\s*\()", opt), _fmt(s["builtin"])),
            (QRegularExpression(r"\b[0-9]+(\.[0-9]+)?\b"), _fmt(s["number"])),
            (QRegularExpression(r"'[^']*'"), _fmt(s["string"])),
            (QRegularExpression(r"--[^\n]*"), _fmt(s["comment"], italic=True)),
        ]
        self.rehighlight()

    def highlightBlock(self, text: str) -> None:  # noqa: N802
        for pattern, fmt in self.rules:
            it = pattern.globalMatch(text)
            while it.hasNext():
                m = it.next()
                self.setFormat(m.capturedStart(), m.capturedLength(), fmt)


class _LineNumbers(QWidget):
    def __init__(self, editor: "CodeEditor"):
        super().__init__(editor)
        self.editor = editor

    def sizeHint(self) -> QSize:  # noqa: N802
        return QSize(self.editor.gutter_width(), 0)

    def paintEvent(self, e):  # noqa: N802
        self.editor.paint_gutter(e)


class CodeEditor(QPlainTextEdit):
    run_requested = Signal()

    def __init__(self, ctx, language: str = "python", parent=None):
        super().__init__(parent)
        self.ctx = ctx
        self.language = language
        self.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.gutter = _LineNumbers(self)
        self.blockCountChanged.connect(self._update_margins)
        self.updateRequest.connect(self._update_gutter)
        self.cursorPositionChanged.connect(self._highlight_line)
        self.highlighter = (PythonHighlighter if language == "python" else SqlHighlighter)(
            self.document(), ctx.theme.theme.syntax)
        self.apply_theme()
        self._update_margins()

    # ------------------------------------------------------------- theming
    def apply_theme(self) -> None:
        t = self.ctx.theme.theme
        self.setFont(self.ctx.theme.code_qfont(self.ctx.theme.font_size))
        self.setTabStopDistance(self.fontMetrics().horizontalAdvance(" ") * 4)
        self.setStyleSheet(f"QPlainTextEdit {{ background: {t.code_bg}; color: {t.syntax['text']}; "
                           f"border: 1px solid {t.border}; border-radius: 8px; padding: 4px; "
                           f"selection-background-color: {t.selection}; }}")
        self.highlighter.set_colors(t.syntax)
        self._highlight_line()
        self.gutter.update()

    # --------------------------------------------------------------- gutter
    def gutter_width(self) -> int:
        digits = max(2, len(str(max(1, self.blockCount()))))
        return 14 + self.fontMetrics().horizontalAdvance("9") * digits

    def _update_margins(self, *_):
        self.setViewportMargins(self.gutter_width(), 0, 0, 0)

    def _update_gutter(self, rect, dy):
        if dy:
            self.gutter.scroll(0, dy)
        else:
            self.gutter.update(0, rect.y(), self.gutter.width(), rect.height())

    def resizeEvent(self, e):  # noqa: N802
        super().resizeEvent(e)
        cr = self.contentsRect()
        self.gutter.setGeometry(QRect(cr.left(), cr.top(), self.gutter_width(), cr.height()))

    def paint_gutter(self, event) -> None:
        t = self.ctx.theme.theme
        p = QPainter(self.gutter)
        p.fillRect(event.rect(), QColor(t.code_bg))
        block = self.firstVisibleBlock()
        num = block.blockNumber()
        top = round(self.blockBoundingGeometry(block).translated(self.contentOffset()).top())
        bottom = top + round(self.blockBoundingRect(block).height())
        current = self.textCursor().blockNumber()
        while block.isValid() and top <= event.rect().bottom():
            if block.isVisible() and bottom >= event.rect().top():
                p.setPen(QColor(t.text if num == current else t.syntax["line_number"]))
                p.drawText(0, top, self.gutter.width() - 6, self.fontMetrics().height(),
                           Qt.AlignmentFlag.AlignRight, str(num + 1))
            block = block.next()
            top = bottom
            bottom = top + round(self.blockBoundingRect(block).height())
            num += 1

    def _highlight_line(self) -> None:
        sel = QTextEdit.ExtraSelection()
        sel.format.setBackground(QColor(self.ctx.theme.theme.syntax["current_line"]))
        sel.format.setProperty(QTextFormat.Property.FullWidthSelection, True)
        sel.cursor = self.textCursor()
        sel.cursor.clearSelection()
        self.setExtraSelections([sel])

    # --------------------------------------------------------------- keys
    def keyPressEvent(self, e):  # noqa: N802
        key, mods = e.key(), e.modifiers()
        ctrl = bool(mods & Qt.KeyboardModifier.ControlModifier)
        if (ctrl and key in (Qt.Key.Key_Return, Qt.Key.Key_Enter)) or key == Qt.Key.Key_F5:
            self.run_requested.emit()
            return
        if ctrl and key == Qt.Key.Key_Slash:
            self.toggle_comment()
            return
        if key == Qt.Key.Key_Tab and not mods:
            cur = self.textCursor()
            if cur.hasSelection():
                self._indent_selection(1)
            else:
                cur.insertText("    ")
            return
        if key == Qt.Key.Key_Backtab:
            self._indent_selection(-1)
            return
        if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            cur = self.textCursor()
            line = cur.block().text()
            indent = re.match(r"[ \t]*", line).group(0)
            stripped = line[: cur.positionInBlock()].rstrip()
            if self.language == "python" and stripped.endswith(":"):
                indent += "    "
            super().keyPressEvent(e)
            self.textCursor().insertText(indent)
            return
        if key == Qt.Key.Key_Backspace and not self.textCursor().hasSelection():
            cur = self.textCursor()
            before = cur.block().text()[: cur.positionInBlock()]
            if before and before.strip() == "" and len(before) % 4 == 0:
                for _ in range(4):
                    cur.deletePreviousChar()
                return
        super().keyPressEvent(e)

    def _indent_selection(self, direction: int) -> None:
        cur = self.textCursor()
        start, end = sorted((cur.selectionStart(), cur.selectionEnd()))
        cur.setPosition(start)
        first = cur.blockNumber()
        cur.setPosition(end)
        last = cur.blockNumber()
        cur.beginEditBlock()
        for n in range(first, last + 1):
            block = self.document().findBlockByNumber(n)
            c = QTextCursor(block)
            if direction > 0:
                c.insertText("    ")
            else:
                text = block.text()
                remove = len(text) - len(text.lstrip(" ")) if text.startswith(" ") else 0
                for _ in range(min(4, remove)):
                    c.deleteChar()
        cur.endEditBlock()

    def toggle_comment(self) -> None:
        marker = "# " if self.language == "python" else "-- "
        cur = self.textCursor()
        start, end = sorted((cur.selectionStart(), cur.selectionEnd()))
        cur.setPosition(start)
        first = cur.blockNumber()
        cur.setPosition(end)
        last = cur.blockNumber()
        blocks = [self.document().findBlockByNumber(n) for n in range(first, last + 1)]
        all_commented = all(b.text().lstrip().startswith(marker.strip()) for b in blocks if b.text().strip())
        cur.beginEditBlock()
        for b in blocks:
            text = b.text()
            if not text.strip():
                continue
            c = QTextCursor(b)
            indent = len(text) - len(text.lstrip())
            c.movePosition(QTextCursor.MoveOperation.Right, n=indent)
            if all_commented:
                stripped = text.lstrip()
                n = len(marker) if stripped.startswith(marker) else len(marker.strip())
                for _ in range(n):
                    c.deleteChar()
            else:
                c.insertText(marker)
        cur.endEditBlock()
