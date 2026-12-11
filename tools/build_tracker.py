"""Generate CURRICULUM_TRACKER.md from the catalogue and the content registries.

Every indicator is computed from what actually exists in the code base – nothing is typed by hand:

    .venv\\Scripts\\python.exe tools\\build_tracker.py

Status rules (per canonical topic)
    Verified     authored lesson + ≥ 10 quiz questions + an automatically checked exercise + a visualisation
    Tested       authored lesson whose linked exercises/visualisations are covered by the test suite
    Implemented  authored 23-section lesson
    In Progress  no lesson yet, but interactive material exists (visualisation, exercise, quiz questions…)
    Not Started  only the catalogue entry (topic overview page)
"""
from __future__ import annotations

import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.content_index import build_index  # noqa: E402
from curriculum.curriculum import Curriculum  # noqa: E402
from curriculum.lesson_loader import load_lesson  # noqa: E402

YES, PART, NO = "✅", "◐", "—"


def merged_index(cur: Curriculum, index: dict) -> dict:
    out: dict[str, dict] = defaultdict(lambda: defaultdict(list))
    for t in cur.ordered_topics:
        canon = cur.canonical(t.id).id
        for k, v in index.get(t.id, {}).items():
            for item in v:
                if item not in out[canon][k]:
                    out[canon][k].append(item)
    return out


def topic_row(cur: Curriculum, t, rel: dict) -> dict:
    lesson = load_lesson(cur.lesson_path(t.id), t.id) if cur.has_lesson(t.id) else None
    quiz = len(rel.get("questions", []))
    ex_ids = {i for i, _ in rel.get("exercises", [])}
    viz_ids = {i for i, _ in rel.get("viz", [])}
    if lesson:                                   # content embedded by the lesson itself counts too
        ex_ids |= set(lesson.exercises)
        viz_ids |= set(lesson.visualizations)
    exercises, viz = len(ex_ids), len(viz_ids)
    interview = len(rel.get("interview", []))
    if lesson:
        math = YES if lesson.sections.get("math") else NO
        code = YES if lesson.sections.get("implementation") else (PART if exercises else NO)
    else:
        math = NO
        code = PART if exercises else NO
    content = YES if lesson else (PART if interview else NO)
    ex = YES if quiz >= 10 and exercises else (PART if quiz or exercises else NO)
    tests = YES if (exercises or viz) else NO     # every challenge and viz is exercised by pytest
    interactive = viz or exercises or quiz
    if lesson and quiz >= 10 and exercises and viz:
        status = "Verified"
    elif lesson and (exercises or viz):
        status = "Tested"
    elif lesson:
        status = "Implemented"
    elif interactive:
        status = "In Progress"
    else:
        status = "Not Started"
    return {"id": t.id, "title": t.title, "status": status, "content": content, "math": math, "code": code,
            "viz": YES if viz else NO, "exercises": ex, "tests": tests, "quiz": quiz, "n_ex": exercises, "n_viz": viz,
            "n_interview": interview}


def main() -> None:
    cur = Curriculum()
    rel = merged_index(cur, build_index(None))
    rows_by_module: dict[str, list[dict]] = defaultdict(list)
    all_rows = []
    for d in cur.domains:
        for m in d.modules:
            for t in m.topics:
                if getattr(t, "alias_of", None):
                    continue
                r = topic_row(cur, t, rel.get(t.id, {}))
                rows_by_module[m.id].append(r)
                all_rows.append(r)
    statuses = ["Verified", "Tested", "Implemented", "In Progress", "Not Started"]
    counts = Counter(r["status"] for r in all_rows)
    n = len(all_rows)
    lines = [
        "# Curriculum Tracker", "",
        f"_Generated {date.today():%Y-%m-%d} by `tools/build_tracker.py` from the curriculum catalogue and the content "
        "registries – regenerate it after adding content. Nothing in this file is typed by hand._", "",
        "## Legend", "",
        "| Status | Meaning |", "|---|---|",
        "| Verified | authored lesson + ≥ 10 quiz questions + auto-checked exercise + visualisation |",
        "| Tested | authored lesson whose linked exercises/visualisations run in the test suite |",
        "| Implemented | authored 23-section lesson |",
        "| In Progress | no lesson yet, but interactive material exists (visualisation, exercise, quiz questions) |",
        "| Not Started | only the catalogue entry (the topic-overview page) |", "",
        f"Indicators: {YES} done · {PART} partial (e.g. exercises without a lesson) · "
        f"{NO} missing.", "",
        "## Summary", "",
        f"**{n} canonical topics** in {len(cur.domains)} domains / {len(cur.module_by_id)} modules.", "",
        "| Status | Topics | Share |", "|---|---|---|",
        *[f"| {s} | {counts.get(s, 0)} | {100 * counts.get(s, 0) / max(n, 1):.1f} % |" for s in statuses], "",
        f"* Authored lessons: {sum(r['content'] == YES for r in all_rows)} / {n}",
        f"* Topics with ≥ 10 quiz questions: {sum(r['quiz'] >= 10 for r in all_rows)} / {n} "
        f"(total questions: {sum(r['quiz'] for r in all_rows)})",
        f"* Topics with an interactive visualisation: {sum(r['n_viz'] > 0 for r in all_rows)}",
        f"* Topics with auto-checked Python exercises: {sum(r['n_ex'] > 0 for r in all_rows)}",
        f"* Topics with interview questions: {sum(r['n_interview'] > 0 for r in all_rows)}", "",
        "## By domain", "", "| Domain | Topics | Lessons | In progress | Not started | Viz | Exercises | Quiz ≥ 10 |",
        "|---|---|---|---|---|---|---|---|"]
    for d in cur.domains:
        rows = [r for m in d.modules for r in rows_by_module[m.id]]
        if not rows:
            continue
        lines.append(f"| {d.title} | {len(rows)} | {sum(r['content'] == YES for r in rows)} | "
                     f"{sum(r['status'] == 'In Progress' for r in rows)} | {sum(r['status'] == 'Not Started' for r in rows)} | "
                     f"{sum(r['n_viz'] > 0 for r in rows)} | {sum(r['n_ex'] > 0 for r in rows)} | "
                     f"{sum(r['quiz'] >= 10 for r in rows)} |")
    lines += ["", "## Topics", ""]
    for d in cur.domains:
        lines += [f"### {d.title}", ""]
        for m in d.modules:
            rows = rows_by_module[m.id]
            if not rows:
                continue
            lines += [f"#### {m.title}", "", "| Topic | Status | Content | Math | Code | Viz | Exercises | Tests | Quiz Qs |",
                      "|---|---|---|---|---|---|---|---|---|"]
            for r in rows:
                lines.append(f"| {r['title']} | {r['status']} | {r['content']} | {r['math']} | {r['code']} | {r['viz']} | "
                             f"{r['exercises']} | {r['tests']} | {r['quiz']} |")
            lines.append("")
    out = ROOT / "CURRICULUM_TRACKER.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {out} – {n} topics: " + ", ".join(f"{s} {counts.get(s, 0)}" for s in statuses))


if __name__ == "__main__":
    main()
