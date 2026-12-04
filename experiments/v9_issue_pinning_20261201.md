# v9: retain the issue contract across context compaction

Prepared December 1, 2026 (Asia/Shanghai).

## Starting point and public evidence

The detailed Kaggle API now confirms v8 submission `58654221` completed with public score **0.15** and no error description. The runtime repair completed a full scoring run, but did not improve the public score. The account's 0.18 submission is not relabeled as v8.

The November 24 submission `58814371` scored **0.12**. Its recovered original file is binary-identical to the November 21 v8 ZIP (SHA-256 `30d85dad83566d5f707cc5b10e904d575fd859cadfdbbd6ccf45e4a3715ec577`). This is direct evidence of differing scores for the same archive, not evidence identifying whether sampling, hardware or grader changes caused the difference. Single public-score draws must not be presented as an isolated causal improvement.

On December 1, the original file for the account's best submission `58414795` was recovered through the official submission-download API. Its four member contents exactly match the downloaded Three Tweaks notebook's FILES mapping, including issue pinning, but with a different prompt/tool set and 8-minute/80-turn budgets. The recovered archive SHA-256 is `b6caa165af5c684dbcc8a04af09c3b3c2519e7d00833874dff9b5781cf7ed951`; it is retained locally without modification under ignored submissions. This establishes a real 0.18 run for that exact source in this account, not independent evidence for pinning or a 0.22 reproduction.

The public [Three Tweaks notebook](https://www.kaggle.com/code/bliverrigpdoge/lb-0-22-3-tweaks-40-tool-calls-no-training) appends `{problem_description}` to its system instruction. It simultaneously changes call budget and final-response behavior; the downloaded source has no scored-version binding. Its 0.22 title is not evidence of an isolated pinning gain. [Repair Lab](https://www.kaggle.com/code/denpugovkin/gemma-4-repair-lab-compare-before-you-submit) separately labels its retained scored release and current unscored experiment; they must not be conflated.

The official `HARNESS_README.md` documents that `session.state.problem_description` is populated for each task and interpolated in `LlmAgent.instruction`. Pinning therefore keeps the contract in system instructions even when conversational history is compacted. Only the guaranteed issue variable is used; optional hints are not added.

Recent [large local experiments](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/762144) do not establish that lowering thinking improves correctness, and [parser reports](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/760830) remain community observations. No speculative parser or scorer patch is inserted into the agent. The [local evaluation kit discussion](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/762302) explains src-layout/import problems; the current comparison retains the original native verifier and reference/empty gates rather than silently changing the grading environment.

Current swegemma and adk-submission wheel SHA-256 values match the earlier v8 environment exactly: `9ad876581f3acde8ec3c369858f0834e2b9f41a3cffce3ca42f09cb090aea9d3` and `f156f0bd84580ccb9334726d114d7a5481f16d3a6e2887cc4d276ced0ef8d99d`. An older announced reasoning fix is not treated as a new package update.

## Candidate and validation gate

v9 appends a current-issue block to the v8 instruction. Agent YAML, tool list, model, sampling and evaluation budgets are byte-identical: 31B, thinking 4096, output 8192, 40 paid calls, 40 turns, 5.5 minutes. This tests one hypothesis instead of mixing budget reductions with prompt changes.

Nine local tests pass. Every archive member matches source; the generated notebook embeds the same v8/v9 bundles. Diagnostics additionally record peak prompt tokens and exact repeated read_file calls, which are descriptive counters and not proof that every repeat is wasted.

The December 1 panel is selected by a deterministic ID hash before inference and excludes all previously selected/audited IDs. It targets two valid Rich and two valid FastAPI tasks. Each task must fail an empty patch and pass its reference patch before either agent runs. This improves on the earlier inspected two-task screen, but remains a small public development comparison with one seed; Requests/httpx coverage is not claimed.

Advancement requires no clear resolution regression, an intact evaluated archive, and acceptable resource usage. If pinning fails this gate, retain v8 instead of spending a submission solely because a public notebook title advertises a score.

Private run: `kuangzhengyi/gemma-v8-v9-issue-pinning-20261201/1`.

- Archive SHA-256: `7a978ec027da287e3dedad16b275e6d93d866a20b28d9335be7d2ed8b38d3c77`.
- Notebook SHA-256: `aea135654f70ca6333166d9bc10969dbecddbe8c9284d282beca5696beb5bb98`.
- GPU allowance: 30 hours; used 0, reserved 0, remaining 30 at launch; reset December 5 at 00:00 UTC.

## Completed comparison — collected December 4, 2026

The existing private kernel completed in 3474.00 seconds. Its final summary and eight per-arm metric rows agree: v8 and v9 each resolved **2/4**, with zero paired wins or losses. Mean active agent time was 266.42 seconds for v8 and 236.85 seconds for v9 (11.1% lower). Both arms reached the session limit on the same two failed tasks.

Issue pinning did not improve resolution on this four-task, one-seed development panel. The time reduction is not a leaderboard result. No v9 competition submission has been sent. Released public/private scores for previously submitted bundles are recorded separately in the [leaderboard snapshot](../docs/leaderboard_results.md).
