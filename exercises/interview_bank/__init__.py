"""Interview preparation bank.

Every entry is a dict::

    {id, category, kind, level, question, answer (markdown), topics: [topic ids], followups: [str],
     practice: None | {"python": challenge_id}}

Content lives in ``*_iq.py`` modules of this package; ``all_interview_questions()`` loads and validates them.
"""
from __future__ import annotations

import importlib
import pkgutil
from functools import lru_cache, partial

CATEGORIES = {
    "complexity": "Complexity", "math": "Maths & Bits", "arrays": "Arrays & Strings", "hashing": "Hashing",
    "linked_lists": "Linked Lists",
    "stacks_queues": "Stacks & Queues", "searching_sorting": "Searching & Sorting", "trees": "Trees",
    "heaps": "Heaps", "graphs": "Graphs", "backtracking": "Recursion & Backtracking", "greedy": "Greedy",
    "dp": "Dynamic Programming",
}
KINDS = {"conceptual": "Conceptual", "coding": "Coding", "analysis": "Complexity analysis",
         "comparison": "Approach comparison", "scenario": "Real-world scenario"}
LEVELS = ("beginner", "intermediate", "advanced")


def Q(category: str, qid: str, kind: str, level: str, question: str, answer: str, topics=(), followups=(),
      practice: dict | None = None) -> dict:
    return {"id": f"iq.{category}.{qid}", "category": category, "kind": kind, "level": level,
            "question": question.strip(), "answer": answer.strip(), "topics": list(topics),
            "followups": list(followups), "practice": practice}


def maker(category: str):
    return partial(Q, category)


@lru_cache(maxsize=1)
def _load() -> tuple[dict, ...]:
    out, seen = [], set()
    for mod in pkgutil.iter_modules(__path__):
        if not mod.name.endswith("_iq"):
            continue
        m = importlib.import_module(f"{__name__}.{mod.name}")
        for q in getattr(m, "QUESTIONS", []):
            if q["id"] in seen:
                raise ValueError(f"duplicate interview question id {q['id']}")
            if q["category"] not in CATEGORIES or q["kind"] not in KINDS or q["level"] not in LEVELS:
                raise ValueError(f"bad metadata in {q['id']}")
            seen.add(q["id"])
            out.append(q)
    out.sort(key=lambda q: (list(CATEGORIES).index(q["category"]), LEVELS.index(q["level"]), q["id"]))
    return tuple(out)


def all_interview_questions() -> list[dict]:
    return list(_load())


def question_by_id(qid: str) -> dict | None:
    return next((q for q in _load() if q["id"] == qid), None)
