"""Curriculum structure, lessons and every content bank that references curriculum topics."""
import re
from collections import Counter

import pytest

from curriculum.lesson_loader import LESSON_SECTIONS, load_lesson


def test_curriculum_loads(curriculum):
    st = curriculum.stats()
    assert st["domains"] == len(curriculum.domains) >= 1
    for d in curriculum.domains:
        assert d.modules, d.id
        for m in d.modules:
            assert m.topics and m.summary, m.id
            for t in m.topics:
                assert t.summary, t.id


def test_ids_unique_and_aliases_resolve(curriculum):
    ids = [t.id for t in curriculum.ordered_topics]
    assert len(ids) == len(set(ids))
    for t in curriculum.ordered_topics:
        canon = curriculum.canonical(t.id)
        assert canon.id in curriculum.topic_by_id
        assert getattr(canon, "alias_of", None) in (None, "")


def test_icons_exist(qapp, curriculum):
    """Every domain, section and visualisation-category icon must exist, or the app shows blank icons."""
    import qtawesome as qta
    from core.navigation import SECTIONS
    from ui.visualizations.page import CATEGORY_ICONS
    names = [d.icon for d in curriculum.domains] + [s.icon for s in SECTIONS] + list(CATEGORY_ICONS.values())
    for name in names:
        assert not qta.icon(name).isNull(), name


def test_content_bank_ids_are_unique():
    """Banks are stored in the database by id, so a repeated id would silently overwrite another item."""
    from exercises.interview_bank import all_interview_questions
    from exercises.python_challenges import CHALLENGES
    from exercises.question_bank import all_questions
    from visualizations.registry import all_visualizations
    for name, items in [("questions", all_questions()), ("challenges", CHALLENGES),
                        ("interview questions", all_interview_questions()),
                        ("visualisations", [{"id": v.id} for v in all_visualizations()])]:
        repeated = sorted(i for i, n in Counter(x["id"] for x in items).items() if n > 1)
        assert not repeated, (name, repeated[:10])


def test_content_links_point_at_real_topics(curriculum):
    """Challenges, quiz questions, interview questions and visualisations may only name topics that exist."""
    from exercises.interview_bank import all_interview_questions
    from exercises.python_challenges import CHALLENGES
    from exercises.question_bank import all_questions
    from visualizations.registry import all_visualizations
    bad = [(c["id"], t) for c in CHALLENGES for t in [c["topic"]] + c.get("also", [])
           if not curriculum.has_topic(t)]
    bad += [(q["id"], q["topic"]) for q in all_questions() if not curriculum.has_topic(q["topic"])]
    bad += [(q["id"], t) for q in all_interview_questions() for t in q["topics"] if not curriculum.has_topic(t)]
    bad += [(v.id, t) for v in all_visualizations() for t in v.topics if not curriculum.has_topic(t)]
    assert not bad, bad


def test_content_index_and_sync_load_cleanly(ctx, caplog):
    """Every registry the app wires in must import and load without logging an error."""
    import logging
    from core.content_index import build_index
    from core.content_sync import sync_all_content
    with caplog.at_level(logging.ERROR):
        build_index(ctx)
        report = sync_all_content(ctx, force=True)
    assert not [r.getMessage() for r in caplog.records if r.levelno >= logging.ERROR]
    assert set(report) == {"questions", "exercises"}


def test_every_lesson_is_complete_and_renders(curriculum, qapp):
    """Every authored lesson: all 20 authored sections, valid links/ids, formulas that render."""
    from exercises.python_challenges import CHALLENGE_BY_ID
    from ui.widgets.math_render import MathRenderer
    from visualizations.registry import get_spec
    assert len(LESSON_SECTIONS) == 23
    mr = MathRenderer(None)
    problems = []
    for tid in curriculum.lesson_topic_ids:
        lesson = load_lesson(curriculum.lesson_path(tid), tid)
        if lesson.missing_sections():
            problems.append((tid, "missing", lesson.missing_sections()))
        problems += [(tid, "viz", v) for v in lesson.visualizations if get_spec(v) is None]
        problems += [(tid, "exercise", e) for e in lesson.exercises if e not in CHALLENGE_BY_ID]
        text = "\n".join(lesson.sections.values())
        for link in re.findall(r"\(topic:([\w.]+)\)", text):
            if not curriculum.has_topic(link):
                problems.append((tid, "topic link", link))
        prose = re.sub(r"^```.*?^```|`[^`\n]+`", "", text, flags=re.S | re.M)       # maths is never inside code
        for tex in re.findall(r"\$\$(.+?)\$\$", prose, re.S) + re.findall(r"\\\((.+?)\\\)", prose, re.S):
            err = mr.validate(tex.strip())
            if err:
                problems.append((tid, "math", tex.strip()[:60], err[:80]))
        # the renderer knows $$…$$ and \(…\); a pandoc-style $…$ would show up as raw TeX
        single = re.compile(r"(?<![$\\])\$(?![$\s])(.+?)(?<![\s\\])\$(?![$\d])")
        problems += [(tid, "inline maths needs \\( … \\)", tex[:40])
                     for tex in single.findall(re.sub(r"\$\$.+?\$\$", "", prose, flags=re.S))]
    assert not problems, problems


# Import names of optional packages (core/optional_deps.py). Code that stops because one of them is not installed is
# skipped, not failed; a missing module outside this list is still an error.
OPTIONAL_MODULES = frozenset({"sortedcontainers", "networkx"})


def _missing_optional(error_text):
    """The optional package named by a ModuleNotFoundError in ``error_text`` if it is not installed, else None."""
    import importlib.util
    m = re.search(r"ModuleNotFoundError: No module named '([\w.]+)'", error_text or "")
    name = m.group(1).split(".")[0] if m else None
    return name if name in OPTIONAL_MODULES and importlib.util.find_spec(name) is None else None


def _implementation_blocks():
    from curriculum.curriculum import Curriculum
    cur = Curriculum()
    out = []
    for tid in cur.lesson_topic_ids:
        lesson = load_lesson(cur.lesson_path(tid), tid)
        m = re.search(r"```python\n(.*?)```", lesson.sections.get("implementation", ""), re.S)
        if m:
            out.append((tid, m.group(1), lesson.runtime_s))
    return out


@pytest.mark.slow
@pytest.mark.parametrize("tid,code,runtime_s", _implementation_blocks(), ids=[t for t, _, _ in _implementation_blocks()])
def test_lesson_implementation_code_runs(tid, code, runtime_s, tmp_path):
    """The 'Python Implementation' block of every lesson must run as written (in the sandbox), within the time the
    app grants it: a lesson's front-matter ``runtime`` raises the limit, as in the Python Playground."""
    from core.sandbox import run_python
    r = run_python(code, timeout_s=max(120, runtime_s), memory_mb=2048, mpl_cache=tmp_path / "mpl")
    if not r.ok and _missing_optional(r.stderr):
        pytest.skip(f"optional package not installed: {_missing_optional(r.stderr)}")
    assert r.ok, (r.stderr or r.stdout)[-1500:]


def test_question_bank_answers_are_accepted(curriculum):
    from exercises.question_bank import all_questions
    from exercises.quiz_engine import check, correct_answer_text
    for q in all_questions():
        assert curriculum.has_topic(q["topic"]), q["id"]
        a = q["answer"]
        given = {"mcq": lambda: {"index": a.get("index")}, "multi": lambda: {"indices": a.get("indices")},
                 "truefalse": lambda: {"value": a.get("value")}, "code_output": lambda: {"text": a.get("text")},
                 "numeric": lambda: {"value": a.get("value")}}[q["type"]]()
        assert check(q, given), q["id"]
        assert correct_answer_text(q)


def test_code_output_questions_print_their_answer():
    """Run every code-output quiz question and compare with the stored answer."""
    import contextlib
    import io
    from exercises.question_bank import all_questions
    from exercises.quiz_engine import _norm_text
    wrong = []
    for q in all_questions():
        if q["type"] != "code_output":
            continue
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                exec(compile(q["code"], q["id"], "exec"), {"__name__": "__quiz__"})
        except ModuleNotFoundError as e:
            if _missing_optional(f"ModuleNotFoundError: No module named '{e.name}'"):
                continue
            raise
        if _norm_text(buf.getvalue()) != _norm_text(q["answer"]["text"]):
            wrong.append((q["id"], buf.getvalue().strip(), q["answer"]["text"]))
    assert not wrong, wrong


def test_interview_bank(curriculum):
    from exercises.interview_bank import all_interview_questions
    from exercises.python_challenges import CHALLENGE_BY_ID
    for q in all_interview_questions():          # loading already checks category, kind, level and unique ids
        assert q["topics"] and all(curriculum.has_topic(t) for t in q["topics"]), q["id"]
        assert len(q["answer"]) > 80, q["id"]
        pr = q["practice"] or {}
        assert set(pr) <= {"python"}, q["id"]
        if "python" in pr:
            assert pr["python"] in CHALLENGE_BY_ID, q["id"]
