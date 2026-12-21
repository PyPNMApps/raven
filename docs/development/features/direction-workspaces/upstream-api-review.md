# Upstream simulation API review

[Direction design](design.md) owns this review; original
[RAVEN-P4](../../../../development/checklist.md#arc-raven-p4) owns acceptance.

For the current dependency and regression results see the [v0.9.2 comparison](design.md#merlin-v092). The instructions below preserve the original API review.

## Reviewed revision

Use the already-approved MERLIN v0.6.0 revision
`d01235446557061d7587243eaab303aad099fa88`. Review immutable Git objects and the
matching Cargo source, rather than the newer mutable local checkout. No dependency
upgrade or MERLIN modification is needed for the following public surface.

| Responsibility | Reviewed public owner | RAVEN boundary |
| --- | --- | --- |
| Channel and IUC inventory | `merlin::upstream::{ConfigurationDocument, BasicOfdmaConfiguration}` | Admit explicit user configuration; never infer IUC assignment from RxMER |
| Per-IUC selection | `ConfigurationDocument::with_synthetic_transmit_iuc` | Explicit synthetic schedule; refuse absent profiles/captured MAP modes |
| Original observations | `merlin::upstream::inputs::{RxmerCapture, PreEqCapture, MeasuredExperiment}` | Preserve native bytes and explicit association; no replacement parser or Q-format conversion |
| CM/CCAP/RPD/interface/time/grid association | `CaptureAssociation`, `MeasuredExperiment::admit` | Require external CCAP-ifIndex/CM-channel/CMTS mapping, time bounds and adapter interpretation evidence |
| Runtime/work/retention limits | `ExperimentOptions`, configuration admission | Apply finite application ceilings in addition to native validation |
| Execution and cancellation | `Simulation::{configure_measured, run_with_control}`, `RunControl` | Worker-owned sessions, cooperative cancellation and stale-result guards |
| BER and coverage | `BatchReport`, `verification()` | Preserve compared/generated/unverified scopes and null BER with no compared bits |
| LDPC and per-IUC outcomes | `iuc_performance`, `IucFecStatistics` | Retain actual iterations, clean/corrected/uncorrectable/fill outcomes; do not fabricate BCH counters |
| Provenance and export | Native `BatchReport` / `iuc_performance`, `measurement_provenance_json` | Retain heavy native reports locally; export full-carrier performance/settings/provenance through existing bounded no-clobber output |

These are source-confirmed capabilities, not a claim that RAVEN integration has
executed successfully. Runtime acceptance requires its own tests and receipt.

## Input semantics

RxMER does not supply a UCD, modulation assignment, MAP schedule or CMTS MAC.
RAVEN requires a separate explicit setup using MERLIN's canonical configuration
and association types. This setup is configuration for a simulation, not a
claim that those settings were captured from the modem. The accompanying demo
must declare its synthetic assignments and retain its source manifest.

The probe's raw PreEq byte is retained by RAVEN; its general Boolean/measurement
plane interpretation remains unverified. MERLIN's measured adapter requires an
explicit MS-octet-first / Boolean 0/1 interpretation evidence statement and validates
that profile. A setup author must supply that association evidence; RAVEN cannot
infer it from a filename, FQDN or raw flag. Optional current Pre-EQ must match
the configured CM, CMTS MAC, upstream channel, time and physical grid. Last-update
is not substituted for the initial applied bank. No source padding/interpolation
or silent association relaxation is permitted.

Synthetic IUC comparisons use independent engine sessions with identical explicit
source/settings. Cancellation preserves actual completed observations; later
cases remain not started. Native execution scope and failure are independent of
zero post-FEC errors. Upstream outcomes remain separate from downstream FEC/AI
evidence; local Reports does not enable a provider request.

## Implementation owners

The optional adapter belongs under `apps/viewer/src/simulation/iuc/`, outside PNM
analysis. Qt has a dedicated adapter and `qml/upstream/iuc-performance/` workspace.
Reuse native file loading, chart/range projection, report rendering, no-clobber
export, worker conventions and cancellation. Do not copy downstream simulation
or create universal physical settings/results. The legacy migration remains P7.

The optional `merlin-iuc` feature enables the existing pinned native-input and
upstream libraries; `merlin-fec` remains the supported downstream-only feature.
This brings MERLIN's preserved Git PNM 0.3.6 decoder into the lockfiles alongside
RAVEN's path PNM 0.7.2. Rust imports still resolve their declared owner. Maintained
core Cargo commands select `--manifest-path crates/core/Cargo.toml` explicitly;
unqualified `-p pnm` is ambiguous. The version helper preserves the foreign Git
version and updates qualified local dependency selectors during later version
changes. This milestone does not bump any project or dependency version.

The view sends only bounded names, probe points and scalar per-IUC summaries to
QML. Full native reports stay in Rust. Export includes all original FFT-bin IUC
performance, iteration histograms and measured provenance; internal per-word LLR
and waveform histories are outside the export. There is no new Python simulation
adapter or provider request. The standalone Python PNM package remains independent
of the viewer and MERLIN, with its existing file-layer regression obligations.
