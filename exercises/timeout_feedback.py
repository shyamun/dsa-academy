"""Feedback for a challenge check that ran out of time (feature 12 in APP_FEATURES.md).

The test harness prints one result per test as soon as the test finishes, so after a timeout the results that did
arrive are exactly the tests that finished, in order. The next test is the one that ran out of time.

`slow_spots(code)` reads the learner's code (without running it) and points at the usual causes of slow Python:
a loop inside a loop (also a call, inside a loop, to a function of the learner's that loops), a whole-list operation
inside a loop (including `pop` from the middle of a list), a list used for membership tests, repeated string or list
concatenation, and recursion that calls itself more than once without a memo. These are suggestions, so the wording
says "likely".
"""
from __future__ import annotations

import ast
import html
from dataclasses import dataclass, field

_LOOPS = (ast.For, ast.AsyncFor, ast.While)
_COMPS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
_WHOLE_LIST_FUNCS = {"sum", "max", "min", "sorted", "list", "tuple", "set", "any", "all", "reversed"}
_CACHE_DECORATORS = {"cache", "lru_cache", "cached"}

# Order of the messages when several apply: the most specific first.
_RANK = {"recursion": 0, "stuck_mid": 0, "pop0": 1, "insert0": 1, "pop_mid": 1, "list_in": 2, "method": 2, "whole": 3, "per_call": 3,
         "loop_call": 3, "slice": 4,
         "concat": 4, "string": 4, "nested": 5, "big_range": 6}
_KEY_FUNCS = {"sorted", "min", "max", "sort", "nlargest", "nsmallest"}


@dataclass
class TimeoutReport:
    passed: int                     # tests that finished and passed
    finished: int                   # tests that finished (passed or failed)
    total: int
    slow_test: str | None           # the test expression that was running when time ran out
    spots: list[tuple[int, str]] = field(default_factory=list)
    html: str = ""


def _name(node) -> str | None:
    return node.id if isinstance(node, ast.Name) else None


def _is_zero(node) -> bool:
    return isinstance(node, ast.Constant) and node.value == 0 and not isinstance(node.value, bool)


class _Scanner(ast.NodeVisitor):
    def __init__(self, looping_funcs: frozenset = frozenset()):
        self.looping_funcs = looping_funcs   # the learner's own functions that contain a loop
        self.current: str | None = None      # name of the function being scanned
        self.depth = 0
        self.found: dict[int, tuple[str, str]] = {}
        self.list_names: set[str] = set()
        self.str_names: set[str] = set()
        self.params: set[str] = set()
        self.method: str | None = None       # name of the class method being scanned (called once per operation)

    def add(self, node, kind: str, text: str) -> None:
        line = getattr(node, "lineno", 0)
        old = self.found.get(line)
        if old is None or _RANK[kind] < _RANK[old[0]]:
            self.found[line] = (kind, text)

    # -- what kind of value a name holds (only simple, local evidence)
    def note_assign(self, target, value) -> None:
        if isinstance(target, ast.Tuple) and isinstance(value, ast.Tuple) and len(target.elts) == len(value.elts):
            for t, v in zip(target.elts, value.elts):      # a, b = [], 0
                self.note_assign(t, v)
            return
        name = _name(target)
        if name is None:
            return
        if isinstance(value, (ast.List, ast.ListComp)) or (
                isinstance(value, ast.Call) and _name(value.func) == "list"):
            self.list_names.add(name)
        elif isinstance(value, ast.Constant) and isinstance(value.value, str) or isinstance(value, ast.JoinedStr):
            self.str_names.add(name)
        else:
            self.list_names.discard(name)
            self.str_names.discard(name)

    def visit_Assign(self, node):
        for t in node.targets:
            self.note_assign(t, node.value)
            if (self.depth and isinstance(node.value, ast.BinOp) and isinstance(node.value.op, ast.Add)
                    and _name(node.value.left) is not None and _name(node.value.left) == _name(t)
                    and isinstance(node.value.right, (ast.List, ast.ListComp))):
                self.add(node, "concat", f"`{_name(t)} = {_name(t)} + [...]` inside a loop builds a new list every "
                                         "time, copying everything so far: O(n²) in total. Use `.append` or "
                                         "`.extend`.")
        self.generic_visit(node)

    def visit_AnnAssign(self, node):
        if node.value is not None:
            self.note_assign(node.target, node.value)
        self.generic_visit(node)

    def visit_AugAssign(self, node):
        name = _name(node.target)
        if self.depth and isinstance(node.op, ast.Add) and name:
            if name in self.str_names:
                self.add(node, "string", f"`{name} += ...` on a string inside a loop may copy the whole string "
                                         "each time. Collect the pieces in a list and use `\"\".join(...)` once.")
        self.generic_visit(node)

    # -- loops
    def _loop(self, node, what: str):
        if self.depth:
            self.add(node, "nested", f"{what} inside another loop. If both run over the input, the work grows "
                                     "as n² (n × n steps). Can a set, a dictionary or a running total replace the "
                                     "inner loop?")
        self.depth += 1
        self.generic_visit(node)
        self.depth -= 1

    def visit_For(self, node):
        it = node.iter
        if (isinstance(it, ast.Call) and _name(it.func) == "range" and len(it.args) == 1
                and _name(it.args[0]) in self.params):
            n = _name(it.args[0])
            self.add(node, "big_range", f"This loop runs once for every unit of `{n}`. When a test passes a very "
                                        f"large `{n}` (such as 10**12), even one pass is too slow: look for a "
                                        "formula, or a loop that halves or doubles.")
        self._per_call_loop(node, it)
        self.visit(node.iter)            # the iterable is evaluated once, outside the loop body
        self.depth += 1
        for part in node.body + node.orelse:
            self.visit(part)
        self.depth -= 1
        if self.depth:
            self.add(node, "nested", "A `for` loop inside another loop. If both run over the input, the work grows "
                                     "as n² (n × n steps). Can a set, a dictionary or a running total replace the "
                                     "inner loop?")

    visit_AsyncFor = visit_For

    def visit_While(self, node):
        self._per_call_loop(node, node.test)
        self._check_stuck_mid(node)
        self._loop(node, "A `while` loop")

    def _check_stuck_mid(self, loop) -> None:
        """Binary search that rounds mid down and then sets the low end to mid never moves on two values."""
        lows: dict[str, tuple[str, str]] = {}        # mid's name -> (low end it rounds towards, high end)
        for n in ast.walk(loop):
            if isinstance(n, ast.Assign) and len(n.targets) == 1 and _name(n.targets[0]):
                low = _rounds_down_from(n.value)
                if low:
                    lows[_name(n.targets[0])] = low
        for n in ast.walk(loop):
            if (isinstance(n, ast.Assign) and len(n.targets) == 1 and _name(n.targets[0])
                    and _name(n.value) in lows and lows[_name(n.value)][0] == _name(n.targets[0])):
                mid = _name(n.value)
                low, high = lows[mid]
                self.add(n, "stuck_mid", f"`{low} = {mid}` after a `{mid}` that rounds down: when only two values "
                                         f"are left, `{mid}` equals `{low}`, so this line changes nothing and the "
                                         f"loop never ends. Round up with `({low} + {high} + 1) // 2`, or set "
                                         f"`{low} = {mid} + 1`.")

    def _per_call_loop(self, node, over) -> None:
        """A loop over stored data inside a method runs on every call of that method."""
        if self.method and self.method != "__init__" and not self.depth and any(
                isinstance(n, ast.Attribute) and _name(n.value) == "self" for n in ast.walk(over)):
            self.add(node, "per_call", f"This loop goes over the stored items every time `{self.method}` is called. "
                                       "With one call per operation, that is O(n) per operation and O(n²) in total. "
                                       "Can each item be moved or looked at only a constant number of times?")

    def _comp(self, node):
        if self.depth or len(node.generators) > 1:
            self.add(node, "nested", "A comprehension inside a loop (or with two `for` parts) runs once for every "
                                     "pass of the outer loop: n × n steps if both cover the input.")
        self.depth += 1
        self.generic_visit(node)
        self.depth -= 1

    visit_ListComp = visit_SetComp = visit_DictComp = visit_GeneratorExp = _comp

    # -- costly operations inside a loop
    def visit_Call(self, node):
        if self.depth:
            f = node.func
            if isinstance(f, ast.Attribute):
                obj = _name(f.value) or "the list"
                if f.attr == "pop" and node.args and _is_zero(node.args[0]):
                    self.add(node, "pop0", f"`{obj}.pop(0)` inside a loop shifts every remaining item left: O(n) "
                                           "each time. Use `collections.deque` and `popleft()`, or move an index "
                                           "forward instead.")
                elif f.attr == "insert" and node.args and _is_zero(node.args[0]):
                    self.add(node, "insert0", f"`{obj}.insert(0, ...)` inside a loop shifts every item right: O(n) "
                                              "each time. Append and reverse once at the end, or use a deque.")
                elif f.attr == "pop" and node.args and _name(f.value) in self.list_names and not (
                        isinstance(node.args[0], ast.UnaryOp) and isinstance(node.args[0].op, ast.USub)
                        and isinstance(node.args[0].operand, ast.Constant) and node.args[0].operand.value == 1):
                    self.add(node, "pop_mid", f"`{obj}.pop(...)` with a position, inside a loop, removes from the "
                                              "middle of a list and shifts every later item left: O(n) each time. "
                                              "A linked list (or a `collections.deque` with `rotate`) removes in "
                                              "O(1).")
                elif f.attr in ("remove", "index", "count") and not (
                        isinstance(f.value, ast.Constant) and isinstance(f.value.value, str)):
                    self.add(node, "method", f"`{obj}.{f.attr}(...)` inside a loop scans the list from the start "
                                             "each time: O(n) per call. A dictionary or a set can usually answer "
                                             "in O(1).")
            elif _name(f) in self.looping_funcs and _name(f) != self.current:
                self.add(node, "loop_call", f"`{_name(f)}(...)` runs a loop of its own, and here it is called inside "
                                            "a loop, so the two loops multiply. Can you work out its results once, "
                                            "before the loop, and look them up (a table or a dictionary)?")
            elif _name(f) in _WHOLE_LIST_FUNCS and len(node.args) == 1 and self._is_collection(node.args[0]):
                self.add(node, "whole", f"`{_name(f)}(...)` inside a loop goes over a whole collection every time. "
                                        "Can you keep the answer up to date as you go (a running sum, a heap, a "
                                        "deque) instead of recomputing it?")
        elif self.method and self.method != "__init__" and _name(node.func) in _WHOLE_LIST_FUNCS | {"sorted"} \
                and node.args and isinstance(node.args[0], ast.Attribute) and _name(node.args[0].value) == "self":
            self.add(node, "per_call", f"`{_name(node.func)}(self.{node.args[0].attr})` goes over every stored item "
                                       f"each time `{self.method}` is called: O(n) or more per call. Keep a "
                                       "structure that answers directly, such as a heap of size k.")
        fname = _name(node.func) or (node.func.attr if isinstance(node.func, ast.Attribute) else None)
        if fname in _KEY_FUNCS:
            for kw in node.keywords:
                if kw.arg == "key" and isinstance(kw.value, ast.Lambda):
                    self.visit(node.func)
                    for a in node.args:
                        self.visit(a)
                    self.depth += 1          # the key function runs once per item
                    self.generic_visit(kw.value)
                    self.depth -= 1
                    return
        self.generic_visit(node)

    def _is_collection(self, arg) -> bool:
        return (isinstance(arg, ast.Subscript) and isinstance(arg.slice, ast.Slice)) or _name(arg) in self.list_names \
            or _name(arg) in self.params or isinstance(arg, ast.Attribute)

    def visit_Subscript(self, node):
        if self.depth and isinstance(node.slice, ast.Slice) and isinstance(node.ctx, ast.Load):
            self.add(node, "slice", "A slice inside a loop copies that part of the list or string every time. "
                                    "Pass indices instead of slices, or use a prefix sum for range totals.")
        self.generic_visit(node)

    def visit_Compare(self, node):
        if self.depth:
            for op, right in zip(node.ops, node.comparators):
                if isinstance(op, (ast.In, ast.NotIn)) and (
                        (_name(right) in self.list_names) or isinstance(right, ast.List) and len(right.elts) > 8):
                    who = _name(right) or "a list"
                    self.add(node, "list_in", f"`x in {who}` with a list checks the items one by one: O(n) each "
                                              "time inside a loop. Keep a set for membership tests.")
        self.generic_visit(node)

    # -- functions: the loop depth restarts, and recursion is checked
    def visit_FunctionDef(self, node):
        saved = (self.depth, set(self.list_names), set(self.str_names), self.params, self.method, self.current)
        self.depth = 0
        self.current = node.name
        for arg in node.args.args:
            self.list_names.discard(arg.arg)
            self.str_names.discard(arg.arg)
        self.params = {a.arg for a in node.args.args} - {"self"}
        self.method = node.name if self._in_class else None
        self._in_class = False
        self._check_recursion(node)
        self.generic_visit(node)
        self.depth, self.list_names, self.str_names, self.params, self.method, self.current = saved

    _in_class = False

    def visit_ClassDef(self, node):
        for item in node.body:
            self._in_class = isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
            self.visit(item)
        self._in_class = False

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Lambda(self, node):
        saved = self.depth
        self.depth = 0
        self.generic_visit(node)
        self.depth = saved

    def _check_recursion(self, fn) -> None:
        """Flag a function that calls itself twice in one statement, or in a loop with arguments that do not
        change with the loop (so the same call repeats). Recursion over different children is normal."""
        decorators = set()
        for d in fn.decorator_list:
            target = d.func if isinstance(d, ast.Call) else d
            decorators.add(_name(target) or getattr(target, "attr", None))
        if decorators & _CACHE_DECORATORS:
            return
        worst = 0

        def own_calls(node):
            return [n for n in ast.walk(node) if isinstance(n, ast.Call) and _name(n.func) == fn.name]

        for stmt in ast.walk(fn):
            if isinstance(stmt, ast.stmt) and not isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef,
                                                                     ast.ClassDef, ast.If, ast.For, ast.While,
                                                                     ast.With, ast.Try)) and stmt is not fn:
                worst = max(worst, len(own_calls(stmt)))
        for loop in ast.walk(fn):
            if isinstance(loop, _LOOPS + _COMPS):
                targets = loop.generators if isinstance(loop, _COMPS) else [loop]
                names = {n.id for t in targets for n in ast.walk(getattr(t, "target", ast.Pass()))
                         if isinstance(n, ast.Name)}
                for call in own_calls(loop):
                    used = {n.id for a in call.args for n in ast.walk(a) if isinstance(n, ast.Name)}
                    if names and not (used & names):
                        worst = max(worst, 2)
        if worst >= 2 and not any(isinstance(n, ast.Subscript) and isinstance(n.ctx, ast.Store) for n in ast.walk(fn)):
            self.add(fn, "recursion", f"`{fn.name}` can call itself more than once with overlapping arguments and "
                                      "keeps no memo, so the number of calls can grow exponentially. If the same "
                                      "arguments come up again, store each result (a dictionary or "
                                      "`functools.lru_cache`); if one call can serve twice, call once and reuse "
                                      "the result.")


def _rounds_down_from(value) -> tuple[str, str] | None:
    """(low, high) names if `value` is `(lo + hi) // 2` or `lo + (hi - lo) // 2`, else None."""
    if (isinstance(value, ast.BinOp) and isinstance(value.op, ast.FloorDiv) and isinstance(value.right, ast.Constant)
            and value.right.value == 2 and isinstance(value.left, ast.BinOp) and isinstance(value.left.op, ast.Add)
            and _name(value.left.left) and _name(value.left.right)):
        return _name(value.left.left), _name(value.left.right)
    if (isinstance(value, ast.BinOp) and isinstance(value.op, ast.Add) and _name(value.left)
            and isinstance(value.right, ast.BinOp) and isinstance(value.right.op, ast.FloorDiv)
            and isinstance(value.right.right, ast.Constant) and value.right.right.value == 2
            and isinstance(value.right.left, ast.BinOp) and isinstance(value.right.left.op, ast.Sub)
            and _name(value.right.left.right) == _name(value.left) and _name(value.right.left.left)):
        return _name(value.left), _name(value.right.left.left)
    return None


def slow_spots(code: str, limit: int = 4) -> list[tuple[int, str]]:
    """Likely slow places in `code` as (line number, explanation), most specific first. [] if it does not parse."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []
    looping = frozenset(f.name for f in tree.body if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))
                        and any(isinstance(n, _LOOPS + _COMPS) for n in ast.walk(f)))
    scanner = _Scanner(looping)
    scanner.visit(tree)
    ranked = sorted(scanner.found.items(), key=lambda kv: (_RANK[kv[1][0]], kv[0]))
    return [(line, text) for line, (_, text) in ranked[:limit]]


def _md_code(text: str) -> str:
    """Escape for HTML and turn `code` spans into <code> elements."""
    parts = html.escape(text).split("`")
    return "".join(f"<code>{p}</code>" if i % 2 else p for i, p in enumerate(parts))


def timeout_report(challenge: dict, results: list[dict], code: str, limit_s: float) -> TimeoutReport:
    """Explain a timed-out check. `results` are the test results that arrived before the process was stopped."""
    tests = [t[0] for t in challenge.get("tests", [])]
    finished = len(results)
    passed = sum(1 for r in results if r.get("passed"))
    slow = tests[finished] if finished < len(tests) else None
    spots = slow_spots(code)
    limit = f"{limit_s:g} s"
    parts = []
    if not tests:                                   # an expected-output challenge
        parts.append(f"<b>Your program ran out of time</b> (limit {limit}) before it finished printing.")
    elif slow is None:
        parts.append(f"<b>All {len(tests)} tests finished, then the program ran out of time</b> (limit {limit}). "
                     "Look for code after your function that keeps running, such as a loop at the end of the file.")
    elif finished == 0:
        parts.append(f"<b>Ran out of time on the first test</b> (limit {limit}): <code>{html.escape(slow)}</code>. "
                     "No test finished. Check first for a loop that never ends (a <code>while</code> whose condition "
                     "never becomes false) or recursion that never reaches its base case. If the code ends on small "
                     "inputs, it is too slow for this one.")
    else:
        if passed == finished:
            before = f"after passing all {finished} test{'s' if finished > 1 else ''} before it"
            verdict = ("Your answer is right on the smaller tests, so it is probably correct but too slow for this "
                       "input size.")
        else:
            before = f"after {finished} tests finished ({passed} passed, {finished - passed} failed)"
            verdict = "Fix the failing tests first, then look at the speed."
        not_run = len(tests) - finished - 1
        later = f" The {not_run} test{'s' if not_run > 1 else ''} after it did not run." if not_run else ""
        parts.append(f"<b>Ran out of time on test {finished + 1} of {len(tests)}</b> (limit {limit}), {before}: "
                     f"<code>{html.escape(slow)}</code>.{later} {verdict}")
    if spots:
        items = "".join(f"<li>Line {line}: {_md_code(text)}</li>" for line, text in spots)
        parts.append(f"<b>Likely slow spots in your code:</b><ul style='margin-top:2px'>{items}</ul>")
    elif tests and finished:
        parts.append("No common slow pattern found in your code. Count how many times your innermost line runs for "
                     "this input, and compare it with the efficiency the challenge asks for.")
    parts.append("Raising the time limit in Settings rarely helps: the large tests are sized so that a slower "
                 "method needs far longer than the limit.")
    return TimeoutReport(passed, finished, len(tests), slow, spots, "<br>".join(parts))
