# Incremental RAVEN development

Index: [feature index](../README.md)
User documentation: Not applicable: this is a developer and QA workflow.

[ARCH-ARC](../../../../development/architecture.md#arc-arch-arc) ·
[REQ-ARC-04](../../../../development/requirements.md#arc-req-arc-04) ·
[DEV-WORKFLOW-01](../../../../development/checklist.md#arc-dev-workflow-01) ·
[Footprint](footprint.md)

## Ownership and decisions

The original ARC already traces requirements, dependencies and acceptance to
source fingerprints. Git-save checks staged inputs. The central validator
selects documentation or full validation. Those checks alone could not tell
a new agent which changes survived an interruption or whether an action was
still authorized. Re-reading all prior discussions and rebuilding every
component during each edit also repeated unrelated work.

Use the [development skill](../../../../skills/raven-development/references/incremental-development.md)
and [compact template](../../templates/checkpoint-handoff.md). The existing
[ARC validator](../../../../tools/development/arc.py) checks enrolled features
on both validation routes. The heading fragment opts the task into one current
handoff, checks required fields and execution decisions, and binds validated
states to task evidence and a baseline. Historical tasks retain their original
dispositions. Enroll other features on their next active checkpoint.

Git records committed work. Only interrupted or otherwise unsaved work needs
a local patch. [Recovery tests](../../../../tools/ci/test_checkpoint_recovery.py)
run the actual skill examples. [ARC tests](../../../../tools/ci/test_arc.py)
exercise bad links, status, baseline and evidence. Scope approval, dependency
readiness, current authorization, exact Git effects and scientific equivalence
remain review decisions. There is no credit meter or automatic resume action.

## Local guidance reviewed

Adapted from PDE revision `3d30337151bf7bde20a92f1e7ee9d6927407ba31`.
These reference files matched that revision. RAVEN runs independently.

| Reference | SHA-256 |
| --- | --- |
| `skills/development-workflow/references/incremental-development.md` | `f8f6f8f9d92390443dba66e5c149f035d7d5848ee5e503fe16f5f0f6796babf5` |
| `templates/project/checkpoint-handoff.md` | `f8dac7294393ceec1bd6acdb56ebed42f46a1f9352ca6ef2d2801d699f3433f6` |

## Commands

From the checkout root run focused checks during editing. Run the full gate
for milestone acceptance and final handoff.

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
scripts/validation-python.sh -m unittest tools.ci.test_arc tools.ci.test_checkpoint_recovery &&
scripts/validation-python.sh tools/development/arc.py --check-changes
```

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
bash scripts/check-before-push.sh --release
```

Inspect the [Git workflow](../../git.md) before an authorized save with
`tools/git/git-save.sh --commit-msg`. Verify the full SHA and message against
the reviewed tree. Keep transient logs and reviewed patch records under
`local/checkpoints/dev-workflow-01/`. For scope comparison inspect
`git diff --name-only 641e68c3c446c427d5e8da74d8a98388b609f6c3 HEAD` at the
handoff commit. Limit the diff to developer guidance, ARC, validation and tests.

## Current handoff

Checkpoint: DEV-WORKFLOW-01
Scope: RAVEN development owner, REQ-ARC-04. Extend skills, developer docs, ARC and checks after ARC-01 and RESOURCE-FOOTPRINT-01. One local save only.
Baseline: 641e68c3c446c427d5e8da74d8a98388b609f6c3
Revision: Resolve with `git log -1 --format=%H -- docs/development/features/incremental-development/design.md` after saving.
State: Implemented but unverified
Verified: Focused ARC and Git recovery examples passed.
Partial: Full validation and review pending.
Preserved: Working tree against baseline. No prerequisite patches.
Validation: Focused tests in Commands passed on the working tree.
Blockers: None
Decisions: None
Next: Run full checks, review the candidate and verify the authorized Git-save.
Recovery: Inspect branch, status, staged and untracked files, compare the baseline and current receipt, then verify the commit and task dependencies.
Commands: [Focused, full and Git-save](#commands)
Builds: Allowed
Tests: Allowed
Local commit: Allowed
Push: Withheld
Release: Withheld
