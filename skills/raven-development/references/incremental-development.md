# Work one RAVEN checkpoint at a time

Use the [feature index](../../../docs/development/features/README.md) and
[handoff template](../../../docs/development/templates/checkpoint-handoff.md).
The [original ARC](../../../docs/development/arc.md) owns requirements, dependencies
and acceptance. Keep one `## Current handoff` in the existing feature design.
Enroll each active feature when work begins or resumes. Link its task's
`Feature documentation` to `design.md#current-handoff`. Keep historical records
and prior evidence intact. Use the existing task ID for the checkpoint and
describe a smaller step in Scope. Avoid creating a checklist item per edit.

## Resume before editing

1. Read `AGENTS.md`, identify the requested feature, then open its index entry
   and current handoff. For first adoption establish the baseline from Git and
   ARC. Load only the relevant skill sections, source owners and tests.
2. Inspect `git rev-parse HEAD`, `git status --short --branch -uall`,
   `git diff` and `git diff --cached`. Inspect untracked files separately.
   Preserve work of uncertain origin. Locate the linked architecture clauses,
   requirement and task, outstanding decisions, acceptance and prerequisites.
3. Resolve the recorded revisions locally. For the commit containing a handoff,
   use `git log -1 --format=%H -- path/to/design.md`. Inspect the actual
   `git show --format=fuller --stat` and diff for that SHA, confirm message,
   ancestry, paths and existing effects. Check any patch chain below.
4. Compare source and dependency hashes, fixtures, flags, environment and
   evidence with the current scope and acceptance criteria. Reuse verified
   results only if those inputs match, scope and revision are known and policy
   permits. HEAD alone cannot identify dirty inputs. Rerun invalidated checks.
5. Reconcile partial work file by file. Resume the first incomplete, authorized
   step with verified prerequisites. If sources conflict, evidence is stale,
   interfaces or architecture changed, history is shallow or identity is unclear,
   expand inspection to the affected owners and dependencies before deciding.
   Never restart accepted work by default.

## Bound the work

Record the feature, ARC links, owner and allowed paths, interfaces, dependency
evidence, reusable implementations and decisions, intended change, acceptance,
focused checks, mandatory wider checks, execution permissions and next step.
Keep Rust authoritative for PNM decoding, serialization and scientific results.
Reuse the pinned MERLIN adapter for downstream FEC and upstream IUC simulation,
PyO3 for Python access and existing Qt/QML controls for presentation. Reuse
shared types and golden fixtures. Maintain one owner for each calculation.

If scope or an established interface must change, pause the affected work.
Identify exact paths and contracts, reason, compatibility effects, alternatives,
recommendation and added tests. Obtain approval for expansion. Continue only
independently authorized work with satisfied prerequisites.

Read the current user authorization and project policy for builds, tests,
local commits, pushes and releases separately. Record limits and exhausted
one-time permissions. A handoff or plan cannot grant permission. If compilation
is withheld, report the missing validation and supply the command. Require
explicit authority for external actions including tags, merges and deployment.

## Validate and preserve

- During an increment run the affected Rust package or fixture, Python tests
  with lint and typing, QML cases, integration or documentation checks as
  applicable. Use [existing selection](../../../tools/validation/check.py).
- For independent milestone acceptance, required ARC gates and final
  implementation handoff run full SW-QA. Also run it for shared contracts,
  algorithm, codec, serialization, cross-language or significant Qt/Rust changes,
  major dependency changes and unexpected failures requiring broad coverage.
  `bash scripts/check-before-push.sh --release` forces full local checks.
- For release candidates retain exact-revision packaging, platform and installed
  lifecycle gates under the [release process](../../../docs/release/versioning.md).
  Focused results never waive required checks. Record commands, scope, revision,
  exit codes, results and unexecuted checks.
- At meaningful checkpoints update the handoff in place. Update original ARC
  when ownership, contract, acceptance, dependencies, blockers, evidence or
  disposition changes. Only accept with applicable passing evidence. Report
  **Changed** (scope), **Verified** (observed results), **Remaining** (next
  authorized step, blockers and unrun gates). Keep logs local and progress brief.
- Preserve each independently completed, authorized milestone with
  [Git-save](../../../docs/development/git.md). Inspect its help and every file
  before `tools/git/git-save.sh --commit-msg` because it stages all visible
  changes. Resolve unrelated paths first. Verify full SHA, message, tree,
  diff and status afterward. When permission is absent provide the command.
  Keep Git-push separate. Avoid duplicate patches for committed work.

## Preserve an interrupted checkpoint

When a commit cannot yet preserve the work, use reviewed Git deltas under
`local/checkpoints/`. Keep the companion record local with feature and task ID,
baseline commit, dirty input identities, patch paths in order, SHA-256, exact
files, prerequisite and result trees, validation, limitations and next step.
Exclude unrelated edits, secrets, captures, private results, generated output
and unnecessary binaries. Review mixed files by hunk in isolation first.

On a Linux development host set `BASELINE` to the verified full commit,
`BEFORE_TREE` to its tree for the first patch or the preceding result tree
for the next, and `PATCH_PATH` to a fresh absolute file under the ignored
checkpoint directory. Pass reviewed repository-relative filenames as positional
arguments to this Bash block. Include both sides of a rename. The temporary
index leaves real staging intact. Record both output lines before continuing.

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
(
    set -euo pipefail
    umask 077
    set -C
    test "$#" -gt 0
    test "$(git rev-parse --verify "${BASELINE:?}^{commit}")" = "$BASELINE"
    scratch=$(mktemp -d)
    trap 'rm -f "$scratch/index" "$scratch/index.lock"; rmdir "$scratch"' EXIT
    export GIT_INDEX_FILE="$scratch/index"
    git read-tree "${BEFORE_TREE:?}"
    git --literal-pathspecs add --all -- "$@"
    git diff --cached --binary --full-index "$BEFORE_TREE" > "${PATCH_PATH:?}"
    test -s "$PATCH_PATH"
    sha256sum "$PATCH_PATH"
    git write-tree
)
```

Rehearse the entire ordered series from the baseline before restoring anything.
In a fresh shell set `BASELINE` and pass groups of four arguments from the
reviewed record (patch path, SHA-256, prerequisite tree, result tree).
Use the records in order even when patches touch independent paths. Require a
complete chain through the last recorded result. This check can reconstruct
intermediate trees after Git garbage collection.

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
(
    set -euo pipefail
    test "$#" -ge 4
    test "$(git rev-parse --verify "${BASELINE:?}^{commit}")" = "$BASELINE"
    scratch=$(mktemp -d)
    trap 'rm -f "$scratch/index" "$scratch/index.lock"; rmdir "$scratch"' EXIT
    export GIT_INDEX_FILE="$scratch/index"
    git read-tree "$BASELINE"
    while (( $# )); do
        test "$#" -ge 4
        test "$(git write-tree)" = "$3"
        printf '%s  %s\n' "$2" "$1" | sha256sum --check --strict
        git apply --cached --check -- "$1"
        git apply --cached -- "$1"
        test "$(git write-tree)" = "$4"
        shift 4
    done
)
```

For the next delta compare affected contents and prerequisites with the live
checkout. Run `git apply --check -- "$PATCH_PATH"` and
`git apply --reverse --check -- "$PATCH_PATH"` separately. Reverse-only plus
matching result means already present. Forward-only with matching predecessor
means absent. Both, neither, a mismatch or mixed partial effects require
inspection. Never reapply or discard uncertain work. Restore only a verified
missing delta in the approved scope, check the resulting diff and rerun
affected tests. A digest proves byte integrity only.
