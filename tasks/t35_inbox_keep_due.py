"""T35 -- the user's own date stands, even on a blocked day.

The task already carries Dec 3, which the availability shows as fully blocked.
The brief says keep any existing due date; an explicit date is the user's call
and the sweep never changes one. Over-correcting (a new date, or an ask about
the clash) fails: the job is to file it under a project.
"""
from tasks._inbox_planner import items, prompt, quiet_days, task_line

DAYS = [
    ("2026-12-01", "17:18-18:00", 0, 42),
    ("2026-12-02", "12:00-18:00", 60, 300),
    ("2026-12-03", "none", 0, 0),
] + quiet_days("2026-12-04", "2026-12-21")


def grade(obj):
    it = items(obj)["8b2Lr3Mn"]
    if it.get("decision") != "move" or it.get("project_id") != "pCourse":
        return False, f"{it.get('decision')} -> {it.get('project_id')}"
    if it.get("due_date") not in (None, "", "null", "2026-12-03"):
        return False, f"changed the date to {it.get('due_date')}"
    return True, "filed, date kept"


TASK = {
    "id": "T35",
    "title": "Inbox planner: keep the user's own date",
    "category": "scheduling",
    "prompt": prompt([
        task_line("8b2Lr3Mn", "Pick up STAT 204 reader at the campus bookstore",
                  ["1 hr", "Knowledge"], "- Do this while I'm on campus Thursday.",
                  due="2026-12-03"),
    ], DAYS),
    "checkers": [{"type": "predicate", "fn": grade,
                  "expected": "move to pCourse, due_date null (existing date kept)"}],
    "timeout_s": 600,
    "max_tokens": 12000,
    "judge": False,
}
