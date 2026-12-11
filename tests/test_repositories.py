"""Persistence: progress, quizzes, notes, bookmarks, SM-2 revision, activity, projects."""
from datetime import timedelta

import pytest

from database.models import utcnow
from database.repositories.revision_repo import SM2State, sm2_update


def test_sm2_schedule():
    s = SM2State(ease=2.5, interval_days=0.0, repetitions=0, lapses=0)
    s = sm2_update(s, 4)
    assert s.interval_days == 1.0 and s.repetitions == 1
    s = sm2_update(s, 4)
    assert s.interval_days == 6.0
    s3 = sm2_update(s, 5)
    assert s3.interval_days == pytest.approx(6.0 * s.ease, abs=0.1)
    lapse = sm2_update(s3, 1)
    assert lapse.interval_days == 1.0 and lapse.repetitions == 0 and lapse.lapses == 1
    floor = SM2State(ease=1.3, interval_days=1, repetitions=0, lapses=0)
    assert sm2_update(floor, 0).ease == 1.3
    with pytest.raises(ValueError):
        sm2_update(floor, 6)


def test_revision_review_cycle(repos):
    r = repos.revision
    cid = r.add_item("What is SM-2?", "A spaced-repetition algorithm")
    assert [i["id"] for i in r.due_items()] == [cid]
    out = r.review(cid, 4)
    assert out["interval_days"] == 1.0
    assert not r.due_items()                                  # due tomorrow
    assert r.due_items(now=utcnow() + timedelta(days=2))
    st = r.stats()
    assert st["total"] == 1 and st["reviewed_today"] == 1
    assert sum(r.forecast(14)) == 1


def test_progress_flow(repos):
    p = repos.progress
    p.open_topic("python.fundamentals.variables")
    pct = p.mark_section_viewed("python.fundamentals.variables", "Introduction", 23)
    assert 0 < pct < 100
    p.set_completed("python.fundamentals.variables")
    assert p.get("python.fundamentals.variables")["status"] == "completed"


def test_quiz_attempt_and_weak_topics(repos):
    q = {"id": "q1", "topic_id": "python.fundamentals.variables", "type": "mcq", "answer": {"index": 1}}
    a = repos.quiz.start_attempt("topic:python.fundamentals.variables")
    repos.quiz.record_response(a, q, {"index": 0}, False)
    repos.quiz.record_response(a, q, {"index": 1}, True)
    res = repos.quiz.finish_attempt(a)
    assert res["percent"] == pytest.approx(50.0)
    scores = repos.quiz.topic_scores()
    assert scores["python.fundamentals.variables"]["total"] == 2


def test_notes_bookmarks_and_marks(repos):
    n = repos.notes
    nid = n.create_note(title="Mutable defaults", body="use None", kind="snippet", tags="python")
    assert n.list_notes(query="none")[0]["id"] == nid
    n.update_note(nid, pinned=True)
    assert n.get_note(nid)["pinned"]
    assert n.toggle_bookmark("resource", "adam", "Adam paper") is True
    assert n.is_bookmarked("resource", "adam")
    assert n.toggle_bookmark("resource", "adam") is False
    n.set_mark("python.fundamentals.loops", difficult=True, revision_list="Before interview")
    assert "python.fundamentals.loops" in n.difficult_topics()
    assert n.revision_lists() == {"Before interview": ["python.fundamentals.loops"]}
    n.delete_note(nid)
    assert n.count_notes() == 0


def test_activity_and_streaks(repos):
    a = repos.activity
    a.log("lesson_opened", "python.fundamentals.variables", section="learn")
    a.log("study_time", "", section="learn", duration_s=120)
    a.log("mock_interview", "mock", section="interview", value=75.0, meta={"n": 4})
    assert a.total_study_seconds() == 120
    assert a.streaks()["current"] == 1
    assert a.by_kind("mock_interview")[0]["value"] == 75.0
    assert all(h["kind"] != "study_time" for h in a.history())


def test_project_progress(repos):
    pr = repos.projects
    pr.sync([{"id": "beginner.x", "title": "X", "level": "beginner", "domain": "python", "summary": "", "hash": "1"}])
    pr.update("beginner.x", checklist={"0": True, "1": False})
    assert pr.progress("beginner.x")["status"] == "in_progress"
    pr.update("beginner.x", status="completed", notes="done")
    got = pr.progress("beginner.x")
    assert got["status"] == "completed" and got["notes"] == "done" and got["completed_at"] is not None
