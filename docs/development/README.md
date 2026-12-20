# Developer guide

[Documentation index](../README.md) · [User guide](../ui/README.md) ·
[Technical reference](../reference/README.md) · [Release guide](../release/README.md)

Choose the current owner for the work. This index separates implementation
guides from historical assessments and validation snapshots; it is not another
architecture or checklist baseline.

## Start and contribute

| Work | Owner/guide |
| --- | --- |
| Set up dependencies | [Development installation](../install/development.md) |
| Load the checkout root | [Project environment](project-environment.md) |
| Launch from VS Code, clean caches, test or use Git | [Common commands](common-command.md) |
| Plan, change or remove functionality | [Original ARC governance](arc.md) |
| Save and push reviewed changes | [Git workflow](git.md) |
| Write or reorganize documentation | [Audience and ownership rules](documentation.md), [review and migration map](documentation-review.md) |

The canonical [architecture](../../development/architecture.md),
[requirements](../../development/requirements.md) and
[checklist](../../development/checklist.md) remain the only ARC. Other ignored
root `development/` plans/private evidence are supporting records and may be
absent from a clone. Never infer completion from historical checkbox marks.

## Current architecture and analysis

| Component | Implementation guide | Reader-facing reference |
| --- | --- | --- |
| Rust parsers and numerical owners | [Rust development](rust.md), [runnable examples](../../crates/core/examples/README.md) | [Format/API/math reference](../reference/README.md) |
| Unified optional Python API | [Feature design and inventory](features/python-pnm-api/design.md), [parity matrix](features/python-pnm-api/parity.md), [feature index](features/README.md) | [Python API guide](../../bindings/python/README.md), [public surface matrix](../reference/api-capabilities.md) |
| Native Qt desktop | [Setup and checks](qt.md), [measurement internals](qt-measurements.md) | [Measurement guides](../ui/measurements.md) |
| OFDM profile workspace | [Workspace design](ofdm-profile-performance.md), [MERLIN FEC adapter](merlin-fec.md) | [User walkthrough](../ui/measurements/ofdm-profile-performance/README.md) |
| Channel-estimation collections | [Complex averaging, delay and lifecycle](channel-estimation-collections.md) | [Multi Capture and Playback](../ui/measurements/channel-estimation/collections.md) |
| QAM resources and geometry | [Conversion and decision boundaries](qam-resources.md) | [Constellation guide](../ui/measurements/constellation/README.md) |
| Spectrum integration and ranges | [dBmV math and ownership](../reference/spectrum-power.md) | [Spectrum guide](../ui/measurements/spectrum-analyzer/README.md) |
| Local adapter and optional retrieval | [Implemented boundary and separately labeled future operations](api-contract.md) | No claim of implemented remote retrieval from this plan |

MERLIN/Rust remain the numerical owners. The guides above describe implemented
integration; the [earlier MERLIN assessment and v0.6.0 acceptance](../history/README.md#merlin-review-and-migration)
are separate dated records, not instructions to replay a migration.

## AI and engineering reports

- [Native report architecture and schema](engineering-reports.md)
- [AI Assistance implementation](ai-assistance.md)
- [Prepared questions and analysis coverage](ai-prepared-prompts.md)
- [Versioned AI evidence and response schemas](../reference/README.md#ai-evidence-contracts)
- User workflows: [reports](../ui/engineering-reports.md), [AI setup/review](../ui/ai-assistance.md)

These documents distinguish optional OFDM provider review from local reports
available across analyses. Neither navigation nor AI prose changes scientific
results or authorizes outbound data.

## Delivery, validation and assets

| Work | Guide |
| --- | --- |
| Python/Rust coding standards and native Python QA | [Permanent coding-style owner](../../skills/coding-style/SKILL.md), [Python QA coverage and setup](python-qa.md) |
| Run and interpret required checks | [CI](ci.md), [Intel compiler cache recovery](release-validation/intel-cache/README.md), [validation design and measured results](validation-performance-plan.md) |
| Prepare versions and releases | [Release preparation](releasing.md), [release policy and templates](../release/README.md) |
| Reclaim inactive development caches | [Guarded manual cleanup](disk-cleanup.md), [automatic 95% guard](maintenance.md) |
| Refresh actual UI evidence | [Screenshots](screenshots.md), [branding sources](../images/README.md) |
| Inspect recorded acceptance | [Validation catalog](../history/README.md#validation-evidence) |

`VERSION` owns the product version; `python3 tools/release/versions.py` checks
generated consumers. Read [repository guidance](../../AGENTS.md) and the
[skill catalog](../../skills/README.md) for the affected component before edits.

## Preserved URLs and historical context

The former [commands page](commands.md), [spectrum math page](spectrum-power.md)
and [rebranding page](rebranding.md) forward to their authoritative owners.
The [history index](../history/README.md) explains dated findings and protected
records. Preserve old URLs/anchors when consolidating a guide.

See the [platform and runtime lifecycle](features/platform-support/design.md) for supported environments, migration and validation.

See the [toolchain inventory, version contracts and modernization review](features/toolchain-lifecycle/design.md) for Rust, Python, Qt and MERLIN. The [pre-v1 dependency review](features/dependency-version-alignment/design.md) records the wheel-builder upgrade and the MERLIN serializer constraint, with [validation commands](features/dependency-version-alignment/commands.md).

[Feature footprint management](features/resource-footprint/design.md) explains how to plan measurements, compare resources and qualify a candidate.
