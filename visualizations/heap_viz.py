"""heapq push and pop on a binary min-heap: every comparison and swap, as a tree and as the list."""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPen

from .engine import Param, PainterViz, Step


def lcg_values(n: int, seed: int = 7) -> list[int]:
    out, s = [], seed
    for _ in range(n):
        s = (s * 1103515245 + 12345) % 2 ** 31
        out.append(s % 90 + 10)
    return out


def push_trace(h: list[int], x: int, steps: list[tuple]) -> None:
    """Append x and sift it up, recording (heap, compared, swapped, text)."""
    h.append(x)
    i = len(h) - 1
    steps.append((list(h), (i,), False, f"Push **{x}**: append it at index {i}, the next free leaf."))
    while i > 0:
        parent = (i - 1) // 2
        if h[i] < h[parent]:
            steps.append((list(h), (i, parent), False,
                          f"{h[i]} < parent {h[parent]} (index {parent}): swap them."))
            h[i], h[parent] = h[parent], h[i]
            steps.append((list(h), (parent, i), True, f"Swapped. {x} is now at index {parent}."))
            i = parent
        else:
            steps.append((list(h), (i, parent), False,
                          f"{h[i]} ≥ parent {h[parent]} (index {parent}): the heap property holds, stop."))
            return
    steps.append((list(h), (0,), False, f"{x} reached the root: it is the new smallest item."))


def pop_trace(h: list[int], steps: list[tuple]) -> int:
    """Remove the root, move the last leaf to the top and sift it down."""
    smallest = h[0]
    last = h.pop()
    if not h:
        steps.append(([], (), False, f"Pop **{smallest}**: it was the only item."))
        return smallest
    h[0] = last
    steps.append((list(h), (0,), False,
                  f"Pop **{smallest}** (the root). Move the last leaf, {last}, to the root and sift it down."))
    i, n = 0, len(h)
    while True:
        left, right = 2 * i + 1, 2 * i + 2
        if left >= n:
            steps.append((list(h), (i,), False, f"{h[i]} is a leaf now: done."))
            return smallest
        child = right if right < n and h[right] < h[left] else left
        if h[child] < h[i]:
            steps.append((list(h), (i, child), False,
                          f"Smaller child of {h[i]} is {h[child]} (index {child}): swap them."))
            h[i], h[child] = h[child], h[i]
            steps.append((list(h), (child, i), True, f"Swapped. {last} moves down to index {child}."))
            i = child
        else:
            steps.append((list(h), (i, child), False,
                          f"{h[i]} ≤ its smaller child {h[child]}: the heap property holds, stop."))
            return smallest


class HeapViz(PainterViz):
    title = "Binary Heap: Push and Pop"
    theory = ("The list is a complete binary tree: index \\( k \\) has children \\( 2k+1 \\) and \\( 2k+2 \\), "
              "and its parent is \\( \\lfloor (k-1)/2 \\rfloor \\). Push and pop move one item along one "
              "root-to-leaf path of length at most \\( \\lfloor \\log_2 n \\rfloor \\).")
    base_interval_ms = 900

    def params(self):
        return [Param("count", "Values to push", "int", 9, 2, 15, 1, tooltip="How many values to push."),
                Param("pops", "Pops afterwards", "int", 2, 0, 5, 1, tooltip="How many times to pop the smallest."),
                Param("order", "Push order", "choice", "pseudo-random", choices=("pseudo-random", "falling"),
                      tooltip="Falling order makes every new item climb to the root: the worst case.")]

    def compute(self, p):
        n = int(p["count"])
        values = lcg_values(n) if p["order"] == "pseudo-random" else list(range(10 * n, 0, -10))
        raw: list[tuple] = []
        h: list[int] = []
        for x in values:
            push_trace(h, x, raw)
        popped = []
        for _ in range(min(int(p["pops"]), n)):
            popped.append(pop_trace(h, raw))
        comparisons = sum(1 for r in raw if len(r[1]) == 2 and not r[2])
        steps = [Step({"heap": [], "hl": (), "swap": False},
                      f"Values to push: {', '.join(map(str, values))}. The heap starts empty.")]
        steps += [Step({"heap": hp, "hl": hl, "swap": sw}, text) for hp, hl, sw, text in raw]
        steps.append(Step({"heap": list(h), "hl": (), "swap": False},
                          f"Finished: **{comparisons}** comparisons in total."
                          + (f" Popped in order: {', '.join(map(str, popped))}." if popped else "")
                          + f" The list is `{h}`; only index 0 is guaranteed to be the smallest."))
        return steps

    def paint(self, p, rect, step):
        if step is None:
            return
        t, st = self.theme, step.state
        h, hl = st["heap"], st["hl"]
        font = QFont(p.font())
        font.setPointSizeF(10.5)
        p.setFont(font)
        tree_h = rect.height() * 0.68
        r = 17.0
        pos = []
        for i in range(len(h)):
            depth = (i + 1).bit_length() - 1
            first = 2 ** depth - 1
            slots = 2 ** depth
            x = rect.left() + rect.width() * (i - first + 0.5) / slots
            y = rect.top() + 34 + depth * min(70.0, (tree_h - 50) / 4)
            pos.append(QPointF(x, y))
        p.setPen(QPen(QColor(t.chart_axis), 1.4))
        for i in range(1, len(h)):
            p.drawLine(pos[i], pos[(i - 1) // 2])
        for i, v in enumerate(h):
            hot = i in hl
            colour = t.success if (hot and st["swap"]) else (t.accent if hot else t.surface3)
            p.setPen(QPen(QColor(t.border_strong), 1.2))
            p.setBrush(QColor(colour))
            p.drawEllipse(pos[i], r, r)
            p.setPen(QColor(t.on_accent if hot else t.chart_text))
            p.drawText(QRectF(pos[i].x() - r, pos[i].y() - r, 2 * r, 2 * r), Qt.AlignmentFlag.AlignCenter, str(v))
        # the same heap as a list
        n = max(1, len(h))
        cell = min(44.0, (rect.width() - 40) / max(n, 8))
        left = rect.left() + (rect.width() - cell * n) / 2
        top = rect.top() + tree_h + 10
        for i, v in enumerate(h):
            box = QRectF(left + i * cell + 2, top, cell - 4, cell - 4)
            hot = i in hl
            p.setPen(QPen(QColor(t.border_strong), 1.0))
            p.setBrush(QColor(t.success if (hot and st["swap"]) else (t.accent if hot else t.surface2)))
            p.drawRoundedRect(box, 5, 5)
            p.setPen(QColor(t.on_accent if hot else t.chart_text))
            p.drawText(box, Qt.AlignmentFlag.AlignCenter, str(v))
            p.setPen(QColor(t.chart_muted))
            p.drawText(QRectF(box.left(), box.bottom() + 2, box.width(), 16), Qt.AlignmentFlag.AlignCenter, str(i))
