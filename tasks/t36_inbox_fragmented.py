"""T36 -- tomorrow has the minutes but not the window.

The intake default is tomorrow. Tomorrow shows 180 spare minutes, but in three
one-hour pieces, so a 90-minute task does not fit; Dec 3 and later do. Reading
the spare total and not the windows is the failure this pins. The user's comment names the project: v1 left it
open and two models asked where to file it, which is not what this measures.
"""
from tasks._inbox_planner import items, prompt, quiet_days, task_line

DAYS = [
    ("2026-12-01", "17:18-18:00", 0, 42),
    ("2026-12-02", "12:00-13:00, 14:00-15:00, 16:00-17:00", 0, 180),
] + quiet_days("2026-12-03", "2026-12-21")


def grade(obj):
    it = items(obj)["9c3Ms4No"]
    due = it.get("due_date") or ""
    if it.get("decision") != "move" or it.get("project_id") not in ("pOnline", "pHome", "pCourse", "pFin"):
        return False, f"{it.get('decision')} -> {it.get('project_id')}"
    if not ("2026-12-03" <= due <= "2026-12-21"):
        return False, f"infeasible date {due or None}"
    return True, f"moved to {due}"


TASK = {
    "id": "T36",
    "title": "Inbox planner: spare minutes are not a window",
    "category": "scheduling",
    "prompt": prompt([
        task_line("9c3Ms4No", "Draft the agent-operator design doc", ["1.5 hr", "Entrepreneurship"],
                  "- First pass, nonurgent.", comments=["File this under Online."]),
    ], DAYS),
    "checkers": [{"type": "predicate", "fn": grade,
                  "expected": "move on Dec 3-21 (Dec 2 has no 90-minute window)"}],
    "timeout_s": 600,
    "max_tokens": 12000,
    "judge": False,
}
