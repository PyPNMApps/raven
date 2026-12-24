# RAVEN canonical requirements

This is the original authoritative ARC record at its established path. Active
records follow the preserved history. Read [the ARC workflow](../docs/development/arc.md).

The pre-governance content is retained verbatim, including superseded statements
and historical check marks. It is not fresh acceptance evidence. Its private
working-document links can be unavailable in a fresh clone. ARC-02 explicitly
defers retrospective ownership/evidence backfill; do not certify those marks.

<details>
<summary>Preserved pre-ARC record — historical, not current acceptance</summary>

<!-- ARC-HISTORY sha256=41403bbe7a67d07ac93474a99bc8b4672da392f71085a8396fd82f9453dc2408 -->
# Active requirements

[Architecture narrative](architecture.md) · [Validation checklist](checklist.md)

| Requirement | Contract |
| --- | --- |
| Product | RAVEN, with standalone pnm-decode |
| Desktop | Qt Quick/QML with Rust; System, Light and Dark appearance |
| Offline use | Open existing local captures without a server or network |
| Parsing | Central identity routing, shared composed header, typed bounded decoders |
| Scientific work | Rust owns analysis, DSP, unit conversion and JSON calculations |
| Data integrity | Preserve original bytes, invalid values, gaps and source files |
| Output | Bounded JSON; no silent overwrite; diagnostics include original offsets |
| Evidence | Versioned DOCSIS 3.1/4.0 sources, provenance and independent tests |
| Platforms | Ubuntu 22.04/24.04/26.04 x64, Windows x64, macOS Intel/Apple Silicon |
| Packaging | CLI-only installation; desktop packages include/depend on matching CLI |
| Size | Each primary distributable at most 50,000,000 bytes |
| Licensing | Apache-2.0 reusable libraries; GPL-3.0-only desktop and viewer adapter |
| Release | Root VERSION, three-component versions, gated native checks, draft first |

## Future scope requiring its own design and validation

- Feature-gated Rust retrieval of existing PyPNM files, without uploads, remote
  analysis, SNMP/TFTP or capture initiation.
- Compatible multi-capture comparison by device/channel/type/version/unit/grid.
- History/storage, general raw-byte inspection, cancellation and progress.
- Evidence-backed symbol payload decoding and real-fixture latency validation.

Exact support and current limitations are in the architecture and distributed
[format matrix](../docs/reference/formats.md). Resource limits are application
policy; performance and installed-platform claims require measured evidence.
The original bootstrap requirements are [archived](archive/original-requirements.md).

## Spectrum frequency tools

Right-click Spectrum to Calculate power by dragging a band, or open Frequency
with Start/Stop and Hz/kHz/MHz/GHz radio units. Reject invalid/out-of-capture
bounds and create a separate tab over the existing capture for valid ranges.
Each tab supports the existing WindowAvg/visibility controls and independent zoom.
Integrate original source mean-square voltage in Rust, corrected by acquisition
ENBW and fractional boundary-bin overlap, reporting dBmV to one decimal place.
No dBm conversion. Document 10-log versus 20-log and 75-ohm impedance cancellation.
See features/spectrum-range-power/design.md and ../docs/development/spectrum-power.md.

RAVEN identity migration: see docs/development/rebranding.md and development/raven-rebrand/assessment.md. Public APIs and scientific algorithms are preserved; native installer lifecycle evidence remains platform-specific.

## CMTS upstream RxMER foundation

USMER-01 through06 in [feature design](features/cmts-upstream-rxmer/design.md)
cover specification evidence, bounded Rust decoding, independent synthetic
fixtures, optional Python API parity, shared CLI/Qt presentation and traceable
validation. Only verified PNN major2 is enabled; legacy remains unsupported.

## REQ-MAINT-CLEAN-01

The standalone manual cleanup tool MUST default to read-only preview, require
explicit apply, restrict deletion to ignored regenerable caches within named
scopes, preserve source/Git state and recognized artifacts, reject redirected
or active targets, and disclose partial failures and process-visibility limits.
It MUST NOT change the automatic Cargo cleanup policy or require another checkout.
Its discoverable skill MUST retain explicit user scope and local commands.
Architecture: [owner](architecture.md#guarded-manual-disk-cleanup).
Task: [MAINT-CLEAN-01](checklist.md#maint-clean-01).
Owners/tests/acceptance: [design](features/disk-cleanup/design.md).

## REQ-DEV-ENV-01

Register the namespaced checkout root without requiring dependency setup; preserve
unrelated user configuration, make repeat/check/dry-run safe, require explicit
root replacement and keep application/build discovery independent. See
[architecture](architecture.md#development-checkout-environment) and
[DEV-ENV-01](checklist.md#dev-env-01).
<!-- /ARC-HISTORY -->

</details>

<a id="arc-req-product-01"></a>
## REQ-PRODUCT-01 — Product and standalone CLI

Status: Active
Contract: RAVEN MUST retain the native viewer and independently usable pnm-decode CLI.
Architecture: [ARCH-CORE](architecture.md#arc-arch-core)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-req-desktop-01"></a>
## REQ-DESKTOP-01 — Native desktop

Status: Active
Contract: RAVEN MUST use Rust and native Qt Quick/QML with System, Light and Dark appearance; QML presents Rust-owned measurements.
Architecture: [ARCH-DESKTOP](architecture.md#arc-arch-desktop)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-req-offline-01"></a>
## REQ-OFFLINE-01 — Offline viewing

Status: Active
Contract: RAVEN MUST open existing local captures without a server, provider account or network; optional network operations require their own explicit contracts.
Architecture: [ARCH-CORE](architecture.md#arc-arch-core)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-req-parsing-01"></a>
## REQ-PARSING-01 — One decoder authority

Status: Active
Contract: RAVEN MUST use central content identity routing, composed PnmHeader and bounded typed Rust decoders, with no independent Python or UI parser.
Architecture: [ARCH-CORE](architecture.md#arc-arch-core)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-req-science-01"></a>
## REQ-SCIENCE-01 — Scientific ownership

Status: Active
Contract: Rust MUST own DSP, scientific comparisons, unit conversions and JSON calculations; reuse existing owners and retain versioned DOCSIS evidence and independent vectors.
Architecture: [ARCH-SCIENTIFIC](architecture.md#arc-arch-scientific)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-req-data-01"></a>
## REQ-DATA-01 — Measurement provenance

Status: Active
Contract: RAVEN MUST preserve source bytes, identities, invalid readings, frequency gaps and measurement provenance; alignment requires an explicit compatible-grid contract.
Architecture: [ARCH-CORE](architecture.md#arc-arch-core)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-req-output-01"></a>
## REQ-OUTPUT-01 — Bounded output and diagnostics

Status: Active
Contract: RAVEN MUST bound imports/JSON/work, refuse silent source overwrite and expose typed errors with original byte offsets rather than infer semantics from display strings.
Architecture: [ARCH-CORE](architecture.md#arc-arch-core)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-req-evidence-01"></a>
## REQ-EVIDENCE-01 — Evidence boundaries

Status: Active
Contract: RAVEN MUST distinguish pinned specification authority, interpretation, synthetic tests, actual captures, local checks and native/hosted evidence; unknown layouts remain unsupported.
Architecture: [ARCH-SCIENTIFIC](architecture.md#arc-arch-scientific)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-req-platforms-01"></a>
## REQ-PLATFORMS-01 — Native platform support

Status: Active
Contract: RAVEN MUST provision only approved Ubuntu development hosts, build Linux packages on the minimum x64 baseline, validate identical DEBs on every supported Ubuntu release, and retain Windows x64 and macOS arm64/x64 gates. Apply the [platform policy](../platform-support.json) to CPython QA and wheel metadata. New versions require explicit admission. Existing builds, source installs and package producers MUST use the selected stable toolchains and fail on mismatch. All first-party Rust crates MUST use the common compiler floor. A new component or authorized modernization MUST document minimum, development, release and actually tested versions, current upstream support, compatibility and rollback. Preserve one locked PNM JSON writer across CLI, Qt and Python. Evaluate future alignment against the immutable scientific dependency, exact JSON bytes and the installed stable ABI. See [dependency alignment](../docs/development/features/dependency-version-alignment/design.md). The first-party Rust MSRV MUST equal the exact compiler selected for development, CI and release builds. A compatible prebuilt Python wheel MUST install without a Rust compiler.
Architecture: [ARCH-DELIVERY](architecture.md#arc-arch-delivery)
Tasks: [ARC-02](checklist.md#arc-arc-02), [PLATFORM-01](checklist.md#arc-platform-01), [TOOLCHAIN-01](checklist.md#arc-toolchain-01)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation. 2026-12-07 — Retire the former Ubuntu 22.04 and Python through 3.11 obligations. Select Ubuntu 24.04 and CPython 3.12 as the minimums and preserve the historical evidence. 2026-12-07 — Track local adoption separately from release acceptance. 2026-12-07 — Run Windows QML checks in master and pull request preflight to detect native layout defects before packaging. 2026-12-07 — Extend the platform contract to compilers, native SDKs, wheel tooling and their actual build consumers. 2026-12-08 — Review pre-v1 dependency alignment against pinned MERLIN and canonical JSON. 2026-12-08 — Clarify source and prebuilt installation requirements under TOOLCHAIN-01. 2026-12-18 — Keep Ubuntu 22.04 retired by default and scope the development exception to the approved VM. Preserve package and release baselines. 2026-12-23 — Prefer the pinned Rust LLD for native Linux Qt builds missing system LLD. Preserve explicit linker choices and unrelated Cargo targets.

<a id="arc-req-packaging-01"></a>
## REQ-PACKAGING-01 — Complete desktop and independent CLI

Status: Active
Contract: Each desktop installer MUST include the same-version CLI/manual without requiring the standalone CLI package; CLI-only delivery MUST remain independently installable without file conflicts.
Architecture: [ARCH-DELIVERY](architecture.md#arc-arch-delivery)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Replace the historical include/depend packaging wording with the established complete-desktop contract; no packaging behavior changes here.

<a id="arc-req-size-01"></a>
## REQ-SIZE-01 — Current installer budget

Status: Active
Contract: Each primary architecture-specific distributable MUST be at most 75,000,000 bytes, counting bundled prerequisites/assets; installed footprint and external prerequisites remain distinct.
Architecture: [ARCH-DELIVERY](architecture.md#arc-arch-delivery)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Retain the superseded 50,000,000-byte contract explicitly; use the existing AGENTS.md 75,000,000-byte limit without changing packaging.

<a id="arc-req-licensing-01"></a>
## REQ-LICENSING-01 — Licensing

Status: Active
Contract: Reusable libraries/tooling MUST retain Apache-2.0, desktop/viewer GPL-3.0-only, and applicable third-party licenses, notices and provenance.
Architecture: [ARCH-DELIVERY](architecture.md#arc-arch-delivery)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-req-release-01"></a>
## REQ-RELEASE-01 — Gated release delivery

Status: Active
Contract: Candidate preparation MUST verify version-only changes, preserve historical receipts and keep source-bound validation and wheel license review effective. RAVEN MUST use root VERSION, synchronized three-component metadata and gated native delivery; public assets remain immutable and publishing requires session authorization or an already authorized workflow. Product maturity MUST be development below 1.0.0 and stable from 1.0.0; do not call stable releases legacy or change complete/partial publication gates. Desktop delivery MUST include the matched synthetic setup, CMTS RxMER and optional current Pre-EQ under files/demo/ofdma-iuc-performance and validate them against their source fixtures. Cache selection, initialization, transfer and diagnostics MUST allow uncached compilation without a dependency source build. Compiler, test, package, lifecycle and stable acceptance failures remain blocking.
Architecture: [ARCH-DELIVERY](architecture.md#arc-arch-delivery)
Tasks: [RELEASE-01](checklist.md#arc-release-01)
Changes: 2026-12-02 — Retain historical draft-first delivery as superseded; current established automatic multi-OS gates and authorization remain unchanged. 2026-12-04 — Confirm the product maturity threshold without changing native acceptance or latest/prerelease rules. 2026-12-04 — Prepare candidate v0.7.0; publication/installed acceptance is not asserted. 2026-12-04 — Prepare candidate v0.7.1; publication/installed acceptance is not asserted. 2026-12-06 — Prepare candidate v0.7.2; publication/installed acceptance is not asserted. 2026-12-06 — Prepare candidate v0.8.0; publication/installed acceptance is not asserted. 2026-12-06 — Require the three upstream IUC demo inputs in each desktop package. 2026-12-06 — Prepare candidate v0.8.1; publication/installed acceptance is not asserted. 2026-12-07 — Prepare candidate v0.8.2; publication/installed acceptance is not asserted. 2026-12-07 — Prepare candidate v0.8.3; publication/installed acceptance is not asserted. 2026-12-07 — Prepare candidate v0.8.4; publication/installed acceptance is not asserted. 2026-12-07 — Prepare candidate v0.8.5; publication/installed acceptance is not asserted. 2026-12-07 — Prepare candidate v0.8.6; publication/installed acceptance is not asserted. 2026-12-08 — Prepare candidate v0.8.7; publication/installed acceptance is not asserted. 2026-12-08 — Prepare candidate v0.8.8; publication/installed acceptance is not asserted. 2026-12-19 — Prepare candidate v0.9.0; publication/installed acceptance is not asserted. 2026-12-19 — Repair candidate evidence after the v0.9.0 version changes invalidated Cargo fingerprints. Preserve the original full release gate. 2026-12-19 — Separate optional caching from native acceptance after Intel setup timed out in run 50550847127. 2026-12-20 — Record pre-release checks on fdef745 without changing the version. Require platform installation evidence before stable acceptance. 2026-12-20 — Prepare candidate v1.0.0; publication/installed acceptance is not asserted. 2026-12-21 — Prepare candidate v1.0.1; publication/installed acceptance is not asserted. 2026-12-23 — Prepare candidate v1.0.2; publication/installed acceptance is not asserted. 2026-12-24 — Prepare candidate v1.0.3; publication/installed acceptance is not asserted. 2026-12-24 — Prepare candidate v1.0.4; publication/installed acceptance is not asserted.



<a id="arc-req-size-legacy"></a>
## REQ-SIZE-LEGACY — Historical 50 MB budget

Status: Superseded
Contract: Each primary distributable was limited to 50,000,000 bytes.
Architecture: [ARCH-DELIVERY](architecture.md#arc-arch-delivery)
Tasks: None
Replaced by: [REQ-SIZE-01](requirements.md#arc-req-size-01)
Disposition: Retained historical contract; replacement records the current established requirement.
Changes: 2026-12-02 — Assign an ID to the preserved pre-ARC contract and record its existing replacement; do not remove its historical wording.

<a id="arc-req-packaging-legacy"></a>
## REQ-PACKAGING-LEGACY — Historical separate CLI dependency

Status: Superseded
Contract: Desktop packages could include or depend on a separate matching CLI.
Architecture: [ARCH-DELIVERY](architecture.md#arc-arch-delivery)
Tasks: None
Replaced by: [REQ-PACKAGING-01](requirements.md#arc-req-packaging-01)
Disposition: Retained historical contract; replacement records the current established requirement.
Changes: 2026-12-02 — Assign an ID to the preserved pre-ARC contract and record its existing replacement; do not remove its historical wording.

<a id="arc-req-release-legacy"></a>
## REQ-RELEASE-LEGACY — Historical draft-first delivery

Status: Superseded
Contract: Release delivery originally required draft-first publication.
Architecture: [ARCH-DELIVERY](architecture.md#arc-arch-delivery)
Tasks: None
Replaced by: [REQ-RELEASE-01](requirements.md#arc-req-release-01)
Disposition: Retained historical contract; replacement records the current established requirement.
Changes: 2026-12-02 — Assign an ID to the preserved pre-ARC contract and record its existing replacement; do not remove its historical wording.

<a id="arc-usmer-01"></a>
## USMER-01 — CMTS upstream RxMER USMER-01

Status: Active
Contract: RAVEN MUST preserve this existing contract: Distinct content identities and evidence-backed formats.
Architecture: [ARCH-SCIENTIFIC](architecture.md#arc-arch-scientific)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-usmer-02"></a>
## USMER-02 — CMTS upstream RxMER USMER-02

Status: Active
Contract: RAVEN MUST preserve this existing contract: Borrowed safe Rust parser, bounded arithmetic, raw values and canonical JSON.
Architecture: [ARCH-SCIENTIFIC](architecture.md#arc-arch-scientific)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-usmer-03"></a>
## USMER-03 — CMTS upstream RxMER USMER-03

Status: Active
Contract: RAVEN MUST preserve this existing contract: Independent synthetic golden bytes and malformed/boundary fixtures.
Architecture: [ARCH-SCIENTIFIC](architecture.md#arc-arch-scientific)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-usmer-04"></a>
## USMER-04 — CMTS upstream RxMER USMER-04

Status: Active
Contract: RAVEN MUST preserve this existing contract: Optional Python binding to Rust, bytes/files, hints and typed errors.
Architecture: [ARCH-SCIENTIFIC](architecture.md#arc-arch-scientific)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-usmer-05"></a>
## USMER-05 — CMTS upstream RxMER USMER-05

Status: Active
Contract: RAVEN MUST preserve this existing contract: Existing CLI dispatch and shared Qt chart, zoom, null gaps and reports.
Architecture: [ARCH-SCIENTIFIC](architecture.md#arc-arch-scientific)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-usmer-06"></a>
## USMER-06 — CMTS upstream RxMER USMER-06

Status: Active
Contract: RAVEN MUST preserve this existing contract: Traceability and honest synthetic-only/platform validation scope.
Architecture: [ARCH-SCIENTIFIC](architecture.md#arc-arch-scientific)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-01"></a>
## AI-01 — Optional AI AI-01

Status: Active
Contract: RAVEN MUST preserve this existing contract: Add Settings → AI Services. Configure independent provider/model selections and credential status; choose a default provider. No application-startup authentication prompt.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-02"></a>
## AI-02 — Optional AI AI-02

Status: Active
Contract: RAVEN MUST preserve this existing contract: Accept API credentials in a masked temporary input. Open the provider's official key-management page in the system browser through Get API key. Never collect account passwords or reuse browser cookies.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-03"></a>
## AI-03 — Optional AI AI-03

Status: Active
Contract: RAVEN MUST preserve this existing contract: Offer session-only credentials by default and explicit Remember credentials on this computer. Persistent secrets use the OS credential store; unavailable/locked storage offers a clear retry or session-only choice, never plaintext fallback.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-04"></a>
## AI-04 — Optional AI AI-04

Status: Active
Contract: RAVEN MUST preserve this existing contract: Provide Test connection and Forget credentials. Testing uses no PNM/customer data and reports authentication, model access, quota, network and timeout failures separately where the provider supplies enough information. State that a test request may incur usage. Forget must remove remembered and session credentials and report deletion failure truthfully.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-05"></a>
## AI-05 — Optional AI AI-05

Status: Active
Contract: RAVEN MUST preserve this existing contract: Offer AI Analysis after simulation results exist, including explicitly marked partial/failed runs. Missing credentials lead to optional setup; cancelling setup preserves the workspace.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-06"></a>
## AI-06 — Optional AI AI-06

Status: Active
Contract: RAVEN MUST preserve this existing contract: Before submission, preview the numerical summary, provider/model and editable question. Only an explicit Analyze action sends the reviewed request. Hide/anonymize MAC addresses and omit local paths by default. No automatic uploads, background analysis or cross-provider fallback.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-07"></a>
## AI-07 — Optional AI AI-07

Status: Active
Contract: RAVEN MUST preserve this existing contract: Build a bounded, versioned Rust summary from immutable results. Include selected profiles, settings, receiver mode, channel supplied/ignored state, observation duration, counter scopes, FEC, BER and LDPC statistics. Preserve gaps, unavailable values, run errors and cancellation. Never turn missing results into zero.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-08"></a>
## AI-08 — Optional AI AI-08

Status: Active
Contract: RAVEN MUST preserve this existing contract: Include Rust-derived RxMER/frequency-region summaries when available; do not imply whole-channel averages describe a narrow impairment. Do not send raw binaries, payload text, private specifications, credentials or full sample arrays in the first delivery.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-09"></a>
## AI-09 — Optional AI AI-09

Status: Active
Contract: RAVEN MUST preserve this existing contract: Use a versioned DOCSIS prompt that separates observations, hypotheses and missing evidence. Distinguish simulation results from measured modem counters. No invented DOCSIS thresholds or unsupported claims of real-world causation.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-10"></a>
## AI-10 — Optional AI AI-10

Status: Active
Contract: RAVEN MUST preserve this existing contract: Present a structured report with summary, findings, evidence references, limitations and suggested checks. Record provider/model, prompt/summary versions, time and source snapshot identity. Support explicit export; no automatic report persistence.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-11"></a>
## AI-11 — Optional AI AI-11

Status: Active
Contract: RAVEN MUST preserve this existing contract: Rust/MERLIN remain authoritative for parsing, DSP/FEC, scientific calculations and numerical comparisons. AI cannot change inputs, settings, files or run simulations. Qt renders controls and reports.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-12"></a>
## AI-12 — Optional AI AI-12

Status: Active
Contract: RAVEN MUST preserve this existing contract: Run requests off the GUI thread with bounded request/response sizes, timeouts, cancellation and duplicate-submit protection. Late results must not attach to a different capture or simulation generation.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-13"></a>
## AI-13 — Optional AI AI-13

Status: Active
Contract: RAVEN MUST preserve this existing contract: Provider adapters normalize success, refusal, incomplete output, malformed output, authentication, quota and transport failures. Never render remote HTML or executable content. Schema compliance does not establish factual correctness.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-14"></a>
## AI-14 — Optional AI AI-14

Status: Active
Contract: RAVEN MUST preserve this existing contract: Normal capture viewing and simulation stay usable offline without AI accounts. No API keys bundled into installers. Credentials and authorization headers must not appear in diagnostics, crash attachments, screenshots, reports or exported configuration.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-15"></a>
## AI-15 — Optional AI AI-15

Status: Active
Contract: RAVEN MUST preserve this existing contract: Verify credential lifecycle and themed UI on Ubuntu, Windows and macOS. Test each provider against its actual API before claiming support; mocks and local Ubuntu checks do not establish native OS or live-provider behavior.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-16"></a>
## AI-16 — Optional AI AI-16

Status: Active
Contract: RAVEN MUST preserve this existing contract: Preserve scientific provenance for every numerical claim: immutable source/run/profile identity; RAVEN/MERLIN versions and pinned revision; calculation owner/method/version; explicit units, aggregation domain, denominator/sample coverage, metric scope, effective transmission/receiver settings and configured/defaulted/derived origins. Separate measured inputs, simulation outputs, analytical bounds, configurable candidate targets and heuristics. Mark absent provenance unknown; never fabricate it or infer it from current UI state. Review and reuse existing numerical owners before proposing a calculation.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-17"></a>
## AI-17 — Optional AI AI-17

Status: Active
Contract: RAVEN MUST preserve this existing contract: Generate versioned deterministic findings in Rust before optional AI analysis. Each finding has a stable ID, rule/version, reproducible predicate, status and validated evidence references; any threshold has a documented source and applicability. Findings remain available offline and cannot be modified or suppressed by the AI. The AI explains these facts and may add labeled hypotheses, not replace calculations, decide compliance from invented thresholds or equate zero observed errors with proof of an error-free channel.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-18"></a>
## AI-18 — Optional AI AI-18

Status: Active
Contract: RAVEN MUST preserve this existing contract: Define a strict, closed, versioned evidence schema and a separate strict AI-response schema, with required fields, bounded collections/text/depth, finite numbers, exact counters, explicit units/scopes, nullability and availability reasons. Reject unknown versions/fields, duplicate keys, invalid types/enums/ranges and inconsistent identities/scopes before submission or report acceptance. Use one schema/type source or mechanically check agreement. Validation failure must not trigger automatic conversion, guessed defaults, silent truncation or an AI repair request.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-19"></a>
## AI-19 — Optional AI AI-19

Status: Active
Contract: RAVEN MUST preserve this existing contract: Approve the exact outbound request: after redaction and provider formatting, preview all submitted instructions, evidence, question, provider/model, destination and generation options. Freeze the UTF-8 JSON body bytes and bind approval to their digest plus destination/model/configuration and source generation. The transport sends those same bytes with separately supplied credentials; no hidden context, provider enrichment, summaries or prompt rewriting may be added after approval. Changes invalidate approval and require a new preview/Analyze action. Secrets are never included in the preview or digest.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-20"></a>
## AI-20 — Optional AI AI-20

Status: Active
Contract: RAVEN MUST preserve this existing contract: Validate every AI evidence reference against the immutable, approved evidence snapshot, using only locally enumerated bounded references. Check finding/metric identity, profile/run, units, scope, availability and any structured copied value. Reject unresolved, cross-profile, incompatible-scope, fabricated or unauthorized references without fetching files, URLs or private data. Locally attach trusted provenance; model text cannot override it. Run adversarial tests for forged references, prompt injection, exfiltration requests, payload-approval bypass, credential leakage and malicious/oversized responses; valid references alone do not prove the model's conclusions.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-21"></a>
## AI-21 — Optional AI AI-21

Status: Active
Contract: RAVEN MUST preserve this existing contract: Maintain a versioned per-analysis chat log with ordered user questions, accepted AI answers, sanitized failure/cancellation records, timestamps, provider/model identity, prompt/schema/rule versions, exact approved request-body digest and references to immutable evidence and deterministic findings. Show follow-up questions only within the same OFDM run snapshot. Each follow-up must preview and approve its complete outbound body, including any locally selected prior messages; never automatically resend the transcript, hidden context or provider-side conversation history. Keep unsent drafts and rejected raw provider responses out of saved transcripts.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-22"></a>
## AI-22 — Optional AI AI-22

Status: Active
Contract: RAVEN MUST preserve this existing contract: Provide local Chat history for OFDM analyses: list saved conversation title, date, run/profile summary, provider/model and status; reopen/read offline, explicitly save/export, delete one and clear all. Default to session-only transcripts; Save conversation is an explicit persistence action, consistent with AI-10. Bound saved count, bytes and transcript length, show storage/write/delete failures truthfully, and never silently discard or truncate scientific evidence. Store no credentials, auth headers, unapproved paths or raw captures. Saved history does not upload on open, restore approval, revive a provider session or imply the current workspace uses its historical inputs.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-23"></a>
## AI-23 — Optional AI AI-23

Status: Active
Contract: RAVEN MUST preserve this existing contract: Record provider-reported usage per exchange and conversation totals, with input/output/cache/reasoning categories retained according to each provider's documented semantics without double counting. Unknown usage stays unknown, including cancelled requests. Any cost is explicitly an estimate calculated in Rust using dated provider/model pricing and currency; preserve historical rate provenance. Budget warnings do not guarantee the provider's final bill. No pricing or usage calls happen implicitly.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-24"></a>
## AI-24 — Optional AI AI-24

Status: Active
Contract: RAVEN MUST preserve this existing contract: Share one Rust analysis interface and HTTPS/validation/history ownership across OpenAI, Gemini, Claude and Grok, using their documented OpenAI-compatible chat interface where its verified features meet RAVEN's contracts. Endpoint/auth/model/capability and usage differences remain small explicit handlers, not four engines or SDK stacks. Check strict output, failure and usage behavior per provider; do not silently downgrade contracts. Open Responses is a reviewed future option, not assumed universally supported. Kiro is deferred and is not presented as an available API provider.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-25"></a>
## AI-25 — Optional AI AI-25

Status: Active
Contract: RAVEN MUST preserve this existing contract: Show a compact clickable AI Assistance status chip on the top bar. Gray/Off means not configured or disabled, but the chip remains operable and opens the credentials popup. Settings → System → AI opens the identical popup. The groundwork offers masked key/model entry, independent settings for the four providers, explicit session enable/disable and Forget, with no automatic network or disk persistence. Distinguish configured/untested from verified; never imply saving a key enables a working analysis feature before that feature exists. Existing presentation refinement: use Provider, Connect, Key & model, Disconnect and Disable; the focused child dialog owns draft keys/models, unsupported connections stay disabled and saving never connects or sends evidence.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-27"></a>
## AI-27 — Optional AI AI-27

Status: Active
Contract: RAVEN MUST preserve this existing contract: Present request review, findings, accepted report and history as wrapped human-readable text with working vertical scrolling, paired theme colors and no horizontal scroll. Keep exact outbound bytes/destination/model/digest in an explicit Technical details view. Build review from frozen approved evidence, preserve values/units/scopes, plain-text rendering and one-shot exact-payload approval.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-28"></a>
## AI-28 — Optional AI AI-28

Status: Active
Contract: RAVEN MUST preserve this existing contract: Every AI-enabled PNM test/analysis has a versioned prepared question and explicit allowlisted evidence requirements reviewed against existing Rust numerical owners. Users may edit/reset/select questions, invalidating prior approval without sending. Initially implement only the existing OFDM Profile Performance prompts; define future per-PNM requirements without enabling new upload paths. See `docs/development/ai-prepared-prompts.md` for the coverage matrix and tests.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-29"></a>
## AI-29 — Optional AI AI-29

Status: Active
Contract: RAVEN MUST preserve this existing contract: Offer unchecked Remember controls for API keys and ChatGPT sign-in. Rust stores versioned, bounded, provider-bound records only in Ubuntu Secret Service, Windows Credential Manager or macOS Keychain. No plaintext fallback. Read only nonsecret provider/model hints on startup; restore secrets only on explicit Connect. Forget clears active credentials and removes saved credentials, reporting failures truthfully. Known ChatGPT expiry and provider authentication rejection require reconnect without automatic retries, evidence upload or billing fallback. Unknown API-key expiry must not be presented as a known expiration date.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-ai-26"></a>
## AI-26 — ChatGPT subscription contract

Status: Active
Contract: Explicit Continue with ChatGPT browser sign-in shall use official OAuth/PKCE, verified OIDC identity and granted plan scopes, loopback-only bounded callbacks, session-only tokens and stable nonsecret registration metadata. Rust shall load the account model catalog and send only exactly approved OFDM evidence using Responses. Require complete SSE and existing report/reference validation. No API-key fallback, automatic inference, Codex credential reuse or demo escape. Track interactive account/VM validation separately from offline test evidence. See the tracked AI architecture for detailed requirements-to-test mapping.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.

<a id="arc-req-maint-clean-01"></a>
## REQ-MAINT-CLEAN-01 — Guarded manual cleanup

Status: Active
Contract: The standalone manual cleaner MUST default to read-only preview, require explicit apply, restrict removal to ignored regenerable caches within named scopes, preserve source/Git/artifacts, reject redirects/active targets and disclose partial failures; automatic Cargo cleanup remains unchanged.
Architecture: [ARCH-MAINT](architecture.md#arc-arch-maint)
Tasks: [MAINT-CLEAN-01](checklist.md#arc-maint-clean-01)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation. 2026-12-04 — Require controlled child-process visibility tests and explicit permission-denial refusal; hosted process restrictions must not authorize deletion.


<a id="arc-req-dev-env-01"></a>
## REQ-DEV-ENV-01 — Checkout registration

Status: Active
Contract: RAVEN MUST register its namespaced physical checkout root without dependency setup, preserve unrelated startup content, support safe repeat/check/dry-run, require explicit replacement and keep script/resource discovery independent. The common command reference MUST use the registered root, distinguish build/run/skip-build, document same-user VM desktop login and session discovery without fixed display/auth paths, preserve cleanup safeguards and separate command examples from executed checks.
Architecture: [ARCH-DEV-ENV](architecture.md#arc-arch-dev-env)
Tasks: [DEV-ENV-01](checklist.md#arc-dev-env-01)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation. 2026-12-04 — Add reusable command and VM-launch documentation requirements without changing helper behavior or authorizing installer/build/release execution. 2026-12-04 — Revalidate the command guide after approved performance changes: 124 links, 21 Bash/ShellCheck examples and seven read-only help probes pass; retain original registration/display evidence. 2026-12-04 — Accept DOCS-01 documentation fingerprint revalidation after 62 CI tests (including 23 ARC and five docs cases), 36 skill paths, current command-guide links/examples and seven help probes; preserve earlier evidence and unchanged implementation. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified.


<a id="arc-req-arc-01"></a>
## REQ-ARC-01 — One original ARC

Status: Active
Contract: Every addition, modification and removal MUST update the original architecture, requirements and checklist in order: Architecture → Requirements → Checklist → Implementation → Tests → Validation Evidence. Supporting feature notes MUST remain subordinate.
Architecture: [ARCH-ARC](architecture.md#arc-arch-arc)
Tasks: [ARC-01](checklist.md#arc-arc-01)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified.


<a id="arc-req-arc-02"></a>
## REQ-ARC-02 — Traceability and completion

Status: Active
Contract: Active ARC records MUST have reciprocal architecture/requirement/task ownership, valid dependencies and original anchors; Complete tasks MUST link code, tests and successful source-bound evidence. Deferred work MUST state its disposition.
Architecture: [ARCH-ARC](architecture.md#arc-arch-arc)
Tasks: [ARC-01](checklist.md#arc-arc-01)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation. 2026-12-04 — Revalidate the developer-index documentation fingerprint after adding the common-command reference, 124 local-link checks and 23 passing ARC regressions; governance implementation is unchanged. 2026-12-04 — Revalidate changed mandatory gate/release wiring with 56 CI, 30 Git, 62 release and 92 script regressions plus the passing full Rust/QML gate; refresh only tested fingerprints and retain historical evidence. 2026-12-04 — Accept DOCS-01 documentation fingerprint revalidation after 62 CI tests (including 23 ARC and five docs cases), 36 skill paths, current command-guide links/examples and seven help probes; preserve earlier evidence and unchanged implementation. 2026-12-04 — Reaccept affected source fingerprints after 32 Git, 62 CI, 275 Rust and 204 QML cases plus full local validation of the newly authorized release-message change; retain the verified d929d2a documentation commit and unchanged protected evidence.


<a id="arc-req-arc-03"></a>
## REQ-ARC-03 — Append-preserving changes

Status: Active
Contract: ARC IDs and historical content MUST NOT silently disappear. Compatible changes MUST append reasons; incompatible changes MUST preserve the original record with Deprecated, Superseded or Removed status and replacement/disposition. Git baselines MUST detect deletions. Consolidated historical evidence MUST retain task identity, original bytes, labels and paths in a verifiable tracked batch, independent of local output.
Architecture: [ARCH-ARC](architecture.md#arc-arch-arc)
Tasks: [ARC-01](checklist.md#arc-arc-01)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation. 2026-12-24 — Verify recoverable historical batches separately from current task acceptance. 2026-12-24 — Consolidate historical receipts with lossless source sharing and independent Git verification.

<a id="arc-req-arc-history-01"></a>
## REQ-ARC-HISTORY-01 — Honest historical enrollment

Status: Active
Contract: The complete pre-ARC narratives and checklist assertions MUST remain protected and available in their original files. Retrospective traceability/evidence gaps MUST remain explicitly deferred until individually reviewed, not accepted by bulk migration.
Architecture: [ARCH-ARC](architecture.md#arc-arch-arc)
Tasks: [ARC-02](checklist.md#arc-arc-02)
Changes: 2026-12-02 — Enroll the existing requirement in the original baseline without claiming additional implementation or validation.


<a id="arc-req-merlin-ds-01"></a>
## REQ-MERLIN-DS-01 — Dependency and API assessment

Status: Active
Contract: RAVEN MUST record exact pinned/candidate revisions and dirty scope, inspect actual downstream owners, inventory every existing capability, classify compatibility and retain executed baseline/candidate evidence before recommending migration.
Architecture: [ARCH-MERLIN-DS](architecture.md#arc-arch-merlin-ds)
Tasks: [MERLIN-DS-REVIEW](checklist.md#arc-merlin-ds-review), [MERLIN-V090-01](checklist.md#arc-merlin-v090-01), [MERLIN-V092-01](checklist.md#arc-merlin-v092-01), [MERLIN-V101-01](checklist.md#arc-merlin-v101-01)
Changes: 2026-12-02 — Register downstream review and proposed acceptance boundaries without changing production behavior. 2026-12-02 — Complete bounded source/API assessment with exact-revision evidence; future scientific/application migration gates remain open. 2026-12-19 — Assess MERLIN v0.9.0 against the accepted adapter and independent PNM boundaries. 2026-12-20 — Validate v0.9.2 against the existing adapter and independent reference cases. 2026-12-21 — Compare MERLIN v1.0.1 with both adapters using the v1.0.0 production baseline.

<a id="arc-req-merlin-ds-02"></a>
## REQ-MERLIN-DS-02 — Proposed downstream migration contract

Status: Active
Contract: RAVEN MUST consume immutable MERLIN v0.6.0 through merlin::downstream (facade downstream feature, default features disabled), with an identical-revision merlin-geometry alias limited to existing public PLC layout access without duplicated parsing/science, preserve source grids/nulls/roles/identity/epochs and explicit CE/MCE/ignore policies, retain bounded worker cancellation and scoped per-profile optional metrics, and preserve the original pin until acceptance.
Architecture: [ARCH-MERLIN-DS](architecture.md#arc-arch-merlin-ds)
Tasks: [MERLIN-DS-ADAPT](checklist.md#arc-merlin-ds-adapt)
Changes: 2026-12-02 — Register downstream review and proposed acceptance boundaries without changing production behavior. 2026-12-04 — Activate the user-authorized v0.6.0 implementation using supported Option B; pin source and notices together, retain versioned failure export until a public typed getter exists. 2026-12-04 — Accept released-contract and scientific/application evidence; retain optional future API and native-delivery dispositions separately.

<a id="arc-req-merlin-ds-03"></a>
## REQ-MERLIN-DS-03 — Scientific and language acceptance

Status: Active
Contract: Any downstream migration MUST validate clean/degraded/narrowband and multi-profile cases, CE policies, invalid data, complete/partial/cancelled states and FEC/LDPC consistency with fixed inputs/settings/seeds; explain numerical changes. Rust owns science; future Python uses the same contract without a desktop Python runtime.
Architecture: [ARCH-MERLIN-DS](architecture.md#arc-arch-merlin-ds)
Tasks: [MERLIN-DS-VERIFY](checklist.md#arc-merlin-ds-verify), [MERLIN-V090-01](checklist.md#arc-merlin-v090-01), [MERLIN-V092-01](checklist.md#arc-merlin-v092-01), [MERLIN-V101-01](checklist.md#arc-merlin-v101-01)
Changes: 2026-12-02 — Register downstream review and proposed acceptance boundaries without changing production behavior. 2026-12-04 — Apply the full scientific, feature-off/on and native Qt/AI regression gate to the authorized migration, with local commit only after evidence passes. 2026-12-04 — Revalidate release-version metadata for the v0.7.0 candidate without changing the scientific dependency pin or accepted DS domain. 2026-12-04 — Revalidate version-only metadata for the authorized v0.7.1 cleanup-test patch; scientific code and MERLIN pin remain unchanged. 2026-12-19 — Assess MERLIN v0.9.0 against the accepted adapter and independent PNM boundaries. 2026-12-20 — Validate v0.9.2 against the existing adapter and independent reference cases. 2026-12-21 — Compare MERLIN v1.0.1 with both adapters using the v1.0.0 production baseline.


<a id="arc-req-merlin-ds-04"></a>
## REQ-MERLIN-DS-04 — Proposed MERLIN-owned API gaps

Status: Deferred
Contract: RAVEN MUST document missing high-level execution/statistics/geometry contracts with existing MERLIN ARC references and acceptance tests instead of implementing scientific or lifecycle workarounds. MERLIN source and canonical ARC remain read-only in this task.
Architecture: [ARCH-MERLIN-DS](architecture.md#arc-arch-merlin-ds)
Tasks: [MERLIN-DS-UPSTREAM](checklist.md#arc-merlin-ds-upstream)
Disposition: Separate MERLIN task and approval required for facade/statistics/failure refinements; they do not block simulation through the downstream facade with the existing same-package PLC geometry reference. Proposals here do not amend upstream requirements.
Changes: 2026-12-02 — Register downstream review and proposed acceptance boundaries without changing production behavior. 2026-12-04 — Preserve API proposals as optional future facade improvements after verifying the released source, without blocking the authorized direct integration. 2026-12-04 — Preserve the preferred DS domain and exact pin/feature equality for its bounded geometry exception; no upstream/native-input or duplicate scientific implementation.

<a id="arc-req-validation-perf-01"></a>
## REQ-VALIDATION-PERF-01 — Validation efficiency

Status: Active
Contract: RAVEN MUST measure real compilation and test costs, retain exact-input validation and all full-source/release checks, classify the complete incoming change range with unknown inputs selecting full validation, keep Cargo/Qt/feature/profile boundaries correct, bound independent parallel work, preserve failure propagation and report cache reuse truthfully. The user-approved documentation-only route MUST use an explicit human-documentation allowlist and retain ARC/hygiene/link/example validation without a general skip flag. Release tags and explicit native runs retain the full native/installed/publication gates. Disposable Git fixtures MUST isolate parent checkout validation inputs and include push-environment regression coverage. Hosted code checks MUST provision Rust in a fresh job-specific directory on the full route. Desktop preflight MAY overlap CodeQL after code checks pass. Required checks MUST enforce both outcomes on a full branch run. Each CodeQL language MUST retain its own result category. Publishing any tagged package requires a processed analysis for each language matching the upload, tag and commit with at least one rule and no analysis error or warning.
Architecture: [ARCH-DELIVERY](architecture.md#arc-arch-delivery)
Tasks: [VALIDATION-PERF-01](checklist.md#arc-validation-perf-01)
Changes: 2026-12-04 — Record the user-requested plan before implementation; preserve current validation and cleanup policies until the proposal is approved. 2026-12-04 — Implement the approved validation-performance plan; accept source-bound evidence only after focused and full local checks pass. 2026-12-04 — Record passing local full/docs/no-op and feature-off acceptance with source-bound evidence; hosted native timing/installed budgets and isolated cold-build comparisons are not claimed. 2026-12-04 — Reproduce the push-only test failure: the exported real-checkout baseline leaked into disposable Git fixtures. Isolate only fixture validation inputs and add a nested test under the real push environment; retain production baseline and full-release guards. 2026-12-04 — Accept the push-environment fixture fix after reproducing the original failure, passing 22 focused and 57 CI cases with the outer baseline exported, and passing the full gate (275 Rust, 204 QML, all helpers) in 69.97 s. Production selectors and native acceptance boundaries remain unchanged. 2026-12-06 — Prevent runner toolchain conflicts and remove a serial CI dependency while preserving the security gate. 2026-12-07 — Require validation logging to retain the child exit code and readable diagnostics on a legacy console. 2026-12-08 — Require processed, nonempty per-language reports on the tag before any package can publish.

<a id="arc-req-docs-01"></a>
## REQ-DOCS-01 — Documentation ownership and preservation

Status: Active
Contract: Documentation MUST identify its primary audience and authoritative topic owner, keep current implementation guidance distinct from historical assessment, expose navigable topic indexes and retain valid local links/anchors. Inventory and map moves before implementation. Keep canonical ARC locations, IDs, anchors and historical bytes; preserve MERLIN review/migration records, schemas, vectors, screenshots and runtime-consumed templates. Source-bound documentation changes require actual revalidation with prior fingerprints retained. No runtime/scientific/dependency/packaging behavior changes. Complete only after documentation/ARC/skill checks, applicable tests and a verified authorized local helper commit; never push or publish for this task. For each new or revised equation, document its numerical domain, verify it against its scientific owner and visually verify the publication renderer. Record blocked rendering separately from successful local checks. External guides must distinguish core, public language APIs, CLI and desktop capabilities, identify actual artifacts by version and demonstrate supported operations on installed packages without expanding an API. The searchable Python reference MUST be generated from a verified current-source installed wheel, committed as distributable HTML, and checked for exact freshness in full QA and CI. Independent Rust consumers must be able to verify the existing contract from an immutable Git revision without desktop, Python or simulation dependencies.
Architecture: [ARCH-DOCS](architecture.md#arc-arch-docs)
Tasks: [DOCS-01](checklist.md#arc-docs-01), [DOCS-02](checklist.md#arc-docs-02), [DOCS-SPHINX-01](checklist.md#arc-docs-sphinx-01), [PNM-RUST-ACCEPT-01](checklist.md#arc-pnm-rust-accept-01)
Changes: 2026-12-04 — Register the requested documentation review/refactor and authorized local commit, with complete inventory, conservative migrations and protected-evidence validation. 2026-12-04 — Accept two mapped moves with legacy anchors, 83 navigable Markdown pages, unchanged 143 protected files and all original ARC history; full gate passes 275 Rust, 204 QML and all helper suites. Finish with the explicitly authorized local helper commit and verify its actual SHA/message; no push or publication. 2026-12-04 — Reaccept affected source fingerprints after 32 Git, 62 CI, 275 Rust and 204 QML cases plus full local validation of the newly authorized release-message change; retain the verified d929d2a documentation commit and unchanged protected evidence. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified. 2026-12-06 — Retain one README tagline in the title, present the expanded name as a larger heading, remove the italic toolkit description, replace duplicate development prose with a badge and preserve all historical evidence; no commit or push is authorized for this follow-up. 2026-12-07 — Require mathematical meaning, target compatibility and explicit renderer evidence. 2026-12-08 — Extend documentation acceptance to independently consumed Rust and Python interfaces. 2026-12-08 — Extend external API documentation to tracked Sphinx output and installed-wheel freshness verification. 2026-12-19 — Scope independent Rust acceptance at efb533c without reopening earlier milestones. 2026-12-20 — Connect both simulation directions to public measurement examples and scientific validation. Preserve the December 19 inventory and verify generated references. 2026-12-22 — Replace the obsolete development badge with supported CPython versions and the minimum Rust compiler for library users. 2026-12-24 — Separate private working output from published documentation and durable acceptance records. 2026-12-24 — Consolidate historical receipts with lossless source sharing and independent Git verification. 2026-12-24 — Keep only active artwork in the checkout. Preserve nine unused originals in ignored storage and document exact recovery from Git.


<a id="arc-req-release-msg-01"></a>
## REQ-RELEASE-MSG-01 — Tagged release commit identity

Status: Active
Contract: A newly generated RAVEN release commit MUST have the exact first line Release RAVEN vMAJOR.MINOR.PATCH, a blank line, meaningful change bullets and a final nonempty - Tests: line describing the successfully executed local gate. The helper MUST verify the committed message before creating a new tag. Recognize both current and legacy prepared-release subjects when preventing a second bump. Ordinary Feature/BugFix/Documentation messages and existing-tag retries remain unchanged; never rewrite historical commits/tags or infer hosted success from local checks.
Architecture: [ARCH-DELIVERY](architecture.md#arc-arch-delivery)
Tasks: [RELEASE-MSG-01](checklist.md#arc-release-msg-01)
Changes: 2026-12-04 — User requests adoption after read-only review of PDE's new release identity contract; adapt the existing helper without importing PDE or adding a second version owner. 2026-12-04 — Accept exact generated message/tag identity, hook modification rejection, new/legacy prepared-header recovery and unchanged existing-tag retries in 26 local release transactions; 32 Git, 62 CI, 275 Rust and 204 QML cases pass. No actual version bump or release; supply reviewed commit/master commands. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified.


<a id="arc-req-coding-qa-01"></a>
## REQ-CODING-QA-01 — Permanent coding policy

Status: Active
Contract: New and materially modified Python/Rust code MUST follow the existing coding-style owner: meaningful public documentation, explicit strict Python types, cohesive semantic model ownership, stable enum/JSON contracts, missing-value preservation, scientific provenance and bounded resource lifetimes. Reuse Rust/MERLIN calculations. Preserve public APIs and wire encodings; evaluate external validation dependencies only when justified. No broad application refactor or parallel coding standard. Use RAVEN for maintained product naming and first-party contributor attribution. Preserve original years, SPDX license identifiers, upstream notices and legacy upgrade identifiers. Direct imports, including same-organization sources, must preserve provenance, applicable notices and local changes. Verify imported bytes, adapter compatibility and distributed notices through the existing validation gate. Use native manifests for linked dependencies. When tools, installers, builds, tests, QA, benchmarks or diagnostics introduce or change checkout-local output, review its purpose, require the narrowest shared Git directory rule, verify generated and legitimate paths, and review tracked artifacts before any authorized change to the index.
Architecture: [ARCH-CODING-QA](architecture.md#arc-arch-coding-qa)
Tasks: [CODING-QA-01](checklist.md#arc-coding-qa-01)
Changes: 2026-12-06 — Adopt the user-requested permanent Python/Rust engineering rules in existing discoverable skills. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified. 2026-12-06 — Clarify the original encoded RxMER member with a semantic byte alias and member documentation; retain the public raw field, native scaling and unavailable semantics. Revalidate the affected source-bound acceptance after targeted documentation/static checks; no new commit execution is authorized by this follow-up. 2026-12-06 — Accept the member-documentation follow-up after Ruff and strict mypy pass eleven files and 23 ARC regressions pass. Retain previous full/native evidence separately; decoding, runtime field names and scientific algorithms remain unchanged. Supply the reviewed local commit command without executing it. 2026-12-07 — Adopt current RAVEN naming and retain upstream attribution and historical identities. 2026-12-07 — Adopt third-party integration rules for RAVEN and bind QA to its existing QAM provenance. 2026-12-07 — Require reproducible Git exclusions that protect source, fixtures and configuration across checkouts.


<a id="arc-req-coding-qa-02"></a>
## REQ-CODING-QA-02 — Mandatory scoped Python quality

Status: Active
Contract: The single validation runner MUST execute pinned Ruff and strict mypy for its documented Python scope during full validation, retain each command's diagnostics/status and fail on missing tooling, tool failure or input mutation. Documentation-only validation retains its conservative existing route. CI MUST use the same configuration and focused owner. Record baseline deficiencies, narrowly justified exclusions and tool versions; never lower thresholds, suppress broadly or claim an unexecuted tool passed.
Architecture: [ARCH-CODING-QA](architecture.md#arc-arch-coding-qa)
Tasks: [CODING-QA-01](checklist.md#arc-coding-qa-01)
Changes: 2026-12-06 — Enforce applicable Python quality alongside existing ARC/hygiene/Rust/Qt/platform checks, with repository-local tooling only. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified.


<a id="arc-req-coding-qa-03"></a>
## REQ-CODING-QA-03 — Native Python compatibility evidence

Status: Active
Contract: Python QA MUST distinguish static checks, installed-wheel imports, native integration and Rust/CLI parity. Designated Ubuntu CI runners and local supported full validation MUST build a fresh locked wheel and run tests against that installed wheel and the real CLI, retaining units, nulls, errors, exports and original bytes. Serialize Cargo writers and preserve cancellation. Unsupported native targets MUST be explicit; desktop runtime and scientific algorithms remain unchanged.
Architecture: [ARCH-CODING-QA](architecture.md#arc-arch-coding-qa)
Tasks: [CODING-QA-01](checklist.md#arc-coding-qa-01)
Changes: 2026-12-06 — Integrate previously manual wheel acceptance without duplicating native scientific validation in Python. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified.


<a id="arc-req-python-api-01"></a>
## REQ-PYTHON-API-01 — Complete typed decoding coverage

Status: Active
Contract: Python MUST expose generic Rust-owned file identification/header inspection and automatic typed dispatch for all eleven supported PNM identities. Each measurement MUST expose usable typed metadata and family-specific records, original bytes and exact Rust canonical JSON. Preserve PNN1 header-only and unsupported/unknown/version diagnostics; never identify by filename or duplicate the binary registry/parser in Python. Preserve existing CmtsUsOfdmaRxMer imports, constructor, fields, errors and JSON. Binary encoding was outside this decoder-only acceptance; the later [REQ-CODEC-01](requirements.md#arc-req-codec-01) separately governs the explicit codec extension.
Architecture: [ARCH-PYTHON-API](architecture.md#arc-arch-python-api)
Tasks: [PYTHON-API-01](checklist.md#arc-python-api-01)
Feature documentation: [design](../docs/development/features/python-pnm-api/design.md)
Changes: 2026-12-06 — Register complete supported-catalog API coverage, typed records and explicit unsupported identities before implementation. 2026-12-06 — Accept PYTHON-API-01 locally after the full gate passes 79 CI (31 ARC), 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and 23 installed-wheel cases; Ruff/mypy pass 22 source files and 36 skill paths validate. All eleven canonical byte/adapter fingerprints pass. Preserve all 143 protected assets, original ARC history and existing CMTS contracts. Revalidate affected parent receipts without replacing prior attestations. Other native Python targets and hosted CI remain unverified; verify the authorized local helper commit in Git handoff. 2026-12-06 — Separately authorized REQ-CODEC-01 adds lossless encoding after the original decoder-only acceptance; retain this original scope and its evidence.


<a id="arc-req-python-api-02"></a>
## REQ-PYTHON-API-02 — Bounded ownership and scientific parity

Status: Active
Contract: Rust MUST own all decoding, frequency mapping, scaling, validity, scientific analyses and serialization. The binding MUST retain one shared original-byte allocation with safe lifetimes, explicit input/record/output/page budgets, bounded Python materialization and precise errors. Tests MUST compare each installed wrapper against the actual Rust CLI and independent anchors, including nulls, fixed-point values, counters, timestamps, raw bytes, lifetime, repeated decode, truncation and budgets. Document synthetic-only evidence and complexity; do not claim zero-copy or unexecuted platforms.
Architecture: [ARCH-PYTHON-API](architecture.md#arc-arch-python-api)
Tasks: [PYTHON-API-01](checklist.md#arc-python-api-01)
Feature documentation: [design](../docs/development/features/python-pnm-api/design.md)
Changes: 2026-12-06 — Require bounded projections and explicit materialization instead of mechanically copying the legacy eager JSON snapshot across all decoders. 2026-12-06 — Accept PYTHON-API-01 locally after the full gate passes 79 CI (31 ARC), 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and 23 installed-wheel cases; Ruff/mypy pass 22 source files and 36 skill paths validate. All eleven canonical byte/adapter fingerprints pass. Preserve all 143 protected assets, original ARC history and existing CMTS contracts. Revalidate affected parent receipts without replacing prior attestations. Other native Python targets and hosted CI remain unverified; verify the authorized local helper commit in Git handoff.


<a id="arc-req-python-api-03"></a>
## REQ-PYTHON-API-03 — Standards and feature traceability

Status: Active
Contract: Apply the reviewed local PDE principles selectively through RAVEN's existing coding-style owner: strict typing, meaningful private/public documentation, semantic scalar/composite returns, finite-choice contracts, distinct hierarchy responsibilities and compatibility-preserving exports. Keep one subordinate feature owner with reciprocal original ARC and public-guide links, plus a per-family parity matrix. Use existing mandatory QA and source-bound evidence. PDE remains read-only, without remote access or copied private documents. Complete with an inspected verified local helper commit only; never push, tag, merge or publish.
Architecture: [ARCH-PYTHON-API](architecture.md#arc-arch-python-api)
Tasks: [PYTHON-API-01](checklist.md#arc-python-api-01)
Feature documentation: [design](../docs/development/features/python-pnm-api/design.md)
Changes: 2026-12-06 — Adopt the current local PDE semantic-return, hierarchy and subordinate feature-documentation rules while preserving RAVEN ARC/history, public APIs and configured native QA. 2026-12-06 — Accept PYTHON-API-01 locally after the full gate passes 79 CI (31 ARC), 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and 23 installed-wheel cases; Ruff/mypy pass 22 source files and 36 skill paths validate. All eleven canonical byte/adapter fingerprints pass. Preserve all 143 protected assets, original ARC history and existing CMTS contracts. Revalidate affected parent receipts without replacing prior attestations. Other native Python targets and hosted CI remain unverified; verify the authorized local helper commit in Git handoff.


<a id="arc-req-python-api-04"></a>
## REQ-PYTHON-API-04 — Typed compatible serialization adapters

Status: Active
Contract: All affected families MUST construct typed Rust metadata/record adapters from existing domain owners before serialization. Dispatch MUST select concise family adapters. Replace ambiguous optional argument bundles with named options and controlled family/Q-format identifiers with typed domain values; reuse meaningful widths/units/limits. Preserve current canonical JSON bytes and projected field names, nesting, values, nullability, units, precision and ordering. Direct native metadata access MUST avoid reparsing large JSON, while bounded JSON record pages remain an explicit transport boundary. Document the compact constellation reference summary and retain complete canonical scientific data. No parser/scientific/Qt/AI changes or new serialization framework.
Architecture: [ARCH-PYTHON-API](architecture.md#arc-arch-python-api)
Tasks: [PYTHON-API-01](checklist.md#arc-python-api-01)
Feature documentation: [design and findings](../docs/development/features/python-pnm-api/design.md)
Changes: 2026-12-06 — Integrate the user's structured-serialization prompt into the ongoing implementation; review all eleven adapters and current uncommitted PDE guidance separately from reviewed dd6df3b8d23d34940bff6dff453b036aebf4d60e. Preserve before-refactor native projections/canonical hashes for compatibility testing. 2026-12-06 — Accept PYTHON-API-01 locally after the full gate passes 79 CI (31 ARC), 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and 23 installed-wheel cases; Ruff/mypy pass 22 source files and 36 skill paths validate. All eleven canonical byte/adapter fingerprints pass. Preserve all 143 protected assets, original ARC history and existing CMTS contracts. Revalidate affected parent receipts without replacing prior attestations. Other native Python targets and hosted CI remain unverified; verify the authorized local helper commit in Git handoff.


<a id="arc-req-codec-01"></a>
## REQ-CODEC-01 — Lossless typed binary contract

Status: Active
Contract: Rust MUST encode verified supported PNM formats from explicit typed protocol fields and raw values using checked widths, lengths, counts, padding and output limits. Preserve existing decoders, canonical analysis JSON, scientific results and Python compatibility. Expose equivalent Rust/Python lossless text/encoding and structured errors. Independently verified golden fixtures MUST prove B0=B1=B2, typed reconstruction/semantic equality and T1=T2 in memory. Unsupported/unverified formats remain explicit. Independent Rust consumers must be able to verify the existing contract from an immutable Git revision without desktop, Python or simulation dependencies.
Architecture: [ARCH-CODEC](architecture.md#arc-arch-codec)
Tasks: [CODEC-01](checklist.md#arc-codec-01), [PNM-RUST-ACCEPT-01](checklist.md#arc-pnm-rust-accept-01)
Feature documentation: [design](../docs/development/features/pnm-codec/design.md)
Changes: 2026-12-06 — Register the verified implementation and acceptance boundary before source changes. 2026-12-19 — Scope independent Rust acceptance at efb533c without reopening earlier milestones. 2026-12-20 — Freeze the Rust pnm 1.0.0 candidate with unchanged binary and JSON contracts.


<a id="arc-req-codec-02"></a>
## REQ-CODEC-02 — Mandatory source-bound codec gates

Status: Active
Contract: Every relevant git-save MUST run fast golden/error/limit and installed Python parity checks before committing, preserving hygiene and message behavior. git-push MUST retain the central correctness gate and run bounded performance smoke for codec-related changes. Use the same authoritative tests and reject missing tools, failures, unknown classifier states and stale source receipts. Preserve docs routing and never stage private benchmark history. Test success/failure/stale/no-network behavior in isolated repositories. Save and push validation MUST prefer the provisioned checkout QA interpreter, enforce the CPython lifecycle policy before starting work and preserve the selected runtime for child validation commands.
Architecture: [ARCH-CODEC](architecture.md#arc-arch-codec)
Tasks: [CODEC-GATES-01](checklist.md#arc-codec-gates-01)
Feature documentation: [design](../docs/development/features/pnm-codec/design.md)
Changes: 2026-12-06 — Register the verified implementation and acceptance boundary before source changes. 2026-12-08 — Select the checkout QA interpreter for Git validation after reproducing an Ubuntu shell selecting CPython 3.10.


<a id="arc-req-codec-03"></a>
## REQ-CODEC-03 — Local equivalent performance evidence

Status: Active
Contract: Rust/Python benchmarks MUST use equivalent operations, identical golden inputs and optimized builds, excluding build/loading/setup from timing. Measure warm multiple-sample latency, throughput, meaningful quantiles and repeated memory behavior; document unsupported allocation measurements and allocator effects. Compare only compatible accepted local baselines; absent/noisy baselines are unestablished/inconclusive. Keep all machine-specific results ignored/local, never publish them or require private artifacts in fresh clones.
Architecture: [ARCH-CODEC](architecture.md#arc-arch-codec)
Tasks: [CODEC-PERF-01](checklist.md#arc-codec-perf-01)
Feature documentation: [design](../docs/development/features/pnm-codec/design.md)
Changes: 2026-12-06 — Register the verified implementation and acceptance boundary before source changes.


<a id="arc-req-codec-04"></a>
## REQ-CODEC-04 — Standalone native Python distribution

Status: Active
Contract: The existing raven-pnm package MUST expose codec functionality without Qt, the desktop executable or an entire UI source download. Prepare architecture-specific native CPython wheels for Ubuntu/Linux x64, Windows x64 and macOS arm64/x64 with the existing pinned PyO3/maturin stack. Use the policy-defined minimum CPython stable ABI where supported, audit package contents and test actual installed imports. Provide reproducible build/install/CLI docs and manually invokable build-only CI; no package publication or cross-platform runtime claim without execution. Desktop controls remain deferred by explicit user selection.
Architecture: [ARCH-CODEC](architecture.md#arc-arch-codec)
Tasks: [CODEC-PACKAGE-01](checklist.md#arc-codec-package-01), [CODEC-PACKAGE-02](checklist.md#arc-codec-package-02)
Feature documentation: [design](../docs/development/features/pnm-codec/design.md)
Changes: 2026-12-06 — Integrate the user-requested standalone OS packages within the same canonical feature and retain core/CLI-only desktop scope. 2026-12-07 — Supersede the original cp310 wheel target for future builds. 2026-12-07 — Protect the reviewed wheel license text from platform newline conversion and retain the exact-byte audit.


<a id="arc-req-direction-01"></a>
## REQ-DIRECTION-01 — Direction workspaces

Status: Active
Contract: RAVEN MUST route by Rust identity, distinguish RF direction from collection point, preserve neutral fallback and loaded sessions, and relocate downstream FEC to the sidebar without changing the simulator. The downstream performance input dialog MUST accept one to three local captures per drop, classify by content, retain other roles across drops, and preserve accepted inputs on failure. Continue requires the modulation profile and RxMER.
Architecture: [ARCH-DIRECTION](architecture.md#arc-arch-direction)
Tasks: [RAVEN-P1](checklist.md#arc-raven-p1)
Feature documentation: [design](../docs/development/features/direction-workspaces/design.md)
Changes: 2026-12-06 — Map roadmap phase 1 to the original ARC without a competing status baseline. 2026-12-08 — Add incremental drag-and-drop to downstream OFDM Profile Performance inputs.


<a id="arc-req-direction-02"></a>
## REQ-DIRECTION-02 — Synthetic upstream measurements

Status: Active
Contract: RAVEN MUST generate specification-backed deterministic aligned PNN105 and current PNN6 fixtures, mean 36 dB and population SD 0.75 dB within quarter-dB quantization, with raw provenance and exact codec/Python parity.
Architecture: [ARCH-DIRECTION](architecture.md#arc-arch-direction)
Tasks: [RAVEN-P2](checklist.md#arc-raven-p2)
Feature documentation: [design](../docs/development/features/direction-workspaces/design.md)
Changes: 2026-12-06 — Map roadmap phase 2 to the original ARC without a competing status baseline. 2026-12-06 — Select 3800 active carriers, physical indices 148–3947, within the 4096-point upstream FFT; preserve source and CM/interface distinctions. 2026-12-20 — Verify the two upstream fixture equations with GitHub math delimiters and preserve the original inputs and numerical expectations.


<a id="arc-req-direction-03"></a>
## REQ-DIRECTION-03 — CMTS RxMER collections

Status: Active
Contract: RAVEN MUST reuse bounded import, aggregation, decimation and playback; isolate upstream source/interface/grid identities, preserve missing values, and provide native import, zoom, export, reports and prepared questions.
Architecture: [ARCH-DIRECTION](architecture.md#arc-arch-direction)
Tasks: [RAVEN-P3](checklist.md#arc-raven-p3)
Feature documentation: [design](../docs/development/features/direction-workspaces/design.md)
Changes: 2026-12-06 — Map roadmap phase 3 to the original ARC without a competing status baseline. 2026-12-06 — Keep raw quarter-dB source values/hashes and isolate CM/CCAP/RPD/interface/grid/version/averaging/PreEq metadata before epoch ordering; expose upstream collections through shared native controls and offline reports.


<a id="arc-req-direction-04"></a>
## REQ-DIRECTION-04 — Upstream IUC performance

Status: Active
Contract: RAVEN MUST review and pin an immutable public MERLIN upstream API only when this phase starts; validate associations and delegate all OFDMA/FEC science, cancellation and results. Record precise upstream blockers instead of duplicating algorithms. Accept one to three local files dropped together or individually in any order. Identify setup, CMTS RxMER and optional current Pre-EQ by content. Reject duplicate roles and invalid drops without replacing a usable selection. Validate the combined sources with MERLIN before publishing a complete drop. Show pending compatibility for partial input. Preserve native browse and explicit IUC selection on Continue. Support setup allocation or a positive exact payload per selected IUC in bits, bytes, KiB or MiB. Reject invalid or inadmissible changes before replacing the session. Expose the accepted traffic in the workspace and export. About must display the bundled MERLIN release and short Git revision. Keep Start and Stop visible at the upper right. Enable Start only for an idle prepared session and Stop only for an active run awaiting its first stop request. Indicate running and stopping until the worker returns. Show configured QAM on IUC hover before and after preparation, independent of chart zoom. Identify multiple distinct data orders as MixModulation, excluding zero loading. Present all completed, partial, failed and unstarted results together in an on-demand FEC dialog. Each IUC chip must expose its configured modulation on hover. Compare outcomes and counters without selecting or paging between IUCs. Show IUC Performance Results immediately to the left of Start. Traffic mode and payload unit must remain legible in both themes when closed and when selecting an option.
Architecture: [ARCH-DIRECTION](architecture.md#arc-arch-direction)
Tasks: [RAVEN-P4](checklist.md#arc-raven-p4), [MERLIN-V090-01](checklist.md#arc-merlin-v090-01), [MERLIN-V092-01](checklist.md#arc-merlin-v092-01), [MERLIN-V101-01](checklist.md#arc-merlin-v101-01)
Feature documentation: [design](../docs/development/features/direction-workspaces/design.md)
Changes: 2026-12-06 — Map roadmap phase 4 to the original ARC without a competing status baseline. 2026-12-06 — Require an explicit source-preserving setup document with advertised IUCs, synthetic scheduling settings and external CM/CMTS/interface/time association. Native CMTS RxMER and optional current Pre-EQ remain original bytes. Each selected IUC retains independent outcomes and provenance; missing observed metrics remain unavailable. 2026-12-06 — Preserve both path and foreign decoder identities with explicit core manifest selectors and source-aware local version propagation. Retain native full-carrier IUC outcomes separately from heavy decoder/waveform histories; preserve bypassed-bank hashes and bounded offline report scope. 2026-12-06 — Display selected IUC bit loading and ideal Shannon MER against the physical probe grid before a run. Show the five CMTS receiver settings from the accepted configuration. 2026-12-06 — Expand result chips across the available row width, including after wrapping. 2026-12-06 — Accept one to three local files dropped together or individually in any order. Identify setup, CMTS RxMER and optional current Pre-EQ by content. Reject duplicate roles and invalid drops without replacing a usable selection. Validate the combined sources with MERLIN before publishing a complete drop. Show pending compatibility for partial input. Preserve native browse and explicit IUC selection on Continue. 2026-12-06 — Add exact per-IUC payload control while retaining setup allocation as the default. 2026-12-06 — Track the requested IUC Start/Stop controls and native activity indication. 2026-12-06 — Track full-profile IUC hover labels and a selectable FEC results dialog. 2026-12-06 — Supersede the paged FEC view with simultaneous IUC rows and chip modulation tooltips. 2026-12-06 — Track IUC result placement and dropdown contrast. 2026-12-07 — Keep Results, Start and Stop visible and right-aligned in a 520-pixel workspace, including with larger button text. 2026-12-07 — Keep the right edge of the Stop button inside the viewport after resizing with enlarged text. 2026-12-07 — Keep all three IUC actions and their complete labels visible with enlarged text in the narrow workspace. 2026-12-19 — Assess MERLIN v0.9.0 against the accepted adapter and independent PNM boundaries. 2026-12-20 — Validate v0.9.2 against the existing adapter and independent reference cases. 2026-12-21 — Compare MERLIN v1.0.1 with both adapters using the v1.0.0 production baseline.


<a id="arc-req-direction-05"></a>
## REQ-DIRECTION-05 — Cross-direction validation

Status: Active
Contract: RAVEN MUST execute scientific, codec, installed Python, Qt, report, cancellation and resource regressions plus existing local optimized benchmarks; preserve historical evidence and keep machine histories ignored.
Architecture: [ARCH-DIRECTION](architecture.md#arc-arch-direction)
Tasks: [RAVEN-P5](checklist.md#arc-raven-p5)
Feature documentation: [design](../docs/development/features/direction-workspaces/design.md)
Changes: 2026-12-06 — Map roadmap phase 5 to the original ARC without a competing status baseline. 2026-12-06 — Begin Phase 5 after verified local predecessor a943b3db1669fd5fcaec3ab0fecf42ac01ed35ed; preserve source-bound history, direction-specific ownership and external acceptance limits.


<a id="arc-req-direction-06"></a>
## REQ-DIRECTION-06 — Feature-completeness assessment

Status: Active
Contract: RAVEN MUST assess verified, insufficiently validated, in-progress, deferred and blocked capabilities against original ARC, scientific, API, platform, documentation and release gaps. Do not claim v1 readiness or publish.
Architecture: [ARCH-DIRECTION](architecture.md#arc-arch-direction)
Tasks: [RAVEN-P6](checklist.md#arc-raven-p6)
Feature documentation: [design](../docs/development/features/direction-workspaces/design.md)
Changes: 2026-12-06 — Map roadmap phase 6 to the original ARC without a competing status baseline. 2026-12-06 — Begin Phase 6 after verified local predecessor ee3a64818dd7db68f15f544695d712083002afa5; preserve source-bound history, direction-specific ownership and external acceptance limits.


<a id="arc-req-direction-07"></a>
## REQ-DIRECTION-07 — Directional source ownership and legacy migration

Status: Active
Contract: New Phase 3 CMTS collection analysis MUST live under crates/core/src/pnm/analysis/upstream/rxmer/ and new upstream presentation under apps/qt/qml/upstream/rxmer/. Phase 4 IUC presentation MUST live under qml/upstream/iuc-performance/ while MERLIN integration remains in its RAVEN simulation adapter. Shared algorithms MUST retain one common owner; preserve public Rust/Python paths and scientific/wire behavior through deliberate compatibility exports. After Phase 6, RAVEN-P7 MUST review and migrate remaining legacy analysis, shell, shared controls and directional presentation owners, updating registrations, resources, imports, tests and documentation. Do not create empty placeholders or mechanically symmetric duplicates, and do not bulk-migrate legacy files during Phase 3.
Architecture: [ARCH-DIRECTION](architecture.md#arc-arch-direction)
Tasks: [RAVEN-P3](checklist.md#arc-raven-p3), [RAVEN-P4](checklist.md#arc-raven-p4), [RAVEN-P7](checklist.md#arc-raven-p7)
Feature documentation: [design](../docs/development/features/direction-workspaces/design.md)
Changes: 2026-12-06 — Add the user's mandatory ownership/timing refinement to the original ARC; retain all accepted milestones and existing compatibility contracts. 2026-12-06 — Begin Phase 7 after verified local predecessor 455317689d7150e857095062973d7a2f38bca7a6; preserve source-bound history, direction-specific ownership and external acceptance limits. 2026-12-06 — Verify final Phase 7 local helper commit 1715c6f4cee2f8d787ff4b19aa3a5283568b7bd6; all seven milestone SHAs are recoverable from the original checklist and Git history. No remote or release operation occurred.

<a id="arc-req-footprint-01"></a>
## REQ-FOOTPRINT-01 — Reproducible feature resource evidence

Status: Active
Contract: New and materially changed features MUST record applicability, accountable owner, comparison baseline, evidence classification, limitations and verification plan for source, dependencies, build and runtime costs. Owners MUST reconcile material changes, lifecycle cleanup, capacity, soak coverage and artifact identity at acceptance. Only approved canonical requirements may set or change limits. Missing mandatory candidate evidence blocks acceptance. Apply the process incrementally.
Architecture: [ARCH-ARC](architecture.md#arc-arch-arc)
Tasks: [RESOURCE-FOOTPRINT-01](checklist.md#arc-resource-footprint-01)
Feature documentation: [design](../docs/development/features/resource-footprint/design.md)
Changes: 2026-12-16 — Adopt feature-level footprint management and retain existing package budgets.

<a id="arc-req-arc-04"></a>
## REQ-ARC-04 — Bounded development and recoverable handoff

Status: Active
Contract: Each active feature MUST bind one current handoff to its authorized, dependency-ready checkpoint. Verify Git, ownership, source and evidence freshness before resuming. Reuse valid findings and focused tests while preserving required full acceptance gates. Save reviewed work through an authorized local commit or a scoped, independently verifiable patch when needed. Require separate authority for scope expansion and external operations.
Architecture: [ARCH-ARC](architecture.md#arc-arch-arc)
Tasks: [DEV-WORKFLOW-01](checklist.md#arc-dev-workflow-01)
Feature documentation: [workflow design](../docs/development/features/incremental-development/design.md)
Changes: 2026-12-17 — Add interruption recovery and execution boundaries to the original governance contract. 2026-12-17 — Keep the historical workflow request discoverable without treating it as active execution authority.

<a id="arc-req-sid-01"></a>
## REQ-SID-01 — FBC acquisition and preprocessing

Status: Active
Contract: Use the authoritative downstream spectrum decode and checked bin centers. Preserve source identity, raw order, amplitudes and acquisition settings. Keep masks, derived samples and original indices separate. Scale processing to physical resolution and abstain when context is inadequate. Bound allocation before deriving a grid and reject mismatched masks. Keep gaps and short runs out of the derived trace.
Architecture: [ARCH-SID](architecture.md#arc-arch-sid)
Tasks: [SID-01](checklist.md#arc-sid-01)
Feature documentation: [SID design](../docs/development/features/fbc-spectrum-impairment-detection/design.md)
Changes: 2026-12-23 — Define the SID contract before implementation. Define explicit downstream selection and physical window coverage.

<a id="arc-req-sid-02"></a>
## REQ-SID-02 — Spectral features and localization

Status: Active
Contract: Detect the supported spectral shapes on measured regions with explicit units, reference checks and uncertainty. Return all overlapping candidates with disjoint zero-based inclusive ranges per instance. Count the union once. Amplitude ripple alone cannot establish phase or fault distance.
Architecture: [ARCH-SID](architecture.md#arc-arch-sid)
Tasks: [SID-02](checklist.md#arc-sid-02)
Feature documentation: [SID design](../docs/development/features/fbc-spectrum-impairment-detection/design.md)
Changes: 2026-12-23 — Define the SID contract before implementation. 2026-12-23 — Implement experimental spectral candidates, robust evidence and the separate Rust report contract. Keep field accuracy and visual review open. 2026-12-23 — Document the experimental SID equations, decision rules, reproducible examples and limits.

<a id="arc-req-sid-03"></a>
## REQ-SID-03 — Explainable statistical classification

Status: Active
Contract: Implement justified statistical or unsupervised methods in Rust. Record parameters, scaling and seeds. Separate detection strength, classification support and severity. Preserve ambiguous results and never infer confirmed physical causes from clusters.
Architecture: [ARCH-SID](architecture.md#arc-arch-sid)
Tasks: [SID-03](checklist.md#arc-sid-03)
Feature documentation: [SID design](../docs/development/features/fbc-spectrum-impairment-detection/design.md)
Changes: 2026-12-23 — Define the SID contract before implementation. 2026-12-23 — Implement experimental spectral candidates, robust evidence and the separate Rust report contract. Keep field accuracy and visual review open. 2026-12-23 — Compare the frozen detector with a deterministic two-means baseline on new fractional-grid unit vectors.

<a id="arc-req-sid-04"></a>
## REQ-SID-04 — Independent Rust API and analysis JSON

Status: Active
Contract: Expose typed input, configuration, errors and results without desktop or Python dependencies. Serialize a separate versioned report with provenance, status, methods, units, frequency and bin ranges, evidence, limitations and summaries. Preserve lossless PNM contracts.
Architecture: [ARCH-SID](architecture.md#arc-arch-sid)
Tasks: [SID-04](checklist.md#arc-sid-04)
Feature documentation: [SID design](../docs/development/features/fbc-spectrum-impairment-detection/design.md)
Changes: 2026-12-23 — Define the SID contract before implementation. 2026-12-23 — Implement experimental spectral candidates, robust evidence and the separate Rust report contract. Keep field accuracy and visual review open.

<a id="arc-req-sid-05"></a>
## REQ-SID-05 — Automatic Spectrum Analyzer analysis and reporting

Status: Active
Contract: Render the source first and start analysis automatically off the UI thread. Support bounded cancellation, supersession, configuration reruns, selectable overlays, table, zoom, engineering reports and no-clobber JSON export in the existing workflow.
Architecture: [ARCH-SID](architecture.md#arc-arch-sid)
Tasks: [SID-05](checklist.md#arc-sid-05)
Feature documentation: [SID design](../docs/development/features/fbc-spectrum-impairment-detection/design.md)
Changes: 2026-12-23 — Define the SID contract before implementation. 2026-12-23 — Connect the original spectrum to asynchronous experimental SID, chart overlays, engineering reports and separate JSON export.

<a id="arc-req-sid-06"></a>
## REQ-SID-06 — Independent synthetic corpus and demonstrations

Status: Active
Contract: Generate seeded, versioned, openable spectra through supported PNM encoding. Derive truth from injection parameters independently of the detector. For derivatives of existing FBC examples, preserve acquisition fields and every sample outside injection support. Limit truth to the introduced changes. Separate numerical tests, full captures, desktop demos and authorized external labels. Provide an individual native render and an initially unchecked human review item for every synthetic capture. Keep visual review separate from scientific acceptance. Demonstrate actual detector output in the application.
Architecture: [ARCH-SID](architecture.md#arc-arch-sid)
Tasks: [SID-06](checklist.md#arc-sid-06), [SID-DEMO](checklist.md#arc-sid-demo)
Feature documentation: [SID design](../docs/development/features/fbc-spectrum-impairment-detection/design.md)
Changes: 2026-12-23 — Define the SID contract before implementation. 2026-12-23 — Package versioned experimental spectrum examples with injection truth and compare automatic and context-aware performance.

<a id="arc-req-sid-07"></a>
## REQ-SID-07 — Scientific validation and resource acceptance

Status: Active
Contract: Measure classification and localization against independent truth with reviewed class-specific tolerances. Preserve measurement, codec, simulation and desktop regressions. Record matched resource evidence under RESOURCE-FOOTPRINT-01 and limit claims to demonstrated domains. Identify SID as Experimental in all user-facing documentation, examples, results and reports. Retain this designation until a separate evidence-based review approves a change.
Architecture: [ARCH-SID](architecture.md#arc-arch-sid)
Tasks: [SID-07](checklist.md#arc-sid-07)
Feature documentation: [SID design](../docs/development/features/fbc-spectrum-impairment-detection/design.md)
Changes: 2026-12-23 — Define the SID contract before implementation. 2026-12-23 — Package versioned experimental spectrum examples with injection truth and compare automatic and context-aware performance.

<a id="arc-req-sid-08"></a>
## REQ-SID-08 — Experimental classification evidence

Status: Active
Contract: Extend the existing detector with segmented ripple, excess energy, waveform product matching and contextual transitions. Preserve v1. Localize in original bins and report ambiguity, alternatives and corroboration. Account for all fifteen research classes without asserting physical causes.
Architecture: [ARCH-SID](architecture.md#arc-arch-sid)
Tasks: [SID-08](checklist.md#arc-sid-08)
Feature documentation: [SID design](../docs/development/features/fbc-spectrum-impairment-detection/design.md)
Changes: 2026-12-24 — Require experimental classification evidence and separate cause attribution from measured features. 2026-12-24 — Freeze the development catalog and register the evidence matrix. 2026-12-24 — Build independent development, withheld and measured FBC injection plans. 2026-12-24 — Measure varying ripple amplitude and period on contiguous original-bin runs. 2026-12-24 — Measure excess bands and reference-relative floor changes without service attribution. 2026-12-24 — Test harmonic and intermodulation coincidences against a linear waveform control. 2026-12-24 — Distinguish sampled filter responses from supplied adjacent level expectations. 2026-12-24 — Expose versioned Rust evidence through the installed native Python module. 2026-12-24 — Use the existing Qt SID worker, report path and demo catalog for schema 2. 2026-12-24 — Evaluate frozen detectors on independent splits, verify original bytes and record resource costs. 2026-12-24 — Use the installer manifest path rules for nested SID truth files and references so Windows preflight checks the same entries as Linux and macOS.

<a id="arc-req-sid-py"></a>
## REQ-SID-PY — Experimental Python access to Rust SID

Status: Active
Contract: The optional raven_pnm package MUST provide typed access to the same Rust SID inputs, configuration, results, errors and versioned JSON as direct Rust callers. Preserve exact original-bin coverage, metrics, uncertainty and provenance. Keep scientific computation and serialization in Rust, independent of Qt and Python. Preserve existing Python decoding and codec contracts.
Architecture: [ARCH-SID](architecture.md#arc-arch-sid)
Tasks: [SID-PY](checklist.md#arc-sid-py)
Feature documentation: [SID design](../docs/development/features/fbc-spectrum-impairment-detection/design.md)
Changes: 2026-12-23 — Include Python parity in the approved SID scope. 2026-12-23 — Expose experimental SID through the typed Python package and compare installed results with Rust.
