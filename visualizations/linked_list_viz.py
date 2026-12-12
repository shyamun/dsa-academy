"""Singly linked lists step by step: insert, delete, reverse and merge, one reference change or move per step."""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainterPath, QPen, QPolygonF

from .engine import Param, PainterViz, Step

MODES = {
    "insert": "Insert a value at a position (dummy node)",
    "delete": "Delete the node at a position (dummy node)",
    "reverse": "Reverse the list in place (prev, cur, nxt)",
    "merge": "Merge two sorted lists by relinking nodes",
}
DUMMY = 0            # node id of the dummy node; real nodes are numbered from 1


def lcg_values(n: int, seed: int, lo: int, hi: int) -> list[int]:
    """n deterministic pseudo-random integers in [lo, hi], so a step can always be recomputed exactly."""
    x, out = 3 + 104729 * seed, []
    for _ in range(n):
        x = (x * 1103515245 + 12345) % 2 ** 31
        out.append(lo + (x >> 8) % (hi - lo + 1))
    return out


class _Heap:
    """Nodes stored by id as [value, next id], so every step can keep an exact snapshot of all the links."""

    def __init__(self):
        self.val: dict[int, object] = {}
        self.nxt: dict[int, int | None] = {}

    def new(self, nid: int, val) -> int:
        self.val[nid], self.nxt[nid] = val, None
        return nid

    def chain(self, ids: list[int]) -> None:
        for a, b in zip(ids, ids[1:]):
            self.nxt[a] = b

    def values_from(self, nid: int | None, limit: int = 1000) -> list:
        out = []
        while nid is not None and len(out) < limit:
            out.append(self.val[nid])
            nid = self.nxt[nid]
        return out

    def snap(self, **extra) -> dict:
        return {"next": dict(self.nxt), **extra}


def insert_trace(values: list[int], index: int, new_val: int) -> tuple[list[dict], _Heap]:
    """Walk prev from the dummy to the node before `index`, then two writes: new.next = prev.next, prev.next = new."""
    h = _Heap()
    h.new(DUMMY, None)
    ids = [h.new(i + 1, v) for i, v in enumerate(values)]
    h.chain([DUMMY] + ids)
    index = max(0, min(index, len(values)))
    events = [h.snap(event="start", ptr={"dummy": DUMMY, "prev": DUMMY})]
    prev, moves = DUMMY, 0
    for _ in range(index):
        prev = h.nxt[prev]
        moves += 1
        events.append(h.snap(event="walk", ptr={"dummy": DUMMY, "prev": prev}, moves=moves))
    new = h.new(len(values) + 1, new_val)
    events.append(h.snap(event="create", ptr={"dummy": DUMMY, "prev": prev, "new": new}, new=new))
    h.nxt[new] = h.nxt[prev]
    events.append(h.snap(event="link_new", ptr={"dummy": DUMMY, "prev": prev, "new": new}, new=new))
    h.nxt[prev] = new
    events.append(h.snap(event="link_prev", ptr={"dummy": DUMMY, "prev": prev, "new": new}, new=new,
                         moves=moves, result=h.values_from(h.nxt[DUMMY])))
    return events, h


def delete_trace(values: list[int], index: int) -> tuple[list[dict], _Heap]:
    """Walk prev to the node before `index`, then one write: prev.next = prev.next.next."""
    h = _Heap()
    h.new(DUMMY, None)
    ids = [h.new(i + 1, v) for i, v in enumerate(values)]
    h.chain([DUMMY] + ids)
    events = [h.snap(event="start", ptr={"dummy": DUMMY, "prev": DUMMY})]
    if not values:
        events.append(h.snap(event="empty", ptr={"dummy": DUMMY}, result=[]))
        return events, h
    index = max(0, min(index, len(values) - 1))
    prev, moves = DUMMY, 0
    for _ in range(index):
        prev = h.nxt[prev]
        moves += 1
        events.append(h.snap(event="walk", ptr={"dummy": DUMMY, "prev": prev}, moves=moves))
    gone = h.nxt[prev]
    events.append(h.snap(event="target", ptr={"dummy": DUMMY, "prev": prev, "gone": gone}, gone=gone))
    h.nxt[prev] = h.nxt[gone]
    events.append(h.snap(event="unlink", ptr={"dummy": DUMMY, "prev": prev}, gone=gone, moves=moves,
                         result=h.values_from(h.nxt[DUMMY])))
    return events, h


def reverse_trace(values: list[int]) -> tuple[list[dict], _Heap]:
    """The three-pointer reversal: save nxt, turn cur's arrow to prev, step forward. One write per node."""
    h = _Heap()
    ids = [h.new(i + 1, v) for i, v in enumerate(values)]
    h.chain(ids)
    head = ids[0] if ids else None
    events = [h.snap(event="start", ptr={"prev": None, "cur": head}, writes=0)]
    prev, cur, writes = None, head, 0
    while cur is not None:
        nxt = h.nxt[cur]
        events.append(h.snap(event="save", ptr={"prev": prev, "cur": cur, "nxt": nxt}, writes=writes))
        h.nxt[cur] = prev
        writes += 1
        events.append(h.snap(event="turn", ptr={"prev": prev, "cur": cur, "nxt": nxt}, writes=writes, turned=cur))
        prev, cur = cur, nxt
        events.append(h.snap(event="step", ptr={"prev": prev, "cur": cur}, writes=writes))
    events.append(h.snap(event="done", ptr={"head": prev}, writes=writes, result=h.values_from(prev)))
    return events, h


def merge_trace(a: list[int], b: list[int]) -> tuple[list[dict], _Heap]:
    """Merge two sorted lists into a dummy node: compare the fronts, attach the smaller (the first list on a tie)."""
    h = _Heap()
    h.new(DUMMY, None)
    ia = [h.new(i + 1, v) for i, v in enumerate(a)]
    ib = [h.new(len(a) + i + 1, v) for i, v in enumerate(b)]
    h.chain(ia)
    h.chain(ib)
    pa, pb = (ia[0] if ia else None), (ib[0] if ib else None)
    tail, compares = DUMMY, 0
    events = [h.snap(event="start", ptr={"tail": tail, "a": pa, "b": pb}, compares=0)]
    while pa is not None and pb is not None:
        compares += 1
        take_a = h.val[pa] <= h.val[pb]
        events.append(h.snap(event="compare", ptr={"tail": tail, "a": pa, "b": pb}, compares=compares,
                             take="a" if take_a else "b"))
        if take_a:
            h.nxt[tail], pa = pa, h.nxt[pa]
        else:
            h.nxt[tail], pb = pb, h.nxt[pb]
        tail = h.nxt[tail]
        events.append(h.snap(event="attach", ptr={"tail": tail, "a": pa, "b": pb}, compares=compares,
                             took="a" if take_a else "b"))
    rest = pa if pa is not None else pb
    h.nxt[tail] = rest
    events.append(h.snap(event="rest", ptr={"tail": tail, "a": pa, "b": pb}, compares=compares,
                         rest="a" if pa is not None else ("b" if pb is not None else None),
                         result=h.values_from(h.nxt[DUMMY])))
    return events, h


def _layout(mode: str, n_a: int, n_b: int, index: int = 0) -> dict[int, tuple[float, float]]:
    """Fixed (column, row) of every node id, so arrows move while nodes stay put."""
    pos: dict[int, tuple[float, float]] = {}
    if mode == "reverse":
        for i in range(n_a):
            pos[i + 1] = (float(i), 0.0)
    elif mode == "merge":
        pos[DUMMY] = (-1.2, 0.5)
        for i in range(n_a):
            pos[i + 1] = (float(i), 0.0)
        for i in range(n_b):
            pos[n_a + i + 1] = (float(i), 1.0)
    else:
        pos[DUMMY] = (0.0, 0.0)
        for i in range(n_a):
            pos[i + 1] = (float(i + 1), 0.0)
        if mode == "insert":
            pos[n_a + 1] = (index + 0.5, -1.0)
    return pos


class LinkedListViz(PainterViz):
    title = "Linked List: Insert, Delete, Reverse and Merge"
    theory = ("A singly linked list is a chain of nodes, each holding a value and a reference to the next node. "
              "Changing the chain means changing references, never moving values.\n\n"
              "- **Insert** at position \\( i \\): walk \\( i \\) links to the node before it, then two writes, "
              "`new.next = prev.next` and `prev.next = new`. The order matters.\n"
              "- **Delete**: walk to the node before, then one write, `prev.next = prev.next.next`.\n"
              "- **Reverse**: save `nxt`, turn `cur.next` back to `prev`, step forward: one write per node, "
              "\\( O(n) \\) time and \\( O(1) \\) space.\n"
              "- **Merge** two sorted lists: compare the two fronts and attach the smaller; at most "
              "\\( m + n - 1 \\) comparisons.\n\n"
              "A **dummy** node in front of the head gives every position a predecessor, so the head needs no "
              "special case.")
    base_interval_ms = 1000

    def params(self):
        return [Param("mode", "Operation", "choice", "insert", choices=tuple(MODES),
                      tooltip="; ".join(f"{k}: {v}" for k, v in MODES.items())),
                Param("n", "List length", "int", 6, 1, 9, 1, tooltip="How many nodes (each list, when merging)."),
                Param("seed", "Input", "int", 1, 1, 9, 1, tooltip="Picks different values of the same length."),
                Param("index", "Position", "int", 2, 0, 9, 1,
                      tooltip="Insert or delete: the 0-based position (clipped to the list).")]

    def compute(self, p):
        mode, n, seed, index = str(p["mode"]), int(p["n"]), int(p["seed"]), int(p["index"])
        if mode == "merge":
            a = sorted(lcg_values(n, seed, 1, 30))
            b = sorted(lcg_values(n, seed + 50, 1, 30))
            return self._merge_steps(a, b)
        values = lcg_values(n, seed, 1, 99)
        if mode == "insert":
            return self._insert_steps(values, min(index, n), lcg_values(1, seed + 20, 1, 99)[0])
        if mode == "delete":
            return self._delete_steps(values, min(index, n - 1))
        return self._reverse_steps(values)

    # ---- captions, built from the traces --------------------------------------------------------------------------
    @staticmethod
    def _state(mode, h, ev, pos, **more):
        return {"mode": mode, "val": dict(h.val), "next": ev["next"], "ptr": ev.get("ptr", {}), "pos": pos, **more}

    @staticmethod
    def _mark_changes(steps):
        """Highlight the arrows whose target changed since the previous step: the writes of this step."""
        before = {}
        for step in steps:
            now = step.state["next"]
            step.state["hot"] = {k for k, v in now.items() if k in before and before[k] != v}
            before = now
        return steps

    def _insert_steps(self, values, index, x):
        events, h = insert_trace(values, index, x)
        pos = _layout("insert", len(values), 0, index)
        steps = []
        for ev in events:
            e = ev["event"]
            hide_new = e in ("start", "walk")
            if e == "start":
                cap = (f"Insert **{x}** at position {index} of {values}. Start **prev** at the dummy node, which "
                       f"stands before position 0.")
            elif e == "walk":
                cap = (f"Move **prev** one link forward ({ev['moves']} of {index}). It must stop on the node "
                       f"**before** position {index}.")
            elif e == "create":
                cap = f"**prev** is in place. Create the new node holding {x}; nothing points at it yet."
            elif e == "link_new":
                cap = ("First write: **new.next = prev.next**. The new node now points at the rest of the list, "
                       "so nothing is lost.")
            else:
                cap = (f"Second write: **prev.next = new**. Done after {ev['moves']} moves and 2 writes; no value "
                       f"moved. The list is now {ev['result']}. Doing the writes in the other order would lose "
                       f"the rest of the list.")
            steps.append(Step(self._state("insert", h, ev, pos, hidden={len(values) + 1} if hide_new else set(),
                                          focus=ev.get("new")), cap))
        return self._mark_changes(steps)

    def _delete_steps(self, values, index):
        events, h = delete_trace(values, index)
        pos = _layout("delete", len(values), 0)
        steps = []
        for ev in events:
            e = ev["event"]
            if e == "start":
                cap = (f"Delete the node at position {index} of {values}. Start **prev** at the dummy node, so even "
                       f"the head has a node before it.")
            elif e == "walk":
                cap = f"Move **prev** one link forward ({ev['moves']} of {index})."
            elif e == "target":
                cap = f"**prev.next** is the node to remove, holding {h.val[ev['gone']]}."
            elif e == "unlink":
                cap = (f"One write: **prev.next = prev.next.next**. The node holding {h.val[ev['gone']]} is no "
                       f"longer reachable from the head (Python frees it once nothing refers to it). The list is "
                       f"now {ev['result']}.")
            else:
                cap = "The list is empty: there is nothing to delete."
            steps.append(Step(self._state("delete", h, ev, pos, faded={ev["gone"]} if e == "unlink" else set(),
                                          focus=ev.get("gone")), cap))
        return self._mark_changes(steps)

    def _reverse_steps(self, values):
        events, h = reverse_trace(values)
        pos = _layout("reverse", len(values), 0)
        steps = []
        for ev in events:
            e, ptr = ev["event"], ev["ptr"]
            name = (lambda k: "None" if ptr.get(k) is None else str(h.val[ptr[k]]))
            if e == "start":
                cap = f"Reverse {values} in place. **prev** starts at None and **cur** at the head."
            elif e == "save":
                cap = f"Save **nxt = cur.next** ({name('nxt')}) before changing anything, or the rest is lost."
            elif e == "turn":
                cap = (f"Turn the arrow round: **cur.next = prev**, so {name('cur')} now points at {name('prev')}. "
                       f"Writes so far: {ev['writes']}.")
            elif e == "step":
                cap = f"Step forward: **prev = cur**, **cur = nxt**. cur is now {name('cur')}."
            else:
                cap = (f"cur is None, so stop. **prev** is the new head. The list reads {ev['result']}, after "
                       f"{ev['writes']} writes, one per node, and no extra list.")
            steps.append(Step(self._state("reverse", h, ev, pos), cap))
        return self._mark_changes(steps)

    def _merge_steps(self, a, b):
        events, h = merge_trace(a, b)
        pos = _layout("merge", len(a), len(b))
        steps = []
        for ev in events:
            e, ptr = ev["event"], ev["ptr"]
            if e == "start":
                cap = (f"Merge the sorted lists a = {a} and b = {b}. **tail** starts at a dummy node; the merged "
                       f"list grows from it.")
            elif e == "compare":
                va, vb = h.val[ptr["a"]], h.val[ptr["b"]]
                rel = "<=" if va <= vb else ">"
                cap = (f"Comparison {ev['compares']}: a's front {va} {rel} b's front {vb}, so take from "
                       f"**{ev['take']}**" + (" (on a tie, a first keeps the merge stable)." if va == vb else "."))
            elif e == "attach":
                cap = (f"Attach it: **tail.next** = that node, then move **tail** to it and **{ev['took']}** to "
                       f"its next node.")
            else:
                left = ev["rest"]
                cap = ("One list is empty. " + (f"Attach the rest of **{left}** in one write, without comparing. "
                                                if left else "")
                       + f"Merged {ev['result']} with {ev['compares']} comparisons (at most "
                       f"{len(a)} + {len(b)} - 1 = {len(a) + len(b) - 1}).")
            steps.append(Step(self._state("merge", h, ev, pos), cap))
        return self._mark_changes(steps)

    # ---- drawing ------------------------------------------------------------------------------------------------
    def paint(self, p, rect, step):
        if step is None:
            return
        st, t = step.state, self.theme
        pos = st["pos"]
        hidden, faded = st.get("hidden", set()), st.get("faded", set())
        ids = [i for i in pos if i not in hidden]
        if not ids:
            return
        cols = [pos[i][0] for i in ids]
        rows = [pos[i][1] for i in ids]
        c0, c1 = min(cols), max(cols)
        r0, r1 = min(rows), max(rows)
        margin = 30
        gap = min(118.0, (rect.width() - 2 * margin) / (c1 - c0 + 1.25))
        w, hgt = gap * 0.62, min(40.0, gap * 0.46)
        row_h = min(150.0, (rect.height() - 120) / max(1.0, r1 - r0 + 1.0))
        left = rect.left() + (rect.width() - gap * (c1 - c0 + 1)) / 2 + gap * 0.15
        top = rect.top() + 70 + (rect.height() - 120 - row_h * (r1 - r0)) / 2 - hgt / 2

        def box(i):
            c, r = pos[i]
            return QRectF(left + (c - c0) * gap, top + (r - r0) * row_h, w, hgt)

        font = QFont(p.font())
        font.setPointSizeF(max(7.5, min(12.0, hgt / 3.2)))
        p.setFont(font)
        ptr_on = {}
        for name, nid in st["ptr"].items():
            if nid is not None and nid in pos and nid not in hidden:
                ptr_on.setdefault(nid, []).append(name)
        focus = st.get("focus")
        # arrows first, so boxes sit on top of them
        for i in ids:
            j = st["next"].get(i)
            r = box(i)
            split = r.left() + r.width() * 0.68
            start = QPointF((split + r.right()) / 2, r.center().y())
            hot = i in st.get("hot", ())
            colour = QColor(t.text_faint if i in faded else (t.accent if hot else t.chart_muted))
            if j is None or j in hidden:
                continue
            skip = pos[j][1] == pos[i][1] and pos[j][0] - pos[i][0] > 1.01   # jumps over a node: bend below it
            self._arrow(p, start, box(j), colour, 2.4 if hot else 1.6, skip)
        for i in ids:
            r = box(i)
            is_dummy = st["mode"] != "reverse" and i == DUMMY
            active = i in ptr_on
            if i in faded:
                fill, text = QColor(t.surface2), QColor(t.text_faint)
            elif i == focus and st["mode"] in ("insert", "delete"):
                fill, text = QColor(t.danger if st["mode"] == "delete" else t.success), QColor(t.on_accent)
            elif active:
                fill, text = QColor(t.surface3), QColor(t.chart_text)
            else:
                fill, text = QColor(t.surface2), QColor(t.chart_text)
            pen = QPen(QColor(t.border_strong if active else t.border), 1.3)
            if is_dummy:
                pen.setStyle(Qt.PenStyle.DashLine)
            p.setPen(pen)
            p.setBrush(fill)
            p.drawRoundedRect(r, 6, 6)
            split = r.left() + r.width() * 0.68
            p.drawLine(QPointF(split, r.top()), QPointF(split, r.bottom()))
            if st["next"].get(i) is None:          # a null link: a slash through the next cell
                p.drawLine(QPointF(split + 4, r.bottom() - 5), QPointF(r.right() - 4, r.top() + 5))
            p.setPen(text)
            label = "D" if is_dummy else str(st["val"][i])
            p.drawText(QRectF(r.left(), r.top(), split - r.left(), r.height()), Qt.AlignmentFlag.AlignCenter, label)
        # pointer labels: below the node on the first row, above it on the others
        colours = {"prev": t.success, "cur": t.danger, "nxt": t.chart_muted, "tail": t.success, "a": t.accent,
                   "b": t.accent, "head": t.success, "new": t.success, "gone": t.danger, "dummy": t.chart_muted}
        small = QFont(font)
        small.setPointSizeF(max(7.0, font.pointSizeF() - 1.5))
        p.setFont(small)
        for nid, names in ptr_on.items():
            r = box(nid)
            below = pos[nid][1] >= 0 and not (st["mode"] == "merge" and pos[nid][1] == 0)
            for k, name in enumerate(names):
                if name == "dummy":
                    continue
                y = r.bottom() + 8 + 16 * k if below else r.top() - 24 - 16 * k
                p.setPen(QColor(colours.get(name, t.accent)))
                p.drawText(QRectF(r.left() - 10, y, r.width() * 0.68 + 20, 16), Qt.AlignmentFlag.AlignCenter, name)
        # headline
        p.setFont(font)
        p.setPen(QColor(t.chart_text))
        head = MODES[st["mode"]]
        p.drawText(QRectF(rect.left(), rect.top() + 12, rect.width(), 24), Qt.AlignmentFlag.AlignCenter, head)

    @staticmethod
    def _arrow(p, start: QPointF, target: QRectF, colour: QColor, width: float, skip: bool = False):
        """A straight arrow to the next node on the right, otherwise a curve (below when it jumps over a node)."""
        end = QPointF(target.left(), target.center().y())
        path = QPainterPath(start)
        same_row = abs(end.y() - start.y()) < 1
        if same_row and end.x() > start.x() and not skip:
            path.lineTo(end)
            tip_dir = QPointF(1, 0)
        else:
            if same_row and skip:                 # jumping forward over a node: bend below the row
                end = QPointF(target.center().x(), target.bottom())
                ctrl = QPointF((start.x() + end.x()) / 2, target.bottom() + 46)
            elif same_row:                        # pointing back: bend above the row
                end = QPointF(target.center().x(), target.top())
                ctrl = QPointF((start.x() + end.x()) / 2, target.top() - 46)
            else:                                 # another row: meet the target's nearer edge
                end = QPointF(target.center().x(), target.top() if target.top() > start.y() else target.bottom())
                ctrl = QPointF((start.x() + end.x()) / 2, (start.y() + end.y()) / 2)
            path.quadTo(ctrl, end)
            d = QPointF(end.x() - ctrl.x(), end.y() - ctrl.y())
            length = max(1e-6, (d.x() ** 2 + d.y() ** 2) ** 0.5)
            tip_dir = QPointF(d.x() / length, d.y() / length)
        p.setPen(QPen(colour, width))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPath(path)
        nx, ny = -tip_dir.y(), tip_dir.x()
        size = 7.0
        back = QPointF(end.x() - tip_dir.x() * size, end.y() - tip_dir.y() * size)
        tip = QPolygonF([end, QPointF(back.x() + nx * size * 0.5, back.y() + ny * size * 0.5),
                         QPointF(back.x() - nx * size * 0.5, back.y() - ny * size * 0.5)])
        p.setBrush(colour)
        p.drawPolygon(tip)
