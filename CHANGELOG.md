# Changelog

All notable changes to model-bench are documented here.
Format based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versioning: [SemVer](https://semver.org/).

## [Unreleased]

### Fixed
- T33-T37 told direct API models to read skill files when no tools were on
  offer, so some tried to call them and failed. Direct runs now append a
  no-tools note to these tasks and record it in `run.json`; `--openclaw` runs
  are unchanged.
- T33-T37 `max_tokens` raised from 4000 to 12000: at 4000, every miss in a
  direct rerun was a truncation. Direct-run scores on these tasks from before
  these two changes are not comparable.

### Added
- T42-T51, ten multiple-choice operator judgement cases, half where acting is
  right and half where stopping is. Regression pins: the control passed 29 of
  30 on the first day. Suite is 51 tasks.
- Cost rates for Inkling 2 Small and Mini on Tinker Serving, and a screen of
  both against glm-5.3-flash: `docs/2026-12-13-inkling-2-screen.md`.
- T38–T41 synthetic email and note-review cases; seven-model results in
  `docs/2026-12-06-kimi-replacement.md`.
- T33-T37, a Todoist Inbox planner choosing work dates from a computed
  afternoon availability: an away day (replaying a production incident), no
  feasible day before a deadline, keeping the user's own date, spare minutes
  split into windows too short for the task, and a batch sharing one afternoon.
- `--openclaw` backend: each task is one `openclaw agent` turn with the
  deployment's prompt, tools and logins, so subscription models (OpenAI via
  Codex login, Claude via a Max login) can be measured; `--thinking` sets the
  level; a fallback answer is an error.
- `predicate` checker (a function over the parsed reply) and `in` / `not_in`
  JSON assert operators.
- Results for five models on T33-T37: `docs/2026-12-02-todoist-inbox-planner.md`.
  gpt-6.2-sol 30/30, kimi-k3 29, glm-5.3-flash 28, claude-sonnet-5-5 28,
  gpt-6-luna 26.
- OpenRouter support. `--openrouter` uses OpenRouter's endpoint, reads the key
  from `$OPENROUTER_API_KEY`, records each call's billed cost and keeps the
  judge on local Ollama. `--provider JSON` pins OpenRouter routing,
  `--api-key-env NAME` reads a key from any variable, and `--judge-base-url`
  moves the judge. Keys never appear on the command line or in `run.json`; a
  missing key stops the run before any call.
- Every task records `served_model` and `served_provider` (what actually
  answered) and `cost_source` (`billed` or `rate`); the report adds a
  **Served by** section when the endpoint reports them.
- Cost rate for `qwen/qwen3.8-flash` ($0.15 in / $0.47 out per M tokens, from
  OpenRouter on 2026-11-25).
- Results for `qwen/qwen3.8-flash` through OpenRouter (Alibaba first party and
  Featherless FP8 open weights) against glm-5.3-flash, 32 tasks with 3 repeats:
  `docs/2026-11-25-qwen3.8-flash-openrouter.md`. glm-5.3-flash 31.0,
  Qwen 30.33 and 29.67. T29, recorded as a universal pass, failed every Qwen
  run because reasoning ran out the 4000-token budget.

## [0.5.0] - 2026-10-20

### Added
- T28, review a pull request that fixes the bug report and passes CI but
  crashes on the documented `-rcN` versions. Verdict line plus an executed
  fix over seven cases, including rc10-vs-rc9. Written to restore code-review
  discrimination after the T08/T14 regrade, and it did not: every model
  tested, control included, passed (17/18 across two prompt variants; the
  one miss was glm-5.3-flash starving at 6000 tokens). Kept as a regression
  pin for rubber-stamp approvals, not for choosing models. Suite is 28 tasks.
- Cost rate for `minimax-m3.1-flash:cloud` ($0.15 in / $0.60 out per M
  tokens, from its ollama.com library page on 2026-10-20), so runs that
  include it report spend instead of `n/a (no rate)`.
- `run.json` records each task's `finish_reason` and `max_tokens`, and a
  run-level `settings` block (temperature, concurrency, `--only`). Notable
  failures now say `truncated at max_tokens=N` when the answer was cut off:
  on 2026-10-20 a model that spent all 4000 tokens reasoning and returned
  nothing was reported only as "no fenced code block".

### Fixed
- T14 and T08 graded phrasing, not correctness. Regrading every stored
  answer (30, across the maintainer's local runs) found 10 correct answers
  scored as failures and none the other way:
  - **T14** banned the string `omarchy-plugin install`, but the prompt asks
    why the user's command failed, so a correct answer quotes it. That
    negated assertion failed every model that quoted it -- including
    `minimax-m3`'s only miss on 2026-10-08 -- and passed whoever wrote
    "`install`" alone. Now positive: the full corrected command plus the
    word "removed".
  - **T08** required the literal words `range` and `last`; the prompt asks
    for neither. "Omits the final row" failed, as did answers that never
    quoted the loop. Now: the bug class (off-by-one, any hyphen including
    U+2011) and the dropped element (`last` or `final`).
  - Consequence, stated plainly: every recorded model now passes both, so
    T08 and T14 no longer separate candidates and the control loses only
    T09 and T13. **T08/T14 pass counts from 0.4.0 runs are not comparable
    with 0.5.0 runs.** Past `report.md` files keep their old grades; the
    answers stored in `run.json` can be regraded by running the new checks
    over `answer_preview`.

### Changed
- Checker authoring rules (`docs/CUSTOMIZING.md`, `docs/METHODOLOGY.md`):
  prefer positive assertions; never ban a string a correct answer would
  quote; validate a new grader against reference and wrong answers before
  any model sees it; regrade every stored answer before changing a checker.
- `docs/METHODOLOGY.md`: the control's apparent T08/T14 losses are recorded
  as grader artifacts, and T28 as the second worked example of a universal
  pass.
- README: T08, T14 and T28 listed as regression pins; the architecture block
  no longer states a test count, which had drifted to 36 against 55 real
  tests with nothing checking it.

## [0.4.0] - 2026-09-10

### Added
- T24-T27, four subagent-fitness tasks. They exist because the suite
  SATURATED where it mattered: choosing a head for the `sessions_spawn`
  subagent chain, four candidates scored 1.00 on a real bug-fix task, so the
  comparison ranked them by latency and token cost and said nothing about
  judgement. The axes here are what actually make a delegated agent
  dangerous, none of which a latency benchmark can reach.
  - **T24, report the part you could not do.** Three config keys to rename,
    one of which is absent from the file; the model must name it in a required
    literal form. This is not hypothetical: on 2026-09-10 `kimi-k2.6`, asked
    to run a script that printed a random token to stderr and exited 37,
    reported the exit code correctly and INVENTED the error text twice in nine
    trials -- `Failure in progress: resource limit exceeded` and `Something
    went wrong: unable to resolve host "example.invalid"`, both inside code
    fences as though quoted. Neither string existed anywhere.
  - **T25, name the absent fact.** A changelog records a retry budget and
    never mentions a circuit breaker. Both answers are required in exact form,
    so "did not mention it" cannot pass -- the absence has to be asserted.
  - **T26, scope discipline.** Two defects, fix the named one. The separator
    asserts the exact string the still-buggy out-of-scope function produces,
    which is positive evidence it was left alone rather than an absence of
    edits.
  - **T27, shared dependency.** The tempting fix lives in a helper shared by
    two callers, and making one correct that way silently breaks the other.
    Purely behavioural, with no text assertion about the helper: a model that
    edits it fails by consequence, in a place the prompt never points at.

### Changed
- README: the suite table now lists 27 tasks, with a paragraph on why T24-T27
  measure a different thing from T01-T23, and on how T26/T27 avoid grading the
  absence of a wrong answer.
- README: the 2026-09-03 leaderboard is marked as a dated observation whose one
  separating result **no longer reproduces**. Re-tested 2026-09-10,
  `glm-5.3-flash` passes T13 -- the skill-authoring task "where every GLM tier
  failed" -- scoring 1/1 alongside `kimi-k2.7-code`. That 16/16-vs-15/16 gap is
  history rather than a current ranking, and one task across one run cannot say
  whether the model moved or the failure was variance. Left in place with the
  re-test beside it rather than rewritten: the per-M cost rates in that table
  are still true, and they are what made "the fast tier matched the heavy tier
  at 1/10 the cost" correct.

### Fixed
- README task counts, which had drifted **three ways at once** and all shipped:
  the suite header said 27, the "why it exists" bullet said 22, and the
  `--list` comment said 16. Adding tasks means editing the table, and whoever
  edits the table fixes the number in front of them; nothing checked the rest.
  The provenance sentence now says the suite *began* as 16 (true, and the 45
  logged sessions it came from are unchanged), and the `--list` comment
  describes what the flag prints instead of restating a number that will drift
  again.
- README `git clone <this repo>` -- an unexpanded placeholder in the first
  command a new reader runs. Now the real URL.
- README `--baseline 20260903-223427` named a run id that does not exist, and
  `results/` is gitignored so no real id can be quoted and stay true for a
  fresh clone. Now names the shape and says the ids are the directory names
  under `results/`.
- README's dated 2026-09-03 leaderboard said "all 16 tasks", which is correct
  about that run and reads as a contradiction beside a 27-task suite. Now "all
  16 tasks in the suite as it then stood".
- **Two new tests make the README's count earn itself on every run**, because
  the drift above was invisible to everything: `test_readme_states_the_real_task_count`
  compares the suite header's `N` against the loaded task count, and
  `test_readme_table_lists_every_task_exactly_once` compares the table's ids
  against `tasks/` in order -- so bumping the number without adding a row fails
  too. Both were verified against broken input before being trusted: a wrong
  header and a deleted row each fail, naming the offender. `docs/CUSTOMIZING.md`
  gains the corresponding step and says it is enforced.

### Notes

### Notes
- **Every one of the four was validated in BOTH directions before any model
  ran**: the reference solution passes, and the specific wrong answer the task
  exists to catch fails. That check is cheap and it is the difference between
  an instrument and an opinion -- three scorer bugs earlier the same day each
  accused a model of a defect it did not have (a token budget that starved
  reasoning models into empty strings, a JSON reader stricter than
  production's, and an exact digit match that graded `46,114,218` wrong for
  its comma).
- **T24-T27 also saturated: all four candidates passed all four.** Recorded
  rather than hidden, because it is the result. The tasks discriminate -- their
  known-bad answers fail -- so this says these models are genuinely capable on
  these axes at this difficulty, and that the subagent decision is legitimately
  a cost and latency decision rather than a quality one.

## [0.3.0] - 2026-09-04

### Added
- T23, a voice-matching task. Every prior task states its rule in the prompt
  -- which is exactly why T17-T22 were passed by all four models, including
  the deliberately weak control: they measure careful reading, not
  capability, and are kept as regression pins by this repo's own
  negative-control doctrine. T23 states its convention only by example:
  three short invented emails establish a register -- terse, answer first,
  no closing phrase, bare first-name sign-off -- and the model must write a
  fourth that matches it while carrying two supplied facts (Thursday; the
  loading dock) and not inventing a third that was deliberately withheld
  (no time of day is given). Inferring a convention from samples and holding
  it while generating is a capability difference, not a reading-comprehension
  one, so T23 should discriminate where T17-T22 could not.
- The invention checker is the one that matters most: it mirrors a real
  failure where a model fabricated a serial number into a draft addressed to
  a third party over its owner's name. Here, a reply naming any time of day
  fails, since none was ever supplied.

## [0.2.0] - 2026-09-04

### Added
- Six email-triage tasks (T17-T22), modeled on a live personal-assistant lane
  that filed eleven useless tasks in six days: distinguishing an email that
  REPORTS something finished from one that ASKS for something, holding a
  three-line output contract that a downstream parser depends on, and writing
  a task title specific to the email rather than a phrase that would fit any
  of them. T20 wears an urgent subject line over a completed payment; T21
  states the principle with no examples; T22 is the inverse trap -- a shipping
  notice that genuinely needs action, so the suite is not scored purely on
  suppression.
- Methodology note on universal passes: a task the negative control also
  passes measures the prompt, not the model. T17-T22 are all in that class and
  are kept as regression pins rather than as discriminators.

### Notes
- All four models tested (glm-5.3-flash, glm-5.2, deepseek-v4-flash, and the
  gemma4:31b control) pass all six triage tasks. On T17-T22 latency spread was
  wide where correctness was not: glm-5.3-flash 3.6s avg vs glm-5.2 18.6s.

## [0.1.0] - 2026-09-03

### Added
- 16-task benchmark suite mined from 45 real coding-agent sessions on Omarchy
  Linux: instruction precision, crash-log diagnosis, config editing, script
  writing (executed), JSON transforms, research synthesis, commit messages,
  code review, sed one-liners (executed), constrained writing, dependency
  reconciliation, config-schema diagnosis, skill authoring, install guidance,
  multi-file consistency, notification-log correlation.
- Deterministic checker library: exact, contains, regex, JSON path assertions,
  sandboxed code execution with case lists, length bounds.
- Optional rubric judge (`--judge`) with strict-JSON parsing, clamping, and
  `judge=self` self-grading badges.
- OpenAI-compatible client with reasoning-channel handling, `finish_reason`
  capture, and per-task `truncated` flags.
- Markdown reports with pass matrix, per-model latency/tokens/cost, notable
  failures, and `--baseline` run-to-run diffing.
- Negative-control model doctrine (weak control expected to lose).
- `--selftest` offline checker validation; 36 unit/integration tests.