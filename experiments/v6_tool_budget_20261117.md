# v6 tool-call budget experiment

Reviewed November 17, 2026, China Standard Time.

Kaggle records submission 58221616 (v4) at 0.15. The November 16 submission 58414795 scored 0.18. Its description is “Notebook # LB 0.22”, and no bundle hash ties it to a workspace baseline. Submission 58459785 was pending when queried on November 17.

Two current public notebooks have a 0.22 linked best score and discuss a 40-call cap. [Repair Lab](https://www.kaggle.com/code/denpugovkin/gemma-4-repair-lab-compare-before-you-submit) identifies the scored version separately from its current, unscored 40-call experiment. [Three tweaks](https://www.kaggle.com/code/bliverrigpdoge/lb-0-22-3-tweaks-40-tool-calls-no-training) combines more calls with a shorter closing response and task-statement pinning. It cannot isolate the call cap. A [22-submission recap](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/758969) reports a 0.15 run with 40 calls and 5.5 minutes and reports several differences between repeat draws. [Thinking-budget discussion](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/759329) likewise reports divergent scores for identical bundles. The source list was sorted by linked public score. The two cited 0.22 notebooks had 122 and 78 votes, respectively, at review time.

v6 branches from v4 and changes only max_tool_calls from 28 to 40 plus the matching number in the prompt. The existing 8-minute cap, model, sampling and tools stay matched to the control. The evaluation tests whether extra calls buy successful corrections within the existing time limit. The v5 output ceiling of 16384 is a separate experiment. The workspace has no v5 result, and its recorded remote URL could not be accessed.

Private L4x4 run: `kuangzhengyi/gemma-v4-v6-tool-budget-20261117/1`. Both arms use the frozen November 14 public candidate panel, disjoint from the earlier inspected panels. The official verifier screens each task with reference and empty patches. The run records paired wins/losses, empty patches, calls and active solver time. A repeatable improvement requires more than a single small development run.

Archive SHA-256: `736eefff1480092f23b7b8d9210957c6e230777ea8a77af3f32cff7770c8665e`. Five local tests and ZIP structure/integrity checks passed at evaluation time. All four archive members match the evaluated bundle by SHA-256. Submission 58459785 was still pending after the private run. [Kaggle queue policy and organizer updates](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/747519).

Update, November 19: v6 was submitted on November 18 at the user's request as submission `58505759`. Kaggle's current API reports `COMPLETE` with no visible public score; the missing value is not interpreted as zero. Submission 58459785 has completed with a public score of 0.17. The new deterministic packaging tool preserves bundle contents but does not reproduce the historical ZIP metadata or the archive hash above.

## Results

| Metric | v4 (28 calls) | v6 (40 calls) |
|---|---:|---:|
| Resolved tasks | 0/4 | 0/4 |
| Empty patches | 1 | 1 |
| Mean active agent seconds | 299.9 | 455.5 |
| Mean counted tool calls | 25.5 | 27.5 |

Four of twelve audited tasks qualified, two Rich and two FastAPI. All audited Requests tasks failed their reference check. Runtime was 4175.8 seconds including setup, task audits, both arms, grading and shutdown. This one-seed panel is too small to establish general effects. Keep the 28-call baseline. v6 had zero paired wins or losses and took 51.9% longer on average.

On one FastAPI task, v6 used 39 calls instead of 28 and still failed with inconsistent exception construction across call sites. Another v6 trace recorded 54 unique submit_patch calls and exhausted the 80-turn limit. Two Rich runs in v6 reached the time cap before 28 calls. No output-limit nudges were recorded, and the maximum completion was 4130 tokens across both arms. These observations prioritize checking imports and call-site compatibility on the final patch, and reducing repeated submit calls. They provide no demonstrated benefit for raising either cap on these tasks. Any follow-up should use a fresh panel because these traces have been inspected.

Private artifacts are under `remote_outputs/v6-paired-20261117/attempt1/v6_paired_eval/`. Metrics SHA-256: `262791f14c3cebf19247ace707a9e34fb4f4382240f639453a1af4cd8a8dcda6`.

## Leaderboard update — December 4, 2026

The detailed API confirms submission `58505759` exceeded the allowed notebook runtime; both public and private scores remain empty despite status `COMPLETE`. v4 submission `58221616` has public score 0.15 and private score 0.12. Submission `58414795` has public score 0.18 and private score 0.17; its recovered ZIP matches the public Three Tweaks source, not local v6. See the [dated leaderboard snapshot](../docs/leaderboard_results.md).
