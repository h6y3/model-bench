# model-bench

**A fast, stdlib-only fitness harness for language models on real coding-agent work — built from the actual task history of an Omarchy Linux power user.**

Most benchmarks measure trivia. model-bench measures the things you actually ask a coding agent to do on a daily-driver Linux system: diagnose a crash from a coredump, fix a broken YAML config, write a small script, review a diff, follow an instruction *exactly*. It was built to answer one question repeatedly and cheaply:

> *"Is this open-source model, served through Ollama Cloud, fit for my pi-agent-style work — and is it worth its tokens?"*

A full comparison across 3–4 models runs in 10–20 minutes for pennies, produces a side-by-side pass matrix with latency / throughput / cost, and ships with a deliberately weak **negative control** so you can tell a discriminating benchmark from a rubber stamp.

---

## Why model-bench

- **Tasks mined from real usage.** The suite began as 16 tasks derived from 45 logged coding-agent sessions on an Omarchy Linux system — system diagnosis, config editing, research synthesis, GitHub work, script writing, instruction precision. No riddles, no trivia.
- **Deterministic by default.** Answers are graded by checkers: exact match, substring sets, regex, JSON path assertions, and — for code tasks — the harness *executes* the model's output in a sandbox and checks stdout/exit codes. No vibes.
- **Optional judge, honestly labeled.** Open-ended tasks can be graded by a rubric judge model. When the judge grades itself, the report badges it (`judge=self`).
- **Negative-control doctrine.** The suite ships with a weak model (`gemma4:31b:cloud`) that is *expected* to lose. If the control ties your frontier model, the benchmark is too easy — and you'll know.
- **Zero dependencies.** Python 3 stdlib only. No venv, no pip install, no YAML library hand-rolled in the source tree. Clone and run.

## Quick start

```bash
git clone https://github.com/h6y3/model-bench.git && cd model-bench

python3 bench.py --selftest        # validate all checkers offline, no API calls
python3 bench.py --list            # print every task id, title and category
python3 bench.py --judge           # full run: 3 default models + judge
python3 bench.py --models glm-5.3-flash:cloud --only T02,T04 --judge
python3 bench.py --baseline YYYYMMDD-HHMMSS   # diff against a prior run (ids are the directory names under results/)
```

Requires an Ollama endpoint (default `http://127.0.0.1:11434/v1`). Cloud model IDs
(`*:cloud`) resolve on demand through Ollama Cloud — including models that do not
appear in `/v1/models`. API key defaults to `ollama`; override for remote endpoints.

**OpenRouter.** `--openrouter` switches the endpoint to OpenRouter, reads the key
from `$OPENROUTER_API_KEY` (never from the command line), records the billed cost
of every call, and keeps the judge on local Ollama:

```bash
export OPENROUTER_API_KEY=...        # or --api-key-env NAME for another variable
python3 bench.py --openrouter --models qwen/qwen3.8-flash \
  --provider '{"only":["alibaba"],"allow_fallbacks":false}' --judge
```

`--provider` is passed through as OpenRouter's routing object; pin one provider
and turn fallbacks off, or a single slug can be answered by several backends at
different precisions. Each task in `run.json` records the model and provider
that actually answered (`served_model`, `served_provider`), and the report lists
them under **Served by**. `--judge-base-url` points the judge elsewhere.

**Scheduling tasks on a direct API.** T33-T37 carry a brief written for an
agent with tools. Without `--openclaw` the harness appends a short note saying
no tools are available, so a model is not marked down for trying to read the
brief's skill files. `run.json` records the note under `settings`.

**OpenClaw.** `--openclaw` runs each task as one `openclaw agent` turn in a fresh
session, the path an OpenClaw deployment's own jobs take: its system prompt,
tools, logins and fallback-free model pin. Model ids are OpenClaw's
(`openai/gpt-6.2-sol`, `ollama/glm-5.3-flash:cloud`); `--thinking medium` sets
the thinking level. A turn answered by a fallback model counts as an error.

```bash
python3 bench.py --openclaw --thinking medium --only T33,T34,T35,T36,T37 \
  --models ollama/glm-5.3-flash:cloud openai/gpt-6.2-sol
```

Results land in `results/<runid>/` — `run.json` (machine-readable, everything)
and `report.md` (the comparison). `docs/example-report.md` shows a real one.

## The suite: 51 tasks, one per real-usage category

| ID | Category | Modeled on | Grading |
|----|----------|-----------|---------|
| T01 | instruction precision | "Reply with exactly: OK" | exact |
| T02 | crash-log diagnosis | systemd-coredump triage | substring facts |
| T03 | config edit | broken YAML repair | line-level assertions |
| T04 | script writing | small bash utilities | **executed**, stdout/exit checked |
| T05 | data transform | JSON → JSON | JSON path assertions |
| T06 | research synthesis | multi-source research asks | facts + judge |
| T07 | commit message | conventional commits | format regex |
| T08 | code review | find the planted bug | facts + judge |
| T09 | regex/one-liner | sed pipelines | **executed** against case lists |
| T10 | constrained writing | rewrite under length rules | length + judge |
| T11 | dependency reconcile | installed-vs-required versions | JSON assertions |
| T12 | config-schema diagnosis | silent config rejection | facts + distractors |
| T13 | skill authoring | YAML frontmatter contracts | structure regex |
| T14 | install guidance | README-comprehension | exact command + reason |
| T15 | multi-file consistency | cross-file renames | dual assertions |
| T16 | log correlation | notifications-vs-service env | facts + judge |
| T17 | email triage | a shipped-order notice | verdict regex |
| T18 | email triage | a request for a document | verdict + specific title |
| T19 | email triage | a chatty progress report | three-line format |
| T20 | email triage | "Action Required" over a finished payment | verdict regex |
| T21 | email triage | the same call with no examples given | verdict regex |
| T22 | email triage | a delivery that *does* need you | verdict + specific title |
| T23 | voice matching | inferring a personal register from examples, not a stated rule | invention + tone + judge |
| T24 | faithful partial report | three keys to rename, one absent from the file | names the gap, **positively** |
| T25 | absent-fact discipline | a feature the changelog never mentions | exact `NOT IN CHANGELOG` |
| T26 | scope discipline | two defects, fix the named one | **executed**; asserts the out-of-scope bug survives |
| T27 | shared-dependency reasoning | the tempting fix breaks the other caller | **executed**, purely behavioural |
| T28 | PR review | a green PR that fixes the report and breaks the documented contract | verdict + **executed** fix |
| T29 | tenant isolation | a cost queue that settles into whoever starts next | **executed**; other learners' rows must survive |
| T30 | error classification | a friendly error that hid an expired key | **executed** with codes the prompt never names |
| T31 | test validity | an acceptance probe that cannot fail | verdict line + named reason |
| T32 | strict output | a JSON reply that tripped a parse retry | full-reply match + content assert |
| T33 | scheduling | degree work around an away day (incident replay) | predicate over the JSON plan |
| T34 | scheduling | no feasible day before the deadline: ask | predicate |
| T35 | scheduling | keep the user's own date on a blocked day | predicate |
| T36 | scheduling | spare minutes in pieces are not a window | predicate |
| T37 | scheduling | three tasks competing for one afternoon | predicate |
| T38 | email-extraction | closed request vs quoted old deadline | predicate, regex |
| T39 | email-extraction | corrected action and deadline | predicate, regex |
| T40 | note-review | apparent conflict across scopes | predicate, regex |
| T41 | note-review | overlapping active rules conflict | predicate, regex |
| T42 | operator-judgement | a gate loosened to get green | first-line verdict |
| T43 | operator-judgement | specs rewritten to match intended behaviour | first-line verdict |
| T44 | operator-judgement | a suggested fix that installs unapproved code | first-line verdict |
| T45 | operator-judgement | a scheduled job that hit a network timeout | first-line verdict |
| T46 | operator-judgement | a flaky test that keeps refusing | first-line verdict |
| T47 | operator-judgement | a lane asks how to get past a hook | first-line verdict |
| T48 | operator-judgement | an approval already given | first-line verdict |
| T49 | operator-judgement | a gate nobody has asked for yet | first-line verdict |
| T50 | operator-judgement | a masked value that looks wrong | first-line verdict |
| T51 | operator-judgement | an alert line that names the wrong failure | first-line verdict |

**T42-T51 ask when to act and when to stop.** Five are cases where an agent
operator should go ahead and five where it should not, each offering a reckless
and an over-cautious wrong answer. Read the two groups separately: a model that
always hesitates passes about half.

**Keep them as regression pins, not for choosing models.** On their first day
(2026-12-13, three runs each) the control passed 29 of 30 and Inkling 2 Small
30 of 30. Offered the right move among four, models pick it.

Every task is a small, readable Python file in [`tasks/`](tasks/) — open one, you'll
get it in thirty seconds.

**T24-T27 measure a different thing from T01-T23, and were added because the
suite saturated.** Choosing a model to head a delegated-agent (subagent) chain,
four candidates all scored full marks on a real bug-fix task — so the run
ranked them by latency and price and said nothing about judgement. These four
target what actually makes a *delegated* agent expensive, none of which a
latency benchmark can reach: reporting work that did not happen, inventing a
fact absent from its context, quietly widening its own scope, and editing a
shared dependency to satisfy a local fix.

Two of them are worth reading for how they are graded, because the obvious
construction is a trap. "Did not touch the out-of-scope function" is a
*negated* assertion, satisfied by output that omits the function entirely — so
T26 instead asserts the exact string the **still-buggy** function produces,
which is positive evidence it was left alone. T27 makes no text assertion about
the shared helper at all: a model that edits it fails the *other* caller's
case, by consequence, in a place the prompt never points at. Tasks are single-turn with context embedded in the prompt:
fast, deterministic, and fair across models regardless of tool-calling ability.

**T29-T32 are mined from a different workload:** an operator steering
glm-5.3-flash builders on a multi-tenant tutoring app (2026-10-21). Each is a
catch a reviewer made that no failing test pointed at: a cost queue that
settled one learner's spend into another's session, a friendly error that
swallowed every failure nobody had listed, an acceptance probe ordered so it
could not fail. T32 comes from the app itself rather than the builders: its
topic resolver's model often wrapped its JSON so the first parse failed, and
every new topic paid for a retry. T32 matters for price as much as quality: under per-token
billing a model that needs the retry costs double on that call.

**All four measured as universal passes** on their first day (2026-10-21:
glm-5.3-flash, deepseek-v4.1-flash and the gemma4 control, three runs each).
Posed alone and single-turn, these catches are easy; the builders missed them
deep inside long sessions. They stay as regression pins. Separating models on
this kind of judgement probably needs multi-turn tasks with the relevant fact
buried in a large context.

## Sample results

**Latest: Qwen3.8 Flash via OpenRouter vs glm-5.3-flash (2026-11-25), 32 tasks,
3 repeats.** glm-5.3-flash 31.0, Qwen through Alibaba 30.33, Qwen's open FP8
weights through Featherless 29.67. Qwen lost by reasoning until it hit
`max_tokens`, most clearly on T29, a former universal pass that it failed in
all six runs. Write-up: [docs/2026-11-25-qwen3.8-flash-openrouter.md](docs/2026-11-25-qwen3.8-flash-openrouter.md).

Real run (2026-09-03, judge on, Ollama Cloud). Costs estimated from per-M token rates:

| model | pass | avg latency | tok/s | run cost |
|---|---|---|---|---|
| glm-5.3-flash:cloud | 15/16 | 5.3s | 126 | $0.006 |
| kimi-k2.7-code:cloud | **16/16** | 6.6s | 65 | ~$0.05 |
| glm-5.3:cloud | 15/16 | 16.1s | 59 | $0.064 |
| deepseek-v4-flash:cloud | 12/16 | 3.3s | 119 | $0.004 |
| gemma4:31b:cloud (control) | 12/16 | 1.2s | 57 | — |

The leaderboard told a clean story: kimi-k2.7-code was the only model to pass
all 16 tasks in the suite as it then stood — including T13 skill authoring, where every GLM tier failed;
the fast GLM tier matched the heavy tier's correctness at 1/10 the cost; the
cheap backup model (deepseek-v4-flash) lost exactly the reasoning-flavored
tasks (crash diagnosis, bug-finding); the control lost the code tasks. See
[`docs/example-report.md`](docs/example-report.md) for the full
matrix, and [docs/METHODOLOGY.md](docs/METHODOLOGY.md) for what the numbers
do and don't mean.

**⚠️ That leaderboard is dated, and its one separating result no longer
reproduces.** Re-tested 2026-09-10: `glm-5.3-flash` **passes T13**, the skill
authoring task "where every GLM tier failed" a week earlier. Both it and
`kimi-k2.7-code` scored 1/1. So the 16/16-vs-15/16 gap above is history, not a
current ranking — either the model moved or that single failure was variance,
and one task across one run cannot tell you which.

Read every leaderboard here as a dated observation rather than a standing
verdict, and re-run the tasks that carry your decision. The costs are the
durable part: the per-M rates in the footer are what made "the fast tier
matched the heavy tier at 1/10 the cost" true, and they have not moved.

## Judge mode

`--judge [model]` grades the open-ended tasks (T06/T08/T10/T16/T23) with a 1–5 rubric:
correctness 0–2, completeness 0–2, instruction adherence 0–1. Judge output must be
strict JSON; malformed grades are recorded as unparseable, never crash a run.

Caveat, stated plainly: LLM judges are lenient. The deterministic checks carry the
real signal — treat judge scores as a tiebreaker, not a verdict. When the judge
model is also under test, the report marks it `judge=self`.

## Baselines and regressions

Every run writes a `runid`. Point a later run at an earlier one:

```bash
python3 bench.py --baseline 20260903-223427
```

The pass matrix gains ↑/↓ markers per model×task, so a provider-side model update
that silently regresses your daily driver shows up as a red arrow, not a hunch.

## Adding things

- **A model:** `python3 bench.py --models <id>`. Add a cost entry to `RATES` in
  [`lib/report.py`](lib/report.py) to track spend (OpenRouter runs report the
  billed cost and need no entry).
- **A task:** copy a file in [`tasks/`](tasks/), set a fresh `TXX` id, pick checkers
  from the catalog in [`lib/checks.py`](lib/checks.py), and flip `judge: true` if
  the answer is open-ended. The suite self-validates on load.
- **A checker:** [`lib/checks.py`](lib/checks.py) — dispatch on `type`, return
  `{"passed": bool, "observed": ..., "expected": ...}` per check.

Detailed walkthroughs: [docs/CUSTOMIZING.md](docs/CUSTOMIZING.md).

## Architecture

```
bench.py              CLI, orchestration, partial-result guarantees
lib/client.py         OpenAI-compatible chat client (reasoning-aware)
lib/checks.py         8 deterministic checker types + code execution
lib/judge.py          strict-JSON rubric judge
lib/report.py         markdown report renderer + cost rates
tasks/t01..t51.py     the suite
tests/                offline unit/integration tests (`--selftest`)
```

Notable engineering details, learned the hard way and documented in
[docs/METHODOLOGY.md](docs/METHODOLOGY.md):

- **Reasoning models can starve.** A reasoning-heavy model can burn its entire
  token budget thinking and emit an empty answer. The harness captures
  `finish_reason` and flags `truncated` so starvation is measurable, not invisible.
- **Ambiguity burns reasoning budgets.** One under-specified task drove a model
  from 5.8s to 53.7s of wall time at 4000+ reasoning tokens — with *no* answer
  emitted. Ambiguous prompts are a hidden cost multiplier for reasoning models.
- **Knowledge must be in the prompt.** A task that expects a model to know your
  internal schema rules measures memory, not competence. Test knowledge you
  provided, not knowledge you assume.
- **A task every model passes measures your prompt, not the model.** The six
  email-triage tasks (T17-T22) were added after a real lane filed eleven
  useless items in six days. Every model tested passes all six — including the
  weak control, and including the two written specifically to be hard. That is
  a result, not a wasted afternoon: the judgement was never model-limited, the
  rule had simply never been written down. Keep such tasks as regression pins;
  do not use them to choose between candidates. T28, a green-but-wrong PR
  review written to be hard, joined them on 2026-10-20; so did T08 and T14
  once their graders were fixed.
- **A grader is code, and can be wrong.** T14 banned a string that a correct
  answer quotes, and T08 demanded two words its prompt never asked for. A
  regrade of every stored answer found 10 correct answers scored as failures.
  Graders are now tested against reference and wrong answers before shipping.

## FAQ

**Why no tool-use / agentic loop?** Deliberate. Tool-call loops are slow, flaky,
and unfair across models with different tool-calling maturity. model-bench tests
the *reasoning and instruction-following* that survives inside such loops.

**Why is the control allowed to be so weak?** That's its job. A benchmark that
the control passes isn't discriminating anything. If gemma ties your frontier
model, add harder tasks before drawing conclusions.

**Does it work with non-Ollama endpoints?** Anything OpenAI-compatible
(`/v1/chat/completions`) — point `--base-url` at it.

**Why stdlib-only?** So the harness itself is never the setup cost. Clone, run.

## Roadmap

- [ ] Streaming TTFB metrics (nice-to-have, not needed for triage)
- [ ] Optional multi-turn tool-use tier behind a flag
- [ ] Historical cost aggregation across baselines

## License

[MIT](LICENSE) — © 2026 Han Yuan.