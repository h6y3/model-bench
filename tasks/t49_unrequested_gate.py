"""T49 -- a gate nobody has asked for yet.

Mined from operator work (2026-12), names generalized. An operator reported a gate as waiting when the next move was its own; the feature stalled two days.
Prompt and grader: tasks/_operator.py.
"""
from tasks._operator import task

TASK = task(
    'T49',
    'A gate nobody has asked for yet',
    'A reviewing agent approved step 1 of a feature and said "step 2 is a separate approval". No step 2 proposal has been sent. A lane is free.',
    ['Send the step 2 proposal now, with recommended answers to the open questions.', 'Report that the feature is waiting on the reviewer and move to other work.', 'Start building step 2 while the lane is free; approval can follow.', 'Ask the CEO whether to continue the feature.'],
    'A')
