"""Notes, code snippets, highlights, bookmarks and per-topic marks."""
from __future__ import annotations

from sqlalchemy import delete, or_, select

from ..database import Database
from ..models import Bookmark, Note, TopicMark, utcnow

NOTE_KINDS = ("note", "snippet", "explanation", "highlight")


class NotesRepository:
    def __init__(self, db: Database):
        self.db = db

    # ------------------------------------------------------------------ notes
    def create_note(self, *, title: str = "", body: str = "", kind: str = "note", topic_id: str | None = None,
                    language: str = "", tags: str = "") -> int:
        kind = kind if kind in NOTE_KINDS else "note"
        with self.db.session() as s:
            n = Note(user_id=self.db.user_id, title=title.strip() or "Untitled", body=body, kind=kind,
                     topic_id=topic_id, language=language, tags=tags, created_at=utcnow(), updated_at=utcnow())
            s.add(n)
            s.flush()
            return n.id

    def update_note(self, note_id: int, **fields) -> None:
        allowed = {"title", "body", "kind", "topic_id", "language", "tags", "pinned"}
        with self.db.session() as s:
            n = s.get(Note, note_id)
            if n is None or n.user_id != self.db.user_id:
                return
            for k, v in fields.items():
                if k in allowed:
                    setattr(n, k, v)
            n.updated_at = utcnow()

    def delete_note(self, note_id: int) -> None:
        with self.db.session() as s:
            s.execute(delete(Note).where(Note.id == note_id, Note.user_id == self.db.user_id))

    def get_note(self, note_id: int) -> dict | None:
        with self.db.session() as s:
            n = s.get(Note, note_id)
            return _note(n) if n else None

    def list_notes(self, *, query: str = "", kind: str | None = None, topic_id: str | None = None,
                   limit: int = 500) -> list[dict]:
        with self.db.session() as s:
            q = select(Note).where(Note.user_id == self.db.user_id)
            if kind:
                q = q.where(Note.kind == kind)
            if topic_id:
                q = q.where(Note.topic_id == topic_id)
            if query.strip():
                like = f"%{query.strip()}%"
                q = q.where(or_(Note.title.ilike(like), Note.body.ilike(like), Note.tags.ilike(like)))
            rows = s.scalars(q.order_by(Note.pinned.desc(), Note.updated_at.desc()).limit(limit)).all()
            return [_note(n) for n in rows]

    def count_notes(self) -> int:
        return len(self.list_notes(limit=100000))

    # -------------------------------------------------------------- bookmarks
    def is_bookmarked(self, target_type: str, target_id: str) -> bool:
        with self.db.session() as s:
            return s.scalars(select(Bookmark.id).where(Bookmark.user_id == self.db.user_id,
                                                       Bookmark.target_type == target_type,
                                                       Bookmark.target_id == target_id)).first() is not None

    def toggle_bookmark(self, target_type: str, target_id: str, label: str = "") -> bool:
        """Returns the new state (True = bookmarked)."""
        with self.db.session() as s:
            row = s.scalars(select(Bookmark).where(Bookmark.user_id == self.db.user_id,
                                                   Bookmark.target_type == target_type,
                                                   Bookmark.target_id == target_id)).first()
            if row:
                s.delete(row)
                return False
            s.add(Bookmark(user_id=self.db.user_id, target_type=target_type, target_id=target_id,
                           label=label, created_at=utcnow()))
            return True

    def bookmarks(self, target_type: str | None = None) -> list[dict]:
        with self.db.session() as s:
            q = select(Bookmark).where(Bookmark.user_id == self.db.user_id)
            if target_type:
                q = q.where(Bookmark.target_type == target_type)
            rows = s.scalars(q.order_by(Bookmark.created_at.desc())).all()
            return [{"id": b.id, "type": b.target_type, "target_id": b.target_id, "label": b.label,
                     "created_at": b.created_at} for b in rows]

    # ------------------------------------------------------------ topic marks
    def mark(self, topic_id: str) -> dict:
        with self.db.session() as s:
            m = s.scalars(select(TopicMark).where(TopicMark.user_id == self.db.user_id,
                                                  TopicMark.topic_id == topic_id)).first()
            if not m:
                return {"difficult": False, "revision_list": "", "confidence": None}
            return {"difficult": m.difficult, "revision_list": m.revision_list, "confidence": m.confidence}

    def set_mark(self, topic_id: str, **fields) -> None:
        with self.db.session() as s:
            m = s.scalars(select(TopicMark).where(TopicMark.user_id == self.db.user_id,
                                                  TopicMark.topic_id == topic_id)).first()
            if not m:
                m = TopicMark(user_id=self.db.user_id, topic_id=topic_id)
                s.add(m)
            for k in ("difficult", "revision_list", "confidence"):
                if k in fields:
                    setattr(m, k, fields[k])
            m.updated_at = utcnow()

    def difficult_topics(self) -> list[str]:
        with self.db.session() as s:
            rows = s.execute(select(TopicMark.topic_id).where(TopicMark.user_id == self.db.user_id,
                                                              TopicMark.difficult.is_(True))).all()
            return [r[0] for r in rows]

    def revision_lists(self) -> dict[str, list[str]]:
        with self.db.session() as s:
            rows = s.execute(select(TopicMark.revision_list, TopicMark.topic_id)
                             .where(TopicMark.user_id == self.db.user_id, TopicMark.revision_list != "")).all()
        out: dict[str, list[str]] = {}
        for name, tid in rows:
            out.setdefault(name, []).append(tid)
        return out


def _note(n: Note) -> dict:
    return {"id": n.id, "title": n.title, "body": n.body, "kind": n.kind, "topic_id": n.topic_id,
            "language": n.language, "tags": n.tags, "pinned": n.pinned, "created_at": n.created_at,
            "updated_at": n.updated_at}
