# Herdr Preview

Rust TUI (ratatui) review pane. Crate `herdr-reviewr`, binary `herdr-preview`. `just ci` gates.

Three invariants; violating one is a bug by definition:

- Never mutate the worktree, index, or branches. The only git writes are private refs under `refs/reviewr/`.
- Comments are never lost to a refresh or agent edit and leave only by explicit export; the store is in-memory by design.
- Place state (cursor, scroll, tab, scope, folds) moves only under the user's own input; world events only reconcile it by identity, never row index. Derived state may be stale, never wrong.

Behavior changes land in `specs/` and code together. `specs/overview.md` is the map.
