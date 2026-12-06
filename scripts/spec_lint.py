#!/usr/bin/env python3
"""Mechanical enforcement of the rules prose used to carry.

This script exists so that AGENTS.md, specs/AGENTS.md, and docs/RELEASING.md do not have
to restate checkable rules. Every check here replaces a prose instruction:

- spec front matter (Status/Created/Last edited, ISO dates) — was prose in specs/README.md
- ownership map covers every spec doc — was prose in specs/README.md
- invariant codes use a registered prefix — was prose in specs/AGENTS.md
- relative spec links resolve — was prose in specs/README.md ("keep links relative")
- no `####` headers — was prose ("Headers: ### max")
- every spec ends with a Related specs section — was prose in specs/README.md
- no `git status --ignored` invocation in Rust sources — was prose in AGENTS.md
- Cargo.toml and herdr-plugin.toml versions agree — was prose in docs/RELEASING.md
- release tags match the manifest version (checked when a v* tag is present) — RELEASING.md

Exit 1 if any check fails. Warnings (style-level, e.g. em dashes) print but do not fail;
they are judgment, not mechanics.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPECS = ROOT / "specs"

failures: list[str] = []
warnings: list[str] = []


def fail(msg: str) -> None:
    failures.append(msg)


def warn(msg: str) -> None:
    warnings.append(msg)


# --- spec docs: front matter, ownership, links, headers ---------------------------

# Docs that are guidance/templates rather than contract specs.
NON_CONTRACT = {"AGENTS.md", "CLAUDE.md", "README.md", "spec-template.md"}

readme = (SPECS / "README.md").read_text()
owned = set(re.findall(r"`([a-z-]+\.md)` \(`([A-Z]+)`\)", readme))
owned_files = {f for f, _prefix in owned}
prefixes = {prefix for _f, prefix in owned}

for path in sorted(SPECS.glob("*.md")):
    name = path.name
    if name in NON_CONTRACT or name == "CLAUDE.md":
        continue
    text = path.read_text()

    # Front matter: Status / Created / Last edited, ISO dates (specs/README.md "Status").
    fm = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not fm:
        fail(f"{name}: missing front matter block")
    else:
        block = fm.group(1)
        status = re.search(r"^Status: (\w+)", block, re.M)
        if not status or status.group(1) not in {"Draft", "Current", "Superseded"}:
            fail(f"{name}: Status missing or not one of Draft/Current/Superseded")
        for key in ("Created", "Last edited"):
            m = re.search(rf"^{key}: (\d{{4}}-\d{{2}}-\d{{2}})$", block, re.M)
            if not m:
                fail(f"{name}: `{key}` missing or not an ISO date")

    # Ownership map (specs/README.md): every spec doc registers itself and its prefix.
    if name not in owned_files:
        fail(f"{name}: not registered in the specs/README.md ownership map")

    # Headers: `###` max (specs/AGENTS.md).
    if re.search(r"^####", text, re.M):
        fail(f"{name}: uses a #### header; the bar is ### max")

    # End with a Related specs section (specs/README.md "Conventions").
    if not re.search(r"^## Related specs", text, re.M):
        fail(f"{name}: no `## Related specs` section")

    # Relative links to sibling specs resolve (specs/README.md "Conventions").
    for link in re.findall(r"\]\((\./[a-z0-9-]+\.md)(?:#[a-z0-9-]+)?\)", text):
        if not (SPECS / link[2:]).exists():
            fail(f"{name}: broken spec link {link}")

    # Invariant codes use a registered prefix (specs/AGENTS.md "Invariants").
    for code in re.findall(r"\b([A-Z]{2,4})-[A-Z][A-Z0-9]+(?:-[A-Z0-9]+)+\b", text):
        if code not in prefixes:
            fail(f"{name}: invariant/trace code prefix `{code}` is not in the ownership map")

    # Style warnings only: linear sentences (specs/AGENTS.md "How it reads").
    in_code = False
    for lineno, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code or line.lstrip().startswith("|"):
            continue
        if "—" in line:
            warn(f"{name}:{lineno}: em dash in prose (linear-sentences bar)")


# --- git.rs: never `git status --ignored` (was prose in AGENTS.md) -----------------

git_rs = (ROOT / "src" / "git.rs").read_text()
for m in re.finditer(r'"status"((?:(?!;).)*?)"--ignored"', git_rs, re.S):
    fail("src/git.rs: `git status --ignored` invocation (walks inside ignored trees); use ls-files")
# Same rule for any test or example that shells git.
for rs in list((ROOT / "tests").rglob("*.rs")) + list((ROOT / "examples").rglob("*.rs")):
    body = rs.read_text()
    if re.search(r'"status"[^;]*"--ignored"', body):
        fail(f"{rs.relative_to(ROOT)}: `git status --ignored` invocation")


# --- version agreement (was prose in docs/RELEASING.md) -----------------------------

cargo = (ROOT / "Cargo.toml").read_text()
manifest = (ROOT / "herdr-plugin.toml").read_text()
cv = re.search(r'^version = "([^"]+)"', cargo, re.M)
mv = re.search(r'^version = "([^"]+)"', manifest, re.M)
if cv and mv and cv.group(1) != mv.group(1):
    fail(
        f"version mismatch: Cargo.toml {cv.group(1)} vs herdr-plugin.toml {mv.group(1)}"
    )

# A v* tag pointing at HEAD must match the manifest version (docs/RELEASING.md "one rule").
try:
    tags = subprocess.run(
        ["git", "tag", "--points-at", "HEAD"],
        capture_output=True,
        text=True,
        cwd=ROOT,
    ).stdout.split()
except OSError:
    tags = []
for tag in tags:
    if re.fullmatch(r"v\d+\.\d+\.\d+", tag) and mv and tag[1:] != mv.group(1):
        fail(f"tag {tag} does not match herdr-plugin.toml version {mv.group(1)}")


# --- report --------------------------------------------------------------------------

for w in warnings:
    print(f"warning: {w}")
if failures:
    for f in failures:
        print(f"error: {f}", file=sys.stderr)
    print(f"spec-lint: {len(failures)} error(s)", file=sys.stderr)
    sys.exit(1)
print(f"spec-lint: ok ({len(warnings)} style warning(s))")
