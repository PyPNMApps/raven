# Direction workspaces and upstream development

Index: [Feature index](../README.md)
User documentation: [Direction workspaces](../../../ui/direction-workspaces.md)
Architecture: [ARCH-DIRECTION](../../../../development/architecture.md#arc-arch-direction)
Requirements: [REQ-DIRECTION-01](../../../../development/requirements.md#arc-req-direction-01), [REQ-DIRECTION-02](../../../../development/requirements.md#arc-req-direction-02), [REQ-DIRECTION-03](../../../../development/requirements.md#arc-req-direction-03), [REQ-DIRECTION-04](../../../../development/requirements.md#arc-req-direction-04), [REQ-DIRECTION-05](../../../../development/requirements.md#arc-req-direction-05), [REQ-DIRECTION-06](../../../../development/requirements.md#arc-req-direction-06)
Tasks: [RAVEN-P1](../../../../development/checklist.md#arc-raven-p1), [RAVEN-P2](../../../../development/checklist.md#arc-raven-p2), [RAVEN-P3](../../../../development/checklist.md#arc-raven-p3), [RAVEN-P4](../../../../development/checklist.md#arc-raven-p4), [RAVEN-P5](../../../../development/checklist.md#arc-raven-p5), [RAVEN-P6](../../../../development/checklist.md#arc-raven-p6)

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
