"""Binary search (bisect_left) on a sorted list, one comparison per step."""
from __future__ import annotations

import math

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPen

from .engine import Param, PainterViz, Step


def sorted_values(n: int) -> list[int]:
    """Strictly increasing values with uneven gaps: 3i plus 0, 1 or 2."""
    return [3 * i + (7 * i) % 3 for i in range(n)]


def bisect_left_trace(a: list[int], x: int) -> list[dict]:
    """Run bisect_left and record lo, hi and mid at every comparison."""
    lo, hi, out = 0, len(a), []
    while lo < hi:
        mid = (lo + hi) // 2
        go_right = a[mid] < x
        out.append({"lo": lo, "hi": hi, "mid": mid, "right": go_right})
        if go_right:
            lo = mid + 1
        else:
            hi = mid
    out.append({"lo": lo, "hi": hi, "mid": None, "right": None})
    return out


class BinarySearchViz(PainterViz):
    title = "Binary Search (bisect_left)"
    theory = ("Each comparison halves the candidate range \\( [lo, hi) \\). With \\( n + 1 \\) possible "
              "insertion points, the search ends after at most"
              "\n\n$$\\lceil \\log_2 (n + 1) \\rceil$$\n\ncomparisons.")
    base_interval_ms = 1100

    def params(self):
        return [Param("n", "List length", "int", 16, 1, 31, 1, tooltip="How many sorted values to search."),
                Param("target", "Value to find", "int", 40, -5, 100, 1,
                      tooltip="The search returns the first index whose value is at least this.")]

    def compute(self, p):
        n, x = int(p["n"]), int(p["target"])
        a = sorted_values(n)
        trace = bisect_left_trace(a, x)
        bound = math.ceil(math.log2(n + 1))
        steps = [Step({"a": a, "x": x, "lo": 0, "hi": n, "mid": None},
                      f"Search for **{x}** in {n} sorted values. Every index from 0 to {n} is still a possible "
                      f"answer: the range is **[0, {n})**.")]
        for c, t in enumerate(trace[:-1], start=1):
            lo, hi, mid = t["lo"], t["hi"], t["mid"]
            if t["right"]:
                why = f"a[{mid}] = {a[mid]} < {x}, so the answer is to the right: **lo = {mid + 1}**."
            else:
                why = f"a[{mid}] = {a[mid]} ≥ {x}, so the answer is here or to the left: **hi = {mid}**."
            steps.append(Step({"a": a, "x": x, "lo": lo, "hi": hi, "mid": mid, "right": t["right"]},
                              f"Comparison {c}: range [{lo}, {hi}), mid = ({lo} + {hi}) // 2 = **{mid}**. {why}"))
        end = trace[-1]["lo"]
        comps = len(trace) - 1
        found = end < n and a[end] == x
        where = (f"**{x} is at index {end}.**" if found else
                 f"**{x} is not in the list.** It would be inserted at index **{end}**"
                 + (f", before {a[end]}." if end < n else ", at the end."))
        steps.append(Step({"a": a, "x": x, "lo": end, "hi": end, "mid": None, "done": True},
                          f"lo = hi = {end}. {where} That took **{comps}** comparisons; the bound "
                          f"\\( \\lceil \\log_2({n} + 1) \\rceil \\) is **{bound}**."))
        return steps

    def paint(self, p, rect, step):
        if step is None:
            return
        st, t = step.state, self.theme
        a = st["a"]
        n = len(a)
        if n == 0:
            return
        margin = 24
        cell = min(54.0, (rect.width() - 2 * margin) / n)
        left = rect.left() + (rect.width() - cell * n) / 2
        top = rect.top() + rect.height() * 0.38
        font = QFont(p.font())
        font.setPointSizeF(max(7.0, min(12.0, cell / 3.6)))
        p.setFont(font)
        for i, v in enumerate(a):
            r = QRectF(left + i * cell + 2, top, cell - 4, cell - 4)
            inside = st["lo"] <= i < st["hi"]
            if i == st.get("mid"):
                fill = QColor(t.accent)
            elif inside:
                fill = QColor(t.accent_soft) if not t.accent_soft.startswith("rgba") else QColor(t.surface3)
            else:
                fill = QColor(t.surface2)
            p.setPen(QPen(QColor(t.border_strong if inside else t.border), 1.2))
            p.setBrush(fill)
            p.drawRoundedRect(r, 6, 6)
            p.setPen(QColor(t.on_accent if i == st.get("mid") else (t.chart_text if inside else t.text_faint)))
            p.drawText(r, Qt.AlignmentFlag.AlignCenter, str(v))
            p.setPen(QColor(t.chart_muted))
            p.drawText(QRectF(r.left(), r.bottom() + 4, r.width(), 18), Qt.AlignmentFlag.AlignCenter, str(i))
        # lo and hi markers (hi may equal n, one past the last cell)
        for name, idx, colour, dy in (("lo", st["lo"], t.success, -34), ("hi", st["hi"], t.danger, -18)):
            x = left + idx * cell
            p.setPen(QPen(QColor(colour), 2))
            p.drawLine(int(x), int(top - 6), int(x), int(top + cell))
            p.drawText(QRectF(x - 20, top + dy, 40, 16), Qt.AlignmentFlag.AlignCenter, name)
        p.setPen(QColor(t.chart_text))
        p.drawText(QRectF(rect.left(), rect.top() + 14, rect.width(), 24), Qt.AlignmentFlag.AlignCenter,
                   f"target = {st['x']}    candidate range [{st['lo']}, {st['hi']})")
