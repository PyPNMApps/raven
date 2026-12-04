# Proposed RAVEN migration and scientific acceptance

Supporting design for [ARCH-MERLIN-DS](../../../development/architecture.md#arc-arch-merlin-ds).
No implementation or dependency update is authorized by this document.

## Preferred interaction

Keep the existing high-level evaluation workflow and native worker. Use the
facade for the same downstream operations; adopt richer full-loop jobs only if
their additional behavior is separately required and accepted.

1. RAVEN reads bounded binary sources once and creates canonical parser JSON.
   Original bytes, decoded bytes, hashes, roles, identities and epochs remain
   distinct. Native pickers never supply paths to MERLIN's DSP.
2. The adapter creates the existing typed `Dpd`, `RxMer` and optional
   `ChannelEstimate` using `from_decoded`. A `ProfileCapture` catalog may avoid
   repeating profile decode when tested with the current canonical JSON.
3. The application freezes selected profile IDs and declared configuration:
   DOCSIS scope, overrides/origins, observation, runtime/iteration/detail bounds,
   PRBS/noise seeds, time tolerance and effective CE/receiver policy. CE attachment
   is independent of Used/Ignored/NotUsed; MCE still requires CE in this application.
4. Preflight all selected cases before replacing the accepted workspace. Keep
   empty-selection handling and ascending independent-profile ordering. Reuse
   immutable accepted measurements/catalogs where it reduces copying; no promise
   of zero-copy is justified merely by using an Arc.
5. Ask the public geometry owner for the protected PLC neighborhood. Retain RAVEN's
   existing RxMER/profile display sources, step/gap/zoom/decimation behavior.
6. Run the public evaluation API synchronously on the existing Rust worker with
   one cooperative stop token. It must not block Qt. A batch planner can select
   the subset without inventing one universal engine request or pooling counters.
7. Project public typed results into the current compact presentation contract.
   Use typed FEC/profile getters and the proposed decoder-statistics snapshot.
   Do not serialize the entire report just to extract backend fields.
8. Keep results immutable with engine revision, accepted request/default origins,
   used source fingerprints, status, metric scope and diagnostic category/cause.
   Qt receives bounded scalars/traces; optional AI receives only the existing
   approved evidence contract. Neither recalculates simulated outcomes.

Suggested application result shape, **not a new MERLIN API or implemented type**:

```rust,ignore
struct ProfileRunResult {
    profile_id: ProfileId,
    status: RunStatus,
    fec: Option<ObservationFec>,
    performance: Option<ObservationPerformance>,
    decoder: Option<AllCompletedDecoderStatistics>,
    error: Option<RunDiagnostic>,
    provenance: AcceptedRunProvenance,
}
```

Reuse existing RAVEN/MERLIN types where practical; these conceptual names indicate
responsibilities, not a reason to build another generic DTO framework. UI enum
strings and evidence aliases remain adapter concerns. Original-byte offsets in
parser errors and typed engine categories must survive the public/display boundary.

## File-level migration plan

| File/owner | Proposed change after approval | Acceptance |
| --- | --- | --- |
| `apps/viewer/Cargo.toml` | Change optional dependency package to facade `merlin`, same repository, reviewed exact revision, `default-features = false`, feature `downstream`; retain viewer `merlin-fec` switch | Feature-off core/parser builds remain independent; enabled graph has no upstream/native-input/Qt/Python in simulation closure |
| `Cargo.lock`, `apps/qt/Cargo.lock` | Resolve approved immutable closure; preserve baseline evidence and record exact added/removed packages | Locked root and native Qt validation; no stale direct legacy engine pin elsewhere |
| `apps/viewer/src/simulation/fec/mod.rs` | Alias `merlin::downstream as engine`; retain binary/parser import boundary and error distinction; replace PLC reconstruction with accepted public geometry accessor | Required source roles, original hashes and same admitted geometry; no low-level transmission import |
| `apps/viewer/src/simulation/fec/workspace.rs` | Freeze typed settings; use report getters plus public decoder snapshot; preserve optional metrics/status, structured errors and used-source provenance | Same UI-facing fields, unchanged units/scopes and no whole-report serialization for summaries |
| `apps/viewer/src/simulation/fec/batch.rs` | Reuse accepted catalog/measurements where measured beneficial; keep checkbox subset, ascending order, independent seeds, per-profile outcomes and shared stop | No aggregate BER/FEC; unstarted rows remain explicit; input-copy/retained budgets measured |
| `apps/qt/src/profile_performance.rs` | Adapt only changed application types; retain worker ownership, busy/generation/stop semantics and bounded DTOs | Re-entry rejection, delayed stale callback, worker-spawn failure and backend destruction tests |
| Existing `OfdmProfile*`/`OfdmFecResultsDialog.qml` | No redesign. Change only if accepted DTO mapping requires it; verify dashes, errors, scopes, controls and PLC span | Native Rust registration plus focused QML/offscreen smoke, not only mocked controls |
| `apps/viewer/src/ai/evidence.rs`, `apps/viewer/src/reports/adapter.rs` | Preserve existing local numeric ownership, approved evidence schema and deterministic findings; adapt result mapping only if necessary | Exact counters/settings/source hashes, null versus zero, no network call in regression |
| `tools/development/update-merlin.py`, legal notices | Make explicit facade dependency updates safe; refresh complete applicable licensed closure at accepted revision | Dry-run/update transactions on disposable fixture repos; preserved licenses/copyrights; no automatic release |
| Existing adapter/workspace/batch tests and new scoped cases | Extend existing owners rather than duplicate them with a parallel framework | Full scenario mapping below; measured before/after evidence |
| `docs/development/merlin-fec.md`, `ofdm-profile-performance.md`, user/API guides | Remove stale “no UI yet” prose; document accepted pin/features/lifecycle/configuration and example commands | Relative links/commands agree with actual accepted code |

Canonical delivery: MERLIN-DS-UPSTREAM (separate repository acceptance), then
MERLIN-DS-ADAPT (explicit RAVEN authorization), then MERLIN-DS-VERIFY. Requirements
and statuses remain in the original [checklist](../../../development/checklist.md).
Review completion does not complete these future tasks.

## Executed review cases

Existing pinned tests: `fec_simulation` 6, `fec_workspace` 7,
`fec_profile_batch` 4; additionally `fec_summary` 4 verifies that measured
cable-modem FEC display remains a separate source domain. All **21 passed**.
The real pinned run compared **1,167,024 bits**, zero post-FEC errors, with
**86 all-completed codewords** and zero uncorrectable words. Compilation took
77 seconds; selected test suites reported 20.09 seconds combined. These are local
measurements, not expected push/CI timings.

The [disposable probe](probe.rs) runs identical source-level scenario code through
old `docsis_ofdm_fec::api` and candidate `merlin::downstream`. It imports the same
RAVEN binary parser intermediates. Synthetic RxMER changes are explicitly named
JSON originals: clean 42 dB, uniformly degraded 20 dB, and 42 dB with source
offsets 2840–3159 set to 10 dB (320 × 25 kHz = 8 MHz). No binary fixture is rewritten;
this notch is a synthetic residual envelope, not an LTE waveform reconstruction.

Both engines use DOCSIS 3.1, 1 ms observation, 60,000 ms per-case runtime,
50 iterations, 64 detailed words, PRBS 0x7fff, noise 41 and the same **90,000-second**
fixture association tolerance. Production desktop settings remain unchanged.
The fixture tolerance is explicit because the original sources have different
epochs; no timestamp or frequency grid is rewritten to force admission.

| Same case on both engines | Profile | Compared bits | Post-FEC errors | Post-FEC BER | Mean payload LDPC iterations, AllCompleted |
| --- | --- | --- | --- | --- | --- |
| Clean 42 dB, unity | 0 | 1,167,024 | 0 | 0 | 0 |
| Uniform 20 dB, unity | 0 | 1,167,024 | 83,496 | 0.07154608645580554 | 50 |
| 8 MHz/10 dB notch, unity | 3 | 1,736,304 | 0 | 0 | 2.016 |
| Captured RxMER, supplied CE correction | 0 | 1,167,024 | 0 | 0 | 0 |
| Captured RxMER, supplied CE impairment and received-only MCE | 0 | 1,167,024 | 0 | 0 | 0.011627906976744186 |

All five completed. FEC partitions, compared bits, BER, payload rate, LDPC
histograms/sums/failures and BCH failures matched **exactly in these cases**.
Zero LDPC iterations can be a valid initial accepted codeword and is preserved.
No tolerance was loosened. Host elapsed times are recorded separately and are
not an equivalence metric. These results do not prove equality for other widths,
orders, seeds, processing policies or future revisions.

Additional cases on each version:

- A 1 ms host budget with 100 ms requested observation returned RuntimeExceeded;
  no observation-window profile was invented.
- Cancellation requested after a 250 ms host delay returned Cancelled. This
  verifies cooperative active-job status, not cancellation after a guaranteed
  number of completed codewords or a maximum cancellation latency.
- Four profiles 0–3 pre-cancelled through `run_all_profiles_with_control` retained
  four distinct NotStarted entries without reports.
- Zero duration/iterations, all-missing required RxMER and a mismatched frequency
  grid rejected. Existing RAVEN tests separately verify role/identity/tolerance
  failures and ignoring attached CE without detachment.

The probe compiled the facade with downstream only and preserved the candidate
scientific source fingerprints and Git status. It took 200.558 seconds including
its final incremental build. Its disposable lock is separate from production
locks; cached registry resolution selected a target-only WASI package requiring
newer Rust, but no such package was built for Ubuntu x64. This is not Windows,
macOS, wasm or cross-target acceptance. The first probe compile had a test-only
`unwrap_err` Debug-bound error; it was corrected in the probe, not either engine.

## Required migration acceptance beyond this review

| Regression ID | Scenario and controls | Required assertions / owner | Review coverage and remaining gate |
| --- | --- | --- | --- |
| DSREG-01 | Clean, uniform degradation, narrowband notch; fixed original source/settings/seeds | Status, compared bits, FEC partitions, BER, histogram/sum/mean, failures and nullability from MERLIN | P passes five representative cases; extend actual 10ms desktop and repeatability |
| DSREG-02 | Multiple selected profiles, none selected, subset changes, per-profile failure | Independent rows/state; no pooled denominators; later outcomes retained | B subset/pre-cancel pass; execute multi-profile completion and one failed case after migration |
| DSREG-03 | No CE, ignored CE, supplied CE, MCE | Explicit unity versus measured H, used-source hashes and receiver policy; no hidden H truth in MCE | B/P admission/CE/MCE pass; execute ignored/re-enabled CE equivalence and pilot edge cases |
| DSREG-04 | MAC/channel/epoch/grid/extent mismatch, shifted first bin, 25/50kHz, missing data/control, excluded carriers | Structured rejection before replacing workspace; no interpolation/zero-fill | B/P partial coverage; isolated control/null/exclusion and all supported widths remain |
| DSREG-05 | 24/90/192MHz, supported profile constellations and physical defaults | Same admitted assignments, source coordinates, setting origins, protected neighborhood | Only192MHz reviewed execution; remaining widths/orders and direct neighborhood accessor acceptance pending |
| DSREG-06 | Zero/invalid/excessive settings, runtime timeout, pre-cancel, active cancel after completed payload, failure after work | Distinct None/zero/status; completed science retained; no fabricated success | B/P timeout/pre/active status pass; completed-word cancellation/failure with actual retained partials pending |
| DSREG-07 | Typed statistics/geometry/failure public API projections | Independent histogram/FEC invariants, AllCompleted versus ObservationWindow, known6MHz endpoints and original failure categories | Requires accepted MAPI-01/02/03 upstream evidence; no duplicate science in RAVEN |
| DSREG-08 | Worker lifecycle, repeated run, invalidation, close, destruction, stale generation and spawn failure | Qt remains responsive; actual acknowledgement before stopped; immutable accepted result | Source-reviewed only here; native Rust/QML smoke acceptance pending |
| DSREG-09 | Native chart/reference/report/AI evidence | Same bounded source overlay/PLC interval; exact copied values/settings/hash provenance; unavailable metrics stay unavailable | B evidence/trace cases pass; native integration/report regressions pending; no live AI requests |
| DSREG-10 | Feature-off/offline and downstream facade dependency graph | No Qt/Python/upstream/native binary decoder in core consumer closure; locked builds use exact selected revision | Probe downstream-only compiles; final production locks/builds/license closure pending |
| DSREG-11 | Future Python exposure | Same public Rust validation, units, optionality, status and numbers; input/result lifetime and interpreter lock behavior | RAVEN has no simulation binding; deferred implementation, paired MERLIN additions tested upstream |
| DSREG-12 | Runtime/memory and native platforms | Separate compile/run timings, cancellation latency, source copies, retained/peak memory,16-profile total budget and native test results | Local bounded timing only; memory/Windows/macOS/installed gates pending |

For each changed number classify the cause as mapping, explicit configuration,
algorithm, random seed, measurement interpretation, corrected legacy behavior or
unresolved discrepancy. Retain both raw summaries and resolved requests. Exact
count equality is useful for unchanged deterministic science, but not a universal
requirement after a justified algorithm change. Floating tolerances must follow
the owner’s independent math evidence and declared units; do not enlarge them to
hide failures. Unresolved changes block migration acceptance.

## Reproduce the review probe

Use the existing registered candidate checkout and cached production pin. No
fetch/install/clone is performed; missing cache/env state fails explicitly.

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
python3 docs/development/merlin-downstream-review/run_probe.py
```

Outputs and standalone manifest/lock stay under ignored
`local/merlin-downstream-review/`; compilation uses RAVEN's target directory and
bounded debug profiles. The runner reads MERLIN but writes neither its source
nor its lockfile. Source selection and registry-lock hashes in the evidence make
this review reproducible without changing the production dependency.

Do not call the MERLIN update helper, bypass checks, publish a release or remove
the current integration as part of reproducing this assessment.
