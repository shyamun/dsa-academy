"""Hash table operations step by step: separate chaining or linear probing with tombstones."""
from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPen

from .engine import Param, PainterViz, Step

MODES = {
    "chaining": "Separate chaining (a list per bucket)",
    "probing": "Linear probing with tombstones",
}
TOMB = "X"            # marks a removed key in the probing table


def make_ops(n: int, seed: int, capacity: int) -> list[tuple[str, int]]:
    """n deterministic operations: mostly puts, some gets (hits and misses) and removes. Keys are 10..99."""
    x, ops, live = 1 + 7919 * seed, [], []

    def rnd(m: int) -> int:
        nonlocal x
        x = (x * 1103515245 + 12345) % 2 ** 31
        return (x >> 8) % m

    for i in range(n):
        r = rnd(10)
        if live and i >= 3 and r >= 8:
            k = live[rnd(len(live))]
            ops.append(("remove", k))
            live.remove(k)
        elif live and i >= 3 and r >= 6:
            k = live[rnd(len(live))] if rnd(2) == 0 else 10 + rnd(90)
            ops.append(("get", k))
        elif len(live) < capacity - 1:
            k = 10 + rnd(90)
            while k in live:
                k = 10 + rnd(90)
            ops.append(("put", k))
            live.append(k)
        else:
            ops.append(("get", 10 + rnd(90)))
    return ops


def chaining_trace(capacity: int, ops: list[tuple[str, int]]) -> list[dict]:
    """One event per operation: the bucket, the keys compared in order, the result and the table afterwards."""
    buckets: list[list[int]] = [[] for _ in range(capacity)]
    out = []
    for op, k in ops:
        b = k % capacity
        compared, pos = [], None
        for i, key in enumerate(buckets[b]):
            compared.append(key)
            if key == k:
                pos = i
                break
        if op == "put":
            result = "replaced" if pos is not None else "added"
            if pos is None:
                buckets[b].append(k)
        elif op == "get":
            result = "found" if pos is not None else "missing"
        else:
            result = "removed" if pos is not None else "missing"
            if pos is not None:
                buckets[b].pop(pos)
        out.append({"op": op, "key": k, "slot": b, "compared": compared, "result": result,
                    "table": [list(c) for c in buckets]})
    return out


def probing_trace(capacity: int, ops: list[tuple[str, int]]) -> list[dict]:
    """One event per operation: the slots probed in order, the result and the table afterwards.

    A slot holds None (empty), TOMB (a removed key) or a key. A search stops at the key or at an empty slot and
    steps over tombstones. A put reuses the first tombstone it passed, once it knows the key is not there."""
    table: list = [None] * capacity
    out = []
    for op, k in ops:
        home = k % capacity
        path, found, first_tomb = [], None, None
        for step in range(capacity):
            s = (home + step) % capacity
            path.append(s)
            if table[s] is None:
                break
            if table[s] == TOMB:
                if first_tomb is None:
                    first_tomb = s
                continue
            if table[s] == k:
                found = s
                break
        if op == "put":
            if found is not None:
                result, where = "replaced", found
            else:
                empty = path[-1] if table[path[-1]] is None else None
                where = first_tomb if first_tomb is not None else empty
                result = "added" if where is not None else "full"
                if where is not None:
                    table[where] = k
        elif op == "get":
            result, where = ("found" if found is not None else "missing"), found
        else:
            result, where = ("removed" if found is not None else "missing"), found
            if found is not None:
                table[found] = TOMB
        out.append({"op": op, "key": k, "home": home, "path": path, "result": result, "where": where,
                    "table": list(table)})
    return out


def _plural(n: int, word: str) -> str:
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


class HashTableViz(PainterViz):
    title = "Hash Table: Chaining and Probing"
    theory = ("A hash table puts key \\( k \\) in slot \\( h(k) \\bmod m \\). Here \\( h(k) = k \\), so key 23 in a "
              "table of 7 slots goes to slot 2. Two keys with the same slot **collide**.\n\n"
              "- **Separate chaining** keeps a list in each slot and compares the key with each entry of that one "
              "list.\n"
              "- **Linear probing** keeps one key per slot. On a collision it tries the next slot, wrapping round. "
              "A search stops at the key or at an empty slot, so a removed key leaves a **tombstone** (X) that "
              "searches step over.\n\n"
              "The **load factor** \\( \\alpha = n/m \\) controls the cost: the fuller the table, the longer the "
              "chains and probe runs.")
    base_interval_ms = 900

    def params(self):
        return [Param("mode", "Collision handling", "choice", "chaining", choices=tuple(MODES),
                      tooltip="; ".join(f"{k}: {v}" for k, v in MODES.items())),
                Param("capacity", "Slots m", "int", 7, 5, 13, 1, tooltip="Number of slots in the table."),
                Param("n", "Operations", "int", 10, 4, 16, 1, tooltip="How many put, get and remove operations."),
                Param("seed", "Input", "int", 1, 1, 9, 1, tooltip="Picks a different sequence of operations.")]

    def compute(self, p):
        mode, m, n, seed = str(p["mode"]), int(p["capacity"]), int(p["n"]), int(p["seed"])
        ops = make_ops(n, seed, m)
        if mode == "chaining":
            return self._chain_steps(m, ops)
        return self._probe_steps(m, ops)

    # ---- captions, built from the traces --------------------------------------------------------------------------
    def _chain_steps(self, m, ops):
        trace = chaining_trace(m, ops)
        empty = [[] for _ in range(m)]
        steps = [Step({"mode": "chaining", "table": empty, "m": m},
                      f"An empty table with **{m} buckets**. Each key goes in bucket key % {m}; keys that share a "
                      f"bucket go in its list.")]
        prev = empty
        total = 0
        for c, ev in enumerate(trace, start=1):
            k, b, comp = ev["key"], ev["slot"], ev["compared"]
            lead = f"Operation {c}: **{ev['op']}({k})**. {k} % {m} = {b}, so look in bucket {b}."
            for j, key in enumerate(comp):
                same = key == k
                steps.append(Step({"mode": "chaining", "table": prev, "m": m, "slot": b, "cursor": j,
                                   "match": same},
                                  f"{lead} Compare with {key}: {'**equal**' if same else 'not equal'}."))
                lead = f"Operation {c}: **{ev['op']}({k})** in bucket {b}."
            total += len(comp)
            res = ev["result"]
            if res == "added":
                cap = (f"{k} is not in bucket {b} ({_plural(len(comp), 'comparison')}), so **append it**. "
                       f"Bucket {b} now holds {_plural(len(ev['table'][b]), 'key')}.")
            elif res == "replaced":
                cap = f"{k} is already in bucket {b}, so its value is **replaced**; no new entry."
            elif res == "found":
                cap = f"**Found {k}** after {_plural(len(comp), 'comparison')}."
            elif res == "removed":
                cap = f"**Removed {k}** from bucket {b}. The list simply gets shorter."
            else:
                cap = (f"{k} is **not in the table**: bucket {b} ran out after "
                       f"{_plural(len(comp), 'comparison')}, and no other bucket needs checking.")
            size = sum(len(x) for x in ev["table"])
            steps.append(Step({"mode": "chaining", "table": ev["table"], "m": m, "slot": b, "result": res,
                               "key": k},
                              f"{cap} Load factor {size}/{m} = {size / m:.2f}."))
            prev = ev["table"]
        longest = max((len(x) for x in prev), default=0)
        size = sum(len(x) for x in prev)
        steps.append(Step({"mode": "chaining", "table": prev, "m": m, "done": True},
                          f"**Done.** {size} keys in {m} buckets, longest chain {longest}. The {len(ops)} operations "
                          f"made {_plural(total, 'key comparison')} in total, because each one only looked in one "
                          f"bucket."))
        return steps

    def _probe_steps(self, m, ops):
        trace = probing_trace(m, ops)
        empty = [None] * m
        steps = [Step({"mode": "probing", "table": empty, "m": m},
                      f"An empty table with **{m} slots**, one key each. A key starts at slot key % {m} and moves to "
                      f"the next slot while that one is taken.")]
        prev = empty
        total = 0
        for c, ev in enumerate(trace, start=1):
            k, home, path = ev["key"], ev["home"], ev["path"]
            for j, s in enumerate(path):
                v = prev[s]
                if v is None:
                    what = "empty, so the search stops here"
                elif v == TOMB:
                    what = "a tombstone, so keep going"
                elif v == k:
                    what = f"holds {k}: **found**"
                else:
                    what = f"holds {v}, not {k}: try the next slot"
                head = (f"Operation {c}: **{ev['op']}({k})**. {k} % {m} = {home}. " if j == 0
                        else f"Operation {c}: **{ev['op']}({k})**. ")
                steps.append(Step({"mode": "probing", "table": prev, "m": m, "path": path[:j + 1], "cursor": s},
                                  f"{head}Slot {s} is {what}."))
            total += len(path)
            res, where = ev["result"], ev["where"]
            if res == "added":
                reused = prev[where] == TOMB
                cap = (f"{k} is not in the table, so it goes in slot {where}"
                       + (", **reusing a tombstone**." if reused else ".")
                       + f" That took {_plural(len(path), 'probe')}.")
            elif res == "replaced":
                cap = f"{k} is already in slot {where}, so its value is **replaced**."
            elif res == "found":
                cap = f"**Found {k}** in slot {where} after {_plural(len(path), 'probe')}."
            elif res == "removed":
                cap = (f"**Removed {k}** from slot {where}, leaving a **tombstone**. An empty slot here would stop "
                       f"later searches early and hide keys stored after it.")
            elif res == "full":
                cap = f"Every slot is taken, so {k} cannot be added. A real table resizes long before this."
            else:
                if prev[path[-1]] is None:
                    cap = (f"{k} is **not in the table**: the search reached an empty slot after "
                           f"{_plural(len(path), 'probe')}.")
                else:
                    cap = (f"{k} is **not in the table**, but with no empty slot left to stop at, the search checked "
                           f"all {m} slots. Tombstones still count as taken, which is why tables rebuild themselves "
                           f"when too many pile up.")
            live = sum(1 for v in ev["table"] if v is not None and v != TOMB)
            steps.append(Step({"mode": "probing", "table": ev["table"], "m": m, "path": path, "result": res,
                               "where": where, "key": k},
                              f"{cap} Load factor {live}/{m} = {live / m:.2f}."))
            prev = ev["table"]
        live = sum(1 for v in prev if v is not None and v != TOMB)
        tombs = sum(1 for v in prev if v == TOMB)
        steps.append(Step({"mode": "probing", "table": prev, "m": m, "done": True},
                          f"**Done.** {live} keys and {_plural(tombs, 'tombstone')} in {m} slots. The {len(ops)} "
                          f"operations probed {_plural(total, 'slot')} in total."))
        return steps

    # ---- drawing ------------------------------------------------------------------------------------------------
    def paint(self, p, rect, step):
        if step is None:
            return
        st, t = step.state, self.theme
        font = QFont(p.font())
        p.setFont(font)
        if st["mode"] == "chaining":
            self._paint_chaining(p, rect, st, t, font)
        else:
            self._paint_probing(p, rect, st, t, font)

    def _box(self, p, r, text, fill, fg, border):
        p.setPen(QPen(QColor(border), 1.2))
        p.setBrush(QColor(fill))
        p.drawRoundedRect(r, 6, 6)
        p.setPen(QColor(fg))
        p.drawText(r, Qt.AlignmentFlag.AlignCenter, text)

    def _paint_chaining(self, p, rect, st, t, font):
        table, m = st["table"], st["m"]
        top_pad = 40
        row = min(40.0, (rect.height() - top_pad - 16) / m)
        cell = min(56.0, row * 1.5)
        font.setPointSizeF(max(7.0, min(12.0, row / 3.2)))
        p.setFont(font)
        x0 = rect.left() + 30
        slot = st.get("slot")
        for b in range(m):
            y = rect.top() + top_pad + b * row
            active = b == slot
            r = QRectF(x0, y + 2, cell, row - 4)
            self._box(p, r, str(b), t.surface3 if active else t.surface2,
                      t.chart_text, t.accent if active else t.border)
            # arrow into the chain
            p.setPen(QPen(QColor(t.chart_muted), 1.2))
            p.drawLine(int(r.right()), int(r.center().y()), int(r.right() + 16), int(r.center().y()))
            for j, key in enumerate(table[b]):
                kr = QRectF(r.right() + 18 + j * (cell + 14), y + 2, cell, row - 4)
                fill, fg, border = t.surface2, t.chart_text, t.border
                if active and st.get("cursor") == j:
                    fill = t.success if st.get("match") else t.accent
                    fg = t.on_accent
                elif active and st.get("result") in ("added", "found", "replaced") and key == st.get("key"):
                    fill, fg = t.success, t.on_accent
                elif active and st.get("cursor") is not None and j < st["cursor"]:
                    border = t.border_strong
                self._box(p, kr, str(key), fill, fg, border)
                if j + 1 < len(table[b]):
                    p.setPen(QPen(QColor(t.chart_muted), 1.2))
                    p.drawLine(int(kr.right()), int(kr.center().y()), int(kr.right() + 14), int(kr.center().y()))
        size = sum(len(c) for c in table)
        p.setPen(QColor(t.chart_text))
        p.drawText(QRectF(rect.left(), rect.top() + 10, rect.width(), 22), Qt.AlignmentFlag.AlignCenter,
                   f"bucket = key % {m}    keys = {size}    load factor = {size / m:.2f}")

    def _paint_probing(self, p, rect, st, t, font):
        table, m = st["table"], st["m"]
        margin = 24
        cell = min(58.0, (rect.width() - 2 * margin) / m)
        font.setPointSizeF(max(7.0, min(12.0, cell / 3.6)))
        p.setFont(font)
        left = rect.left() + (rect.width() - cell * m) / 2
        top = rect.top() + rect.height() * 0.40
        path = st.get("path") or []
        cursor = st.get("cursor")
        for i, v in enumerate(table):
            r = QRectF(left + i * cell + 2, top, cell - 4, cell - 4)
            text = "" if v is None else str(v)
            fill, fg, border = t.surface2, t.chart_text, t.border
            if v == TOMB:
                fg = t.danger
            if i in path:
                fill, border = t.surface3, t.border_strong
            if i == cursor:
                fill, fg, border = t.accent, t.on_accent, t.accent
            if st.get("where") == i and st.get("result") in ("added", "found", "replaced"):
                fill, fg, border = t.success, t.on_accent, t.success
            self._box(p, r, text, fill, fg, border)
            p.setPen(QColor(t.chart_muted))
            p.drawText(QRectF(r.left(), r.bottom() + 4, r.width(), 18), Qt.AlignmentFlag.AlignCenter, str(i))
        # probe path as arrows above the cells
        p.setPen(QPen(QColor(t.accent), 2))
        for a, b in zip(path, path[1:]):
            xa, xb = left + a * cell + cell / 2, left + b * cell + cell / 2
            y = top - 14
            if b > a:
                p.drawLine(int(xa), int(y), int(xb), int(y))
            else:                                   # wrapped round to slot 0
                p.drawLine(int(xa), int(y), int(left + m * cell), int(y))
                p.drawLine(int(left), int(y), int(xb), int(y))
            p.drawLine(int(xb), int(y), int(xb), int(top - 4))
        live = sum(1 for v in table if v is not None and v != TOMB)
        tombs = sum(1 for v in table if v == TOMB)
        p.setPen(QColor(t.chart_text))
        p.drawText(QRectF(rect.left(), rect.top() + 14, rect.width(), 24), Qt.AlignmentFlag.AlignCenter,
                   f"start = key % {m}    keys = {live}    tombstones = {tombs}    load factor = {live / m:.2f}")
