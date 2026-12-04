# MERLIN follow-up task: complete the downstream facade boundary

This is a copyable implementation prompt for a **separate MERLIN session**.
RAVEN must not edit MERLIN. The RAVEN v0.6.0 migration remains separate and uses merlin::downstream with
one same-package public PLC geometry reference. The statistical/failure
projections are refinements; the geometry accessor removes that last exception.

## Execution request

Work only in the MERLIN repository. Inspect its current checkout, AGENTS.md,
public-api/development/testing skills and original canonical ARC before editing.
Preserve unrelated work and all existing accepted scientific evidence.

Baseline release: v0.6.0, annotated tag object
`b3e11c8aec988b000ea9d574f9c3a5a7dfaec7c9`, underlying commit
`d01235446557061d7587243eaab303aad099fa88`.
Verify current source before implementing; do not assume an accessor is missing
if another session has added it since this baseline.

Implement the three additive public operations specified below through existing
numerical and diagnostic owners. They allow RAVEN to use only
`merlin::downstream` without lower-level geometry reconstruction or backend JSON
field extraction. No RAVEN, Qt or Python runtime dependency belongs in the engine.
Do not add a second simulator, parser, error hierarchy or calculation.

Keep old imports, types, fields, serialized reports and saved-workbench behavior.
Update the original MERLIN ARC, public operation matrix, Rust/Python documentation
and actual paired tests/evidence. Do not replace historical completed records.
Use current MERLIN task/requirement IDs; the MAPI labels below are consumer
proposal labels, not canonical upstream IDs.

Acceptance includes a standalone facade consumer built with default features
**disabled** and only `downstream` enabled. It must retrieve the protected PLC
neighborhood, scoped decoder statistics and recorded failure details through
public APIs without enabling upstream/native-input or importing backend modules.

Use the existing deterministic clean/degraded/notch/CE/MCE cases and actual
complete/partial/cancelled/failed outcomes. Scientific results must not change
merely from adding read-only projections. Verify None versus zero, histogram
bin zero, independent scopes, original diagnostic codes and immutable result
ownership. Python wraps the same Rust operations; it must not calculate values.

Do not move or overwrite the public v0.6.0 tag or release. Prepare a follow-up
version/immutable revision and report its exact commit plus validation. Commit,
push, tagging and publication require the authorization applicable in that
MERLIN session; this prompt itself does not authorize a release or push.

Required handoff back to RAVEN: exact accepted Rust signatures and public paths,
immutable commit/release identity, feature-isolation results, scientific and
Rust/Python test counts, compatibility notes and any remaining gaps. RAVEN will
select that new version in a separate dependency-update task; do not silently
change RAVEN's current v0.6.0 target.

## Concrete implementation specifications

The following preserved proposal was written against the earlier reviewed
source. All three gaps were rechecked against immutable v0.6.0 on 2026-12-04:
`PerformanceReport::diagnostics()` still returns the backend report; the protected
PLC neighborhood is still available only on `transmission::layout::CarrierLayout`;
`PerformanceReport::construction_error` remains private with no typed getter.
Treat suggested names as proposals and reuse the current upstream naming/types.

## Scope and existing upstream authority

Preserve the public `merlin::downstream` facade and the independent OFDM engine.
Add small immutable projections over existing owners. No new parser, scientific
formula, LDPC/BCH, PLC placement, universal job controller or RAVEN dependency.

MERLIN's existing canonical references (repository-relative, inspect there):

| Canonical owner | Existing references to extend |
| --- | --- |
| Architecture | `docs/architecture.md#unified-rust-python-and-cli-apis`, `#api-rust-01-basic-rust-api-and-optional-native-adapters`, `#api-ocd-01-captured-profile-bandwidth-resolution` |
| Compatibility requirements | `docs/requirements.md`: REQ-DS-API-01, REQ-COM-API-07, REQ-COM-API-08, REQ-COM-API-09 |
| Scientific requirements | REQ-DS-PHY-01, REQ-DS-FEC-01, REQ-DS-RUN-01; preserve their existing owners and evidence |
| Delivery/checklist | `docs/development/checklist.md`: INT-API-MAP-01, INT-RUST-01, INT-PY-01; UIU-API-01/02 identify existing physical/result public operations |
| Detailed contracts | `docs/development/features/high-level-api/{namespace-design,compatibility-matrix}.md` and its existing operation matrix/evidence |

These are current source references, not authorization to reopen or overwrite
accepted upstream tasks. The MERLIN integration lead should create scoped
follow-up IDs, preserve completed evidence and link back to these requirements.
RAVEN's MAPI labels below are proposal labels, **not newly assigned MERLIN ARC IDs**.

## MAPI-01 — Public scoped decoder statistics

Priority: **P1, required for preferred typed-result migration.**

### Existing source and behavior

`crates/ofdm/src/api/reports.rs` exposes typed FEC, source comparison, status,
elapsed time and sources. `PerformanceReport::diagnostics()` borrows the existing
backend `simulation::channel::ChannelJobResult`. Serialized diagnostics contain
`summary.payload_mean_ldpc_iterations`, `payload_ldpc_iteration_sum`, the
iteration histogram, failures and NCP/PLC totals. `FullLoopResult::report()`
re-exports the same backend report through an alias. The numerical owner is
`crates/ofdm/src/simulation/channel/results.rs` and its existing accumulation path.

RAVEN's current `Session::run` serializes the full report to access these fields.
It needs payload mean/sum/histogram/failure counts, BCH failures, and NCP/PLC
iteration totals, all in **AllCompleted** scope. It must distinguish an absent
engine result from an actual executed result with zero completed decodes.

The values exist, but consuming backend struct fields or string-named JSON
diagnostics is unnecessary coupling for a high-level downstream report consumer.
Do not make RAVEN recalculate means, histograms or corrected/uncorrectable classes.

### Suggested additive contract

Names/signatures below are proposed, not existing symbols. Reuse existing
quantity types where their semantics fit; avoid new wrappers for every integer.

```rust,ignore
#[non_exhaustive]
pub struct DecoderStatistics {
    pub scope: MetricScope, // AllCompleted
    pub payload_codewords: CodewordCount,
    pub payload_mean_ldpc_iterations: Option<f64>,
    pub payload_ldpc_iteration_sum: u64,
    pub payload_ldpc_iterations: Vec<u64>, // index = exact iteration count
    pub payload_ldpc_failures: CodewordCount,
    pub payload_bch_failures: CodewordCount,
    pub ncp_ldpc_iterations: u64,
    pub plc_ldpc_iterations: u64,
}

impl PerformanceReport {
    pub fn decoder_statistics(&self) -> Option<DecoderStatistics>;
}
// Expose the same owner projection on FullLoopResult if adding a paired accessor;
// do not implement a second summary or change FullLoopReport's existing alias.
```

Semantics: `None` only when no actual backend job exists. A job with no payload
decodes returns an empty/zero snapshot with optional mean None. Preserve the
owner's legitimate zero-iteration successful codewords and histogram bin zero;
an iteration count of zero is not automatically missing or failure. Means/counts
must be copied from the existing summary; no source-bit truth becomes decoder
input. Expose the scope explicitly and document control totals as iterations,
not payload codeword counts. Keep bounded histogram size and ownership clear.

### Compatibility and acceptance

- Additive Rust export, with existing report getters, diagnostics, JSON fields,
  schema versions and old imports preserved. Keep the facade a re-export layer.
- Add paired Python access using the same Rust projection; do not add Python
  arithmetic or a desktop Python dependency. Update exact operation mapping.
- Independent assertions: completed payload FEC partition equals total; histogram
  sum equals completed payload codewords; weighted histogram equals recorded
  iteration sum; nonempty mean agrees within a declared arithmetic tolerance;
  zero payloads imply mean None; successful zero-iteration bin survives.
- Validate complete/noisy/uncorrectable, cancelled after work, runtime partial,
  not-started and construction-failed outcomes. Do not force partials to zero or
  conflate all-completed counts with observation-window counts.
- Projection must leave existing FEC, BER, retained detail and scientific state
  unchanged; no simulation reruns or full JSON serialization. Native Python
  results match the same immutable Rust snapshot after controller disposal.
- Reference the accepted RAVEN [probe outcomes](outcomes.json) as consumer needs,
  not independent implementation truth. Run the owning MERLIN scientific tests.

Dependency: RAVEN MERLIN-DS-ADAPT can move result mapping only after this contract
or an explicitly approved equivalent public projection is accepted upstream.

## MAPI-02 — Authoritative protected PLC neighborhood

Priority: **P1, required to remove lower-level geometry reconstruction.**

### Existing source and behavior

`crates/ofdm/src/transmission/layout/physical.rs` owns
`CarrierLayout::plc_neighborhood_hz()`, the half-open **6 MHz** physical interval.
It derives guard extent using the accepted PLC bins and numerology and checks
frequency underflow/overflow. That method is already the scientific owner.

`crates/ofdm/src/api/physical.rs` exposes configured physical-role inspection;
`PhysicalLayoutView` includes `plc_first_bin`/`plc_end_exclusive` and per-carrier
coordinates. Those bins represent the PLC itself, **not** its protected 6 MHz
neighborhood. No accessor in the reviewed high-level configuration returns the
existing neighborhood. RAVEN's current adapter rebuilds lower-level transmission
and layout objects only to call the correct owner method. The facade does not
re-export the old top-level `transmission` namespace.

### Suggested additive contract

Expose the accepted geometry, preferably on the existing resolved configuration:

```rust,ignore
#[non_exhaustive]
pub struct ProtectedPlcNeighborhood {
    pub start_hz: FrequencyHz,
    pub end_hz_exclusive: FrequencyHz,
}
impl ResolvedConfiguration {
    pub fn protected_plc_neighborhood(&self)
        -> ApiResult<ProtectedPlcNeighborhood>;
}
```

An equivalent extension to the existing physical-view model is acceptable if it
works for RAVEN's existing `Simulation::ocd()?.configuration()` flow without
reconstructing lower-level settings. Forward the current layout owner; do not
copy its six-megahertz/guard formula into an API helper or consumer. Do not add a
RAVEN-specific color, pixel, theme or viewport property.

### Compatibility and acceptance

- Preserve existing layout fields and old lower-level method. Additive export
  and Python accessor with identical Hz and half-open end semantics.
- Known geometry assertions at both 25/50 kHz spacing and shifted zero/first-bin
  grids: the declared interval is exactly 6,000,000 Hz and contains the PLC bins.
  Test endpoints independently, not only by comparing a getter with itself.
- Preserve layout admission errors, bounds and overflow categories. No guessed
  PLC position when captured roles/layout cannot be admitted.
- Getter is passive, bounded, immutable and does not run or alter simulation.
  RAVEN shading retains its existing absolute-Hz span after facade adoption.
- Record ARC, operation matrix and Rust/Python evidence through existing owners.

Dependency: RAVEN MERLIN-DS-ADAPT must not substitute PLC-bin shading or duplicate
guard calculations if this accessor is unavailable.

## MAPI-03 — Typed recorded failure detail

Priority: **P1, required to remove report-JSON error extraction.**

Existing source: `crates/ofdm/src/api/reports.rs`, `PerformanceReport::new` stores
the original `ApiError` in private `construction_error` when job construction
fails. `diagnostics()` is then None. For an actual failed job, the engine retains
its original `SimulationError` in `ChannelJobResult::error`. The current RAVEN
workspace extracts both through serialized report fields.

Stable preflight `ApiError` getters already exist, but there is no typed public
getter for the recorded construction cause. RAVEN must preserve meaningful
per-profile errors even when no numerical report can be constructed. Requiring a
consumer to serialize the whole report to retrieve that cause is a public-API
usability gap, distinct from RAVEN's own flattening of preflight diagnostics.

Suggested additive signature (proposed, not implemented):

```rust,ignore
impl PerformanceReport {
    pub fn failure(&self) -> Option<ApiError>;
}
```

Forward the recorded construction `ApiError`, or adapt an existing execution
`SimulationError` through the unchanged typed `ApiError::from` conversion. Keep
category, original engine code and message. Do not synthesize an error simply
because status is Cancelled or RuntimeExceeded; only expose a cause actually
recorded by the owner. Returning an owned small diagnostic avoids result-lifetime
and temporary-conversion problems. An equivalent borrowed typed failure view is
acceptable if it preserves both source kinds without another error hierarchy.

Acceptance: construction-failed results expose the original category/cause even
with diagnostics absent; failures after completed work preserve partial counters
and original engine code; successful/no-recorded-cause reports return None.
Reading the diagnostic never throws away the result, reruns a job or converts
status into an exception. Existing serialized fields/schema and diagnostics API
remain compatible. Expose the same data semantics to Python without parsing
Display text or raising merely because a failed report is inspected. Extend the
existing upstream API/operation/ARC owners listed above and add focused tests.

Dependency: accepted typed-result migration needs this accessor or an explicitly
approved equivalent public error projection, not another JSON workaround.

## Explicitly unnecessary changes

No new “RAVEN run” endpoint or monolithic all-purpose request is proposed.
Existing `Simulation` already supports selected profiles, preflight, execution,
cooperative cancellation, partial states and owned FEC/BER reports.
`FullLoopRequest`/`FullLoopControl` already supply richer progress/pause when a
separately approved workflow needs them. No callback framework, provider support,
parser port, FEC port or universal downstream/upstream result schema is justified.

Pre-FEC BER would require a separate reference-plane/denominator design if
requested later. It is not reconstructed from RxMER/LDPC counts. The declared
decoder producer allowlist also stays unchanged until separately specified and
tested; do not merely add RAVEN's version string as a workaround.
