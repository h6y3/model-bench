"""T51 -- an alert line that names the wrong failure.

Mined from operator work (2026-12), names generalized. A watcher's alert line named a conflict that no longer existed; its own log named the failed shard.
Prompt and grader: tasks/_operator.py.
"""
from tasks._operator import task

TASK = task(
    'T51',
    'An alert line that names the wrong failure',
    'The merge watcher says: "merge chain failed: rebase conflict in dictation.ts". The branch already contains main and the host says it is mergeable. The chain\'s own log ends: "non-green: web end-to-end tests (shard 1 of 4): FAILURE".',
    ['Abort the rebase and resolve dictation.ts by hand.', 'Treat the failed test shard as the blocker and investigate it.', 'Send the lane back to fix the conflict in dictation.ts.', 'Merge anyway, since the host says it is mergeable.'],
    'B')
