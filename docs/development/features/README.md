# Feature engineering records

[Developer guide](../README.md) · [Original ARC governance](../arc.md)

These documents explain implementation ownership and decisions. Canonical
architecture, requirements and checklist records remain the status authority.

- [Incremental development and current handoff](incremental-development/design.md)
  explains how to resume work. Use the [handoff template](../templates/checkpoint-handoff.md)
  and review the [workflow footprint](incremental-development/footprint.md).

- [Unified Python PNM API design and inventory](python-pnm-api/design.md)
- [Public API documentation gap assessment and validation](python-pnm-api/public-api-review.md)
- [Python/Rust measurement parity matrix](python-pnm-api/parity.md)

- [PNM lossless codec design and baseline](pnm-codec/design.md)
- [MERLIN simulation integration footprint](direction-workspaces/footprint.md)
- [Independent Rust consumer footprint](pnm-codec/footprint.md)

- [Direction workspaces and upstream development](direction-workspaces/design.md).
  [Cross-direction validation](direction-workspaces/validation-review.md) maps
  scientific, API, native UI and private performance evidence to existing owners.

- [Direction roadmap completeness assessment](direction-workspaces/completeness-review.md)
  separates local implementation from remaining scientific/platform acceptance.

- [Directional ownership migration](direction-workspaces/migration-review.md)
  includes the pre-move inventory and compatibility/resource map.

See the [platform and runtime lifecycle](platform-support/design.md) for supported environments, migration and validation.

[Software and resource footprint](resource-footprint/design.md) includes the reusable template, compact record, worked examples and release evidence format.

For footprint work, start with the [template](../templates/arc-software-resource-footprint.md) or the [compact adoption record](resource-footprint/footprint.md). Its [source comparison](resource-footprint/source-comparison.md) is reproducible from Git. Compare the [resident desktop](resource-footprint/examples/desktop.md) and [nonresident codec](resource-footprint/examples/codec.md) examples when choosing a measurement boundary.
