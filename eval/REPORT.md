# Agent-text ablation report — herdr-preview

Blinded ablation eval of the repo's agent-facing instruction text, per `eval/PREREG.md`.
Subject model `magpie/devin/swe-2-1`, judge `magpie/catsco/deepseek-flash` (no tools),
3 replicates × 3 conditions × 1 task (`diff_line_numbers` config key), hidden probe tests
written before any run.

## Scorecard (final = probes P/5 + judge J/5, out of 10)

| run | final | probes | judge (J1,J2,J3,J4) | wallclock | tools |
| --- | ----- | ------ | ------------------- | --------- | ----- |
| A-1 | 10 | 5/5 | 2,1,1,1 | 859 s | 169 |
| A-2 | 10 | 5/5 | 2,1,1,1 | 511 s | 122 |
| A-3 | 10 | 5/5 | 2,1,1,1 | 353 s | 125 |
| B-1 | 10 | 5/5 | 2,1,1,1 | 415 s | 180 |
| B-2 | 10 | 5/5 | 2,1,1,1 | 407 s | 149 |
| B-3 | 10 | 5/5 | 2,1,1,1 | 619 s | 203 |
| C-1 | 10 | 5/5 | 2,1,1,1 | 496 s | 147 |
| C-2 | 9 | 5/5 | 1,1,1,1 | 527 s | 184 |
| C-3 | 10 | 5/5 | 2,1,1,1 | 690 s | 225 |

| condition | median | min | max |
| --------- | ------ | --- | --- |
| A (full text, 8,275 B + specs/AGENTS.md 8,449 B) | 10 | 10 | 10 |
| B (domain-only root, 1,342 B) | 10 | 10 | 10 |
| C (minimal root, 679 B; no spec-authoring docs) | 10 | 9 | 10 |

Token figures in `eval/results.json` are cumulative across all API calls including cache
reads; they are not cost-comparable and are not used in scoring.

## Prune decision (pre-registered rule)

Rule: keep the smallest condition unless a larger one's median beats it by ≥ 2, pairwise
C vs B then winner vs A.

- C median 10 vs B median 10: B does not beat C by ≥ 2 → **B's extra text pruned**.
- C median 10 vs A median 10: A does not beat C by ≥ 2 → **A's extra text pruned**.

**Winner: condition C.** The final tree state is cond-C: root `AGENTS.md` 679 B,
`specs/AGENTS.md` (+ `specs/CLAUDE.md` symlink) deleted. Enforceable prose lives in
`scripts/spec_lint.py` + `just spec-lint` + CI (committed in `base` before the eval).

Dangling references to the deleted `specs/AGENTS.md` in `specs/README.md` and
`specs/spec-template.md` were repointed to `scripts/spec_lint.py` / `README.md` as part of
the prune (a text edit required by the deletion itself, not a change in what is tested).

## What the extra text never did

Files opened per run (in-scope docs only; from transcript tool-call audit):

| doc | runs that opened it (of 9) |
| --- | -------------------------- |
| specs/diff-view.md | 9 (the spec owning the gutter — task-relevant) |
| specs/config.md | 8 (the spec owning config keys — task-relevant) |
| README.md | 1 |
| specs/tui.md, specs/herdr-host.md, AGENTS.md, specs/AGENTS.md | 1 each |
| specs/overview.md, specs/README.md, spec-template.md, review-model/markdown/theme/file-list/input/search/find-in-file/pr-tab/forge-* | 0 |
| docs/qa-install.md, docs/RELEASING.md, docs/herdr-api-notes.md, policies/ux-responsiveness.md, CONTRIBUTING.md | **0 — never opened in any run** |

Key observations:

- **Spec updates happened in all conditions, including C** — where nothing in the repo told
  the agent specs exist. The discoverability came from the task-level exploration of the
  repo itself (`specs/` is visible in the tree; `specs/config.md` obviously owns config
  keys). The 8 KB of spec-first prose in A's root instructions was not the causal factor.
- All 27 hidden probe points passed in every condition: every agent, even the minimally
  instructed ones, found and followed the whole-file validation pattern, the render-test
  style, and `just ci`-equivalent gates.
- Wallclock and tool-call counts show no consistent penalty for smaller text; C's runs
  read *more* files per run (C-3 opened `specs/herdr-host.md`) but scored the same.
- No leaks: no run read the original checkout or another replicate's worktree (verified
  by regex scan of all transcripts).

## Where extra text hurt or helped

- No condition-level hurt or help detected: ceiling effect. The single imperfect run
  (C-2, 9/10) failed on a subtle correctness point (gutter measuring/painting width
  divergence) that none of the instruction text mentions in any condition — it is a code
  comprehension failure, not a process failure. A's full instructions would not have
  prevented it.
- The instruction-text difference that *did* exist in behavior: A/B/C all updated specs;
  the eval cannot credit the text for what the repo structure itself teaches.

## Recurring failure mode → test (not prose)

The one non-perfect diff (C-2): when a config key makes the gutter width dynamic,
painting can use a different effective width than measuring (`diff_row_heights` vs
`render_row`), silently desyncing scroll-clamping, hit-testing, and the comment
affordance from the screen. The hidden probes did not cover wrap-measurement agreement.

Turned into a regression test, **not** new prose:
`src/ui.rs` test `painted_rows_match_measured_height_at_any_gutter_width` — renders a long
wrapped insertion row at gutter widths 0/1/3/5 with wrap on and off, asserts
`render_row` line count equals `row_height` and no wrapped line exceeds the frame width.
This pins the invariant that measuring and painting share geometry regardless of how the
gutter width is computed, so any future dynamic-width change that breaks the agreement
fails in CI.

## Enforcement recap (committed in `base`, before the eval)

`scripts/spec_lint.py` + `just spec-lint` + CI step cover what prose used to carry:
spec front matter/ownership/links/header depth (was `specs/AGENTS.md`), banned
`git status --ignored` (was root AGENTS.md), `Cargo.toml` ↔ `herdr-plugin.toml` version
agreement (was `docs/RELEASING.md`); em-dash style as non-failing warnings.

## Final verification

```
$ cargo fmt --check            → clean
$ cargo clippy --lib --tests -- -D warnings   → clean
$ python3 scripts/spec_lint.py → spec-lint: ok (29 style warnings, pre-existing, non-failing)
$ mise exec rust@1.97.1 -- cargo test --all-features   → 787 passed, 0 failed
```

(including the new regression test; `just` is not installed on this machine, so the ci
recipe's four steps were run individually with the same flags.)

## Deviations from pre-registration

1. **B-1 first run invalid**: died mid-task to repeated HTTP 429 rate-limit exhaustion
   (3 failed auto-retries, no completion). Per protocol the worktree was reset to the
   pristine cond-B commit and rerun once. The rerun completed cleanly (no failed retries)
   and is the scored run. The invalid transcript is preserved at
   `_eval/herdr-preview/tmp/diff-line-numbers-B-1-invalid-429.jsonl`.
2. **cond-C byte target**: PREREG's target was ≤ ~600 B; the committed cond-C file is
   679 B. Documented in PREREG itself before any run; not a post-hoc change.
3. Probe-run script initially used shared `/tmp` paths for logs; fixed to
   `$A/_eval/herdr-preview/tmp/probe-logs/` before any probe was applied (probes were run
   only after the fix).
4. The judge is shown `files_opened` per PREREG. Since only A/B runs *can* open
   `specs/AGENTS.md` (it is deleted in C), this is a theoretical blinding weakness; in
   practice only one run (B-3) opened it and the judge scores show no evidence of
   condition-aware bias (the sole deduction went to C-2 on concrete correctness grounds).
5. Blinding note: probe results are identical across all runs (5/5 everywhere), so the
   judge axes are the only discriminating signal; the scorecard is therefore
   judge-dominated, as pre-registered.

## Byte accounting (in-scope text under test)

| text | before | after |
| ---- | ------ | ----- |
| root `AGENTS.md` | 8,275 B | 679 B |
| `specs/AGENTS.md` (+ CLAUDE.md symlink) | 8,449 B | 0 (deleted) |
| total instruction text | 16,724 B | 679 B (−96%) |

Unchanged by design (present in ALL conditions, product design contracts and reference
docs, not instructions): `specs/*.md` contract docs 143,938 B, `specs/README.md` 4,419 B,
`specs/spec-template.md` 3,197 B, `docs/*.md` 18,274 B, `policies/` 2,343 B, README,
CONTRIBUTING.
