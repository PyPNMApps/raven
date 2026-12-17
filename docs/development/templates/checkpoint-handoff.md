# Checkpoint handoff template

Keep a single section in the feature's existing design and replace its contents
at meaningful checkpoints. Link it from the owning checklist task's
`Feature documentation` field using `#current-handoff`. Retain the index,
user-documentation disposition and reciprocal architecture, requirement and
task links in the design. Follow the [recovery procedure](../../../skills/raven-development/references/incremental-development.md)
and [worked example](../features/incremental-development/design.md#current-handoff).

Use one line per field. Fill in concrete commands or link to the feature's
command section. Use `None` for known empty lists. Record explicit limits in
Scope. Each permission is `Allowed`, `Withheld` or `Consumed`. Confirm current
authority before acting. For an uncommitted result record HEAD and a reproducible
tree, diff or patch identity. To avoid a self-referential SHA, resolve a commit
containing the handoff with `git log -1 --format=%H -- path/to/design.md`,
verify the actual commit and retain its SHA in the verification result.

```text
## Current handoff

Checkpoint: Original checklist ID
Scope: Feature, requirement and task links, owner, paths, intended change, dependencies and limits
Baseline: Full starting Git SHA
Revision: Current Git SHA or command resolving this handoff's commit
State: Applicable checkpoint state
Verified: Completed work and retained decisions
Partial: Work in progress and dirty input identities
Preserved: Verified commits or local patch record, order and prerequisites
Validation: Latest command, result, revision and linked task receipt when available
Blockers: Known impediments or None
Decisions: Unresolved questions or None
Next: First authorized dependency-ready step or explicit stop
Recovery: Git, source, evidence and patch checks for this feature
Commands: Focused, full and Git-save commands or section link
Builds: Withheld
Tests: Withheld
Local commit: Withheld
Push: Withheld
Release: Withheld
```

| Original checklist status | Permitted current state |
| --- | --- |
| Planned | Planned or Blocked |
| In progress | Partially implemented, Implemented but unverified, Validated or Blocked |
| Deferred | Deferred |
| Complete | Accepted |

Validated and Accepted require a single local link in Validation to the
task's passing JSON evidence with matching `baseline_commit`. Link the
tested source through that receipt. An accepted handoff records the decision
for that scope only. Preserve historical dispositions in the original ARC.
