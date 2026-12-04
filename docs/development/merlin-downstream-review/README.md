# MERLIN downstream API integration review

Review date: 2026-12-02. Scope: RAVEN OFDM Profile Performance only.
This is an architectural assessment and validation record, **not migration
approval or a dependency update**. MERLIN is read-only throughout this work.

Canonical ownership: [ARCH-MERLIN-DS](../../../development/architecture.md#arc-arch-merlin-ds),
[REQ-MERLIN-DS-01](../../../development/requirements.md#arc-req-merlin-ds-01),
[MERLIN-DS-REVIEW](../../../development/checklist.md#arc-merlin-ds-review).
The original ARC remains authoritative; this folder elaborates its records.

## Assessment

**HYBRID — MERLIN CHANGES AND RAVEN ADAPTATIONS REQUIRED.**

The revised backend is suitable as the scientific owner. The new `merlin`
package is a thin facade: `merlin::downstream` re-exports the existing downstream
API, rather than replacing it with a universal upstream/downstream controller.
RAVEN's existing simulation operations still have public counterparts. A new
simulator, parser, FEC implementation or Qt orchestration framework is unnecessary.

Three narrow additions should precede the preferred migration:

1. A public, scoped decoder-statistics projection. RAVEN currently reads LDPC
   values by serialized backend field names. The revised API still exposes those
   values through a backend `ChannelJobResult`, rather than a dedicated public
   report contract. A typed snapshot should forward the existing numerical owner.
2. A public accessor for the authoritative **protected 6 MHz PLC neighborhood**.
   The public physical view identifies the PLC bins, which are a different span.
   RAVEN currently reconstructs `TransmissionSettings` and `CarrierLayout` to call
   the owner's neighborhood method. Do not reproduce its guard calculation in
   RAVEN or shrink the shading to the PLC bins during facade adoption.
3. Typed access to recorded construction/execution failures. A construction
   failure's `ApiError` is private inside `PerformanceReport` and available only
   through serialization; `diagnostics()` is absent for that case. Preserve the
   cause without requiring RAVEN to parse a full report or display text.

These are public-boundary gaps, not evidence of missing science. See the
[MERLIN API Change Proposal](merlin-api-change-proposal.md). RAVEN also needs
typed result adaptation, retained errors/provenance and a reviewed source pin.
The [matrix](compatibility-matrix.md) assigns each capability separately.

No production Rust/QML, Cargo manifest/lock, credential, provider or release
behavior changes in this review. Disposable probes are validation tools only.

## Exact dependency baselines

| Item | Observed value | Meaning |
| --- | --- | --- |
| RAVEN branch/base | `master`, `93dc9ba` | Clean at review start; full SHA in evidence. Root package version 0.6.1. |
| Production dependency | Cargo alias `merlin`, package `docsis-ofdm-fec` | Optional `viewer/merlin-fec`; engine feature `high-level-api`. |
| Production Git pin | `096d5a476194d4f2e016863d723b225257bb6037` | v0.4.0-era downstream API. Both root and standalone Qt locks retain this pin. |
| Qt dependency | `viewer` with `merlin-fec`, `credential-store` | Native desktop already enables real simulation. Core/Python parser packages do not. |
| Accessible candidate | `master`, `353f597f151198d8e87dac23a9b636de76d848c7` | Local HEAD and local `origin/master` agree. This review does not refresh or certify remote refs. |
| Candidate package version | 0.5.1 | `merlin` facade, `docsis-ofdm-fec`, shared API/DSP/FEC leaves. |
| Nearest tagged release | `v0.5.1`, `31a67e63f79fa5fe4db489cddd3b5fe897672ff0` | Earlier than reviewed HEAD. A tag label/version is insufficient to select the integration target. |
| Intended public entry | package `merlin`, `default-features = false`, feature `downstream` | Confirmed by MERLIN's architecture, public-API skill and namespace design. |
| Intended production revision | **Not selected** | Choose a reviewed immutable commit after accepted upstream additions and RAVEN regression. No automatic “latest” adoption. |

Discovery followed RAVEN's manifest, lockfiles, fetch script and adapter guide.
The pinned source was already available in its project-local Cargo Git cache;
the current checkout was located through the existing `MERLIN_PROJECT_ROOT`
registration. No additional clone, toolchain, wheel or system package was installed.

The candidate checkout was dirty at entry. Pending changes concern upstream Qt,
upstream configuration/admission, examples, tests and canonical documentation.
The downstream facade, OFDM, shared API/DSP and codec sources used by the probe
were not among its dirty paths. [Evidence](validation.json) records exact state,
source fingerprints and the qualification: tests exercised the accessible source
tree, not an assertion that every file in that tree equaled HEAD. No MERLIN files
were edited. Local source snapshots remain under ignored `local/`.

## Architecture and dependency direction

```mermaid
flowchart TD
    PNM[RAVEN core PNM decoder] --> INPUT[RAVEN immutable capture snapshots]
    INPUT --> ADAPT[RAVEN input validation and adapter]
    SETTINGS[Explicit application settings] --> ADAPT
    ADAPT --> API[merlin::downstream public API]
    API --> DS[Independent downstream OFDM engine]
    DS --> LEAF[Shared API / DSP / FEC leaves]
    US[Independent upstream OFDMA engine] --> LEAF
    DS --> RESULT[Owned scoped scientific reports]
    RESULT --> DTO[RAVEN result adapter]
    DTO --> QT[Qt worker completion and presentation]
    DTO --> REPORT[Local report / approved AI evidence]
```

The facade does not own DSP, conversion or lifecycle. The independent PHYs do not
depend on each other, Qt, Python or the facade. `merlin::common` contains shared
contracts such as cancellation; directional configurations and reports remain
directional. MORGANA consolidation moved shared implementation to leaf crates
while retaining downstream nominal types and compatibility imports.

The current `pnm-input` **package** is an optional native admission adapter. It
depends on a vendored Apache-2.0 `third-party/pnm` core, not the RAVEN application
or a Git fetch back to RAVEN. Its source provenance is retained upstream. Reused
decoder ancestry is not a live dependency cycle. The `pnm-input` **feature** on
`docsis-ofdm-fec` means JSON import support and is not that package dependency.

For this integration, disable facade defaults and enable only `downstream`.
Do not enable `native-input`: it also selects upstream and a second binary-decoder
closure. RAVEN already owns binary decoding. Use the existing `from_decoded`
boundary and retain both original bytes and canonical decoder JSON.

## Existing integration inventory

All paths below are relative to RAVEN. Source behavior was inspected directly;
older prose in `merlin-fec.md` saying “no screen or Qt binding yet” is stale.
The implemented workspace and native worker are the current behavior.

| Owner | Integration and transformations |
| --- | --- |
| [viewer manifest](../../../apps/viewer/Cargo.toml), [root lock](../../../Cargo.lock), [Qt manifest](../../../apps/qt/Cargo.toml), [Qt lock](../../../apps/qt/Cargo.lock) | Optional engine in viewer, explicitly enabled by Qt. No simulator dependency in `pnm` core or RAVEN Python parser extension. |
| [FEC adapter](../../../apps/viewer/src/simulation/fec/mod.rs) | Re-exports `merlin::api` as `engine`; owns `FecError`, `FecSettings`, `FecExperiment`, exact revision constant. Parses originals with RAVEN; serializes bounded canonical parser JSON; imports DPD/RxMER/optional H; selects sources explicitly; prepares idle `Simulation`. |
| Same adapter, `sources`, `profile_ids`, `from_json` | Role check; original bytes and JSON provenance remain distinct. Binary GUI path uses structural `from_decoded(..., None)`; JSON demonstration path preserves JSON originals. Catalog discovery does not guess QAM/profile IDs. |
| Same adapter, `configuration`, `plc_neighborhood` | Exposes resolved values/origins. Reconstructs lower-level transmission/layout solely to ask MERLIN for protected PLC span. This is dependency-specific glue to retire after the proposed public accessor. |
| [workspace](../../../apps/viewer/src/simulation/fec/workspace.rs), `Inputs` | Role-based or 2–3-file content-based import; duplicate/missing/wrong kinds reject transactionally. Native GUI uses binary files. Ignoring CE removes it only from effective run inputs; selected originals stay attached in Qt. |
| Same workspace, `Session::prepare` | Requires profile/RxMER; optional CE; MCE requires CE. Uses DOCSIS 3.1, engine-resolved geometry, explicit observation/runtime/tolerance and receiver mode. Engine checks identity, grid, epochs, carrier coverage and supported profile configuration. |
| Same workspace, `chart` | RAVEN RxMER/profile chart queries produce bounded overlays, original source ranges, gaps and zoom; profile reference is RAVEN's existing Shannon display analysis, not simulated FEC or a modem operating threshold. Protected PLC shading comes from MERLIN. |
| Same workspace, `run` | Runs one engine batch, takes one entry and serializes the entire report to extract scoped FEC/profile plus string-named LDPC diagnostics. Drops much of the full engine provenance/options/assumptions in the compact DTO. Capture/application errors are flattened to `ProfilePerformance` display diagnostics here. |
| [batch](../../../apps/viewer/src/simulation/fec/batch.rs) | At most 16 unique captured IDs, ascending order; preflights every selected profile before publishing. Shares RAVEN `Arc<Capture>` sources but builds separate engine sessions, repeatedly copying/serializing input data. Per-profile independent seeds/state; no pooling BER/FEC. |
| Same batch, `select`, `run` | Checkbox subset can be empty (execution disabled). Sequential runs share cancellation, preserve later NotStarted rows and per-case failures. Per-case runtime 300 seconds, so 16 cases may consume 4,800 seconds. No separate overall batch deadline. |
| [Qt backend](../../../apps/qt/src/profile_performance.rs) | Worker threads own file load, preparation and execution. Busy/running and generation guards prevent stale callbacks/re-entry. Stop and backend Drop signal cooperative cancellation; closing result dialog leaves the worker running. Thread-spawn failures invalidate readiness. No numerical progress, pause or worker join contract. |
| [input popup](../../../apps/qt/qml/OfdmProfileInputDialog.qml), [workspace QML](../../../apps/qt/qml/OfdmProfileWorkspace.qml), [FEC popup](../../../apps/qt/qml/OfdmFecResultsDialog.qml) | Native OS file selection, tolerance, profile checkboxes, ignore CE/MCE, overlay/zoom and FEC Start/Stop/re-run. Nulls render as dashes. Observation FEC and all-completed LDPC have distinct labels. No UI science. |
| [AI evidence](../../../apps/viewer/src/ai/evidence.rs), [local report adapter](../../../apps/viewer/src/reports/adapter.rs) | Consumes compact result values/settings, engine revision and used-source hashes; deterministic findings/optional AI remain read-only. Missing metrics stay missing. Raw engine values are not AI-derived. No provider changes or network analysis are part of this review. |
| [update helper](../../../tools/development/update-merlin.py), [development fetch](../../../scripts/fetch-development-dependencies.sh), [legal closure](../../../LICENSES/merlin) | Fetch exact locked dependencies; explicit update helper currently assumes old package/features and refreshes revision/legal files. It must be reviewed for the facade rather than used unchanged as migration automation. |

### Effective configuration and provenance

The low-level RAVEN `FecSettings` caller can supply `ProtocolScope`, `OcdOverrides`
and `EvaluationOptions`. The **desktop** fixes DOCSIS 3.1 and a 10 ms observation,
300,000 ms host-runtime budget **per profile**, and user-selected association
tolerance (UI default 86,400 seconds). It inherits engine seeds 41/PRBS15 0x7fff,
50 iterations and 64 retained words. CP/roll-off/depth defaults are 512/128/16,
with explicit/defaulted/derived origins; bandwidth is admitted, not assumed to
equal source span. Broad backend controls are not all GUI controls.

RxMER supplies equalized-plane Gaussian residual-power conditions; it is not a
unique reconstruction of interference. CE is imported using MERLIN's existing
complex-H semantics. Missing/ignored CE selects explicit synthetic unity.
Supplied-H correction and received-pilot MCE are distinct; transmitted H is not
MCE receiver truth. Review of this API does not newly certify that arbitrary
vendor CE captures represent H rather than a reciprocal correction response.
Preserve existing source interpretation and label that scientific boundary.

Keep four provenance layers distinct: original measured binary/JSON; declared
synthetic test modifications; explicit application settings/default origins;
MERLIN simulated results. RAVEN's display references and deterministic findings
form a fifth, separately attributed presentation/analysis layer. FEC simulation
counts must never become measured cable-modem counters.

## Public API suitability

The retained high-level `Simulation` supports owned inputs, idle preparation,
typed source selections, independent per-profile runs, finite limits, reproducible
PRBS/noise seeds, cancellation and owned complete/partial reports. Typed FEC,
post-FEC BER, compared bits and payload information rate are already available;
zero, None, NotStarted and Failed have different meanings.

Additional `ProfileCapture` inspection and `run_all_profiles_with_control` can
reduce redundant imports. `FullLoopRequest`/`FullLoopControl` offer frozen requests,
progress/pause and richer observations. They are **an alternative workflow**, not
a drop-in rename: full-loop defaults are 3 ms, include constellation retention,
and currently bound duration to 1,000 ms, while `ObservationDuration` in the
evaluation API permits up to 3,600,000 ms. Do not silently switch execution models
to obtain progress or reset current defaults. The existing Qt worker works with
the synchronous evaluation API. Pause, payload-file upload, per-byte workload,
pre-FEC BER and extra instruments are not required for this migration.

Schema-versioned JSON is available but does not freeze every nested diagnostic
field as a stable application contract. Prefer typed projection of existing
scientific values. The optional JSON producer declaration still only accepts
`pnm-decode` 0.3.6; current RAVEN parser integration uses structural validation
with `None`, not a false producer claim. Formal producer compatibility needs a
separate supported-version decision before cross-version guarantees are made.

## Rust and Python

RAVEN's current Python extension depends only on `pnm` and exposes capture
decoding, including CMTS RxMER; it has **no downstream MERLIN simulation API**.
There is therefore no existing RAVEN FEC Python binding to migrate.

MERLIN's optional native Python distribution already exposes `merlin.downstream`
and compatibility root aliases, using the same Rust owners. Proposed public
statistic/geometry additions should land in Rust first with paired Python
coverage in a separate MERLIN task. Any later RAVEN simulation binding must reuse
the accepted Rust adapter/result contract. No Python runtime belongs in the
desktop and no Python binding implementation is authorized here.

## Evidence and approval gate

See [scientific regression and migration plan](migration-validation.md),
[executed validation](validation.json) and [representative outcomes](outcomes.json).
This is bounded Ubuntu x64 source/API evidence, not a native Qt/platform release
or field-interoperability claim. Broader acceptance remains explicitly planned.

The next decision is whether to accept the three MERLIN public API proposals and
authorize a separate upstream task. Then approve a specific immutable RAVEN
migration target and run the full mapped acceptance. Keep the production pin and
existing behavior until that gate is satisfied.
