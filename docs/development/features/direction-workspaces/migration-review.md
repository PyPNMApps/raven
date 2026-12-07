# Directional ownership migration

[Direction design](design.md) and original
[RAVEN-P7](../../../../development/checklist.md#arc-raven-p7) own this change.
It begins after the separately committed Phase 6 assessment. The
[inventory and migration map](migration-map.json) records every original/proposed
path, pre-move source hash, inbound reference candidates, reason and ARC/evidence
constraints before implementation. It is not another status baseline.

## Actual responsibilities

Move downstream RxMER/capacity, channel estimation, constellation and modulation
analysis into `analysis/downstream/`; upstream CMTS RxMER statistics join its
existing aggregate owner, and Pre-EQ/correction belongs in
`analysis/upstream/pre_equalization/`. Neutral spectrum analysis moves to
`analysis/common/spectrum/`. Shared RxMER arithmetic stays in common; no math,
parser, units, wire format or algorithms are duplicated or redesigned.

Qt keeps one `Main.qml`. Direction navigation and smoke coordination belong in
shell. Generic charts/collection presentation, controls and common dialogs have
shared owners. Measurement-specific views belong in downstream/upstream family
folders; neutral spectrum and optional AI retain their independent owners.
The map creates no empty folders or unused symmetric counterparts. Existing
simulation adapters remain outside PNM analysis.

## Compatibility and registration

Keep original Rust modules as documented re-export facades, including their
supported nested paths. The same nominal types and functions are exposed at
both paths; internal production callers use the directional owner. Python public
modules, typed values and serialized canonical/lossless output remain unchanged.

Register each actual QML component once under its unchanged `Pnm.Viewer` type
name. Old source-relative file imports forward through small compatibility
components. Preserve those old resource URLs in a separate resource collection;
do not register duplicate URI types. Actual implementations import their concrete
shared or family dependencies, without relying on old root facades. Theme and
palette properties retain their canonical types, with compatibility components
as subclasses rather than widened untyped properties.

## Reference and evidence handling

Update current implementation guides, module maps, skills, build resources and
source/test import paths. Keep historical MERLIN integration/codec/scientific
receipts and protected assets in place. Original ARC records append the migration
and revalidation; they retain every prior acceptance and supersession. Existing
root facades retain deliberately supported old links/imports. Subordinate guides
and the feature index link this review without replacing canonical ARC.

## Validation boundary

Add focused old/new nominal type and QML source/resource compatibility regressions
and path/registration checks. Execute the existing full Rust/Python/Qt/SW-QA,
lossless goldens, native routing/collection/simulation/report smokes and protected
asset checks. Compare unchanged native export fields against the pre-move output.
No dependency upgrade, new scientific calculation, provider action or release is
part of this migration. Native-platform and performance limits from the Phase 6
assessment remain outstanding after physical ownership is corrected.

The existing `SpectrumPowerChip` is a generic title/value control already used
by both directions; its public name remains, with a shared physical owner.
Likewise the existing RxMER source name/epoch type moves to the common owner
and is re-exported unchanged from the downstream aggregate path.

## Executed migration acceptance

The final local full gate passed 876 cases, including three nominal Rust
compatibility tests, four ownership/registration checks and both-theme mixed
QML import tests. All 49 old/canonical embedded QML source pairs loaded through
the real native application. The ten single-capture exports, full CMTS aggregate,
per-carrier IUC results and four-profile downstream MCE outcomes match their
pre-move scientific output. All four IUC guide screenshots remain byte-identical.

The existing full optimized Rust/Python codec benchmark ran again over eleven
goldens per API. Comparison remains unestablished without an accepted compatible
baseline; detailed histories remain ignored. Original ARC links the source-bound
acceptance and verified local milestone. The Phase 6 platform, real-source,
long-retention and release gaps remain separate work.
