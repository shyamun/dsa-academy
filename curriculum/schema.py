"""Dataclasses and tiny constructors used by the curriculum catalog files."""
from __future__ import annotations

from dataclasses import dataclass, field

LEVELS = ("beginner", "intermediate", "advanced", "industry")
LEVEL_LABELS = {"beginner": "Beginner", "intermediate": "Intermediate",
                "advanced": "Advanced", "industry": "Industry"}


@dataclass
class TopicSpec:
    slug: str
    title: str
    summary: str = ""
    level: str = ""
    subtopics: tuple[str, ...] = ()
    alias_of: str | None = None          # full id of the canonical topic (no duplicate lessons)
    # filled in by Curriculum
    id: str = ""
    module_id: str = ""
    domain_id: str = ""
    order: int = 0
    sources: tuple[str, ...] = ()        # roadmap step codes, e.g. ("DS1", "AI1")

    @property
    def is_alias(self) -> bool:
        return self.alias_of is not None


@dataclass
class ModuleSpec:
    slug: str
    title: str
    level: str
    topics: list[TopicSpec]
    summary: str = ""
    id: str = ""
    domain_id: str = ""
    order: int = 0


@dataclass
class DomainSpec:
    id: str
    title: str
    summary: str
    icon: str
    color: str
    modules: list[ModuleSpec] = field(default_factory=list)
    order: int = 0


def t(slug: str, title: str, summary: str = "", *, subs: str = "", level: str = "",
      alias: str | None = None) -> TopicSpec:
    """Topic constructor. ``subs`` is a ``;``-separated list of subtopics."""
    subtopics = tuple(s.strip() for s in subs.split(";") if s.strip())
    return TopicSpec(slug=slug, title=title, summary=summary, level=level,
                     subtopics=subtopics, alias_of=alias)


def module(slug: str, title: str, level: str, topics: list[TopicSpec], summary: str = "") -> ModuleSpec:
    if level not in LEVELS:
        raise ValueError(f"Unknown level {level!r} for module {slug}")
    return ModuleSpec(slug=slug, title=title, level=level, topics=topics, summary=summary)


def domain(id: str, title: str, *, summary: str, icon: str, color: str,
           modules: list[ModuleSpec]) -> DomainSpec:
    return DomainSpec(id=id, title=title, summary=summary, icon=icon, color=color, modules=modules)
