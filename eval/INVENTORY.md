# Inventory of agent-facing text

Byte counts at the pre-audit commit (`a8ba705`). Classification per claim group:
**delete** = restates code or types · **enforce** = mechanically checkable (→ the check) ·
**keep?** = irreducible judgment call, candidate to keep only if concise.

## In scope

| file | bytes | role |
| ---- | ----- | ---- |
| `AGENTS.md` (+ `CLAUDE.md` symlink) | 8,275 | root agent instructions |
| `specs/AGENTS.md` (+ `CLAUDE.md` symlink) | 8,449 | the spec-authoring bar |
| `specs/*.md` (16 contract docs) | 143,938 | living design contracts |
| `specs/README.md` | 4,419 | spec index + authoring conventions |
| `specs/spec-template.md` | 3,197 | new-doc template |
| `docs/qa-install.md` | 3,112 | QA-install procedure and its three rules |
| `docs/RELEASING.md` | 4,888 | release procedure |
| `docs/herdr-api-notes.md` | 10,274 | verified external API facts |
| `policies/ux-responsiveness.md` | 2,343 | perceived-latency policy |
| `README.md` | 11,440 | user-facing, but agents read it first |
| `CONTRIBUTING.md` | 2,718 | contributor onboarding |

Total in scope: ~194 KB, of which the spec contracts dominate (144 KB).

## Excluded (with reason)

| file / dir | reason |
| ---------- | ------ |
| `docs/plans/` (33 dirs) | dated plan artifacts — explicitly out of scope |
| `CHANGELOG.md` | dated release history, not instructions |
| `CODE_OF_CONDUCT.md`, `SECURITY.md`, `LICENSE` | community/legal boilerplate, not agent guidance |
| `.github/pull_request_template.md`, `ISSUE_TEMPLATE/*` | human-facing GitHub forms |
| `scripts/bench-results/` | benchmark copies |
| `target/` | build output |
| `herdr-plugin.toml`, `herdr/pane.sh` | executable packaging, not prose |

No `.cursor/rules`, `.cursorrules`, `.github/copilot-instructions.md`, or skills directories
(`.agents/skills`, `.claude/skills`, `.pi/skills`) exist in this repo.

## Per-claim classification

### `AGENTS.md` (8,275 B)

| claim group | class | disposition |
| ----------- | ----- | ----------- |
| "Commands" — `just test/lint/fmt/ci`, mise prefix | delete/enforce | restates `justfile` (`just --list` shows it); mise pin lives in `rust-toolchain.toml` |
| bench command + A/B methodology | keep? | judgment call (when benchmarking is required) but verbose; shrink to a pointer |
| "Spec-first" process paragraph | keep? | behavioral judgment; cannot be linted that an agent *read* a spec before acting. Content is discoverable in `specs/README.md` |
| Invariants (No writes / Comments survive / Continuity) | keep? (condensed) + partially enforce | the no-git-writes rule is partially enforceable and now is: `scripts/spec_lint.py` bans `git status --ignored`; the update-ref-only invariant is architecture-dependent judgment. Continuity/reconciliation is design judgment |
| "Architecture" — module-by-module tour | delete | restates the code: every claim is visible in `src/*.rs` organization and doc comments; drifts out of date |
| QA-install rules 1–3 | partially enforce | rule 1 (fresh-inode swap) already enforced structurally: all swaps route through `scripts/swap-binary.sh`; rule 2/3 are operational judgment about the user's machine, not repo work — delete for repo work, since QA-install is a maintainer-only manual op documented in `docs/qa-install.md` |

### `specs/AGENTS.md` (8,449 B) — the spec-writing bar

| claim group | class | disposition |
| ----------- | ----- | ----------- |
| front matter, `###` max, Related-specs, ownership map, code prefixes, relative links | enforce | → `scripts/spec_lint.py` |
| em dashes / linear sentences | enforce (warning) | → `scripts/spec_lint.py` style warnings (full enforcement would need judgment; kept as warning) |
| "every sentence is a decision / name the losing fork / forgery" | keep? | irreducible editorial judgment — but only relevant when *authoring specs*, a rare operation; 8.4 KB is heavy for that |
| weight/invariants/teaching-budget/lifecycle sections | keep? | same: judgment for spec authors |

### `specs/*.md` contract docs (143,938 B) + `README.md` + template

These are the product's design contracts, not instructions. They are never in the system
prompt; an agent reads them only when its task touches the concept. Per the operating
constraints they are in scope as "living architecture/spec docs," but deleting them is not
viable: they carry decisions the code cannot (non-goals, invariants, failure semantics).
Classification: **keep** as on-demand reference, not as context. What the eval measures is
whether the root text needs to *point* at them and mandate the spec-first process.
Within them: enforceable structure now lives in `scripts/spec_lint.py`.

### `docs/qa-install.md` (3,112 B)

| claim group | class | disposition |
| ----------- | ----- | ----------- |
| the procedure itself | delete (as agent text) | `scripts/qa-install.sh` already *is* the procedure, with the rationale in comments; the doc duplicates it |
| rule 1 (fresh inode) | enforce | structurally enforced — every swap routes through `scripts/swap-binary.sh` |
| rules 2–3 (pane restarts, never script opens) | keep? | operational facts about macOS/herdr that cost sessions; but they matter only for a maintainer doing QA installs, not for coding tasks — wrong weight in a root file, fine in the script/doc |

### `docs/RELEASING.md` (4,888 B)

| claim group | class | disposition |
| ----------- | ----- | ----------- |
| "manifest version and tag must match", two files equal | enforce | → `scripts/spec_lint.py` version checks |
| release steps (changelog, tag, push) | keep? | rare maintainer runbook; process judgment. Low priority for agent context either way |

### `docs/herdr-api-notes.md` (10,274 B)

External-system facts verified live — the code cannot derive them and no lint can check
them. **keep** as on-demand reference; it is already only discovered when touching the
herdr integration.

### `policies/ux-responsiveness.md` (2,343 B)

| claim group | class | disposition |
| ----------- | ----- | ----------- |
| "no blocking external call on the event-loop thread" | partially enforce | architecture-level; a test could assert `src/lib.rs` spawns no `git`/`gh` subprocess inline — not implemented (high false-positive cost vs. benefit) |
| paint-within-a-frame, delayed loading indicator, never blank | keep? | design judgment; the bench harness (`scripts/bench_tui.py`) is the executable form for the latency half |

### `README.md` (11,440 B), `CONTRIBUTING.md` (2,718 B)

User/contributor-facing; agents see them but they are not agent instructions. Mostly
restates the product shape (README) and the just commands (CONTRIBUTING). Out of the
experiment's text under test, but noted: nothing in them is needed for an agent that has
`just --list` and the specs.

## Summary of enforcement added in `base` (commit `c07fae0`)

`scripts/spec_lint.py` + `just spec-lint` + CI step:

1. spec front matter present, ISO dates, valid Status (was: specs/README.md prose)
2. ownership map covers every spec doc, invariant-code prefixes registered (was: specs/AGENTS.md prose)
3. relative spec links resolve; `###` max header depth; Related-specs section (was: README/AGENTS prose)
4. no `git status --ignored` anywhere in Rust sources (was: AGENTS.md prose)
5. `Cargo.toml` ↔ `herdr-plugin.toml` version agreement; tag-vs-manifest match (was: docs/RELEASING.md prose)
6. em-dash linear-sentences bar as non-failing style warnings (judgment-adjacent)
