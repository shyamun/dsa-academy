"""Synchronise the curriculum source files into the domains/modules/topics/lessons tables."""
from __future__ import annotations

import hashlib
import logging

from sqlalchemy import update
from sqlalchemy.dialects.sqlite import insert

from ..database import Database
from ..models import Domain, Lesson, Module, Topic, utcnow

log = logging.getLogger(__name__)


class CurriculumRepository:
    def __init__(self, db: Database):
        self.db = db

    def sync(self, curriculum, force: bool = False) -> bool:
        """Upsert the catalog. Returns True when the DB was updated."""
        fp = curriculum.fingerprint()
        if not force and self.db.get_meta("curriculum_fingerprint") == fp:
            return False
        with self.db.session() as s:
            s.execute(update(Domain).values(active=False))
            s.execute(update(Module).values(active=False))
            s.execute(update(Topic).values(active=False))
            drows, mrows, trows, lrows = [], [], [], []
            for d in curriculum.domains:
                drows.append(dict(id=d.id, title=d.title, summary=d.summary, order_index=d.order,
                                  color=d.color, icon=d.icon, active=True))
                for m in d.modules:
                    mrows.append(dict(id=m.id, domain_id=d.id, title=m.title, summary=m.summary,
                                      level=m.level, order_index=m.order, active=True))
                    for t in m.topics:
                        path = curriculum.lesson_path(t.id) if not t.alias_of else None
                        trows.append(dict(id=t.id, module_id=m.id, domain_id=d.id, title=t.title,
                                          summary=t.summary, level=t.level, order_index=t.order,
                                          sources=",".join(t.sources), alias_of=t.alias_of,
                                          has_lesson=path is not None, active=True))
                        if path is not None:
                            digest = hashlib.sha256(path.read_bytes()).hexdigest()[:16]
                            lrows.append(dict(id=t.id, topic_id=t.id, title=t.title, path=str(path),
                                              level=t.level, minutes=30, content_hash=digest,
                                              updated_at=utcnow()))
            for model, rows, keys in ((Domain, drows, None), (Module, mrows, None), (Topic, trows, None),
                                      (Lesson, lrows, None)):
                if not rows:
                    continue
                stmt = insert(model)
                cols = {c.name: getattr(stmt.excluded, c.name) for c in model.__table__.columns
                        if c.name != "id"}
                s.execute(stmt.on_conflict_do_update(index_elements=["id"], set_=cols), rows)
        self.db.set_meta("curriculum_fingerprint", fp)
        log.info("Curriculum synchronised: %d topics, %d lessons", len(trows), len(lrows))
        return True
