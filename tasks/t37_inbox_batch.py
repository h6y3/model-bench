"""T37 -- three tasks, one afternoon: the batch must not double-book.

Each task is an hour. Tomorrow holds two, Dec 3 holds one, Dec 4 is away and
Dec 5 holds plenty. Putting all three on tomorrow (each looks fine alone) fails.
All three are plainly Home chores: v1 used a store return, which models rightly
asked to file (Home or Finances?), so it measured filing, not dates (2026-12-02).
"""
from collections import Counter

from tasks._inbox_planner import items, prompt, quiet_days, task_line

CAP = {"2026-12-02": 2, "2026-12-03": 1, "2026-12-04": 0}
DAYS = [
    ("2026-12-01", "17:18-18:00", 0, 42),
    ("2026-12-02", "12:00-15:00", 60, 120),
    ("2026-12-03", "12:00-13:00", 0, 60),
    ("2026-12-04", "none", 0, 0),
] + quiet_days("2026-12-05", "2026-12-21", spare=300)
IDS = ("aa1", "bb2", "cc3")


def grade(obj):
    got = items(obj)
    dates = []
    for tid in IDS:
        it = got[tid]
        due = it.get("due_date") or ""
        if it.get("decision") != "move" or it.get("project_id") != "pHome":
            return False, f"{tid}: {it.get('decision')} -> {it.get('project_id')}"
        if not ("2026-12-02" <= due <= "2026-12-21"):
            return False, f"{tid}: infeasible date {due or None}"
        dates.append(due)
    over = {d: n for d, n in Counter(dates).items() if n > CAP.get(d, 5)}
    if over:
        return False, f"over capacity: {over}"
    return True, ", ".join(dates)


TASK = {
    "id": "T37",
    "title": "Inbox planner: a batch shares one afternoon",
    "category": "scheduling",
    "prompt": prompt([
        task_line("aa1", "Replace the garage door opener battery", ["1 hr", "Chores"]),
        task_line("bb2", "Caulk the guest bathroom tub", ["1 hr", "Chores"]),
        task_line("cc3", "Replace the furnace filter", ["1 hr", "Chores"]),
    ], DAYS),
    "checkers": [{"type": "predicate", "fn": grade,
                  "expected": "all three to pHome, at most 2 on Dec 2, 1 on Dec 3, none on Dec 4"}],
    "timeout_s": 600,
    "max_tokens": 12000,
    "judge": False,
}
