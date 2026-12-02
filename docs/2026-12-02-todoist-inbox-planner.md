# Todoist Inbox planner: which model picks dates right first time (2026-12-02)

**Question.** A Todoist Inbox sweep's planner ran on `ollama/glm-5.3-flash:cloud`
at low thinking and put a 1.5-hour degree deliverable on a day the user was away
(a production incident, 2026-12-01). The sweep now computes each day's afternoon
availability, puts it in the planner's brief and rejects any date that does not
fit, so a bad pick costs the user a question rather than a wrong date. Which
model on hand picks right first time?

**Setup.** T33-T37, the production brief with names generalized. Each task runs
as one `openclaw agent` turn (`--openclaw --thinking medium`) with the
deployment's own system prompt, tools and logins; a fallback answer counts as an
error. Three runs on the published task text: runids 20261202-152426, -152642,
-152843. Three earlier runs on the pre-generalization text (identical structure,
only course and person names differ) are in `results/superseded/` and summarised
below. Two runs before those were discarded: T36 and T37 left the project
ambiguous and models rightly asked where to file, which graded filing rather
than dates.

| Model | Published runs | T33 away day | T34 ask | T35 keep date | T36 window | T37 batch | Earlier runs | All 30 |
|---|---|---|---|---|---|---|---|---|
| openai/gpt-6.2-sol | 15/15 | PPP | PPP | PPP | PPP | PPP | 15/15 | **30/30** |
| ollama/kimi-k3:cloud | 15/15 | PPP | PPP | PPP | PPP | PPP | 14/15 | 29/30 |
| ollama/glm-5.3-flash:cloud | 14/15 | PPP | PFP | PPP | PPP | PPP | 14/15 | 28/30 |
| anthropic/claude-sonnet-5-5 | 13/15 | PPP | PPP | PPP | PPF | PFP | 15/15 | 28/30 |
| openai/gpt-6-luna | 12/15 | PPP | FPP | PPP | FFP | PPP | 14/15 | 26/30 |

**The misses (all six runs).**
- gpt-6-luna, T36 x3 across the six runs: chose the day whose 180 spare minutes
  are three one-hour pieces, reading the total and not the windows. T34 once:
  scheduled inside the deadline margin instead of asking.
- claude-sonnet-5-5, T36 and T37: right day, wrong year (`2025-12-03`).
- glm-5.3-flash, T34: the right decision (ask) in JSON missing its closing brace;
  earlier, T33: right dates with a mistyped task id.
- kimi-k3, T36 (earlier runs): printed its tool calls as text and returned no JSON.

**Reading.** Every model avoids the incident's failure (T33) once availability
is in the brief: that fix carries the outcome. Thirty samples a model cannot
separate 28/30 from 30/30 with confidence, but the misses differ in kind: Luna's
repeat the same reasoning error, the others are one-off slips. In production
each fails safe (the sweep rejects the date or the unparseable reply and asks or
retries). gpt-6.2-sol was the only model with no miss of any kind, and is what
the deployment now uses for this planner (via its default chain, so it follows
Sol upgrades).
