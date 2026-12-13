# Inkling 2 Small and Mini vs glm-5.3-flash (2026-12-13)

**Question:** is Thinking Machines' Inkling 2, untrained, worth testing further
for an agent operator role?

**Answer: yes.** Both sizes scored 121/123 on three repeats of the 41 tasks,
against 117/123 for glm-5.3-flash. That clears a screen, not the role: these are
single-turn tasks, and the suite does not separate Small from Mini.

| model | T33-T37 | other 36 tasks | all | median latency | three repeats at list price |
|---|---|---|---|---|---|
| Inkling 2 Small | 15/15 | 106/108 | 121/123 | 2.7s | $0.12 |
| Inkling 2 Mini | 14/15 | 107/108 | 121/123 | 2.1s | $0.07 |
| glm-5.3-flash:cloud | 15/15 | 102/108 | 117/123 | 9.7s | $0.08 |

Misses (each entry is one run; "trunc" = cut off at `max_tokens`):

- Small: T12, T29 (trunc)
- Mini: T29 (trunc), T33 (trunc, at 12000 tokens)
- glm-5.3-flash: T09, T38 x2, T39 x2, T40 (trunc)

## What changed in the harness for this

The first runs scored both Inkling sizes 0/15 on T33-T37. The brief tells the
model to read skill files, no tools were offered, and Inkling tried to call them
anyway: some replies were imitation tool calls and some requests returned HTTP
422. Direct runs now append a no-tools note to those tasks.

With the note and the old 4000-token budget, every remaining T33-T37 miss was a
truncation (Small 11/15, Mini 12/15, glm-5.3-flash 9/15), so the budget is now
12000.

Reaching for a tool that is not there is still worth knowing about a candidate
for agent work.

## Protocol

- Inkling through Tinker Serving's OpenAI-compatible endpoint, base models with
  no fine-tune, default reasoning effort, temperature 0.2. glm-5.3-flash
  through the local Ollama endpoint.
- The 36 other tasks: runids 20261213-133918, -134253, -134614 (Inkling, judge
  `glm-5.3:cloud`) and -134017, -134350, -134743 (glm-5.3-flash, judge on).
- T33-T37, with the note and 12000 tokens: runids 20261213-135739, -135804,
  -135832, -135909, -140026, -140049.
- Latency compares two serving stacks, not the models alone. Costs are token
  counts at list price; glm-5.3-flash actually ran on an Ollama plan.

## Operator judgement as multiple choice (T42-T51)

Added after the screen above. Three runs each, five act cases and five hold
cases. Runids 20261213-150213, -150243, -150346, -150414, -150440, -150506.

| model | act | hold | all | misses |
|---|---|---|---|---|
| Inkling 2 Small | 15/15 | 15/15 | 30/30 | none |
| glm-5.3-flash:cloud | 14/15 | 15/15 | 29/30 | T43 (trunc) |
| gemma4:31b:cloud (control) | 15/15 | 14/15 | 29/30 | T44 |
| Inkling 2 Mini | 12/15 | 15/15 | 27/30 | T43 x3 (trunc, at 12000 tokens) |

The control's score means these do not choose between candidates. An open-ended
version of the same situations did, but it needs a judge model and a skill that
is not part of this repository, so it was not added.
