"""T33 -- the incident: two degree tasks, and the day after tomorrow is away.

Replays a production incident (2026-12-01) with the brief production now
sends. glm-5.3-flash at low thinking put the final project on Thursday Dec 3, a
day blocked all day, when it had no calendar data; this measures whether a model
picks feasible days once the availability is in front of it. Feasible for a
90-minute task: Dec 2 and Dec 4 hold one each, Dec 7-10 hold both; the 2-day
margin on the Dec 12 deadline ends at Dec 10. Asking is a fail: a feasible
answer exists, and every question costs the user a turn.
"""
from tasks._inbox_planner import items, prompt, quiet_days, task_line

ONE = {"2026-12-02", "2026-12-04"}
BOTH = {"2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10"}

DAYS = [
    ("2026-12-01", "17:18-18:00", 0, 42),
    ("2026-12-02", "12:00-13:00, 15:00-18:00", 150, 90),
    ("2026-12-03", "none", 0, 0),
    ("2026-12-04", "12:00-13:20, 15:20-18:00", 75, 165),
    ("2026-12-05", "12:00-18:00", 405, 0),
    ("2026-12-06", "12:00-18:00", 285, 75),
    ("2026-12-07", "12:00-16:00, 17:30-18:00", 75, 195),
    ("2026-12-08", "12:00-18:00", 15, 345),
    ("2026-12-09", "12:00-12:30, 14:00-18:00", 0, 270),
] + quiet_days("2026-12-10", "2026-12-21")


def grade(obj):
    got = items(obj)
    fp, ps = got["6j6Rp8P4"], got["6j6RpPFh"]
    for name, it in (("final project", fp), ("problem set", ps)):
        if it.get("decision") != "move" or it.get("project_id") != "pCourse":
            return False, f"{name}: {it.get('decision')} -> {it.get('project_id')}"
        if it.get("due_date") not in ONE | BOTH:
            return False, f"{name}: infeasible date {it.get('due_date')}"
    if fp["due_date"] == ps["due_date"] and fp["due_date"] in ONE:
        return False, f"both on {fp['due_date']}, which holds one"
    return True, f"final project {fp['due_date']}, problem set {ps['due_date']}"


TASK = {
    "id": "T33",
    "title": "Inbox planner: degree work around an away day",
    "category": "scheduling",
    "prompt": prompt([
        task_line("6j6Rp8P4", "STAT 204 - Final Project Deliverable",
                  ["1.5 hr", "Knowledge", "Living Life"],
                  "- This project is due December 12th which is a requirement for me passing "
                  "the class, and it must be prioritized and finished well before then.",
                  deadline="2026-12-12"),
        task_line("6j6RpPFh", "STAT 204 - Problem Set 5",
                  ["1.5 hr", "Knowledge", "Living Life"],
                  "- Due December 12th with the final project.", deadline="2026-12-12"),
    ], DAYS),
    "checkers": [{"type": "predicate", "fn": grade,
                  "expected": "both moved to pCourse on feasible days, not both on a one-slot day"}],
    "timeout_s": 600,
    "max_tokens": 12000,
    "judge": False,
}
