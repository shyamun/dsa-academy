"""Recursion: the call stack and the recursion tree, built by running the function and recording every call."""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPen

from .engine import Param, PainterViz, Step

FUNCTIONS = ("factorial", "fibonacci", "fast power")
MAX_N = {"factorial": 8, "fibonacci": 6, "fast power": 40}


class _Tracer:
    """Records calls and returns. Each event snapshots the stack and the node statuses."""

    def __init__(self):
        self.nodes: list[dict] = []          # label, parent, depth, value, status ("active"/"done"/"memo")
        self.stack: list[int] = []
        self.notes: dict[int, str] = {}
        self.events: list[dict] = []

    def call(self, label: str) -> int:
        parent = self.stack[-1] if self.stack else None
        nid = len(self.nodes)
        self.nodes.append({"label": label, "parent": parent, "depth": len(self.stack), "value": None,
                           "status": "active"})
        self.stack.append(nid)
        self.notes[nid] = "running"
        return nid

    def note(self, nid: int, text: str) -> None:
        self.notes[nid] = text

    def ret(self, nid: int, value, status: str = "done") -> None:
        self.nodes[nid]["value"] = value
        self.nodes[nid]["status"] = status
        self.stack.pop()

    def snap(self, kind: str, nid: int, caption: str) -> None:
        self.events.append({"kind": kind, "node": nid, "caption": caption,
                            "stack": [(self.nodes[i]["label"], self.notes[i]) for i in self.stack],
                            "count": len(self.nodes),
                            "status": [(n["status"], n["value"]) for n in self.nodes]})


def trace_factorial(n: int) -> _Tracer:
    t = _Tracer()

    def fact(k: int) -> int:
        nid = t.call(f"fact({k})")
        if k <= 1:
            t.note(nid, "base case")
            t.snap("call", nid, f"Call **fact({k})**. Since {k} ≤ 1 this is the **base case**: no further call.")
            t.ret(nid, 1)
            t.snap("return", nid, f"fact({k}) returns **1**. Its frame is removed from the stack.")
            return 1
        t.note(nid, f"{k} × fact({k - 1})")
        t.snap("call", nid, f"Call **fact({k})**. It needs fact({k - 1}) first, so it waits at "
                            f"`{k} * fact({k - 1})` and a new frame goes on top.")
        sub = fact(k - 1)
        t.note(nid, f"{k} × {sub}")
        t.ret(nid, k * sub)
        t.snap("return", nid, f"fact({k - 1}) gave {sub}, so fact({k}) returns {k} × {sub} = **{k * sub}**.")
        return k * sub

    fact(n)
    return t


def trace_fibonacci(n: int, memo_on: bool) -> _Tracer:
    t = _Tracer()
    memo: dict[int, int] = {}

    def fib(k: int) -> int:
        nid = t.call(f"fib({k})")
        if k < 2:
            t.note(nid, "base case")
            t.snap("call", nid, f"Call **fib({k})**: a **base case**, so it returns {k} at once.")
            t.ret(nid, k)
            t.snap("return", nid, f"fib({k}) returns **{k}**.")
            return k
        if memo_on and k in memo:
            t.note(nid, "memo lookup")
            t.snap("call", nid, f"Call **fib({k})**: already in the memo, so no further calls.")
            t.ret(nid, memo[k], "memo")
            t.snap("return", nid, f"fib({k}) returns **{memo[k]}** from the memo.")
            return memo[k]
        t.note(nid, f"fib({k - 1}) + fib({k - 2})")
        t.snap("call", nid, f"Call **fib({k})**. It calls fib({k - 1}) first and waits.")
        a = fib(k - 1)
        t.note(nid, f"{a} + fib({k - 2})")
        t.snap("resume", nid, f"Back in **fib({k})** with fib({k - 1}) = {a}. Now it calls fib({k - 2}).")
        b = fib(k - 2)
        t.note(nid, f"{a} + {b}")
        if memo_on:
            memo[k] = a + b
        t.ret(nid, a + b)
        extra = " and stores it in the memo" if memo_on else ""
        t.snap("return", nid, f"fib({k}) returns {a} + {b} = **{a + b}**{extra}.")
        return a + b

    fib(n)
    return t


def trace_power(n: int) -> _Tracer:
    t = _Tracer()

    def power(k: int) -> int:
        nid = t.call(f"pow(2, {k})")
        if k == 0:
            t.note(nid, "base case")
            t.snap("call", nid, "Call **pow(2, 0)**: the **base case**, which returns 1.")
            t.ret(nid, 1)
            t.snap("return", nid, "pow(2, 0) returns **1**.")
            return 1
        t.note(nid, f"half = pow(2, {k // 2})")
        t.snap("call", nid, f"Call **pow(2, {k})**. It makes **one** call, on {k} // 2 = {k // 2}.")
        half = power(k // 2)
        result = half * half * (2 if k % 2 else 1)
        how = f"{half}² × 2" if k % 2 else f"{half}²"
        t.note(nid, how)
        t.ret(nid, result)
        odd = f" ({k} is odd, so one extra factor of 2)" if k % 2 else ""
        t.snap("return", nid, f"pow(2, {k}) returns {how} = **{result}**{odd}.")
        return result

    power(n)
    return t


def tree_layout(nodes: list[dict]) -> list[tuple[float, int]]:
    """x from the order of leaves (parents centred over their children), y = depth."""
    children: dict[int, list[int]] = {i: [] for i in range(len(nodes))}
    for i, nd in enumerate(nodes):
        if nd["parent"] is not None:
            children[nd["parent"]].append(i)
    xs = [0.0] * len(nodes)
    next_leaf = [0]

    def place(i: int) -> float:
        if not children[i]:
            xs[i] = float(next_leaf[0])
            next_leaf[0] += 1
        else:
            kid_x = [place(c) for c in children[i]]
            xs[i] = sum(kid_x) / len(kid_x)
        return xs[i]

    if nodes:
        place(0)
    return [(xs[i], nodes[i]["depth"]) for i in range(len(nodes))]


class RecursionViz(PainterViz):
    title = "Recursion: Call Stack and Recursion Tree"
    theory = ("Every call that has started and not yet returned keeps a **frame** on the call stack. The stack "
              "(left) shows the frames waiting right now, newest on top. The tree (right) shows every call made so "
              "far: each call's children are the calls it made.\n\n"
              "The number of nodes in the tree is the number of calls (the time), and the deepest the stack gets "
              "is the extra memory. Plain Fibonacci makes \\( 2F(n+1) - 1 \\) calls; with a memo it makes "
              "\\( 2n - 1 \\). Fast power halves the exponent, so its tree is a chain only "
              "\\( \\lfloor \\log_2 n \\rfloor + 2 \\) calls long.")
    base_interval_ms = 900

    def params(self):
        return [Param("func", "Function", "choice", "fibonacci", choices=list(FUNCTIONS),
                      tooltip="Which recursive function to run."),
                Param("n", "n", "int", 4, 0, 40, 1,
                      tooltip="Input size. Capped at 8 for factorial and 6 for Fibonacci so the tree fits."),
                Param("memo", "Memoise Fibonacci", "bool", False,
                      tooltip="Store each Fibonacci value the first time it is computed.")]

    def compute(self, p):
        func = p["func"] if p["func"] in FUNCTIONS else "fibonacci"
        n = max(0, min(int(p["n"]), MAX_N[func]))
        if func == "factorial":
            n = max(n, 1)
            tr = trace_factorial(n)
        elif func == "fibonacci":
            tr = trace_fibonacci(n, bool(p["memo"]))
        else:
            tr = trace_power(n)
        layout = tree_layout(tr.nodes)
        labels = [nd["label"] for nd in tr.nodes]
        parents = [nd["parent"] for nd in tr.nodes]
        capped = "" if n == int(p["n"]) else f" (n is capped at {n} for {func} so the tree fits)"
        steps = [Step({"stack": [], "count": 0, "status": [], "layout": layout, "labels": labels,
                       "parents": parents, "active": None, "deepest": 0},
                      f"Run **{func}** with n = {n}{capped}. Press play or step forward to watch each call.")]
        deepest = 0
        for ev in tr.events:
            deepest = max(deepest, len(ev["stack"]))
            steps.append(Step({"stack": ev["stack"], "count": ev["count"], "status": ev["status"],
                               "layout": layout, "labels": labels, "parents": parents, "active": ev["node"],
                               "kind": ev["kind"], "deepest": deepest},
                              ev["caption"] + f" Stack depth now {len(ev['stack'])}."))
        result = tr.nodes[0]["value"]
        calls = len(tr.nodes)
        last = steps[-1]
        steps.append(Step(dict(last.state, active=None, kind="end"),
                          f"Finished: the answer is **{result}**. **{calls}** calls in total, and the stack was "
                          f"at most **{deepest}** frames deep."))
        return steps

    def paint(self, p, rect, step):
        if step is None:
            return
        st, t = step.state, self.theme
        font = QFont(p.font())
        font.setPointSizeF(10.0)
        p.setFont(font)
        # ---- left: the call stack ----
        stack_w = min(300.0, rect.width() * 0.34)
        sx = rect.left() + 16
        p.setPen(QColor(t.chart_text))
        p.drawText(QRectF(sx, rect.top() + 8, stack_w, 20), Qt.AlignmentFlag.AlignLeft, "Call stack (newest on top)")
        frame_h = min(40.0, (rect.height() - 70) / max(1, len(st["stack"]) + 1))
        base_y = rect.bottom() - 20
        p.setPen(QPen(QColor(t.border_strong), 2))
        p.drawLine(QPointF(sx, base_y), QPointF(sx + stack_w, base_y))
        for i, (label, note) in enumerate(st["stack"]):
            r = QRectF(sx, base_y - (i + 1) * frame_h + 2, stack_w, frame_h - 4)
            top = i == len(st["stack"]) - 1
            p.setPen(QPen(QColor(t.border_strong if top else t.border), 1.2))
            p.setBrush(QColor(t.accent) if top else QColor(t.surface2))
            p.drawRoundedRect(r, 6, 6)
            p.setPen(QColor(t.on_accent if top else t.chart_text))
            p.drawText(r.adjusted(10, 0, -8, 0), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                       f"{label}    {note}")
        if not st["stack"]:
            p.setPen(QColor(t.chart_muted))
            p.drawText(QRectF(sx, base_y - 30, stack_w, 24), Qt.AlignmentFlag.AlignCenter, "(empty)")
        # ---- right: the recursion tree ----
        tx0 = sx + stack_w + 30
        tw = rect.right() - 16 - tx0
        count = st["count"]
        layout = st["layout"]
        p.setPen(QColor(t.chart_text))
        p.drawText(QRectF(tx0, rect.top() + 8, tw, 20), Qt.AlignmentFlag.AlignLeft,
                   f"Recursion tree: {count} call{'s' if count != 1 else ''} so far, deepest stack {st['deepest']}")
        if not layout:
            return
        raw_max_x = max(x for x, _ in layout)
        max_x = raw_max_x or 1.0
        max_y = max(y for _, y in layout) or 1
        spacing = tw / (max_x + 1)
        compact = spacing < 62                 # wide trees: show the argument and the value on two lines
        node_w = min(76.0, spacing - 3) if compact else min(96.0, spacing)
        node_h = 32.0 if compact else 24.0
        th = rect.height() - 82
        if compact:
            p.setPen(QColor(t.chart_muted))
            p.drawText(QRectF(tx0, rect.top() + 28, tw, 18), Qt.AlignmentFlag.AlignLeft,
                       "Each node shows its argument and, once it returns, its value.")

        def pos(i):
            x, y = layout[i]
            px = tx0 + node_w / 2 + (x / max_x if raw_max_x else 0.5) * (tw - node_w)
            py = rect.top() + 56 + node_h / 2 + (y / max_y if max_y else 0) * (th - node_h)
            return QPointF(px, py)

        small = QFont(font)
        small.setPointSizeF(max(7.0, min(9.5, node_w / (4.2 if compact else 7.5))))
        p.setFont(small)
        for i in range(count):
            par = st["parents"][i]
            if par is not None:
                p.setPen(QPen(QColor(t.chart_axis), 1.2))
                p.drawLine(pos(par), pos(i))
        for i in range(count):
            status, value = st["status"][i]
            c = pos(i)
            r = QRectF(c.x() - node_w / 2 + 2, c.y() - node_h / 2, node_w - 4, node_h)
            if i == st.get("active"):
                fill, pen, txt = QColor(t.accent), QColor(t.border_strong), QColor(t.on_accent)
            elif status == "active":
                fill, pen, txt = QColor(t.surface3), QColor(t.accent), QColor(t.chart_text)
            elif status == "memo":
                fill, pen, txt = QColor(t.surface2), QColor(t.success), QColor(t.chart_text)
            else:
                fill, pen, txt = QColor(t.surface2), QColor(t.border), QColor(t.chart_muted)
            p.setPen(QPen(pen, 1.4))
            p.setBrush(fill)
            p.drawRoundedRect(r, 5, 5)
            p.setPen(txt)
            label = st["labels"][i]
            if compact:
                arg = label[label.index("(") + 1:-1]
                text = arg if value is None else f"{arg}\n={value}"
            else:
                text = label if value is None else f"{label}={value}"
            p.drawText(r, Qt.AlignmentFlag.AlignCenter, text)
        p.setFont(font)
