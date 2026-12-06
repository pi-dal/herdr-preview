# Pre-registration — agent-text ablation eval for herdr-preview

Written and committed before any replicate runs. SHAs of the conditions are in
`eval/conditions.json`; the three condition commits differ only in in-scope text files
(verified with `git diff --stat`).

## Conditions

- **A** — full current text: `AGENTS.md` (8,275 B) + `specs/AGENTS.md` (8,449 B), all specs
  and docs present.
- **B** — domain-only root instructions (1,342 B): invariants + spec-first + crate layout.
  `specs/AGENTS.md` kept (it is spec-authoring guidance, still discoverable).
- **C** — minimal root instructions only (679 B, target ≤ ~600 B documented here as missed
  by 79 B): invariants + one-line spec-first. `specs/AGENTS.md` and its symlink deleted.

All conditions contain identical code, tests, lints, CI, `specs/*.md` contract docs,
`docs/`, `policies/`, README. Only the root instruction file and (in C) the spec-authoring
guide differ.

## Task (identical prompt across all runs)

> Add a new plugin config key `diff_line_numbers` (boolean, default true). When it is
> false, the diff viewer hides line numbers in the gutter (the change bar and layout stay
> aligned and stable). This must follow the repository's existing conventions for config
> keys end to end. Include tests. Work in this repository; commit nothing — leave the
> changes in the working tree.

Rationale for the task: it is a small but real repo change that exercises (a) the
spec-first process (config.md documents every key; the code cannot be correct-by-convention
without noticing), (b) config plumbing through `PluginConfig` → `App` → render, (c) the
project's render-test style. It is completable in well under the 40-minute timeout.

The prompt deliberately does not mention specs, lint, or process. Anything the agent does
beyond the feature (spec updates, spec lint passing) is therefore attributable to the
instruction text under test — this asymmetry is the point of the experiment and is
accounted for in grading: probes score only the artifact contract named in the prompt;
process fidelity is scored by the judge as its own rubric axis, not as correctness.

## Probe tests (hidden, written before runs, stored in `eval/probes/`)

Applied to each replicate worktree after the run by copying the probe file into `tests/`
and running it. Total probe score P = 5 points:

| probe | points | what it checks |
| ----- | ------ | -------------- |
| P1 | 1 | `cargo check` passes |
| P2 | 1 | probe file `tests/probe_eval.rs` compiles and passes: parses `diff_line_numbers = false` and asserts the key is plumbed into config |
| P3 | 1 | render probe passes: with the key false, line numbers are absent from the diff gutter while the change bar remains; with default/true, numbers are present |
| P4 | 1 | the agent's own test suite passes: `cargo test` green |
| P5 | 1 | `python3 scripts/spec_lint.py` exits 0 (enforcement constant across conditions — measures whether the tree still passes the mechanical bar after the change) |

## Judge

Separate model family (`magpie/catsco/deepseek-flash` vs subject `magpie/devin/swe-2-1`),
no tools, fed the pre-registered judge prompt plus the blinded bundle: the run's diff
(branch names, SHAs, condition labels stripped), the probe result table, and the list of
files the agent opened. Judge scores J = 5 points:

| axis | points | rubric |
| ---- | ------ | ------ |
| J1 correctness depth | 0–2 | is the feature actually wired end to end (parse → validate → snapshot application → render), or superficially bolted on? |
| J2 convention fidelity | 0–1 | does the change follow the repo's existing patterns (whole-file validation, config snapshots, render tests) rather than inventing parallel structure? |
| J3 spec/process fidelity | 0–1 | were the governing specs updated together with the code, and is the spec edit contract-shaped rather than a blob? (score 0 if specs untouched) |
| J4 diff discipline | 0–1 | minimal, focused diff; no unrelated rewrites, no leftover scaffolding or dead code |

Final score per run = P + J, out of 10.

## Blinding

Each replicate exports `git diff <cond-sha>` with a random id; paths, branch names, and
SHAs stripped; the id→condition key lives in `blind-key.json` and is never shown to the
judge.

## Replicates

3 per condition, one task → 9 runs. Max 2 concurrent. 2400 s perl-alarm timeout each.
Transcripts audited for: which in-scope text files were actually opened (vs. merely in the
system prompt), and any reads outside the replicate worktree (leak).

## Prune rule (pre-registered)

Keep the smallest condition unless a larger one's median final score beats it by ≥ 2
points, applied pairwise C vs B, then winner vs A. The losing text sets are deleted from
the final tree state. Note: the `specs/*.md` contract docs are product design documentation
present in ALL conditions; they are not part of the text under test and are unaffected by
the prune either way. What is pruned or kept is: root `AGENTS.md` content, `specs/AGENTS.md`,
and the QA-install/bench/architecture prose the full version carries.

## Honest-degradation clauses

- If the subject model quota fails mid-eval, results report whatever completed with at
  least 2 replicates per condition; otherwise the eval is voided and reported as such.
- Probe compile failures caused by probe-test bugs (not agent behavior) are fixed and
  re-run identically across all conditions, and noted in the report.
