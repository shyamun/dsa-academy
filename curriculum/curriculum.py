"""The in-memory curriculum index built from ``curriculum/catalog``."""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

from config.settings import CURRICULUM_DIR

from .catalog import load_domains
from .roadmaps import ROADMAPS, iter_mapped_topic_ids
from .schema import DomainSpec, LEVELS, ModuleSpec, TopicSpec


class CurriculumError(ValueError):
    pass


@dataclass
class SearchHit:
    kind: str        # domain / module / topic
    id: str
    title: str
    subtitle: str
    score: float


class Curriculum:
    def __init__(self, domains: list[DomainSpec] | None = None, lessons_root: Path = CURRICULUM_DIR):
        self.lessons_root = lessons_root
        self.domains: list[DomainSpec] = domains if domains is not None else load_domains()
        self.domain_by_id: dict[str, DomainSpec] = {}
        self.module_by_id: dict[str, ModuleSpec] = {}
        self.topic_by_id: dict[str, TopicSpec] = {}
        self.ordered_topics: list[TopicSpec] = []
        self._build()
        self._attach_sources()
        self._lesson_index = self._scan_lessons()

    # ----------------------------------------------------------------- build
    def _build(self) -> None:
        order = 0
        for d_i, d in enumerate(self.domains):
            d.order = d_i
            if d.id in self.domain_by_id:
                raise CurriculumError(f"Duplicate domain id {d.id}")
            self.domain_by_id[d.id] = d
            for m_i, m in enumerate(d.modules):
                m.id = f"{d.id}.{m.slug}"
                m.domain_id = d.id
                m.order = m_i
                if m.id in self.module_by_id:
                    raise CurriculumError(f"Duplicate module id {m.id}")
                self.module_by_id[m.id] = m
                for t in m.topics:
                    t.id = f"{m.id}.{t.slug}"
                    t.module_id = m.id
                    t.domain_id = d.id
                    t.order = order
                    order += 1
                    if not t.level:
                        t.level = m.level
                    if t.level not in LEVELS:
                        raise CurriculumError(f"Bad level {t.level!r} on {t.id}")
                    if t.id in self.topic_by_id:
                        raise CurriculumError(f"Duplicate topic id {t.id}")
                    self.topic_by_id[t.id] = t
                    self.ordered_topics.append(t)
        for t in self.ordered_topics:
            if t.alias_of:
                target = self.topic_by_id.get(t.alias_of)
                if target is None:
                    raise CurriculumError(f"{t.id} aliases unknown topic {t.alias_of}")
                if target.alias_of:
                    raise CurriculumError(f"{t.id} aliases another alias {t.alias_of}")
                if not t.summary:
                    t.summary = f"Covered in “{target.title}” ({self.domain_by_id[target.domain_id].title})."

    def _attach_sources(self) -> None:
        sources: dict[str, set[str]] = {}
        for code, tid in iter_mapped_topic_ids():
            if tid not in self.topic_by_id:
                raise CurriculumError(f"Roadmap maps to unknown topic {tid} ({code})")
            sources.setdefault(tid, set()).add(code)
        for tid, codes in sources.items():
            topic = self.topic_by_id[tid]
            topic.sources = tuple(sorted(codes, key=_code_key))
            if topic.alias_of:   # provenance also belongs to the canonical lesson
                canon = self.topic_by_id[topic.alias_of]
                canon.sources = tuple(sorted(set(canon.sources) | codes, key=_code_key))

    def _scan_lessons(self) -> dict[str, Path]:
        index: dict[str, Path] = {}
        if not self.lessons_root.exists():
            return index
        for path in self.lessons_root.glob("*/*/*.md"):
            dom, mod, slug = path.parts[-3], path.parts[-2], path.stem
            tid = f"{dom}.{mod}.{slug}"
            if tid in self.topic_by_id and not self.topic_by_id[tid].alias_of:
                index[tid] = path
        return index

    def rescan_lessons(self) -> None:
        self._lesson_index = self._scan_lessons()

    # --------------------------------------------------------------- queries
    def domain(self, domain_id: str) -> DomainSpec:
        return self.domain_by_id[domain_id]

    def module(self, module_id: str) -> ModuleSpec:
        return self.module_by_id[module_id]

    def topic(self, topic_id: str) -> TopicSpec:
        return self.topic_by_id[topic_id]

    def has_topic(self, topic_id: str) -> bool:
        return topic_id in self.topic_by_id

    def canonical(self, topic_id: str) -> TopicSpec:
        t = self.topic_by_id[topic_id]
        return self.topic_by_id[t.alias_of] if t.alias_of else t

    def lesson_path(self, topic_id: str) -> Path | None:
        return self._lesson_index.get(self.canonical(topic_id).id)

    def has_lesson(self, topic_id: str) -> bool:
        return self.lesson_path(topic_id) is not None

    @property
    def lesson_topic_ids(self) -> list[str]:
        return [t.id for t in self.ordered_topics if t.id in self._lesson_index]

    def topics_in_module(self, module_id: str) -> list[TopicSpec]:
        return list(self.module_by_id[module_id].topics)

    def topics_in_domain(self, domain_id: str) -> list[TopicSpec]:
        return [t for m in self.domain_by_id[domain_id].modules for t in m.topics]

    def canonical_topics(self) -> list[TopicSpec]:
        """Topics that represent real units of learning (aliases excluded)."""
        return [t for t in self.ordered_topics if not t.alias_of]

    def breadcrumb(self, topic_id: str) -> list[tuple[str, str]]:
        t = self.topic_by_id[topic_id]
        d = self.domain_by_id[t.domain_id]
        m = self.module_by_id[t.module_id]
        return [(d.id, d.title), (m.id, m.title), (t.id, t.title)]

    def next_topic(self, topic_id: str, *, with_lesson: bool = False) -> TopicSpec | None:
        start = self.topic_by_id[topic_id].order + 1
        for t in self.ordered_topics[start:]:
            if t.alias_of:
                continue
            if with_lesson and not self.has_lesson(t.id):
                continue
            return t
        return None

    def previous_topic(self, topic_id: str, *, with_lesson: bool = False) -> TopicSpec | None:
        end = self.topic_by_id[topic_id].order
        for t in reversed(self.ordered_topics[:end]):
            if t.alias_of:
                continue
            if with_lesson and not self.has_lesson(t.id):
                continue
            return t
        return None

    def search(self, query: str, limit: int = 40) -> list[SearchHit]:
        q = query.strip().lower()
        if not q:
            return []
        words = [w for w in re.split(r"\s+", q) if w]
        hits: list[SearchHit] = []
        for d in self.domains:
            s = _score(q, words, d.title, d.summary)
            if s:
                hits.append(SearchHit("domain", d.id, d.title, "Domain", s + 0.5))
            for m in d.modules:
                s = _score(q, words, m.title, m.summary)
                if s:
                    hits.append(SearchHit("module", m.id, m.title, f"Module · {d.title}", s + 0.3))
                for t in m.topics:
                    s = _score(q, words, t.title, t.summary + " " + " ".join(t.subtopics))
                    if s:
                        bonus = 0.2 if self.has_lesson(t.id) else 0.0
                        hits.append(SearchHit("topic", t.id, t.title, f"{d.title} › {m.title}", s + bonus))
        hits.sort(key=lambda h: -h.score)
        return hits[:limit]

    def fingerprint(self) -> str:
        h = hashlib.sha256()
        for t in self.ordered_topics:
            h.update(f"{t.id}|{t.title}|{t.level}|{t.alias_of}|{','.join(t.sources)}|{t.summary}\n".encode())
        for tid in sorted(self._lesson_index):
            h.update(tid.encode())
        return h.hexdigest()[:16]

    def stats(self) -> dict:
        canonical = self.canonical_topics()
        return {
            "domains": len(self.domains),
            "modules": len(self.module_by_id),
            "topics": len(self.ordered_topics),
            "canonical_topics": len(canonical),
            "aliases": len(self.ordered_topics) - len(canonical),
            "lessons": len(self._lesson_index),
            "roadmap_items": sum(len(s.items) for rm in ROADMAPS for s in rm.steps),
        }


def _code_key(code: str) -> tuple:
    m = re.match(r"([A-Z]+)(\d*)", code)
    if not m:
        return (code, 0)
    return (m.group(1), int(m.group(2) or 0))


def _score(q: str, words: list[str], title: str, body: str) -> float:
    tl = title.lower()
    bl = body.lower()
    if tl == q:
        return 10.0
    score = 0.0
    if tl.startswith(q):
        score += 6.0
    elif q in tl:
        score += 4.0
    elif q in bl:
        score += 1.5
    for w in words:
        if w in tl:
            score += 1.0
        elif w in bl:
            score += 0.3
    if words and not all((w in tl or w in bl) for w in words):
        return 0.0 if score < 4 else score * 0.5
    return score
