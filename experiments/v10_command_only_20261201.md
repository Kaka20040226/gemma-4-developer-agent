# v10: simplify the tool interface

Prepared December 1, 2026 (Asia/Shanghai).

This is an independent candidate based on v8, not a combination with v9 issue pinning. It keeps model, sampling and evaluation budgets byte-identical to v8, while exposing only run_command, get_status and submit_patch. File reads and exact edits use a single command string instead of multi-field read_file/edit_file calls.

## Evidence and scope

A local audit of 36 historical traces found malformed read/edit argument shapes in 10 traces, with 15 occurrences in total (11 reads and 4 edits). The traces include repeated tasks and versions, so this is descriptive evidence, not an independent error-rate estimate. Examples include a misspelled start_line key, a path swallowing parameter text, and missing old_string.

The v8 FastAPI trace also copied the literal END SAFE REPLACEMENT marker into a shell command and returned exit code 127. v10 uses a fenced shell example and explicitly executes only its contents. Its Python replacement body is unchanged: exact-match count, syntax parse, then write. The four original editing-recovery cases and a whole-shell-example execution pass.

Community [parser reports](https://www.kaggle.com/competitions/gemma-4-developer-agent/discussion/760830) indicate that malformed arrays can still be generated even for scalar schemas. Simplifying the interface therefore does not claim to eliminate server hangs. No scorer, tests, fixture, parser or dependency environment is modified by this candidate.

## Validation design

Nine local tests pass. The archive contains four files. The generated notebook compares v8/v10 on a separate deterministic panel that excludes all previous candidate/audit IDs, including the v9 panel. It targets two valid Rich and two valid FastAPI tasks after native reference/empty-patch audits. One engine seed and these two repositories cannot establish a leaderboard gain.

The v9 and v10 raw resolution totals are not directly ranked against each other because their panels differ. Decisions compare each candidate with its paired v8 control, including losses, malformed tool calls, patch production, resource use and trace behavior.

- Private run: `kuangzhengyi/gemma-v8-v10-command-only-20261201/1`.
- Archive SHA-256: `01f13673f5859e8f7cc3041d495082645fda60cbcb9dd33e5c18f6be799b88dd`.
- Notebook SHA-256: `fb3eb139aba963c6f0533f565d3643b5d755d1f6b5fba1f5e4118dc7e49f855a`.
- GPU at launch: 30 hours allowed, 0.9074967 used, 0 reserved, 29.0925033 remaining; reset December 5 at 00:00 UTC.

## Completed comparison — collected December 4, 2026

The existing private kernel completed in 2138.21 seconds. Its final summary and eight per-arm metric rows agree: v8 and v10 each resolved **3/4**, with zero paired wins or losses. Mean active agent time was 212.75 seconds for v8 and 180.51 seconds for v10 (15.2% lower). Both arms exhausted the 40-turn budget on the same failed task.

The simpler interface did not improve resolution on this four-task, one-seed development panel. This panel differs from v9's and does not rank v10 against v9. No v10 competition submission has been sent, and the time reduction is not a leaderboard gain. See the separate [leaderboard snapshot](../docs/leaderboard_results.md) for actual submission scores.
