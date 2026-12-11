"""Answer checking for every question type (pure functions – unit tested).

Question dicts (from the bank) carry ``type`` and ``answer``:

* ``mcq``         – answer ``{"index": i}``; given ``{"index": j}``
* ``multi``       – answer ``{"indices": [...]}``; given ``{"indices": [...]}`` (all and only the correct ones)
* ``truefalse``   – answer ``{"value": bool}``; given ``{"value": bool}``
* ``code_output`` – answer ``{"text": "..."}`` (+ optional options); given ``{"text": ...}`` or ``{"index": j}``
* ``numeric``     – answer ``{"value": x, "tol": t}``; given ``{"value": y}``
"""
from __future__ import annotations

import math
import re


def _norm_text(s: str) -> str:
    lines = [ln.rstrip() for ln in str(s).replace("\r\n", "\n").strip().split("\n")]
    return "\n".join(lines)


def parse_number(text: str) -> float | None:
    t = str(text).strip().replace(",", "")
    if not t:
        return None
    m = re.fullmatch(r"([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)\s*%?", t)
    if m:
        return float(m.group(1))
    frac = re.fullmatch(r"([-+]?\d+)\s*/\s*(\d+)", t)
    if frac and int(frac.group(2)) != 0:
        return int(frac.group(1)) / int(frac.group(2))
    return None


def check(question: dict, given: dict) -> bool:
    qtype = question.get("type") or question.get("qtype")
    ans = question["answer"]
    if qtype == "mcq":
        return given.get("index") == ans["index"]
    if qtype == "multi":
        return sorted(given.get("indices", [])) == sorted(ans["indices"])
    if qtype == "truefalse":
        return given.get("value") is ans["value"]
    if qtype == "code_output":
        if "index" in given and question.get("options"):
            return question["options"][given["index"]] == ans["text"]
        return _norm_text(given.get("text", "")) == _norm_text(ans["text"])
    if qtype == "numeric":
        val = given.get("value")
        if isinstance(val, str):
            val = parse_number(val)
        if val is None:
            return False
        tol = ans.get("tol", 1e-6)
        return math.isclose(float(val), float(ans["value"]), rel_tol=0, abs_tol=tol)
    raise ValueError(f"Unknown question type {qtype!r}")


def correct_answer_text(question: dict) -> str:
    qtype = question.get("type")
    ans = question["answer"]
    opts = question.get("options") or []
    if qtype == "mcq":
        return opts[ans["index"]]
    if qtype == "multi":
        return "; ".join(opts[i] for i in ans["indices"])
    if qtype == "truefalse":
        return "True" if ans["value"] else "False"
    if qtype == "code_output":
        return ans["text"]
    if qtype == "numeric":
        return f"{ans['value']:g}" + (f" (± {ans['tol']:g})" if ans.get("tol") else "")
    return str(ans)
