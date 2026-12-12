"""Two pointers and sliding windows over an array, one pointer move per step."""
from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPen

from .engine import Param, PainterViz, Step

MODES = {
    "pair_sum": "Pair with a target sum (opposite ends)",
    "dedup": "Remove duplicates in place (same direction)",
    "fixed_window": "Largest sum of k in a row (fixed window)",
    "longest_unique": "Longest run without repeats (variable window)",
}
LETTERS = "abcdef"


def lcg_values(n: int, seed: int, lo: int, hi: int) -> list[int]:
    """n deterministic pseudo-random integers in [lo, hi], so a step can always be recomputed exactly."""
    x, out = 1 + 7919 * seed, []
    for _ in range(n):
        x = (x * 1103515245 + 12345) % 2 ** 31
        out.append(lo + (x >> 8) % (hi - lo + 1))
    return out


def make_input(mode: str, n: int, seed: int) -> list[int]:
    if mode == "pair_sum":
        return sorted(set(v for v in lcg_values(3 * n, seed, 1, 4 * n)))[:n]
    if mode == "dedup":
        return sorted(lcg_values(n, seed, 1, max(2, n // 2)))
    if mode == "fixed_window":
        return lcg_values(n, seed, -6, 9)
    return lcg_values(n, seed, 0, len(LETTERS) - 1)


def pair_sum_trace(a: list[int], target: int) -> list[dict]:
    """Opposite-end pointers on a sorted list: move lo up when the sum is too small, hi down when too big."""
    lo, hi, out = 0, len(a) - 1, []
    while lo < hi:
        s = a[lo] + a[hi]
        move = "found" if s == target else ("lo" if s < target else "hi")
        out.append({"lo": lo, "hi": hi, "sum": s, "move": move})
        if move == "found":
            return out
        if move == "lo":
            lo += 1
        else:
            hi -= 1
    out.append({"lo": lo, "hi": hi, "sum": None, "move": "none"})
    return out


def dedup_trace(a: list[int]) -> list[dict]:
    """Keep the first copy of each value of a sorted list at the front: `write` is the next free slot."""
    a = list(a)
    out = []
    if not a:
        return [{"arr": [], "write": 0, "read": None, "kept": None}]
    write = 1
    out.append({"arr": list(a), "write": write, "read": 0, "kept": True})
    for read in range(1, len(a)):
        kept = a[read] != a[write - 1]
        if kept:
            a[write] = a[read]
            write += 1
        out.append({"arr": list(a), "write": write, "read": read, "kept": kept})
    return out


def fixed_window_trace(a: list[int], k: int) -> list[dict]:
    """Slide a window of k values: add the value entering on the right, subtract the one leaving on the left."""
    out = []
    if k <= 0 or k > len(a):
        return out
    s = sum(a[:k])
    best, best_left = s, 0
    out.append({"left": 0, "right": k - 1, "sum": s, "best": best, "best_left": 0, "added": None, "removed": None})
    for right in range(k, len(a)):
        s += a[right] - a[right - k]
        if s > best:
            best, best_left = s, right - k + 1
        out.append({"left": right - k + 1, "right": right, "sum": s, "best": best, "best_left": best_left,
                    "added": a[right], "removed": a[right - k]})
    return out


def longest_unique_trace(a: list[int]) -> list[dict]:
    """Grow the window on the right; when the new value repeats, move the left edge just past its last copy."""
    last: dict[int, int] = {}
    left, best, best_left, out = 0, 0, 0, []
    for right, v in enumerate(a):
        jumped_from = None
        if v in last and last[v] >= left:
            jumped_from = left
            left = last[v] + 1
        last[v] = right
        if right - left + 1 > best:
            best, best_left = right - left + 1, left
        out.append({"left": left, "right": right, "best": best, "best_left": best_left, "jumped_from": jumped_from})
    return out


def _letters(k: int) -> str:
    return f"{k} letter" if k == 1 else f"{k} letters"


class TwoPointersViz(PainterViz):
    title = "Two Pointers and Sliding Window"
    theory = ("Two indices replace a nested loop. Each step moves one of them forward (or the right one backward), "
              "and neither ever moves back, so the work is at most about \\( 2n \\) moves: \\( O(n) \\) instead of "
              "\\( O(n^2) \\).\n\n"
              "- **Opposite ends** on a sorted list: if the sum is too small, only a bigger left value can help.\n"
              "- **Same direction**: a slow `write` index keeps the answer, a fast `read` index scans.\n"
              "- **Fixed window**: add the value entering, subtract the one leaving.\n"
              "- **Variable window**: grow on the right, shrink on the left until the window is valid again.")
    base_interval_ms = 1000

    def params(self):
        return [Param("mode", "Technique", "choice", "pair_sum", choices=tuple(MODES),
                      tooltip="; ".join(f"{k}: {v}" for k, v in MODES.items())),
                Param("n", "Array length", "int", 12, 4, 20, 1, tooltip="How many values in the array."),
                Param("seed", "Input", "int", 1, 1, 9, 1, tooltip="Picks a different array of the same length."),
                Param("target", "Target sum", "int", 30, 2, 160, 1, tooltip="Used by the pair-sum technique."),
                Param("k", "Window size k", "int", 3, 1, 10, 1, tooltip="Used by the fixed-window technique.")]

    def compute(self, p):
        mode, n, seed = str(p["mode"]), int(p["n"]), int(p["seed"])
        a = make_input(mode, n, seed)
        if mode == "pair_sum":
            return self._pair_steps(a, int(p["target"]))
        if mode == "dedup":
            return self._dedup_steps(a)
        if mode == "fixed_window":
            return self._window_steps(a, int(p["k"]))
        return self._unique_steps(a)

    # ---- captions, built from the traces --------------------------------------------------------------------------
    def _pair_steps(self, a, target):
        n = len(a)
        steps = [Step({"mode": "pair_sum", "a": a, "pointers": {"lo": 0, "hi": n - 1}, "target": target},
                      f"Find two values in this sorted list that add up to **{target}**. Start with **lo** at the "
                      f"smallest value and **hi** at the largest.")]
        trace = pair_sum_trace(a, target)
        for c, t in enumerate(trace, start=1):
            lo, hi = t["lo"], t["hi"]
            if t["move"] == "found":
                cap = (f"a[{lo}] + a[{hi}] = {a[lo]} + {a[hi]} = **{t['sum']}**, the target. **Found** after {c} "
                       f"comparisons; checking every pair could take {n * (n - 1) // 2}.")
            elif t["move"] == "lo":
                cap = (f"a[{lo}] + a[{hi}] = {a[lo]} + {a[hi]} = {t['sum']} < {target}. Too small, and a[{hi}] is "
                       f"already the largest value left, so a[{lo}] cannot be in any pair: **lo moves right**.")
            elif t["move"] == "hi":
                cap = (f"a[{lo}] + a[{hi}] = {a[lo]} + {a[hi]} = {t['sum']} > {target}. Too big, and a[{lo}] is "
                       f"already the smallest value left, so a[{hi}] cannot be in any pair: **hi moves left**.")
            else:
                cap = (f"The pointers met. **No pair adds up to {target}.** That took {c - 1} comparisons; checking "
                       f"every pair would take {n * (n - 1) // 2}.")
            state = {"mode": "pair_sum", "a": a, "pointers": {"lo": lo, "hi": hi}, "target": target,
                     "found": t["move"] == "found"}
            steps.append(Step(state, f"Step {c}: {cap}" if t["move"] != "none" else cap))
        return steps

    def _dedup_steps(self, a):
        trace = dedup_trace(a)
        steps = [Step({"mode": "dedup", "a": a, "pointers": {}, "keep": 0},
                      "Keep one copy of each value of this sorted list at the front, in place. **write** is the next "
                      "free slot of the answer; **read** scans every value once.")]
        for t in trace:
            r, w = t["read"], t["write"]
            arr = t["arr"]
            if r == 0:
                cap = f"a[0] = {arr[0]} is always kept. The answer is a[0:1], so **write = 1**."
            elif t["kept"]:
                cap = (f"a[{r}] = {a[r]} differs from the last kept value, so copy it to slot {w - 1} and move "
                       f"**write to {w}**.")
            else:
                cap = f"a[{r}] = {a[r]} equals the last kept value a[{w - 1}]. Skip it; write stays at {w}."
            steps.append(Step({"mode": "dedup", "a": arr, "pointers": {"read": r, "write": w}, "keep": w}, cap))
        final = trace[-1]["write"]
        steps.append(Step({"mode": "dedup", "a": trace[-1]["arr"], "pointers": {"write": final}, "keep": final,
                           "done": True},
                          f"**Done:** the first {final} slots hold the {final} distinct values, after {len(a)} reads "
                          f"and no extra list. The values after slot {final - 1} no longer matter."))
        return steps

    def _window_steps(self, a, k):
        n = len(a)
        k = min(k, n)
        trace = fixed_window_trace(a, k)
        steps = [Step({"mode": "fixed_window", "a": a, "window": None, "k": k},
                      f"Find the largest sum of **{k}** values in a row. Instead of adding {k} values for each of "
                      f"the {n - k + 1} windows, keep a running sum and update it as the window slides.")]
        for t in trace:
            lo, hi = t["left"], t["right"]
            if t["added"] is None:
                cap = f"The first window a[0:{k}] sums to **{t['sum']}**. Best so far: {t['best']}."
            else:
                cap = (f"Slide right: add a[{hi}] = {t['added']}, subtract a[{lo - 1}] = {t['removed']}. "
                       f"Window a[{lo}:{hi + 1}] sums to **{t['sum']}**. Best so far: **{t['best']}** "
                       f"(starting at index {t['best_left']}).")
            steps.append(Step({"mode": "fixed_window", "a": a, "window": (lo, hi), "best": t["best"], "sum": t["sum"],
                               "best_window": (t["best_left"], t["best_left"] + k - 1), "k": k}, cap))
        last = trace[-1]
        steps.append(Step({"mode": "fixed_window", "a": a, "window": None, "k": k, "best": last["best"],
                           "best_window": (last["best_left"], last["best_left"] + k - 1), "done": True},
                          f"**Largest sum: {last['best']}**, for a[{last['best_left']}:{last['best_left'] + k}]. "
                          f"After the first window, each slide did one addition and one subtraction: {2 * (n - k)} "
                          f"updates, instead of {k * (n - k + 1)} values added when every window is summed from "
                          f"scratch."))
        return steps

    def _unique_steps(self, a):
        letters = [LETTERS[v] for v in a]
        trace = longest_unique_trace(a)
        steps = [Step({"mode": "longest_unique", "a": letters, "window": None},
                      "Find the longest run of letters with no letter repeated. The window grows on the right; when "
                      "the new letter is already inside it, the left edge jumps just past that letter's last "
                      "position.")]
        for t in trace:
            lo, hi = t["left"], t["right"]
            ch = letters[hi]
            if t["jumped_from"] is not None:
                cap = (f"'{ch}' at {hi} is already in the window, at index {lo - 1}. Move **left from "
                       f"{t['jumped_from']} to {lo}**. Window [{lo}, {hi}] has {_letters(hi - lo + 1)}.")
            else:
                cap = f"'{ch}' at {hi} is new to the window. Window [{lo}, {hi}] has **{_letters(hi - lo + 1)}**."
            cap += f" Longest so far: **{t['best']}**."
            steps.append(Step({"mode": "longest_unique", "a": letters, "window": (lo, hi), "best": t["best"],
                               "best_window": (t["best_left"], t["best_left"] + t["best"] - 1)}, cap))
        if trace:
            last = trace[-1]
            b, bl = last["best"], last["best_left"]
            cap = (f"**Longest run without repeats: {_letters(b)}**, '{''.join(letters[bl:bl + b])}' at index {bl}. "
                   f"Each pointer only moved forward, so the scan took {len(a)} steps.")
            steps.append(Step({"mode": "longest_unique", "a": letters, "window": None, "best": b,
                               "best_window": (bl, bl + b - 1), "done": True}, cap))
        return steps

    # ---- drawing ------------------------------------------------------------------------------------------------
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
        top = rect.top() + rect.height() * 0.40
        font = QFont(p.font())
        font.setPointSizeF(max(7.0, min(12.0, cell / 3.6)))
        p.setFont(font)
        pointers = st.get("pointers", {})
        window = st.get("window")
        best = st.get("best_window") if st.get("done") or window is None else None
        keep = st.get("keep")
        for i, v in enumerate(a):
            r = QRectF(left + i * cell + 2, top, cell - 4, cell - 4)
            on_pointer = i in pointers.values() and st["mode"] == "pair_sum"
            in_window = window is not None and window[0] <= i <= window[1]
            in_best = best is not None and best[0] <= i <= best[1]
            kept = keep is not None and i < keep
            if on_pointer or (in_best and st.get("done")):
                fill, text = QColor(t.success if st.get("found") or st.get("done") else t.accent), QColor(t.on_accent)
            elif in_window or kept:
                fill, text = QColor(t.surface3), QColor(t.chart_text)
            else:
                fill, text = QColor(t.surface2), QColor(t.text_faint if (window or keep is not None) else t.chart_text)
            p.setPen(QPen(QColor(t.border_strong if (in_window or kept or on_pointer) else t.border), 1.2))
            p.setBrush(fill)
            p.drawRoundedRect(r, 6, 6)
            p.setPen(text)
            p.drawText(r, Qt.AlignmentFlag.AlignCenter, str(v))
            p.setPen(QColor(t.chart_muted))
            p.drawText(QRectF(r.left(), r.bottom() + 4, r.width(), 18), Qt.AlignmentFlag.AlignCenter, str(i))
        # window bracket
        if window is not None:
            x0, x1 = left + window[0] * cell, left + (window[1] + 1) * cell
            p.setPen(QPen(QColor(t.accent), 2.4))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(QRectF(x0, top - 4, x1 - x0, cell + 4), 8, 8)
            for name, x in (("left", x0), ("right", x1)):
                p.drawText(QRectF(x - 30, top - 26, 60, 16), Qt.AlignmentFlag.AlignCenter, name)
        # pointer arrows under the cells
        colours = {"lo": t.success, "hi": t.danger, "read": t.danger, "write": t.success}
        rows = {"lo": 0, "write": 0, "hi": 1, "read": 1}
        for name, idx in pointers.items():
            if idx is None:
                continue
            x = left + idx * cell + cell / 2 if name != "write" else left + idx * cell
            y = top + cell + 34 + 18 * rows.get(name, 0)
            p.setPen(QPen(QColor(colours.get(name, t.accent)), 2))
            p.drawLine(int(x), int(y), int(x), int(top + cell + 18))
            p.drawText(QRectF(x - 30, y, 60, 16), Qt.AlignmentFlag.AlignCenter, name)
        # headline
        p.setPen(QColor(t.chart_text))
        mode = st["mode"]
        if mode == "pair_sum":
            head = f"target = {st['target']}"
            if "lo" in pointers and pointers["lo"] < pointers["hi"]:
                head += f"    a[lo] + a[hi] = {a[pointers['lo']] + a[pointers['hi']]}"
        elif mode == "dedup":
            head = f"kept so far: {keep}"
        elif mode == "fixed_window":
            head = (f"k = {st['k']}" + (f"    window sum = {st['sum']}" if "sum" in st else "")
                    + (f"    best = {st['best']}" if "best" in st else ""))
        else:
            head = "longest without repeats" + (f" = {st['best']}" if "best" in st else "")
        p.drawText(QRectF(rect.left(), rect.top() + 14, rect.width(), 24), Qt.AlignmentFlag.AlignCenter, head)
