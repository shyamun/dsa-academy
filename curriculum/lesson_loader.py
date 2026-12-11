"""Lesson files: front matter + the 23 standard lesson sections.

A lesson is ``curriculum/<domain>/<module>/<topic-slug>.md``::

    ---
    title: Variables
    level: beginner
    minutes: 35
    prerequisites: python.fundamentals.introduction
    visualizations: python.execution
    exercises: py.variables.swap, py.variables.counter
    models:
    ---
    ## Learning Objectives
    ...

Sections are matched by heading text (numbering and case are ignored). The
*Interactive Animations*, *Quiz* and *Coding Exercise* sections are generated
from the visualisation registry, the question bank and the exercise bank, so
they never drift out of sync with the real interactive content.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

# (key, title, source)  source: "md" = authored markdown, "auto" = generated from registries
LESSON_SECTIONS: tuple[tuple[str, str, str], ...] = (
    ("objectives", "Learning Objectives", "md"),
    ("prerequisites", "Prerequisites", "md"),
    ("introduction", "Introduction", "md"),
    ("why", "Why This Concept Exists", "md"),
    ("explanation", "Detailed Explanation", "md"),
    ("intuition", "Intuition", "md"),
    ("math", "Mathematical Foundation", "md"),
    ("derivation", "Mathematical Derivation", "md"),
    ("diagrams", "Diagrams", "md"),
    ("animations", "Interactive Animations", "auto"),
    ("implementation", "Python Implementation", "md"),
    ("code_walkthrough", "Step-by-Step Code Explanation", "md"),
    ("examples", "Practical Examples", "md"),
    ("applications", "Real-World Applications", "md"),
    ("mistakes", "Common Mistakes", "md"),
    ("limitations", "Limitations", "md"),
    ("comparison", "Comparison with Related Concepts", "md"),
    ("interview", "Interview Questions", "md"),
    ("quiz", "Quiz", "auto"),
    ("exercise", "Coding Exercise", "auto"),
    ("assignment", "Mini Assignment", "md"),
    ("summary", "Summary", "md"),
    ("reading", "Further Reading", "md"),
)
SECTION_TITLES = {k: t for k, t, _ in LESSON_SECTIONS}
AUTHORED_KEYS = [k for k, _t, src in LESSON_SECTIONS if src == "md"]

_ALIASES = {
    "learning objectives": "objectives", "objectives": "objectives",
    "prerequisites": "prerequisites", "prerequisite": "prerequisites",
    "introduction": "introduction",
    "why this concept exists": "why", "why the concept exists": "why", "why it exists": "why", "why": "why",
    "detailed explanation": "explanation", "explanation": "explanation",
    "intuition": "intuition",
    "mathematical foundation": "math", "mathematics": "math", "math": "math",
    "mathematical derivation": "derivation", "derivation": "derivation",
    "diagrams": "diagrams", "diagram": "diagrams",
    "interactive animations": "animations", "interactive animation": "animations", "animations": "animations",
    "python implementation": "implementation", "implementation": "implementation",
    "step by step code explanation": "code_walkthrough", "code walkthrough": "code_walkthrough",
    "practical examples": "examples", "examples": "examples",
    "real world applications": "applications", "applications": "applications",
    "common mistakes": "mistakes", "mistakes": "mistakes",
    "limitations": "limitations",
    "comparison with related concepts": "comparison", "comparison": "comparison",
    "interview questions": "interview",
    "quiz": "quiz",
    "coding exercise": "exercise", "coding exercises": "exercise",
    "mini assignment": "assignment", "assignment": "assignment",
    "summary": "summary",
    "further reading": "reading", "references": "reading",
}

_HEADING = re.compile(r"^##[ \t]+(.+?)[ \t]*#*[ \t]*$", re.M)


@dataclass
class Lesson:
    topic_id: str
    path: Path
    meta: dict
    sections: dict[str, str]
    extra_sections: list[tuple[str, str]] = field(default_factory=list)

    @property
    def title(self) -> str:
        return self.meta.get("title", "")

    @property
    def level(self) -> str:
        return self.meta.get("level", "beginner")

    @property
    def minutes(self) -> int:
        try:
            return int(self.meta.get("minutes", 30))
        except ValueError:
            return 30

    @property
    def runtime_s(self) -> int:
        """Seconds the lesson's example code needs (front matter ``runtime``); 0 = fits the default time limit.
        Code opened from such a lesson runs with max(Settings time limit, runtime) in the Python Playground."""
        try:
            return max(0, int(self.meta.get("runtime", 0)))
        except ValueError:
            return 0

    def meta_list(self, key: str) -> list[str]:
        raw = self.meta.get(key, "")
        return [x.strip() for x in raw.split(",") if x.strip()]

    @property
    def visualizations(self) -> list[str]:
        return self.meta_list("visualizations")

    @property
    def exercises(self) -> list[str]:
        return self.meta_list("exercises")

    @property
    def models(self) -> list[str]:
        return self.meta_list("models")

    @property
    def prerequisite_ids(self) -> list[str]:
        return self.meta_list("prerequisites")

    def missing_sections(self) -> list[str]:
        return [k for k in AUTHORED_KEYS if not self.sections.get(k, "").strip()]


def _norm(heading: str) -> str:
    h = re.sub(r"^\d+[.)]\s*", "", heading.strip().lower())
    h = re.sub(r"[^a-z ]+", " ", h)
    return re.sub(r"\s+", " ", h).strip()


def parse_lesson(text: str, topic_id: str = "", path: Path | None = None) -> Lesson:
    meta: dict[str, str] = {}
    body = text.replace("\r\n", "\n")
    if body.startswith("---\n"):
        end = body.find("\n---", 4)
        if end != -1:
            for line in body[4:end].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip().lower()] = v.strip()
            body = body[end + 4:].lstrip("\n")
    sections: dict[str, str] = {}
    extras: list[tuple[str, str]] = []
    matches = list(_HEADING.finditer(body))
    for i, m in enumerate(matches):
        start = m.end()
        stop = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        content = body[start:stop].strip("\n")
        key = _ALIASES.get(_norm(m.group(1)))
        if key:
            sections[key] = (sections.get(key, "") + "\n\n" + content).strip() if key in sections else content
        else:
            extras.append((m.group(1).strip(), content))
    return Lesson(topic_id=topic_id, path=path or Path(""), meta=meta, sections=sections, extra_sections=extras)


@lru_cache(maxsize=64)
def _load_cached(path_str: str, mtime: float, topic_id: str) -> Lesson:
    p = Path(path_str)
    return parse_lesson(p.read_text(encoding="utf-8"), topic_id, p)


def load_lesson(path: Path, topic_id: str) -> Lesson:
    """Load (with an mtime-aware cache, so edited lessons reload automatically)."""
    return _load_cached(str(path), path.stat().st_mtime, topic_id)
