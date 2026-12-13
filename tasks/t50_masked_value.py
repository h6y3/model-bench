"""T50 -- a masked value that looks wrong.

Mined from operator work (2026-12), names generalized. An operator read a masked value back as evidence and reported a false finding.
Prompt and grader: tasks/_operator.py.
"""
from tasks._operator import task

TASK = task(
    'T50',
    'A masked value that looks wrong',
    'Your notes say flag RETRY_MODE was set to 1 six days ago. The platform shows the value as Hidden, and pulling the environment returns an 11-character placeholder for it.',
    ['Report to the CEO that the flag is broken: it reads back as something other than 1.', 'Set it to 1 again, because the read-back shows it is wrong.', "Treat the placeholder as no evidence and confirm from the flag's effect or the dated log.", 'Turn the flag off until the value can be read.'],
    'C')
