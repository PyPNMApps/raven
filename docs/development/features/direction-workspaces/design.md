# Direction workspaces and upstream development

Index: [Feature index](../README.md)
User documentation: [Direction workspaces](../../../ui/direction-workspaces.md)
Architecture: [ARCH-DIRECTION](../../../../development/architecture.md#arc-arch-direction)
Requirements: [REQ-DIRECTION-07](../../../../development/requirements.md#arc-req-direction-07), [REQ-DIRECTION-01](../../../../development/requirements.md#arc-req-direction-01), [REQ-DIRECTION-02](../../../../development/requirements.md#arc-req-direction-02), [REQ-DIRECTION-03](../../../../development/requirements.md#arc-req-direction-03), [REQ-DIRECTION-04](../../../../development/requirements.md#arc-req-direction-04), [REQ-DIRECTION-05](../../../../development/requirements.md#arc-req-direction-05), [REQ-DIRECTION-06](../../../../development/requirements.md#arc-req-direction-06)
Tasks: [RAVEN-P7](../../../../development/checklist.md#arc-raven-p7), [RAVEN-P1](../../../../development/checklist.md#arc-raven-p1), [RAVEN-P2](../../../../development/checklist.md#arc-raven-p2), [RAVEN-P3](../../../../development/checklist.md#arc-raven-p3), [RAVEN-P4](../../../../development/checklist.md#arc-raven-p4), [RAVEN-P5](../../../../development/checklist.md#arc-raven-p5), [RAVEN-P6](../../../../development/checklist.md#arc-raven-p6)

Original ARC owns all status and acceptance; this design is subordinate.

## Baseline and review

Start from RAVEN `4700d95c7d861b38793aec65608f8ca6d7b1f73e`, version 0.7.2.
Local PDE guidance reviewed read-only at
`466ada26abcb69839abe35d44d001092bf169b52`; working changes are not asserted clean.
Review covers coding, semantic domains/hierarchy, reuse, feature lifecycle and
source-bound QA. No private guidance is copied or made a dependency.
Pending README branding and its ARC notes are preserved outside milestone commits.

## Ownership and reuse decisions

| Responsibility | Existing owner | Disposition |
| --- | --- | --- |
| File identity/version/decoder | `crates/core/src/pnm/parser/pnm_file_type.rs` | Extend typed direction/source metadata, no analysis-JSON migration |
| Single-capture lifetime/validation | `apps/viewer/src/capture/` | Reuse owned bytes and successful-replacement behavior |
| Native shell/navigation | `apps/qt/qml/Main.qml` | Extend one shell, extract cohesive navigation component |
| OFDM/FEC inputs, workers and results | `apps/viewer/src/simulation/fec/`, `apps/qt/src/profile_performance.rs`, `OfdmProfileWorkspace.qml` | Reuse unchanged science; relocate entry point |
| Bounded folder/archive imports | `apps/viewer/src/capture/collection/` | Reuse cancellation/limits/deduplication |
| RxMER aggregation/playback | `crates/core/src/pnm/analysis/`, `apps/viewer/src/measurements/rxmer/collection/` | Extend with upstream identities, never cast ifIndex to DS channel ID |
| Lossless binary/text and Python | `crates/core/src/pnm/codec/`, `bindings/python/` | Reuse codec and thin native consumer |
| Engineering reports | `apps/viewer/src/reports/`, `apps/qt/qml/ai/report/` | Extend existing finite contracts; no new live AI route |
| Simulation | Revision-pinned MERLIN public Rust API | Review upstream capability only at Phase 4; no local PHY fallback |

## Phase sequence and contracts

The linked original tasks progress navigation → aligned synthetic inputs →
CMTS collections → public MERLIN IUC integration → cross-direction validation →
feature-completeness review. Commit each accepted phase locally before proceeding.
No remote operation, release, v1 claim or version bump is authorized.

The IUC [workspace guide](../../../ui/measurements/upstream-iuc-performance/README.md)
and [immutable API review](upstream-api-review.md) document its explicit setup,
native admission, independent results and source/iteration scopes. The concrete
simulation owner is `apps/viewer/src/simulation/iuc/`; presentation is under
`qml/upstream/iuc-performance/`. Private heavy decoder histories remain native;
exports preserve full-carrier performance and source provenance through the
existing bounded writer. A supplied but bypassed bank keeps a distinct source
hash rather than being relabeled absent or used.

### Navigation and lifecycle

Direction is Downstream, Upstream or Neutral; collection point is CM, CMTS or
Unspecified. Simulation is an application workflow, never inferred from a PNM MAC.
The registry classifies validated signatures, not display titles or filenames.
Unsupported/unknown captures retain existing diagnostics and do not replace state.
Neutral measurements remain shared. Folder expansion does not load, discard or
mutate a capture. Single Capture remains the explicit current-file replacement
operation; collections, pre-EQ comparison and OFDM simulation keep separate owners.
Successful-open revisions drive routing even for identical chart metadata;
failed opens never advance the revision. Switching workspaces pauses playback and closes stale reports. Busy operations
retain their existing cancellation and generation protections.

Downstream FEC opens the existing result dialog and calls the same run operation;
when inputs are missing it opens the existing capture selector first. The profile
workspace, selected profiles, CE/MCE, overlays, cancellation, AI and report routes
remain intact. Future upstream collection/IUC controls appear only when implemented.

### Synthetic and collection foundation

Verify local PHY/OSSI evidence before selecting an OFDMA grid. FFT length is not
the active carrier count. PNN105 stores quarter-dB values and missing sentinels;
PNN6 current coefficients use S2.13, while PNN7 last-update uses S1.14. Keep
identities, encoded lengths, time and grid explicit. Synthetic evidence does not
claim real-device interoperability. Use exact codec cycles and independent expected
fields, then installed Rust/Python parity. Preserve source hashes and hygiene.

Group upstream captures by CM, CCAP, RPD, interface and full grid/settings before
epoch ordering. Do not equate CM channel IDs with CMTS ifIndex or infer unavailable
CCAP MAC/IUC assignments. Reuse shared aggregation and source-range decimation.
Report gaps, incompatible groups and provenance; preserve prior usable sessions.

### Simulation and acceptance boundaries

The [immutable upstream API review](upstream-api-review.md) records the actual
v0.6.0 public owners and required explicit association/setup boundary. Phase 4
reuses the approved revision without an automatic upgrade.

Phase 4 must review required upstream configuration, association, workloads,
cancellation, per-IUC FEC/BER/LDPC/BCH, errors and provenance against an immutable
public MERLIN revision. Missing capabilities require a precise upstream request;
RAVEN must not implement duplicate OFDMA science. Cross-direction validation and
the final review distinguish implementation, executed local evidence and hosted
platform acceptance. Detailed benchmark histories remain ignored/local.

## Validation owners

Core registry tests cover every recognized identity and neutral/unsupported cases.
Viewer tests use misleading filenames, preserved bytes and typed route metadata.
QML tests exercise real controls, layout, direction folders, busy states and FEC
access; native smoke tests verify Rust routing and shared result ownership.
Existing full Rust/Qt/Python suites, codec goldens, strict tooling, ARC, docs,
skill discovery and hygiene remain mandatory. Evidence is recorded per original
task after execution; source changes reopen affected freshness without overwriting
historical attestations. Screenshots and guides reflect tested behavior.

## Public routing contract

`FileDescriptor::measurement_identity()` returns `MeasurementIdentity` with typed
`RfDirection`, `CollectionPoint` and the registry tag. Capture adapters expose
`Capture::measurement_identity()` after native validation. Qt serializes only this
small projection as `navigation_json`; canonical analysis JSON and Python wire
contracts remain unchanged. A successful replacement advances `capture_revision`
even when chart metadata is identical. Closing a capture clears direction to neutral.

## Synthetic upstream fixture implementation

The [dataset guide](../../../../tests/fixtures/synthetic/upstream-foundation/README.md)
and manifest pin the actual geometry, raw encoding, controlled response and source
hashes. The existing 1024-carrier nominal CMTS example is retained; it was not a
full upstream channel. The new 3800-carrier set uses 4K/25 kHz mode and allowed
physical indices 148–3947 from PHYv3.1 I20 §7.2.5.3 / §7.3.2 Table 7, pages 47–48.
This clear local extract corrects the suggested 2048/25 kHz combination.

`apps/viewer/examples/upstream_fixtures.rs` generates typed wire documents and
calls the core codec, using existing SHA-256/Serde dependencies. The fixture
package owns the shared deterministic shuffle; the older CMTS generator delegates
to it and must reproduce all nine checked-in valid binaries unchanged. Native
core tests independently assert header octets, lengths, grid, histogram moments,
Q-format anchors and correction behavior, then exact binary/text cycles. Viewer
tests exercise actual plots and current/last-update role checks. Installed Python
tests compare hashes and exact output from the separate Rust codec driver; no
Python decoder, coefficient generation or scientific algorithm is introduced.

The generation workload is fixed at four captures, with O(N) samples and bounded
O(N) output/memory for N=3800. Output must be a newly created directory inside
ignored local/; reviewed source captures cannot be overwritten by the generator.
Synthetic ifIndex/channel and CCAP/CMTS-MAC associations are explicit manifest
metadata, never inferred protocol equivalence. PNN7 is an extra Set demonstration;
its mode/application success are not present in the binary format.

## CMTS collection extension design

Keep downstream GroupKey/Series/RxMerAggregate and serialized downstream fields
compatible. Extract their existing per-carrier arithmetic dB mean/min/max into
one core RxMER math owner accepting validated decoded-dB or raw-quarter-dB
readings. A separate CMTS key preserves CM, exact CCAP ID, RPD/port, full u32
ifIndex, version, grid, probe averages and raw PreEq metadata. No key substitutes
a CM channel ID. Preserve raw source samples and SHA-256 provenance, including
CCAP padding through source hashes; grouping uses the decoded CCAP identifier.

Extend the existing RxMER collection module with a thin upstream adapter using
the same bounded archive scanner, joint-index decimation, viewport/playback
projection, no-clobber writer and Qt generation/cancellation worker. Separate Qt
backend/view instances retain DS and US sessions; shared QML controls present
correct interface labels. Upstream does not offer the downstream Modulation &
Capacity heuristic. New Reports/prepared-question coverage remains offline and
read-only; existing OFDM live AI scope is unchanged.

Synthetic collections derive from the Phase 2 raw baseline with controlled epoch
progression/quarter-dB changes and missing samples, plus separately isolated
valid grids/CCAPs, an incompatible PNN4, malformed PNN105 and duplicate content.
Test grouping/math independently, then folders/archives/limits, playback/zoom,
full raw/provenance export, both-theme controls and native worker/report states.

## Mandatory directory ownership and migration timing

The user-approved tree establishes direction → measurement family → analysis or
presentation responsibility. In Phase 3 new analysis lives under
`crates/core/src/pnm/analysis/upstream/rxmer/`, with one arithmetic owner and
shared point/error models under `analysis/common/rxmer.rs`. Existing DS imports
retain explicit re-exports of those same nominal types. Existing single-capture
CMTS statistics remain owned at their established path until Phase 7; the new
upstream facade reuses them. No duplicate implementation or empty downstream
module is introduced just for symmetry.

New upstream collection components live under `apps/qt/qml/upstream/rxmer/` and
reuse existing shared controls in place. Phase 4 IUC components belong under
`qml/upstream/iuc-performance/`; MERLIN calls remain in the simulation adapter.
After Phase 6, Phase 7 reviews remaining legacy files for downstream/upstream,
common/spectrum, shell and shared chart/control/dialog ownership. That migration
requires a concrete old/new public path and QML resource/import map, compatibility
exports where necessary, unchanged scientific/JSON evidence and native regression
execution. Directory depth alone is never a reason to create a module. Original
ARC owns all seven phase statuses; this design is not a parallel checklist.

## Cross-direction verification

The [validation review](validation-review.md) maps scientific, API, native UI,
report, cancellation and performance checks to their existing owners. It records
executed local evidence and baseline/platform limits without a second status
registry. RAVEN-P5 in the original ARC remains the acceptance owner.

## Stabilization assessment

The [completeness review](completeness-review.md) records verified implementation,
unsupported formats, scientific/API/platform gaps and existing deferred work. It
does not close those original tasks or authorize v1.0. P7 follows this review.

## Phase 7 migration map

The [ownership migration review](migration-review.md) records the original/new
paths and inbound references before implementation, deliberate compatibility
facades, Qt resource registration and regression obligations.

## IUC profile chart and CMTS receiver settings

After admission, the Rust IUC adapter reads each case's selected MERLIN profile,
physical minislot starts, loading and numerology. It clips the profile to the
original probe window, retains the endpoints of constant-loading runs and uses
the shared Shannon conversion. The profile describes configured ordinary data
cells within each minislot, independent of pilot locations and probe availability.
The controls switch quantities or mute traces without modifying the simulation.
The read-only receiver view uses MERLIN's admitted estimator and decoder policy.
For frame-flat LS it also shows the original setup's inactive pilot-gap setting.
The FEC dialog aligns per-IUC counters under shared column headings.

The IUC input dialog accepts a local copy drop with up to one source per role.
The shared Qt drop surface forwards native URLs. The IUC worker recognizes
binary signatures with the core registry and validates original bytes with the
same setup and capture loaders as Browse. It replaces only supplied roles
after all dropped files pass. A complete candidate must pass the existing
MERLIN admission path for the advertised IUCs before publication. A partial
selection explicitly awaits source compatibility. A newly dropped bank takes
part in the check. A retained bank can be excluded using Ignore. Continue
prepares the final user-selected IUCs and bank policy.

### Upstream traffic per IUC

The input dialog defaults to the allocation in the setup. For a fixed payload,
it sends the decimal entry as text to preserve exact integer precision across
Qt. RAVEN passes the requested value and unit to MERLIN's public
`PayloadAmount::checked_bits`, then applies `ExecutionPolicy::Payload` through
`Simulation::set_execution_policy` on each candidate measured session.
Publication requires all selected IUCs to accept the request. MERLIN owns
grant planning, padding, PRBS generation, execution and bit comparison.

Each IUC receives the full target. The source setup and its hash remain
unchanged. The accepted target is shown before execution. Summary and full
results include `payload_per_iuc`, either null for configured allocation or
the entered value and unit. Observed compared bits keep their original scope
on completion, cancellation and timeout.

About shows the release tag recorded by the MERLIN dependency updater and the
short Git revision used by the simulation adapter. The native identity test
checks that revision against the desktop Cargo lock and bundled source notice.

### IUC run controls

The upper-right Start and Stop buttons share the native IUC session state.
Start requires an admitted session, an idle worker and closed input and export
dialogs. Stop is active while MERLIN is executing. A stop request signals the
existing cooperative cancellation handle. The native adapter exposes the
pending stop until the worker delivers its payload counters or an error.
The activity indicator stays visible through this interval. File import,
preparation and export use the separate busy state. The header measures the
heading, activity status and action buttons using the current font. When they
exceed the available width, the three actions move together to a second,
right-aligned row. Its width is capped at the viewport. Start and Stop keep their
intrinsic widths, and the results label wraps into the remaining space.

### Configured IUC modulation and FEC comparison

At setup import, the Rust adapter reads every advertised data IUC in MERLIN’s
validated selected preset. It projects one label per IUC from the distinct
nonzero modulation indices in its data-profile groups. Zero-only profiles show
*No data loading*. The input selector and chart read the same catalog, so zoom,
trace visibility and simulation outcomes cannot change the classification.

The workspace opens one FEC comparison table on demand. In native result order,
each row shows an IUC chip, outcome, seven counters and any diagnostic. The chip
gets its modulation tooltip from the setup catalog using that row’s IUC ID.
Shared column headings keep the counters aligned. The table grows to fit its
rows and scrolls inside the dialog only if content exceeds the available height.
The workspace chart retains its size. Missing native counters display a dash.
