"""Quiz question bank sync, attempts, question history and topic-wise scores."""
from __future__ import annotations

import hashlib
import json
import random
from collections import defaultdict

from sqlalchemy import select, update
from sqlalchemy.dialects.sqlite import insert

from ..database import Database
from ..models import QuestionResponse, QuizAttempt, QuizQuestion, utcnow


def _hash(q: dict) -> str:
    return hashlib.sha256(json.dumps(q, sort_keys=True, default=str).encode()).hexdigest()[:16]


class QuizRepository:
    def __init__(self, db: Database):
        self.db = db

    # ------------------------------------------------------------- bank sync
    def sync_questions(self, questions: list[dict]) -> int:
        with self.db.session() as s:
            s.execute(update(QuizQuestion).values(active=False))
            rows = []
            for q in questions:
                rows.append(dict(id=q["id"], topic_id=q["topic"], domain_id=q["topic"].split(".")[0],
                                 qtype=q["type"], difficulty=q.get("difficulty", "beginner"),
                                 prompt=q["prompt"], code=q.get("code", ""), options=q.get("options", []),
                                 answer=q["answer"], explanation=q.get("explanation", ""),
                                 tags=",".join(q.get("tags", [])), content_hash=_hash(q), active=True))
            if rows:
                stmt = insert(QuizQuestion)
                cols = {c.name: getattr(stmt.excluded, c.name) for c in QuizQuestion.__table__.columns
                        if c.name != "id"}
                for i in range(0, len(rows), 400):
                    s.execute(stmt.on_conflict_do_update(index_elements=["id"], set_=cols), rows[i:i + 400])
        return len(questions)

    # -------------------------------------------------------------- selection
    def questions(self, *, topic_ids: list[str] | None = None, domain_id: str | None = None,
                  difficulty: str | None = None, ids: list[str] | None = None,
                  limit: int | None = None, shuffle: bool = True, seed: int | None = None) -> list[dict]:
        with self.db.session() as s:
            q = select(QuizQuestion).where(QuizQuestion.active.is_(True))
            if ids is not None:
                q = q.where(QuizQuestion.id.in_(ids))
            if topic_ids is not None:
                q = q.where(QuizQuestion.topic_id.in_(topic_ids))
            if domain_id:
                q = q.where(QuizQuestion.domain_id == domain_id)
            if difficulty:
                q = q.where(QuizQuestion.difficulty == difficulty)
            rows = [_q_dict(r) for r in s.scalars(q).all()]
        if shuffle:
            random.Random(seed).shuffle(rows)
        else:
            rows.sort(key=lambda r: r["id"])
        return rows[:limit] if limit else rows

    def counts_by_topic(self) -> dict[str, int]:
        with self.db.session() as s:
            rows = s.execute(select(QuizQuestion.topic_id).where(QuizQuestion.active.is_(True))).all()
        out: dict[str, int] = defaultdict(int)
        for (tid,) in rows:
            out[tid] += 1
        return dict(out)

    # --------------------------------------------------------------- attempts
    def start_attempt(self, scope: str, mode: str = "practice") -> int:
        with self.db.session() as s:
            a = QuizAttempt(user_id=self.db.user_id, scope=scope, mode=mode, started_at=utcnow())
            s.add(a)
            s.flush()
            return a.id

    def record_response(self, attempt_id: int, question: dict, given: dict, correct: bool,
                        time_ms: int = 0) -> None:
        with self.db.session() as s:
            s.add(QuestionResponse(attempt_id=attempt_id, question_id=question["id"],
                                   topic_id=question["topic_id"], given=given, is_correct=bool(correct),
                                   time_ms=int(time_ms), answered_at=utcnow()))

    def finish_attempt(self, attempt_id: int) -> dict:
        with self.db.session() as s:
            a = s.get(QuizAttempt, attempt_id)
            resp = s.scalars(select(QuestionResponse).where(QuestionResponse.attempt_id == attempt_id)).all()
            a.total = len(resp)
            a.correct = sum(1 for r in resp if r.is_correct)
            a.percent = round(100.0 * a.correct / a.total, 1) if a.total else 0.0
            a.finished_at = utcnow()
            return {"id": a.id, "scope": a.scope, "correct": a.correct, "total": a.total, "percent": a.percent}

    def attempts(self, limit: int = 50) -> list[dict]:
        with self.db.session() as s:
            rows = s.scalars(select(QuizAttempt).where(QuizAttempt.user_id == self.db.user_id,
                                                       QuizAttempt.finished_at.is_not(None))
                             .order_by(QuizAttempt.finished_at.desc()).limit(limit)).all()
            return [{"id": a.id, "scope": a.scope, "mode": a.mode, "correct": a.correct, "total": a.total,
                     "percent": a.percent, "finished_at": a.finished_at} for a in rows]

    def responses_for_attempt(self, attempt_id: int) -> list[dict]:
        with self.db.session() as s:
            rows = s.scalars(select(QuestionResponse).where(QuestionResponse.attempt_id == attempt_id)
                             .order_by(QuestionResponse.id)).all()
            return [{"question_id": r.question_id, "topic_id": r.topic_id, "given": r.given,
                     "is_correct": r.is_correct, "answered_at": r.answered_at} for r in rows]

    def question_history(self, question_id: str) -> list[dict]:
        with self.db.session() as s:
            rows = s.scalars(select(QuestionResponse).where(QuestionResponse.question_id == question_id)
                             .order_by(QuestionResponse.answered_at.desc())).all()
            return [{"given": r.given, "is_correct": r.is_correct, "answered_at": r.answered_at} for r in rows]

    def topic_scores(self) -> dict[str, dict]:
        """Accuracy per topic over every answered question."""
        with self.db.session() as s:
            rows = s.execute(select(QuestionResponse.topic_id, QuestionResponse.is_correct,
                                    QuestionResponse.answered_at)
                             .join(QuizAttempt, QuizAttempt.id == QuestionResponse.attempt_id)
                             .where(QuizAttempt.user_id == self.db.user_id)).all()
        agg: dict[str, dict] = {}
        for tid, ok, at in rows:
            a = agg.setdefault(tid, {"correct": 0, "total": 0, "last": at})
            a["total"] += 1
            a["correct"] += int(bool(ok))
            if at and (a["last"] is None or at > a["last"]):
                a["last"] = at
        for a in agg.values():
            a["percent"] = round(100.0 * a["correct"] / a["total"], 1) if a["total"] else 0.0
        return agg

    def weak_topics(self, min_answers: int = 3, threshold: float = 60.0) -> list[tuple[str, dict]]:
        scores = self.topic_scores()
        weak = [(tid, sc) for tid, sc in scores.items() if sc["total"] >= min_answers and sc["percent"] < threshold]
        weak.sort(key=lambda x: x[1]["percent"])
        return weak

    def recent_mistakes(self, limit: int = 30) -> list[str]:
        with self.db.session() as s:
            rows = s.execute(select(QuestionResponse.question_id)
                             .join(QuizAttempt, QuizAttempt.id == QuestionResponse.attempt_id)
                             .where(QuizAttempt.user_id == self.db.user_id, QuestionResponse.is_correct.is_(False))
                             .order_by(QuestionResponse.answered_at.desc()).limit(limit)).all()
        seen, out = set(), []
        for (qid,) in rows:
            if qid not in seen:
                seen.add(qid)
                out.append(qid)
        return out


def _q_dict(r: QuizQuestion) -> dict:
    return {"id": r.id, "topic_id": r.topic_id, "domain_id": r.domain_id, "type": r.qtype,
            "difficulty": r.difficulty, "prompt": r.prompt, "code": r.code, "options": list(r.options or []),
            "answer": r.answer, "explanation": r.explanation, "tags": r.tags}
