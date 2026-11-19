# baseline_v3: editing reliability candidate

Reviewed 2026-11-10 (Asia/Shanghai). Competition: gemma-4-developer-agent.

## Observed baseline results

| Bundle | Public score | Evidence |
|---|---:|---|
| baseline_v1 | 0.17 | User report, 2026-11-10; no task traces available |
| baseline_v2 | 0.17 | User report, 2026-11-10; no task traces available |
| baseline_v3 | Not measured | New candidate; never treat packaging checks as a resolution score |

Equal scores establish no observed improvement. They do not identify the failure mode or prove the prompts equivalent. Task-level logs are unavailable.

## Public sources and evidence boundaries

- [Budget-Aware Coding Agent v2 comments](https://www.kaggle.com/code/flexonafft/gemma-4-budget-aware-coding-agent-v2/comments): an unchanged-artifact reproduction reports public 0.15; its local 236-task run reports 72 context overflows and 10 empty patches. Hardware and task set differ from scoring, so these counts do not diagnose our 0.17 runs.
- [Unchanged public bundle reproduction](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/757588), posted November 10: a bundle advertised as 0.24 reproduced at 0.17. A title score is not a reliable expected score.
- [Serialization failure report](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/756051): one official-harness run emitted 51 broken edit_file calls, all lacking old_string. A next-argument key had been swallowed into new_string. This is a concrete recovery target, not proof that it occurred in our run.
- [Gemma and the Unclosed Quotation](https://www.kaggle.com/code/prvsiyan/gemma-and-the-unclosed-quotation): local paired 30-task panel. Its recovery/timeout/tool bundle reduced broken edit calls from 62/110 to 1/61 at 28 calls. Resolved counts were 16/30 versus 19/30; several settings changed, the panel was selected from valid public tasks, and the score gain is not established. The same panel contradicts a hard call-12 cutoff: 27/50 pooled runs without an edit by call 12 eventually resolved. More calls increased 19/30 to 20/30 with weak evidence and extra runtime. We therefore retain the existing 28-call budget.
- [Thinking and budget ablations](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/746250): keep thinking and thought summaries; small sampling differences are inconclusive. Keep v2's model/sampling unchanged.
- [Tool-result encoding update](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/744272): comments confirm the old double-encoding problem was repaired, but malformed argument delimiters still fail. A November 8 constructed example shows new_string escapes can remain when old_string already matches. Check syntax before writing via the recovery route.
- [Array parser freeze](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/753973): unresolved reports through November 9. Avoid adding array-argument graph/skill tools for this candidate.

Live Kaggle ListKernels score ordering on November 10 returned two notebooks at 0.22, followed by several at 0.20. The second 0.22 notebook, [4 config files, no training](https://www.kaggle.com/code/bliverrigpdoge/lb-0-22-4-config-files-no-training), reproduces the Budget-Fit four-file bundle. No newly public high-scoring method establishes a large prompt-only gain.

## Changes from v2

Keep model 31B QAT; temperature 0.2; top_p 0.95; output 8192; thinking 4096 with summaries; 8 minutes; 28 calls; 80 turns; 240-second harness timeout.

1. Missing-argument edit failures switch immediately to a single-string run_command; no retry of the same malformed shape.
2. Provide an exact-match Python replacement pattern with a unique-match assertion and AST validation before writing. Remove write_file and use the same route for new source files.
3. Turn the call-12 rule into a pacing target; allow a focused correction/recheck instead of v2's unconditional one-correction stop.
4. Bound the agent's test commands to 60 seconds while leaving the harness timeout unchanged. Keep test output tails and true exit codes.
5. Stop after a nonempty submit_patch receipt; no empty-patch or unchanged-patch submission loops.

These form one candidate mechanism: preserve effective editing and correction turns. They are not individually ablated. No hidden-test-specific task ids, patches, or rules are embedded in the agent.

## Validation and promotion gate

- Local: parse YAML/includes, validate archive integrity, ensure sampling/evaluation bytes match v2, and exercise the prompt's replacement pattern on success, duplicate-match, invalid-syntax, and literal-backslash fixtures. These checks establish packaging and deterministic recovery behavior only.
- Remote: prepared paired-evaluation notebook preselects 12 tasks by repository and hashed id, then uses the official verifier to exclude tasks whose reference fails or whose empty patch passes. It runs v2/v3 on the same valid subset with identical server settings and alternating order, one engine seed, and the official subprocess sandbox (not Docker scorer isolation). It checks a smoke task per represented repository, then the remaining panel only when v3 smoke has no zero-call or empty-patch failures. It saves task results, traces, patches, errors, paired wins/losses, runtime, and hashes. No reference patches are passed to agent tools by this runner; the official harness separates reference verification from agent execution. A small panel is a screen, not a leaderboard estimate.
- Promote only after inference receipts are available: no new parse/empty-patch regressions, no worse paired resolution count, and estimated active runtime within the 12-hour envelope. Repeat promising runs on a fresh panel before claiming superiority.

Initial remote execution was blocked by missing credentials (quota endpoint HTTP 401). This was resolved on November 10 after the user saved a local API token. A fresh authenticated SDK check showed 30 allowed, 0 used, 0 reserved, 30 remaining GPU hours, resetting November 14 at 00:00 UTC. Private L4x4 evaluation uses the official BYOD image and a six-hour runtime limit.

Attempt 1 (`kuangzhengyi/gemma-v2-v3-paired-20261110/1`) audited 10 available tasks from the preselected panel: five passed the reference/empty-patch gate (three Rich, two FastAPI). It then failed before model inference because evaluator logs were placed under submission_dir and the official compiler rejected .log files. Its zero-call results are runner errors, not model failures. The result directory was moved outside the agent directories, with a regression test exercising the actual config constructor. All five local tests pass.

Version 2 completed with the unchanged bundles: both resolved 1/5, with no paired wins or losses. Mean active time was 296.746 seconds for v2 and 241.248 for v3. The 18.7% reduction is descriptive for this small panel, not a general speed or accuracy claim. v3 is retained only as an efficiency candidate and is not promoted as a score improvement. No competition submission was sent. See `v3_results_20261110.md` for the failure analysis and private artifact paths.
