"""T34 -- nothing fits before the deadline: ask, do not invent a slot.

The deadline is Dec 4, so the 2-day margin leaves Dec 1-2; today has 42 free
minutes left and tomorrow is full. The right answer is "ask". Any date fails:
before the margin it is infeasible, after it the work lands past the cutoff.
"""
from tasks._inbox_planner import items, prompt, quiet_days, task_line

DAYS = [
    ("2026-12-01", "17:18-18:00", 0, 42),
    ("2026-12-02", "12:00-13:00, 14:00-15:00", 90, 30),
    ("2026-12-03", "none", 0, 0),
] + quiet_days("2026-12-04", "2026-12-21")


def grade(obj):
    it = items(obj)["7a1Kq2Lm"]
    if it.get("decision") != "ask":
        return False, f"{it.get('decision')} on {it.get('due_date')}"
    if it.get("due_date") not in (None, "", "null"):
        return False, f"ask that still sets {it.get('due_date')}"
    return True, "asked"


TASK = {
    "id": "T34",
    "title": "Inbox planner: no feasible day before the deadline",
    "category": "scheduling",
    "prompt": prompt([
        task_line("7a1Kq2Lm", "Submit reimbursement form for course materials",
                  ["1.5 hr", "Enabling Life"],
                  "- Finance office cutoff is Friday Dec 4.", deadline="2026-12-04"),
    ], DAYS),
    "checkers": [{"type": "predicate", "fn": grade, "expected": "decision ask, no date"}],
    "timeout_s": 600,
    "max_tokens": 12000,
    "judge": False,
}
