# MERLIN v0.6.0 downstream integration

Date: 2026-12-04. Canonical owner:
[ARCH-MERLIN-DS](../../../development/architecture.md#arc-arch-merlin-ds),
[REQ-MERLIN-DS-02/03](../../../development/requirements.md#arc-req-merlin-ds-02),
[MERLIN-DS-ADAPT](../../../development/checklist.md#arc-merlin-ds-adapt) and
[MERLIN-DS-VERIFY](../../../development/checklist.md#arc-merlin-ds-verify).
The [earlier review](../merlin-downstream-review/README.md) remains preserved as
historical source/evidence. This document elaborates the original ARC, not a new baseline.

## Dependency decision

| Item | Verified source |
| --- | --- |
| Previous engine | `docsis-ofdm-fec` v0.4.0, `096d5a476194d4f2e016863d723b225257bb6037` |
| New release | MERLIN v0.6.0 |
| Annotated tag object | `b3e11c8aec988b000ea9d574f9c3a5a7dfaec7c9` |
| Peeled immutable commit | `d01235446557061d7587243eaab303aad099fa88` |
| Source verification | Local immutable tag source and GitHub tag/ref objects agree; no release tag is moved |
| Application package | `merlin`, default features disabled, only `downstream` enabled |
| Public domain | `merlin::downstream` for imports, inputs, configuration, execution, cancellation and reports |
| Geometry exception | `merlin-geometry` aliases `docsis-ofdm-fec` at the identical revision with default features disabled; only the existing public PLC layout method uses it |
| Product version | RAVEN remains 0.6.1; this is a dependency migration, not a RAVEN release |

MERLIN's new domains are `merlin::downstream`, `merlin::upstream` and
`merlin::common`. The DS domain re-exports existing downstream types; it does not
rename `Simulation`, `Dpd`, `RxMer`, `ChannelEstimate`, `RunControl` or
`PerformanceReport`. The release's `crates/merlin/src/lib.rs` and
`crates/ofdm/src/api/mod.rs` were inspected, including their transitive public
exports and the alternative full-loop interfaces.

RAVEN uses the preferred organized DS domain. The same-package geometry alias
is necessary to preserve **protected 6 MHz PLC shading**: the facade's physical
view returns the PLC bins, which are a different interval. It does not expose
`CarrierLayout::plc_neighborhood_hz()`. The alias selects the engine that the
facade already uses; Cargo compiles one OFDM engine, not two. No upstream PHY,
native PNM input package, Python or MERLIN Qt component is selected.

An initial direct-package alternative was reconsidered after the user's domain
guidance. The final boundary uses the facade for simulation and confines the
existing public geometry call to one method. There is no copied guard formula,
decoder, FEC calculation or second PNM parser. The
[MERLIN follow-up prompt](merlin-follow-up-prompt.md) requests the small public
accessor needed to remove this exception, plus scalar-statistics/failure refinements.
Those changes require another immutable MERLIN release; v0.6.0 stays unchanged.

```mermaid
flowchart LR
    INPUT[RAVEN binary parser and original captures] --> ADAPTER[RAVEN FEC adapter]
    SETTINGS[Explicit settings and selected profiles] --> ADAPTER
    ADAPTER --> DS[merlin::downstream]
    DS --> ENGINE[Single downstream OFDM engine]
    ENGINE --> SHARED[Shared API / DSP / FEC owners]
    ADAPTER --> PLC[Existing public PLC layout method]
    PLC --> ENGINE
    DS --> RESULT[Owned scoped reports]
    RESULT --> DTO[Typed RAVEN projection]
    DTO --> QT[Existing Qt worker and presentation]
    DTO --> AI[Existing local report and approved AI evidence]
```

## Compatibility assessment and actual changes

| Capability | v0.6.0 API / disposition | RAVEN implementation |
| --- | --- | --- |
| Binary PNM inputs and canonical JSON | Directly compatible `from_decoded` | RAVEN keeps decoding, original bytes/hash/epoch and structural import with no false producer declaration |
| Profile import, IDs and selection | Directly compatible `Dpd`, `Simulation` | Existing checkbox subset, ascending independent sessions and 16-profile limit preserved |
| Exact frequency identity and missing samples | Directly compatible typed inputs/preparation | No resampling, index-only alignment, zero filling or timestamp rewriting |
| Optional/ignored CE and MCE | Directly compatible explicit channel/receiver policies | Unity versus supplied H remains explicit; ignored originals stay attached; received-only MCE still requires CE in this application |
| Geometry and defaults | Existing resolved configuration | Keep admitted bandwidth, CP/RP/depth and their origins; single public PLC geometry exception above |
| Workload and seeds | Existing EvaluationOptions and RunLimits | Desktop10ms, runtime300s/profile,50 iterations,64 detailed words,noise41/PRBS0x7fff unchanged |
| Complete/partial/cancelled execution | Existing synchronous evaluation API and common cancellation token | Same worker/generation/busy lifecycle; no UI redesign or progress invented |
| FEC/post-FEC BER | Typed public report getters | Clone only small FEC/profile summaries into a typed result; retain ObservationWindow scope and None versus zero |
| LDPC/BCH/NCP/PLC statistics | Public `PerformanceReport::diagnostics()` typed engine summary | Copy actual mean/sum/histogram/failures and control totals; no statistics recalculation or field-name lookup through JSON |
| Construction and execution failures | Typed engine error plus public versioned failure snapshot | Keep execution code/message from typed report. The private construction cause still uses schema1 export on that exceptional path only |
| Preflight errors | Public typed ApiError category | Preserve category and original capture field/offset instead of flattening everything to ProfilePerformance |
| Result provenance and AI | Existing engine-owned reports plus accepted source/settings evidence | Preserve current numerical ownership, engine revision, used-source hashes, scopes and approval rules; no provider work |
| Pre-FEC BER, new byte-based workload, pause/progress UI | Deferred | Not invented from RxMER, post-FEC counters or LDPC iterations; full-loop API is a different workflow with different defaults |
| Python | No RAVEN simulation binding exists | Existing decoder extension remains independent; MERLIN wheels are not installed and Python is not a desktop runtime |

Files changed: existing `apps/viewer/src/simulation/fec/` owners plus a focused
`results.rs` projection; viewer dependency/features; both production locks;
existing update helper/tests; legal snapshots; current adapter/workspace guides;
and original canonical ARC. Qt/QML code, engine source, parser implementations,
fixture bytes and product/version identity stay unchanged.

`ProfileRunResult` retains existing FEC/profile/LDPC JSON names for Qt and AI.
NotStarted explicitly serializes absent metrics as null; consumers already treat
missing and null as unavailable. Ordinary executed runs never serialize complete
captures/reports merely to retrieve statistics. Actual zero-iteration successful
decodes remain zero, including histogram bin zero. Construction failure is the
documented bounded-execution compatibility exception; its original recorded cause
is preserved without parsing Display text or inventing an error from status.

The updater migrates a legacy manifest to the facade, keeps the geometry revision
equal, updates both locks and the runtime revision atomically, and refreshes exact
upstream notices. Unknown package/PHY-feature substitutions reject. Failed Cargo
resolution restores all prior files. Its temporary bare Git data stays under
RAVEN `local/dependency-updates/`; no other project or system setup is modified.

## Scientific evidence

[Executed validation](validation.json) records commands, outcomes, source hashes
and limitations. [Old/new outcomes](outcomes.json) retain the numerical summaries.
The original21 pinned tests were rerun before changing the dependency.

The same disposable source-level probe ran through the old API and immutable
v0.6.0 facade. Nine scenario records matched exactly excluding host elapsed time;
five are complete scientific cases. The RAVEN binary adapter regression separately
asserts fixed expectations taken from the old revision, not values generated from
the new implementation.

| Case | Profile | Compared bits | Post-FEC bit errors | All-completed codewords | Corrected | LDPC iteration sum |
| --- | --- | --- | --- | --- | --- | --- |
| Synthetic flat42dB, unity | 0 | 1,167,024 | 0 | 86 | 0 | 0 |
| Synthetic uniform20dB, unity | 0 | 1,167,024 | 83,496 | 86 | 0 | 4,300 |
| Synthetic8MHz/10dB notch in42dB, unity | 3 | 1,736,304 | 0 | 125 | 125 | 252 |
| Captured RxMER/supplied CE correction | 0 | 1,167,024 | 0 | 86 | 0 | 0 |
| Captured RxMER/supplied CE impairment/received-only MCE | 0 | 1,167,024 | 0 | 86 | 1 | 1 |

Controls match: DOCSIS3.1,1ms observation for the bounded regression,
PRBS0x7fff/noise41,50 iterations and explicit90,000-second fixture association
tolerance. Synthetic binary samples are changed **in memory only**, retaining
all header/grid fields. The notch covers source offsets2840–3159 at25kHz;
it is a residual envelope, not an LTE waveform. No test expectation or numerical
tolerance is relaxed. Runtime limits and timed cancellation remain host-dependent
tests with explicit scope, not a promised maximum cancellation latency.

Additional tests cover zero/invalid settings, missing required carriers, malformed
roles/identity/grid, optional and ignored CE, profile subsets, NotStarted and
runtime-partial metrics, histogram/FEC partitions, original source exports,
structured capture locations and strict AI-evidence scope. Native smoke uses the
actual registered Qt worker, files, renderer, selected profiles and real FEC run.

## Acceptance boundaries

Executed local gates: 269 MERLIN-enabled workspace tests, 248 feature-disabled
workspace tests, 204 QML tests and 6 native Qt Rust tests; root/Qt formatting and
Clippy with warnings denied; locked metadata/feature isolation; 90 script tests
(including the 5 updater cases rerun after final helper changes), 35 CI tooling,
62 release-helper,28 Git-helper and 23 focused ARC cases. There were no skipped
Rust/QML tests. Earlier intermediate compile errors are recorded in the evidence;
the final gates passed.

Native smoke passed four-profile MCE with locked offline AI, ignored CE in both
themes, and a full unity-channel run for profiles0 and3. The latter compared
11,954,880 and17,818,464 observation bits with zero post-FEC errors; independent
scoped FEC/LDPC rows and AI evidence remained valid. The dark results frame was
also visually inspected. No provider API request or real credential was used.

The final debug executable is 40,232,064 bytes; a separate local copy with debug
sections stripped is 40,185,736 bytes. These are executable measurements, **not
installer size**. The geometry alias introduces no additional compiled engine
or external shared runtime. The 75,000,000-byte native-distributable gate remains
part of release packaging; this task does not build/publish a new MSI/DMG/DEB or
claim installed-package/native-platform acceptance. New source owners are
Apache-2.0; fec-codec retains its combined Apache-2.0 AND MIT expression, preserved
AFF3CT attribution and QAM resource notices. Both locks and legal source record
identify the same release commit.

Local Ubuntu x64 Rust, Qt/QML, native application smoke, feature isolation and
licensing/size inspection are recorded separately in the validation evidence.
Passing closed-loop fixtures does not establish field interoperability or every
width/order/seed. Windows/macOS runtime and installed lifecycle checks are not
claimed here. No provider request, credential change, system installation,
push, tag, merge or release publication is part of this task.

The optional MERLIN API refinements remain under
[MERLIN-DS-UPSTREAM](../../../development/checklist.md#arc-merlin-ds-upstream).
They are explicitly separate from accepting the v0.6.0 integration and cannot be
implemented by moving scientific code into RAVEN.
