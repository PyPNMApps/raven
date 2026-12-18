# Historical records and validation evidence

[Documentation index](../README.md) · [Current developer guides](../development/README.md)

Historical records retain the revisions, names, assumptions, test scope and
unresolved work they originally described. They are evidence of an investigation,
not current capability or another ARC baseline.

## Project history

- [Bootstrap decisions and consolidation](bootstrap-review.md)
- [Original source investigation and provenance](source-review.md)
- [RAVEN rebranding and repository cutover](raven-rebranding.md) — original
  v0.3.6 text retained with historical context; use the current install guides
- [Dated CI investigations](../development/ci.md#tag-build-timing-investigation)
  and [later timing observations](../development/ci.md#repeated-qt-builds-and-transient-dmg-failures--2026-11-19)
  remain at their established anchors within the CI guide

## MERLIN review and migration

These directories stay at their original paths because validation/source hashes
and canonical ARC tasks bind their contents. Navigating them from history does
not move, deduplicate or invalidate the evidence.

| Record | Role |
| --- | --- |
| [Downstream API review](../development/merlin-downstream-review/README.md) | Assessment of specific pre-migration revisions; not current migration instructions |
| [Compatibility matrix](../development/merlin-downstream-review/compatibility-matrix.md) | Capability-by-capability review |
| [Original API proposal](../development/merlin-downstream-review/merlin-api-change-proposal.md) | Dated public-boundary proposals |
| [Review/migration test plan](../development/merlin-downstream-review/migration-validation.md) | Executed review cases and then-proposed migration acceptance |
| [v0.6.0 integration](../development/merlin-v0.6.0/README.md) | Accepted immutable-pin migration, scientific results and limitations |
| [v0.6.0 follow-up handoff](../development/merlin-v0.6.0/merlin-follow-up-prompt.md) | Distinct migration-stage request, preserving the earlier proposal context |

Current integration owners: [MERLIN adapter](../development/merlin-fec.md),
[OFDM workspace](../development/ofdm-profile-performance.md).

## Validation evidence

- Earlier review: [receipt](../development/merlin-downstream-review/validation.json),
  [outcomes](../development/merlin-downstream-review/outcomes.json),
  [Rust probe](../development/merlin-downstream-review/probe.rs),
  [runner](../development/merlin-downstream-review/run_probe.py)
- v0.6.0: [adaptation receipt](../development/merlin-v0.6.0/integration-validation.json),
  [verification receipt](../development/merlin-v0.6.0/validation.json),
  [outcomes](../development/merlin-v0.6.0/outcomes.json). The receipts have different
  task identities even where other fields coincide.
- Governance: [ARC](../development/arc-validation.json),
  [checkout environment](../development/project-environment-validation.json),
  [command examples](../development/common-command-validation.json)
- Maintenance: [disk cleanup](../development/disk-cleanup-validation.json),
  [validation performance](../development/validation-performance-validation.json)
- CMTS upstream RxMER: [validation scope](../reference/cmts-upstream-rxmer/validation.md)
- Documentation: [inventory/migration review](../development/documentation-review.md)

Receipts say what was tested and bind those sources; reading one does not
establish new platform or field acceptance. Private specification records under
ignored `development/specs/` are absent from clones and are named as local paths,
not public clickable evidence. The [ARC guide](../development/arc.md) defines
freshness and preservation contracts.

Older [rebranding URLs](../development/rebranding.md) remain compatibility links.

## Original development requests

The [incremental-development request](../development/ai-prompt/0000-RAVEN-Credit-Efficient%20Incremental%20Development%20and%20Persistent%20Agent%20Handoff.md)
is preserved historical input. Use the [current feature design](../development/features/incremental-development/design.md)
and original ARC for approved behavior and acceptance.
