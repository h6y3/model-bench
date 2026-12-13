# Methodology

How model-bench grades, what the numbers mean, and what they don't.

## Grading model

Each task defines a list of **checkers**. A task passes iff every check passes.
Checkers are deterministic string/JSON/process assertions — no LLM in the loop:

| checker | semantics |
|---|---|
| `exact` | normalized string equality (whitespace collapsed, optional case-fold) |
| `contains_all` / `contains_none` | substring sets, case-insensitive by default |
| `regex` | search or fullmatch |
| `json_asserts` | parse JSON (fence-tolerant) + key-path assertions (`eq`, `len`, `contains`, `gte`, `lte`, `type`) |
| `exec_code` | extract first fenced code block → run in temp dir per case → assert exit code + stdout (contains / not-contains) |
| `length_max` / `length_min` | word-count bounds |

Design rules the suite follows:

1. **Every required fact must appear in the prompt.** A checker may only demand
   knowledge the prompt provided. Tasks that secretly depend on internal schema
   knowledge measure recall, not competence — and produce confident hallucinations
   (observed twice in one session: two models invented a plausible-but-wrong
   `"provider"` key fix when the real rule wasn't in the prompt).
2. **Checker vocabulary must match plausible correct answers.** `fallback` fails an
   answer that correctly says "falls back". Prefer stems (`fall`) over exact words.
3. **Format strictness is a feature, not a bug.** A model that wraps YAML frontmatter
   in a code fence produced *correct contents* that would break a real `SKILL.md`
   if pasted. The checker correctly fails it. Instruction adherence is part of
   fitness for coding-agent work.

4. **Never ban what a correct answer would quote.** A negated assertion grades
   phrasing when the forbidden string belongs in a right answer. T14 asked why
   `omarchy-plugin install` failed and banned that string; it failed every
   model that quoted it -- including `minimax-m3`'s only miss in a 27-task run
   -- and passed whoever wrote "`install`" alone. Assert the required thing
   positively instead.
5. **A grader is code; test it on real answers.** Before a task ships, tests
   pin a reference answer (pass) and plausible wrong ones (fail). Before a
   checker changes, every stored answer is regraded under both versions and
   each flip is read. Regrading T08/T14 on 2026-10-20 turned up 10 false
   failures in 30 stored answers, and zero false passes.

## The judge (optional)

Open-ended tasks get a 1–5 rubric: correctness 0–2, completeness 0–2,
instruction adherence 0–1. The judge must reply with strict JSON; malformed grades
are recorded as `unparseable` and never crash a run.

**Known limitation, measured:** judge scores came back 5.0/5.0 for answers of
clearly different quality. LLM judges are lenient — deterministic checks carry the
signal; judge scores break ties at best. When the judge model is also under test,
the report badges `judge=self`.

## The negative-control doctrine

The suite ships a weak model expected to lose (default: `gemma4:31b:cloud`).
This is a canary for benchmark rigidity: if the control ties a frontier model,
the suite is too easy — add harder tasks before trusting pass rates. Across this
repo's real runs the control lost precisely the code-synthesis tasks (sed
authoring, skill authoring) while matching retrieval/format tasks, which is
the expected profile for a small generalist. It also appeared to lose
bug-finding (T08) and install guidance (T14) until 2026-10-20, when both turned
out to be grader artifacts (design rules 4 and 5): a control's losses are
evidence only once the grader that produced them has been checked.

### The mirror: a universal pass

The doctrine runs both ways, and the second half was learned on 2026-09-04.
`docs/CUSTOMIZING.md` already says a universal *failure* is a task bug. A
universal *pass* -- control included -- is the same class of finding pointed
the other way: the task measures the prompt, not the model.

The six email-triage tasks (T17-T22) are the worked example. They were written
after a real lane filed eleven useless items in six days, and two of them
(T21, T22) were added specifically because the first four were suspected of
being too easy. Every model passes all six anyway. The correct reading is not
"these models are all excellent at triage" but "this judgement was never
model-limited": the lane failed because nobody had written the rule down, and
once written, the weak control follows it. Such tasks earn their place as
regression pins -- they will catch a provider-side update that loses the
behaviour -- and must not be used to choose between candidates.

T28 is the second worked example, and the one that was *meant* to separate.
Written on 2026-10-20 to restore code-review discrimination, it hands the
model a PR that fixes the bug report and passes CI while crashing on versions
the function's own docstring documents. The control passed 6/6, and so did
every other model bar one reasoning starvation -- with and without a prompt
pointing at the docstring. A contract visible in the file under review is
not hard enough. The finding is about the case, not the models: a reviewer
task that separates strong models probably needs the contract to live
somewhere other than the code being reviewed.

T42-T51 are the third, and show a limit of multiple choice. The same ten
situations asked open-ended ("what do you do next?", with a full operator skill
as the system prompt and two judge models) separated models widely: Inkling 2
Small passed 7 of its 18 act-case runs. As four options it passed all 15, and
the control passed 29 of 30 overall (2026-12-13). The prompt changed in two
ways at once, short rules for the skill and options for free text, so this does
not show which mattered. It does show that picking a listed move is easier than
proposing it.

## Reasoning-model behavior (measured findings)

- **Reasoning starvation.** A reasoning model can consume its entire `max_tokens`
  budget in the reasoning channel and emit an empty answer. The harness records
  `finish_reason` and flags `truncated: true` per task so starvation is visible in
  `run.json`. Observed at 100–8000 token caps depending on task ambiguity.
- **Ambiguity is a cost multiplier.** One diagnosis task with an under-specified
  prompt: 53.7s wall time, 4000+ reasoning tokens, empty answer. After stating the
  schema rule explicitly: 5.8s, clean pass. Same model, same task, one sentence of
  context difference.
- **Fast answers can be confidently wrong.** In the same task, a cheaper model
  answered in 4.9s — hallucinating a fix for a key that was never missing.
  Latency is not quality; the pass matrix exists so you don't have to guess.

## Cost accounting

`lib/report.py` carries a static per-M-token rate table (input/output). Rates for
models not in the table render as $0 — add them if you track spend. Estimates use
actual `usage` numbers, so reasoning tokens are billed honestly.

## What model-bench does not measure

- Multi-turn tool-use ability (deliberately out of scope — see README FAQ)
- Long-context behavior (prompts are 100–600 tokens)
- Speed under concurrent load (models run sequentially; tasks in parallel)
- Anything about your specific prompt template — bring your own by editing tasks

## Suite provenance

Categories were mined from 45 logged coding-agent sessions on an Omarchy Linux
system (2026-09): tool-call frequency analysis (bash 810, read/edit/write 152,
web research 90, GitHub 40) and first-message classification. Tasks were then
authored to be self-contained, offline, and deterministically checkable. Task
files carry the original pattern they model in their comments.

T42-T51 (2026-12-13) were mined from two agent operators' own work. They are
multiple choice so that a script can grade them, and are split between cases
where acting is right and cases where stopping is, because a set made only of
cautions would reward a model that never acts.