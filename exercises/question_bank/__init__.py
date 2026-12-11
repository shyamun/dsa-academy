"""The quiz question bank.

Each ``*_q.py`` module defines ``QUESTIONS`` using the constructors below.
Every code-output question is executed by the test-suite to prove its stored
answer is what Python actually prints; numeric answers are recomputed where a
``verify`` expression is given.
"""
from __future__ import annotations

import importlib
import pkgutil

DIFFICULTIES = ("beginner", "intermediate", "advanced")


def mcq(id: str, topic: str, difficulty: str, prompt: str, options: list[str], answer: int,
        explanation: str, *, code: str = "", tags: tuple = ()) -> dict:
    return {"id": id, "topic": topic, "type": "mcq", "difficulty": difficulty, "prompt": prompt, "code": code,
            "options": list(options), "answer": {"index": answer}, "explanation": explanation, "tags": list(tags)}


def multi(id: str, topic: str, difficulty: str, prompt: str, options: list[str], answers: list[int],
          explanation: str, *, code: str = "", tags: tuple = ()) -> dict:
    return {"id": id, "topic": topic, "type": "multi", "difficulty": difficulty, "prompt": prompt, "code": code,
            "options": list(options), "answer": {"indices": sorted(answers)}, "explanation": explanation,
            "tags": list(tags)}


def tf(id: str, topic: str, difficulty: str, statement: str, value: bool, explanation: str,
       *, tags: tuple = ()) -> dict:
    return {"id": id, "topic": topic, "type": "truefalse", "difficulty": difficulty, "prompt": statement,
            "code": "", "options": ["True", "False"], "answer": {"value": bool(value)},
            "explanation": explanation, "tags": list(tags)}


def output(id: str, topic: str, difficulty: str, code: str, expected: str, explanation: str,
           *, options: list[str] | None = None, prompt: str = "What does this code print?",
           tags: tuple = ()) -> dict:
    """Code-output question. If ``options`` is given it is shown as multiple choice."""
    return {"id": id, "topic": topic, "type": "code_output", "difficulty": difficulty, "prompt": prompt,
            "code": code.strip("\n"), "options": list(options or []), "answer": {"text": expected},
            "explanation": explanation, "tags": list(tags)}


def numeric(id: str, topic: str, difficulty: str, prompt: str, value: float, explanation: str,
            *, tol: float = 1e-6, verify: str = "", tags: tuple = ()) -> dict:
    q = {"id": id, "topic": topic, "type": "numeric", "difficulty": difficulty, "prompt": prompt, "code": "",
         "options": [], "answer": {"value": float(value), "tol": float(tol)}, "explanation": explanation,
         "tags": list(tags)}
    if verify:
        q["verify"] = verify
    return q


_cache: list[dict] | None = None


def all_questions() -> list[dict]:
    global _cache
    if _cache is None:
        out: list[dict] = []
        for info in sorted(pkgutil.iter_modules(__path__), key=lambda i: i.name):
            if info.name.endswith("_q"):
                mod = importlib.import_module(f"{__name__}.{info.name}")
                out.extend(getattr(mod, "QUESTIONS", []))
        _cache = out
    return list(_cache)
