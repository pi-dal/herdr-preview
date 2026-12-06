# Herdr Preview — agent instructions

A Rust TUI (ratatui) code-review pane. Internal crate `herdr-reviewr`, installed executable
`herdr-preview`. Layout: the frame loop and `App` state machine in `src/lib.rs` / `src/app.rs`,
git subprocesses in `src/git.rs`, the diff build in `src/diff.rs`, rendering in `src/ui.rs`.
`just ci` is the full local gate.

## Invariants (cite by name)

- **No writes**: reviewr never mutates the worktree, index, or branches. Its only git writes
  are private refs under `refs/reviewr/`.
- **Comments survive**: comments are never lost to a refresh or the agent's edits, and leave
  only by explicit export. The comment store is in-memory by design — do not persist it.
- **Continuity**: place state (cursor, scroll, tab, scope, folds, selection, layout) moves
  only under the user's own input. World events may only reconcile it: match by identity
  (path, comment author+anchor — never row index), fall back to the nearest surviving target,
  clamp last. Derived state on screen may be stale, never wrong.

## Spec-first

`specs/` holds the design contracts (`specs/overview.md` is the map). Behavior changes land
in the spec and the code together. Before changing user-visible behavior, read the governing
spec file, and treat divergence between spec and code as a finding to raise, not silently fix.
