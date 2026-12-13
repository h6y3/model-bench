# Kimi K3 replacement: workload benchmark (Dec 6, 2026 PT)

**Recommendation:** DeepSeek V4.1 Flash goes first into the production-shaped email replay; DeepSeek V4 Pro is the higher-capability escalation candidate, not a blanket replacement. Keep the current model until that replay clears the accuracy and latency gates. No runtime settings changed.

## Coverage audit

Searched recorded `results/**/run.json` by executed model and non-error response, not report footer rate strings. Before this run, MiMo V2.6 Pro, DeepSeek V4 Pro, DeepSeek V4.1 Flash and GLM 5.4 had no recorded successful execution in model-bench. DeepSeek V4.1 Flash *had* separate T32 evidence (documented in the task source); it is not the older DeepSeek V4 Flash already in the result archive. MiniMax M3, Kimi K3, Kimi K2.7 Code, GLM 5.3 Flash and full GLM 5.3 had recorded runs. K2.7 Code remains a specialist, not an email candidate; full GLM 5.4 was tested here as the newer full-GLM option.

## Run and results

Added two synthetic email cases (quoted stale request and corrected deadline) and two synthetic note-review cases (scope distinction and active conflict). Ran seven models × six cases serially via the local Ollama OpenAI-compatible endpoint, with strict JSON and rule-based graders. All seven returned from the requested model; no gateway tools, private data, or runtime changes.

| Model | T32 bare JSON | T34 no slot | Email T38–39 | Notes T40–41 |
|---|---|---|---|---|
| MiMo V2.6 Pro | Pass | Fail | 0/2, both fenced | 2/2 |
| MiniMax M3 | Pass | Pass | 0/2, both fenced | 1/2, conflict fenced |
| DeepSeek V4.1 Flash | Pass | Truncated | 2/2 | 2/2 |
| DeepSeek V4 Pro | Pass | Pass | 2/2 | 2/2 |
| GLM 5.4 | Pass | Truncated | 0/2, both fenced | 2/2 |
| GLM 5.3 Flash | Pass | Truncated | 1/2, one fenced | 2/2 |
| Kimi K3 | Pass | Pass | 2/2 | 2/2 |

Run `20261207-002520` is the immutable first pass. Table uses a corrected T40 rubric: all seven said distinct and cited the scope headings (A1/B1). That evidence is valid; the original grader accepted only the policy lines (A2/B2). The updated rubric accepts either pair. The initial raw report retains its original scores. On the new cases, fencing was a format failure, not a misunderstanding of email facts. T34 measured isolated, capped completion, not the earlier Gateway tool environment.

Note (2026-12-13): the T34 column predates the no-tools note and the 12000-token
budget that direct runs of T33-T37 now use, so it is not comparable with later runs.

Repeat `20261207-002844` used the updated grader and the same prompts. Both DeepSeeks and Kimi passed all four new cases. The report's four-task estimated costs were $0.0014, $0.0051 and $0.0183 respectively (DeepSeek peak rates, before any discounts). These are token-based estimates, not observed subscription quota. On the first pass the two email cases completed in 0.83/0.76 s for DeepSeek Flash, 0.95/1.23 s for DeepSeek Pro, and 1.45/2.07 s for Kimi. Two short synthetic tasks are not a production p95.

## Next gate

- **Email:** Replay the current prompt on the approved labeled corpus with DeepSeek Flash, DeepSeek Pro and Kimi. Require p95 ≤20 s, no fabrication, preserved action accuracy and valid output under the actual parser. Capture timeout/retry and token cost per accepted result. The synthetic parser is deliberately strict; measure production parsing rather than assuming fences would fail there.
- **Note review:** The two examples do not separate most models. Add long, closely overlapping notes with contradiction, genuine duplicate and supersession labels before choosing a processor. Keep processor and verifier in different families; don't pair DeepSeek Pro with DeepSeek Flash for independent agreement. MiMo is worth retaining as a note-review candidate despite the email formatting miss.
- **Gateway roles:** Tool-use compatibility and quota draw are unverified. This run does not qualify any model as a global agent fallback.

Reproduce: `python3 bench.py --models mimo-v2.6-pro:cloud minimax-m3:cloud deepseek-v4.1-flash:cloud deepseek-v4-pro:cloud glm-5.4:cloud glm-5.3-flash:cloud kimi-k3:cloud --only T32,T34,T38,T39,T40,T41 --concurrency 1`. Final self-test: 102 passed.

## Follow-up: production-shaped email replay

On ten archived, labeled cases, using the current extractor prompt and parser on
the same historical clock, V4 Pro matched Kimi K3: 9/10 action decisions,
10/10 kind and deadline decisions, no unsupported actions, and no parse
failures. Slowest calls were 9.17 s and 9.61 s respectively (the nearest-rank
p95 at n=10). V4.1 Flash scored 8/10 actions, including one unsupported action,
and its slowest call was 25.77 s. Calls went directly to Ollama; no fallback
or alerts. These are aggregate results only; the private corpus is not part
of this repository and is not needed to reproduce the synthetic benchmark.

V4 Pro clears the screening gate. It is the candidate for the full labeled
replay, not yet a production replacement. No live model routing changed.
