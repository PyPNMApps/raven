# Direction workspaces and upstream development

Index: [Feature index](../README.md)
User documentation: [Direction workspaces](../../../ui/direction-workspaces.md)
Architecture: [ARCH-DIRECTION](../../../../development/architecture.md#arc-arch-direction)
Requirements: [REQ-DIRECTION-07](../../../../development/requirements.md#arc-req-direction-07), [REQ-DIRECTION-01](../../../../development/requirements.md#arc-req-direction-01), [REQ-DIRECTION-02](../../../../development/requirements.md#arc-req-direction-02), [REQ-DIRECTION-03](../../../../development/requirements.md#arc-req-direction-03), [REQ-DIRECTION-04](../../../../development/requirements.md#arc-req-direction-04), [REQ-DIRECTION-05](../../../../development/requirements.md#arc-req-direction-05), [REQ-DIRECTION-06](../../../../development/requirements.md#arc-req-direction-06)
Tasks: [MERLIN-V101-01](../../../../development/checklist.md#arc-merlin-v101-01), [MERLIN-V092-01](../../../../development/checklist.md#arc-merlin-v092-01), [MERLIN-V090-01](../../../../development/checklist.md#arc-merlin-v090-01), [RAVEN-P7](../../../../development/checklist.md#arc-raven-p7), [RAVEN-P1](../../../../development/checklist.md#arc-raven-p1), [RAVEN-P2](../../../../development/checklist.md#arc-raven-p2), [RAVEN-P3](../../../../development/checklist.md#arc-raven-p3), [RAVEN-P4](../../../../development/checklist.md#arc-raven-p4), [RAVEN-P5](../../../../development/checklist.md#arc-raven-p5), [RAVEN-P6](../../../../development/checklist.md#arc-raven-p6)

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

## MERLIN v0.9.0

The [release](https://github.com/mgarcia01752/merlin/releases/tag/v0.9.0) has annotated tag object `af2a67606a4ebfd523c64fa446e5ec3372502638` pointing to `9c97479672f5359fa4652335a2a6c4519fc39ba4`. The GitHub API and local objects agreed. Both [master](https://github.com/mgarcia01752/merlin/actions/runs/50543657597) and [release](https://github.com/mgarcia01752/merlin/actions/runs/50543657599) reported success at this commit. The downloaded SHA256SUMS and all six listed artifact digests matched release metadata. Only Rust source is consumed. No binary installation or independent rebuild of the publisher's artifacts was performed.

### Dependency and ownership

The [viewer](../../../../apps/viewer/Cargo.toml) retains the downstream facade and the same-revision geometry alias for PLC layout. Default viewer features are empty. IUC enables FEC and native-input, bringing upstream measurement admission and the upstream engine. Qt enables both and credential storage. Development setup fetches locked sources through [the existing helper](../../../../scripts/fetch-development-dependencies.sh). Offline simulation uses no MERLIN CLI.

The [downstream adapter](../../../../apps/viewer/src/simulation/fec/mod.rs) supplies original bytes plus bounded parser JSON. The [upstream adapter](../../../../apps/viewer/src/simulation/iuc/mod.rs) supplies binary sources and explicit configuration, association and selection. Both compile without changes to numerical code. MERLIN added profile export and common type and admission exports. Spectrum types now come from its DSP crate. No consumed function required a signature change. The runtime provenance constant changed for both result paths. RAVEN owns PNM codecs, interpretation, association and display. MERLIN owns PHY execution, RF models, FEC and recovery.

The former Git pnm 0.3.6 becomes Git pnm 0.8.8 alongside local pnm 0.8.8. They have distinct Rust identities. No nominal types cross this boundary. MERLIN's [retained provenance](https://github.com/mgarcia01752/merlin/blob/v0.9.0/third-party/raven/pnm/provenance.json) names RAVEN efb533c and its manifest adaptation. The retained and local core src Git trees both equal `1931c7264775b7b38881bf442df80054c5c75d61`. The release NOTICE still describes an older decoder. Preserve the upstream notice verbatim and use the actual manifest, source tree and component provenance for resolution. The core remains acyclic and independent. Select it by manifest path when both packages are active.

Both proposed root and Qt resolutions initially failed on the exact 1.0.145 versus 1.0.157 requirement. OFDM, OFDMA, phy-api, pnm-input and retained core require the latter. An isolated candidate and then the approved production change aligned core, CLI and Python with one serializer. Keeping the previous version blocks resolution. Separate serializers would undermine canonical output. All 11 [goldens](../../../../tests/fixtures/codec/golden.json) gave identical analysis and codec CLI bytes. With the same PNN4 input and `--stdout --rxmer-bit-loading --margin-db 1e20`, the accepted spelling changes from `1e20` to `1e+20`. Parsed numbers agree. The user authorized this difference. No schema change or fixture regeneration.

### Independent comparison

Use [compare.rs](v090/compare.rs) as main.rs in a disposable external Rust 2021 project. Add the pinned viewer manifest's merlin dependency as mandatory with native-input and downstream, local core as pnm, serde 1.0.228 with derive, serde_json 1.0.157 and optional local viewer with merlin-iuc. Define feature `adapter = ["dep:viewer"]`. Copy the root lock and dev numerical profiles, resolve once offline after caching sources, then run from the RAVEN root using the external manifest first without viewer, then with `--features adapter`. Each run emits a downstream report and two upstream entries. Compare parsed documents exactly except downstream diagnostics.elapsed_ms and upstream performance.elapsed_ms. Compare provenance strings including original plan bytes. The first trial's sorted map reordered those bytes. The final probe uses the same typed envelope field order. No numerical tolerance was needed.

Downstream uses the three PyPNM binaries, profile 0, DOCSIS 3.1, explicit supplied CE, 90,000 s profile tolerance, 1 ms observation, 300,000 ms limit, noise seed 41 and PRBS seed 32767. All 1,223,952 transmitted bits were compared and recovered across 86 clean words. The observation window covered 1,167,024 bits and 82 clean words at 1,167,024,000 bit/s. Both scopes had zero errors. Payload LDPC iteration sum was zero. NCP and PLC totals were 112 and 20.

Upstream uses the [explicit setup](../../../../tests/fixtures/synthetic/upstream-iuc/setup.json) and upstream-foundation baseline RxMER and current bank at 25 kHz. For 50 kHz set WIDE_RXMER to MERLIN's examples/measurements/upstream/rxmer/full-width-iuc-performance/50khz/synthetic-cmts-rxmer.bin. Set WIDE to a temporary RAVEN setup document using configuration and association from the parsed contents.input.document of examples/workbench/upstream/full-width-iuc-performance/50khz/iuc-13.merlin.json at the pinned release. Set simulation.retained_points to RAVEN's 4096 limit from 12288 in both runs. No pre-EQ bank for that case. Both use the supplied seed 1, native synthetic IUC selection and configured grant budget. No scheduling or pilot data is inferred from RxMER.

| kHz | IUC | Generated and compared bits | Errors | Clean / corrected / uncorrectable | Mean LDPC iterations | Reference recovered |
|---|---|---|---|---|---|---|
| 25 | 12 | 156504 | 0 | 11 / 0 / 0 | 0 | Yes |
| 25 | 13 | 77496 | 0 | 7 / 0 / 0 | 0 | Yes |
| 50 | 12 | 75392 | 2 | 4 / 0 / 2 | 100/6 | No |
| 50 | 13 | 36768 | 0 | 4 / 0 / 0 | 0 | Yes |

All completed with zero unverified bits. The nonzero BER was 2/75392. The IUC 12 decoder reached the 50-iteration limit on two words in that case. Unknown or cancelled comparisons must retain absent metrics. Existing tests separately cover equal payloads, rejected associations, runtime limits, MCE, notch and degraded conditions. MERLIN's [benchmark](https://github.com/mgarcia01752/merlin/tree/v0.9.0/docs/development/features/fec-benchmark) informs the comparison policy. Its archived revision and waterfall settings differ, so these results establish adapter parity only.

The [pre-EQ handoff](https://github.com/mgarcia01752/merlin/blob/v0.9.0/docs/development/features/raven-upstream-rxmer/raven-codex-prompt.md#pre-eq-minor-versions) identifies an upstream compatibility reader. Existing CM-OSSI I27 tables 78/77 and I13 tables 111/110 evidence and local coverage establish PNN6/7 1.0 only. No independent basis was found for treating nonzero minors as opaque. RAVEN still rejects them before simulation, even where MERLIN alone may read them. Current S2.13 and last-update S1.14 remain distinct. No version expansion or new parser task.

## Previous handoff for MERLIN v0.9.0

Checkpoint: MERLIN-V090-01
Scope: REQ-MERLIN-DS-01, REQ-MERLIN-DS-03 and REQ-DIRECTION-04. One dependency adoption with shared serializer, native desktop, codec and binding checks.
Baseline: 2e144403e3d52ef47550cef98c986b0f5dc035d8
Revision: Resolve with `git log -1 --format=%H -- docs/development/features/direction-workspaces/design.md`.
State: Accepted
Verified: Independent downstream and both upstream spacing comparisons, installed Python parity, Qt and CLI smoke.
Partial: Native hosted and installed-package checks remain outside this development milestone.
Preserved: Baseline commit and historical receipts remain available.
Validation: Full Linux gate passed. See [source-bound evidence](../../release-validation/v0.9.0/merlin-v090-01.json).
Blockers: None for local tests. Hosted and installed-package qualification remain separate.
Decisions: Positive exponent spelling approved.
Next: Use the verified local commit for stabilization. Qualify native packages separately before release.
Recovery: Check Git status, baseline ancestry, both Git package pins and receipt fingerprints. Never regenerate fixtures to remove a difference.
Commands: Run the matrix in the validation receipt, bash scripts/check-before-push.sh and the documented git-save helper.
Builds: Allowed
Tests: Allowed
Local commit: Consumed
Push: Withheld
Release: Withheld

## MERLIN v0.9.2

The verified tag object `ed3c9f2844305baaffd722c04909db5d588040fc` peels to
`6e725794e88fc99ad2f6e08e543365bffb67c58c`. Both viewer dependencies,
root and Qt resolutions, runtime provenance and the notice source now
identify that revision. The five retained legal files are unchanged.
RAVEN remains 0.9.0. Its local core and MERLIN's Git pnm 0.8.8 stay separate.

Repeat the [independent comparison](#independent-comparison) with the new
revision for the facade and both 50 kHz example sources. Use the same
configuration and association overrides. For each JSON line omit only
`elapsed_ms`, serialize with Python `json.dumps(result, sort_keys=True, separators=(',', ':'))`
and hash the UTF-8 bytes with SHA-256. The order per spacing is downstream,
IUC 12, IUC 13. All six adapter documents matched the direct calls and the
[previous digests](v090/acceptance.json). The [worked results](../../../reference/scientific-validation.md)
describe scope and limitations.

## Previous handoff for MERLIN v0.9.2

Checkpoint: MERLIN-V092-01
Scope: REQ-MERLIN-DS-01, REQ-MERLIN-DS-03 and REQ-DIRECTION-04. Local MERLIN v0.9.2 adoption.
Baseline: c942d5530232efa7b47e8758844c407e87d793b0
Revision: Resolve with `git log -1 --format=%H -- docs/development/features/direction-workspaces/design.md`.
State: Accepted
Verified: Locked graphs, four simulation suites and six normalized comparisons.
Partial: Hosted native execution and installed package qualification remain separate.
Preserved: Earlier handoff, comparison source, scientific fixtures and receipts.
Validation: [Local simulation evidence](../../release-validation/v1.0.0/merlin-v092-01.json).
Blockers: No local integration blocker. Native release evidence remains pending.
Decisions: Preserve application version and numerical behavior.
Next: Qualify the codec and native packages separately.
Recovery: Compare the two lockfiles, runtime identity and recorded inputs with the baseline before repeating validation.
Commands: Use the comparison protocol above and the commands in the receipt.
Builds: Allowed
Tests: Allowed
Local commit: Consumed
Push: Withheld
Release: Withheld

## MERLIN v1.0.1

On 2026-12-21 the [published tag](https://github.com/mgarcia01752/merlin/releases/tag/v1.0.1)
object `f318dc17338deab1fc8a0ed4c9d45f7e2409d83a` peeled to
`617098ead192319ab4b5e618242aec9b19639225`. The public facade and OFDM
geometry alias resolve to that revision in both Cargo graphs. Upstream
uses the same facade through `native-input`. No numerical code changed.

RAVEN v1.0.0 is the production compatibility baseline. The local 1.0.1
core keeps the [frozen implementation](../../release-validation/v1.0.0/pnm-freeze.json).
MERLIN's [retained source inventory](https://github.com/mgarcia01752/merlin/blob/617098ead192319ab4b5e618242aec9b19639225/third-party/raven/pnm/provenance.json)
matches all 224 upstream Git blobs at RAVEN `467eb07405204f45a10c250162337ad592cdaca0`.
The upstream NOTICE still names an earlier decoder. The
[source record](../../../../LICENSES/merlin/SOURCE.txt) clarifies that discrepancy.
The five upstream license and notice files were compared byte for byte.
The [adapter guide](../../merlin-fec.md) describes the explicit producer
contract separately from the structural import used here.

Repeat the [comparison protocol](#independent-comparison) with both the
engine and the 50 kHz example inputs from the pinned v1.0.1 tree.
Use the same normalization and row order as in the [digest procedure](#merlin-v092).
The two downstream runs and four upstream entries matched direct MERLIN
and the [v1.0.0 qualification digests](../../release-validation/qualification-2026-12-20/release-01.json).
The 50 kHz IUC 12 case retained two bit errors in 75,392 compared bits.
The checks cover adapter parity under fixed conditions, without extending
production support to development releases.

## Current handoff

Checkpoint: MERLIN-V101-01
Scope: REQ-MERLIN-DS-01, REQ-MERLIN-DS-03 and REQ-DIRECTION-04. Local MERLIN v1.0.1 adoption.
Baseline: 467eb07405204f45a10c250162337ad592cdaca0
Revision: Resolve with `git log -1 --format=%H -- docs/development/features/direction-workspaces/design.md`.
State: Accepted
Verified: Locked graphs, four simulation suites and six normalized comparisons.
Partial: Hosted native execution and installed package qualification remain separate.
Preserved: Earlier handoff, comparison source, scientific fixtures and receipts.
Validation: [Local simulation evidence](../../release-validation/v1.0.3/merlin-v101-01.json).
Blockers: No local integration blocker. Native release evidence remains pending.
Decisions: Align RAVEN and MERLIN at 1.0.1 and retain the 1.0.0 codec contract.
Next: Qualify native installers and standalone wheels on the candidate revision.
Recovery: Compare the two lockfiles, runtime identity and recorded inputs with the baseline before repeating validation.
Commands: Use the comparison protocol above and the commands in the receipt.
Builds: Allowed
Tests: Allowed
Local commit: Consumed
Push: Withheld
Release: Withheld
