# RAVEN canonical checklist

This is the original authoritative ARC record at its established path. Active
records follow the preserved history. Read [the ARC workflow](../docs/development/arc.md).

The pre-governance content is retained verbatim, including superseded statements
and historical check marks. It is not fresh acceptance evidence. Its private
working-document links can be unavailable in a fresh clone. ARC-02 explicitly
defers retrospective ownership/evidence backfill; do not certify those marks.

<details>
<summary>Preserved pre-ARC record — historical, not current acceptance</summary>

<!-- ARC-HISTORY sha256=77d3ec0ca22e91ad4596378a584caad9bc07c48f1c78a9fcf1d8228b4e0855db -->
# Development validation checklist

[Architecture narrative](architecture.md) · [Feature notes](features/README.md)

This is an active checklist, not a claim that every check ran in this cleanup.
Feature-specific results remain with their investigation or CI run. The prior
accumulated log is [archived](archive/original-checklist.md).

## Existing foundations to preserve

- Central identity registry, shared PnmHeader and concrete from_header decoders.
- Original-byte ownership and borrowed parser payloads; checked lengths/offsets.
- One test file per parser plus independent fixed-point/DSP and JSON checks.
- CLI dispatch and bounded no-clobber exports, independent of Qt.
- Nine native measurement views, file open/drop and System/Light/Dark appearance.
- Pinned local dependencies, version consistency, pre-push validation.
- Shared six-platform validation and tag-gated native packaging/lifecycle jobs.

## Before completing a parser or scientific change

- [ ] Record exact versioned source evidence and any ambiguity under specs/.
- [ ] Keep routing centralized and shared header behavior composed.
- [ ] Check real fixture metadata and independently calculated sample values.
- [ ] Exercise truncation, version/type, length, overflow and sentinel cases.
- [ ] Verify core JSON and CLI output; document desktop-specific differences.
- [ ] Run Rust formatting, locked tests and Clippy with warnings denied.
- [ ] Run Qt Rust/QML checks for changed capture or presentation contracts.
- [ ] Update architecture, format documentation, examples and affected feature note.

## Before a release

- [ ] Confirm clean master and VERSION/Cargo metadata consistency.
- [ ] Run the local pre-push gate; inspect the exact hosted matrix results.
- [ ] Require native package lifecycle checks and measured size/checksum reports.
- [ ] Verify install instructions, screenshots and draft asset completeness.
- [ ] Keep public publication, external signing and system installation explicit.

## Open capabilities and validation gaps

- [ ] Consolidate spectrum/channel-estimation derived exports into shared core
  before claiming complete desktop/CLI JSON parity.
- [ ] Validate each new workflow revision on hosted Windows and macOS runners.
- [ ] Obtain a real latency capture; retain synthetic-only labeling until validated.
- [ ] Implement symbol payload decoding only with complete evidence.
- [ ] Design optional retrieval, compatible aggregation and persistent history.
- [ ] Design general cancellation/progress and desktop raw-byte inspection.

- [ ] Inspect explicit Windows QML reports after pushing diagnostics; v0.1.4
  failed without assertions, so the underlying QML cause is still unconfirmed.

## Application updates

- [x] Validate stable-version comparison, bounded HTTP, missing release and failures.
- [x] Verify About and green chip share state in both themes with mocked updates.
- [x] Keep native smoke tests offline and capture operations independent.
- [x] Keep installer handoff deferred until real packages are available.

## Temporary Ubuntu-only delivery

- [ ] Validate the tag-only Ubuntu 22.04 workflow on GitHub after pushing.
- [ ] Test upgrade between two actual successful DEB versions.
- [ ] Resolve Windows/macOS QML failures before restoring automatic full CI.
- [ ] Restore full tag delivery and remove temporary workflow together.

## Viewer source organization

- [x] Validate relocated viewer tests and Qt imports with unchanged JSON exports.
- [x] Validate the new skill through canonical and both discovery paths.

## Ubuntu in-app updates and automatic publication (2026-11-04)

See [implementation design](features/ubuntu-in-app-update/design.md).
Rust services under `apps/viewer/src/updates/ubuntu/` own metadata, downloads,
root-staged verification and apt. Qt exposes progress, cancel and explicit restart.
User authorized automatic publication after existing checks and remote-byte
verification; the temporary Ubuntu-only scope remains. No publication occurred
from this local work. Hosted upgrade/Polkit confirmation remains pending.


## Multi-OS installer delivery

- [x] Configure one automatic multi-OS tag workflow and remove duplicate tag trigger.
- [x] Add x64 MSI authoring, stable family/components and OS-owned lifecycle.
- [x] Keep Mac arm64/Intel DMGs and Ubuntu 22 baseline lifecycle on 22/24/26.
- [x] Keep Windows native file dialogs enabled and require Windows platform plugin.
- [x] Update per-OS docs, Windows 11 security guidance and lean Ubuntu manual install.
- [x] Validate local Python, QML, Rust/Qt, workflow structure and actionlint.
- [x] Verify first full matrix and installer/lifecycle gates: v0.2.2, publication retry passed.
- [ ] Verify Windows 11 UAC/SmartScreen and native Open/Save interactively.
- [ ] Verify both Mac architecture DMGs and Gatekeeper workflow interactively.
- [ ] Verify real installed Ubuntu auto-restart handoff on next release.

## Installer branding and bundled examples

- [x] Embed Windows GUI ICO and Mac bundle ICNS from existing artwork.
- [x] Add navy/teal WiX art and optional desktop shortcut; retain Start menu.
- [x] Package only nine approved sanitized binaries with notices/provenance.
- [x] Resolve initial Open folder from installed executable; Home fallback.
- [x] Test source hashes, resource discovery and all nine deployed Linux exports.
- [x] Update per-OS/development/user docs, architecture and three skills.
- [x] Update --development tools without installing on this VM.
- [x] Pass local gate, 35 QML tests, 32 release tests and installer/shell checks.
- [ ] Pass new MSI opt-in/out, PE icon and shortcut-removal hosted checks.
- [ ] Pass new Mac ICNS and installed sample checks on both native CPUs.
- [ ] Inspect wizard navigation and native icons on Windows/macOS desktops.

## Release latency reduction

- [x] Share ccache compiler configuration between Linux and both Mac hosts.
- [x] Let Ubuntu lifecycle jobs overlap the other five native release jobs.
- [x] Require all individual Ubuntu lifecycle results for Linux publication.
- [x] Validate local gate, workflow lint and updated release skill links.
- [ ] Measure compatible hosted cache hits and lifecycle overlap on the next tag.

## Windows button contrast and compact About

- [x] Paint both foreground and background for About and Open capture actions.
- [x] Remove requested About text blocks and prototype title-bar suffix.
- [x] Pass 55 QML tests including rendered contrast across four appearances.
- [x] Pass full local gate and compiled Qt resource build.
- [ ] Confirm installed Windows dark/light rendering interactively.

## Estimated constellation MER overlay

- [x] Verify existing s2.13 decoding and embedded hard-reference normalization.
- [x] Calculate full-capture MER/powers/statuses in Rust; share CLI/desktop JSON.
- [x] Pair each received sample by actual supported QAM geometry.
- [x] Add compact corner overlay without changing chart margins or controls.
- [x] Cover independent math, exceptional cases, QAM oracle and zoom invariance.
- [x] Cover QML updates, toggles, resize and mouse passthrough.
- [x] Update user/format/developer docs and complete CLI JSON example.
- [x] Pass full local gate and compare actual CLI with independent fixture math.
- [ ] Validate installed Windows/macOS overlay behavior on native hosts.

## Spectrum WindowAvg and guide pictures

- [x] Implement approved linear-power reflected averaging in Rust.
- [x] Preserve source-based zoom, trace budgets and capture exports.
- [x] Add positive N input, WindowAvg and initially disabled Show average toggle.
- [x] Test power math, huge windows, gaps and large level transitions.
- [x] Test rendered red trace and visibility controls in dark/light themes.
- [x] Pass full local pre-push gate and native build.
- [x] Refresh Spectrum and Constellation dark/light screenshots and inspect them.

## Spectrum range integration and frequency tabs

- [x] Add shared Rust ENBW-corrected dBmV integration with fractional edges.
- [x] Add Rust Hz/kHz/MHz/GHz conversion and capture-bound validation.
- [x] Add Calculate power drag and Frequency dialog to spectrum context menu.
- [x] Share capture bytes across bounded independently averaged/zoomed tabs.
- [x] Document equations, 75-ohm cancellation and numeric assumptions.
- [x] Complete full gate and actual native range-tab flow verification.
- [x] Verify mute restoration and closing derived tabs in native dark/light UI.
- [x] Refresh range-power and Frequency dialog pictures for both themes.

## Coefficient I/Q modes

- [x] Verify actual-coordinate dot bounds, exclusions, zeros and endpoints.
- [x] Verify DS and both upstream fixtures preserve first/last I/Q coordinates.
- [x] Test Dots/Density switching and rendered blue/red cells in both themes.
- [x] Pass Qt native checks and document interpretation and display sampling.

## RxMER bit-loading popup

- [x] Review pinned PyPNM, CMTS and WebUI selection-insights source.
- [x] Produce a Rust-calculated fixture graph proof and record model differences.
- [x] Review popup and initial model selection with the user.
- [x] Implement shared Rust analysis/serialization and CLI integration.
- [x] Implement bounded capture DTO, stale-result handling and native Qt popup.
- [x] Validate weakest-carrier behavior, missing values, thresholds and margins.
- [x] Validate original-sample range analysis before display decimation.
- [x] Refresh user docs and native screenshots after implementation.

- [x] Extend RxMER design proof with Rust-calculated gross-rate chip/scenarios.
- [x] Verify 8192-QAM cap versus optional 16384-QAM and OSSI Table 72 defaults.
- [x] Implement uniform gross-rate JSON/CLI sharing and data-role assumptions.
- [x] Test count/spacing, caps, unsupported scenarios, overflow and overhead labels.

## Full-capture Modulation & Capacity

- [x] Reproduce full 7480-carrier analysis and identify WebUI target coverage.
- [x] Rename menu and dialog; start with OSSI candidate defaults by user choice.
- [x] Test full range, limiting carrier and alternate policy before decimation.
- [x] Show completed/no-uniform-result status in dark/light QML tests.
- [x] Refresh native screenshots with the new title/default.
- [x] Verify dirty-control border in dark/light native captures and QML tests.

## Proposed US Pre-EQ correction prediction

- [x] Review OSSI3.1/4.0 file tables and PHY3.1 adjustment semantics.
- [x] Record header exceptions, Q-format difference and file-time limitations.
- [x] Confirm apply-correction-then-delta intent with user.
- [x] Record equal-time fixture pair and synthetic positive-test strategy.
- [x] Review proposed required Adjust/Set selection and comparison UI.
- [x] Implement shared Rust validation, prediction, delta and JSON/CLI.
- [x] Add bounded session, gutter attachment and stale-worker handling.
- [x] Validate math, mismatches, timestamps, exports and dark/light UI.
- [x] Update measurement guides, README links and native screenshots.

- [x] Propose paired Pre-EQ traces and shading with gain-versus-power distinction.
- [x] Validate joint trace sampling, shading and coefficient-power ratio math.

- [x] Build demo-pair Rust calculation and dark/light shaded graph proof.
- [x] Keep equal-time rejection visible and separate gain offset from magnitude span.
- [ ] Validate prediction with real before/correction captures and update mode.

- [x] Select a supplied lab pair by matching fields and nearest newer file time.
- [x] Generate raw and explicitly level-aligned comparison previews in both themes.
- [ ] Confirm actual RNG-RSP mode and application history for modem validation.

## RxMER Playback

See [feature validation](features/rxmer-playback/checklist.md).

## Default workspace navigation

See [workspace validation](features/workspace-navigation/checklist.md).

## Windows About uninstall shortcut

See [validation checklist](features/windows-about-uninstall/checklist.md).

## Demo MAC hygiene and About support

- [x] Implement single/multi-CM aliases, archive traversal and standalone checks.
- [x] Connect SW-QA hygiene to pre-push and CI; update skill/tool/user docs.
- [x] Add Rust-built Report issue draft and themed About action.
- [x] Finish workspace, Qt and native Linux validation (171 Rust, 114 QML,
  4 Qt adapter, 9 hygiene tests; tooling, Clippy, formatting and build passed).
- [ ] Verify native Windows Settings/browser and macOS browser handoff.

## Installer demo archives

- [x] Register sanitized expanded demo sources and exact file manifests.
- [x] Require checks before shared build-time ZIP generation for all installers.
- [x] Document skill, installed folders and source preparation workflow.
- [x] Complete source, generated bundle and installed-resource contract tests
  (48 release tests, 9 hygiene tests; local bundle and relocated resource checks).
- [ ] Verify new native DEB/MSI/DMG builds and size budgets in hosted CI.

RAVEN identity migration: see docs/development/rebranding.md and development/raven-rebrand/assessment.md. Public APIs and scientific algorithms are preserved; native installer lifecycle evidence remains platform-specific.

RAVEN migration local checks complete; native lifecycle, GitHub cutover and release remain pending. Detailed state: development/raven-rebrand/checklist.md.

## MERLIN FEC adapter

- [x] Pin optional upstream Rust engine without pnm-input/Qt/Python coupling.
- [x] Bridge profile, RxMER and channel-estimate originals plus core JSON.
- [x] Reuse typed preflight, cancellation, settings and report/error models.
- [x] Add fixture-backed contracts and explicit feature validation in CI.
- [x] Complete local feature-on/off tests, Clippy and Qt compatibility checks.
- [x] Add licensed 192 MHz / 8 MHz notch JSON demo and native Rust example.
- [ ] Future: native FEC workspace controls, worker lifecycle and result panes.

## OFDM Profile Performance

- [x] Independent left-gutter workspace and native input selection.
- [x] Required modulation profile/RxMER and optional CH-EST with MCE.
- [x] Rust preflight, profile IDs, explicit capture-time tolerance.
- [x] Bounded dB overlay, PLC shading, zoom, worker-owned FEC and cancellation.
- [x] Scoped compact FEC/LDPC results and user/design documentation.
- [ ] Hosted Windows/macOS runtime and installer-size evidence for this feature.

See docs/development/ofdm-profile-performance.md for maintained design and validation.

- [x] OFDM checkbox selection with bounded, independent profile batches.
- [x] Shared overlay display budget and per-profile FEC/LDPC table rows.
- [x] Reject stale selections after replacing capture inputs.


## AI Assistance groundwork

- [x] Add four-provider Rust session configuration without network or persistence.
- [x] Add clickable Off chip and shared System AI setup popup in both themes.
- [x] Verify secret exclusion, input bounds, disable/forget and native bridge.
- [x] Update setup/Home screenshots and local validation record.
- [ ] Complete remaining evidence, approval, provider, history and accounting work
  in the [seven-stage AI plan](features/ai-analysis/plan.md).


## OFDM OpenAI review — first functional slice

- [x] Copy bounded native evidence and effective settings; keep scopes/provenance.
- [x] Add closed schemas, deterministic findings and exact count serialization.
- [x] Freeze full request/destination; approve once; invalidate on context change.
- [x] Add explicit OpenAI model-access test and one-shot inference worker.
- [x] Reject malformed/refused/incomplete reports and invalid evidence references.
- [x] Add plain-text report, current-run accepted-exchange log and explicit export.
- [x] Finish local native screenshots/checks: 210 Rust, 172 QML, five Qt tests;
  Clippy/build, hygiene, `AI_SETUP_OK` and `AI_PREVIEW_OK` pass.
- [ ] Run authorized live-key/provider and installed native-platform checks.
- [ ] Complete saved-history, OS-vault, pricing/context and additional-provider work
  in the [unchanged seven-stage plan](features/ai-analysis/plan.md).


## Local Demo AI

- [x] Add credential-free Rust demo request and exact evidence references.
- [x] Enforce distinct single-use demo/live approvals and no network fallback.
- [x] Add native/launcher --ai-demo lock and optional normal-session checkbox.
- [x] Mark reports, chip, log and exports Demo; omit credential controls and usage.
- [x] Finish native both-theme demo smoke, screenshots and validation record.


## ChatGPT subscription access

- [x] Document browser/PKCE, ephemeral credentials and exact-approval architecture.
- [x] Implement ChatGPT sign-in and account-model selection in Rust.
- [x] Add explicit subscription connection and sign-out buttons.
- [x] Finish offline security regressions, Qt checks and both-theme captures.
- [ ] User verifies browser consent, plan eligibility and actual inference on VM.

## Complete Ubuntu desktop delivery

- [x] Bundle private CLI/manual and remove standalone CLI dependency.
- [x] Add desktop-only update plans with legacy paired-plan compatibility.
- [x] Update install/release instructions and permanent release skill.
- [x] Validate synthetic DEBs, updater contracts, QML and Qt adapters locally.
- [ ] Confirm desktop-only, coexistence and independent removal in native CI.
- [ ] Confirm real installed upgrade/restart on supported Ubuntu releases.

## Multi-capture channel estimation

- [x] Reuse the bounded collection importer and device/channel/grid tree.
- [x] Average complex I/Q before phase unwrap/group delay in Rust.
- [x] Add magnitude Min/Avg I/Q/Max, mean-derived delay and source zoom/reset.
- [x] Add versioned local report prompt and full-resolution JSON export.
- [x] Add visualization skill plus generic PDE guidance.
- [x] Curate 75 real sanitized captures and generate installer demo ZIPs.
- [x] Add user/math docs, README links and native dark/light screenshots.
- [x] Pass local Rust, QML, Qt adapter, native folder/ZIP and packaging checks.
- [x] Add chronological single-capture playback with zoom, stepping and UTC.
- [ ] Confirm native Windows/macOS and installed demos in hosted CI.

## Native build reuse and DMG reliability

- [x] Trace repeated Cargo invalidation to the empty resource-list path.
- [x] Preserve all resource aliases, source tracking and initializers.
- [x] Require a fresh desktop artifact on the unchanged offline build.
- [x] Add bounded busy-only DMG retries and error/output preservation tests.
- [x] Pass local Qt/QML, native resource smokes and packaging/tooling tests.
- [ ] Validate fixes and measure timings on a subsequent hosted tag.

## CMTS upstream OFDMA RxMER

- [x] Verify the MERLIN consumer contract at immutable v0.6.0, adding only
  missing boundary regressions; preserve parser/API implementation and tag.

- [x] Review CCAP3.1 I18 and CCAP4.0 I02 tables and quarter-dB scaling.
- [x] Keep legacy/unknown versions explicitly unsupported.
- [x] Add borrowed core parser, raw validity/grid API and canonical CLI JSON.
- [x] Add deterministic synthetic scenarios and independent golden anchors.
- [x] Add optional PyO3 API, hints, bytes/files and structured exceptions.
- [x] Reuse single-capture chart/report/zoom and isolate downstream analyses.
- [x] Complete final native screenshot/export/Qt and all changed-code checks.
- [ ] Verify real CMTS capture interoperability and later CCAP revisions.
- [ ] Establish legacy layout / PreEq Boolean wire codes from further evidence.
- [ ] Complete native Windows/macOS and installed-package acceptance.

Validation: 246 default / 263 MERLIN-enabled Rust tests, 204 QML tests,
six Qt adapter tests and three Python tests across 17 generated scenarios.
See ../docs/reference/cmts-upstream-rxmer/validation.md for the complete mapping.

## MAINT-CLEAN-01

- [x] Add the standalone manual cleanup tool, tests and discoverable skill.
  Requirement: [REQ-MAINT-CLEAN-01](requirements.md#req-maint-clean-01).
  Architecture: [owner](architecture.md#guarded-manual-disk-cleanup).
  Dependencies: none; existing automatic Cargo cleanup is retained.
  Acceptance: all copied safety cases and existing disk-guard cases pass locally;
  skill/discovery and documentation links resolve; project-local preview removes
  nothing. See [design](features/disk-cleanup/design.md).
  Evidence: 39 isolated/guard tests, metadata/discovery, syntax and links pass;
  project-local preview removed nothing. Tracked results are in
  [the validation record](../docs/development/disk-cleanup-validation.json).
  No full scientific or hosted acceptance claimed.

## DEV-ENV-01

- [x] Register RAVEN_PROJECT_ROOT through backed-up, marked Bash startup blocks.
  Requirement: [REQ-DEV-ENV-01](requirements.md#req-dev-env-01).
  Architecture/files/acceptance: [design](features/project-environment/design.md).
  Dependencies: none; existing setup and common commands are reused.
  Evidence: [18 fixture/installer cases and host acceptance](../docs/development/project-environment-validation.json);
  syntax/docs, fresh login/interactive Bash and unchanged startup bytes pass.
<!-- /ARC-HISTORY -->

</details>

<a id="arc-arc-01"></a>
## ARC-01 — Enforce original ARC governance

Status: Complete
Acceptance: The read-only graph/history/link/evidence validator, adversarial regression suite, original skill/discovery checks and mandatory local/CI wiring pass without scientific/runtime changes.
Architecture: [ARCH-ARC](architecture.md#arc-arch-arc)
Requirements: [REQ-ARC-01](requirements.md#arc-req-arc-01), [REQ-ARC-02](requirements.md#arc-req-arc-02), [REQ-ARC-03](requirements.md#arc-req-arc-03)
Depends on: None
Code: [docs/development/releasing.md](../docs/development/releasing.md), [tools/git/push-release.py](../tools/git/push-release.py), [skills/raven-release/SKILL.md](../skills/raven-release/SKILL.md), [AGENTS.md](../AGENTS.md), [.gitignore](../.gitignore), [skills/raven-development/SKILL.md](../skills/raven-development/SKILL.md), [docs/development/arc.md](../docs/development/arc.md), [docs/development/README.md](../docs/development/README.md), [tools/development/arc.py](../tools/development/arc.py), [tools/ci/test_arc.py](../tools/ci/test_arc.py), [scripts/check-before-push.sh](../scripts/check-before-push.sh), [.github/workflows/ci.yml](../.github/workflows/ci.yml), [history format](../tools/development/evidence_history.py)
Tests: [tools/git/tests/test_release.py](../tools/git/tests/test_release.py), [tools/ci/test_arc.py](../tools/ci/test_arc.py), [history tests](../tools/ci/test_evidence_history.py)
Historical evidence: [docs/development/arc-validation.json](../docs/development/arc-validation.json)
Archived evidence: [18 records](../docs/development/evidence-history/f56160ff1b18267b480378ee001d1137b58bd4da331da6afd20dad07f3295945.json)
Evidence: [Archive validation](../docs/development/arc-evidence/arc-01.json)
Disposition: None
Changes: 2026-12-02 — Enroll original contracts and preserve historical evidence; add governance enforcement without altering scientific behavior. 2026-12-04 — Revalidate the developer-index documentation fingerprint after adding the common-command reference, 124 local-link checks and 23 passing ARC regressions; governance implementation is unchanged. 2026-12-04 — Implement the approved validation-performance plan; accept source-bound evidence only after focused and full local checks pass. 2026-12-04 — Revalidate changed mandatory gate/release wiring with 56 CI, 30 Git, 62 release and 92 script regressions plus the passing full Rust/QML gate; refresh only tested fingerprints and retain historical evidence. 2026-12-04 — Revalidate documentation-bound fingerprints for DOCS-01 before restoring acceptance. 2026-12-04 — Accept DOCS-01 documentation fingerprint revalidation after 62 CI tests (including 23 ARC and five docs cases), 36 skill paths, current command-guide links/examples and seven help probes; preserve earlier evidence and unchanged implementation. 2026-12-04 — Revalidate affected instruction/release-helper and parent-receipt fingerprints for the newly authorized release-message requirement. 2026-12-04 — Reaccept affected source fingerprints after 32 Git, 62 CI, 275 Rust and 204 QML cases plus full local validation of the newly authorized release-message change; retain the verified d929d2a documentation commit and unchanged protected evidence. 2026-12-06 — Reopen source-bound instruction and QA wiring acceptance for CODING-QA-01; preserve earlier attestations pending actual revalidation. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified. 2026-12-06 — Reopen affected source-bound acceptance for PYTHON-API-01; preserve original attestations pending actual revalidation. 2026-12-06 — Accept PYTHON-API-01 locally after the full gate passes 79 CI (31 ARC), 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and 23 installed-wheel cases; Ruff/mypy pass 22 source files and 36 skill paths validate. All eleven canonical byte/adapter fingerprints pass. Preserve all 143 protected assets, original ARC history and existing CMTS contracts. Revalidate affected parent receipts without replacing prior attestations. Other native Python targets and hosted CI remain unverified; verify the authorized local helper commit in Git handoff. 2026-12-06 — Reopen affected codec/API/Git documentation and source freshness for the explicit codec extension; preserve original attestations pending current execution. 2026-12-06 — Accept executed local codec work after full gate success (814 cases), optimized native and standalone-wheel parity, independent goldens, gate failures, private smoke/full measurements and 36 skill paths. Preserve all 143 assets and original history; native Windows/macOS execution remains deferred. Verify the authorized helper commit in the final Git handoff; no push/tag/publication. 2026-12-06 — Revalidate hosted workflow source and retain prior acceptance. 2026-12-07 — Adopt current RAVEN naming and retain upstream attribution and historical identities. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Verify the updated RAVEN development skill and preserve its prior acceptance. 2026-12-07 — Revalidate the equation documentation changes and preserve prior evidence. 2026-12-07 — Revalidate the tracked ignore rules and workflow guidance and preserve prior evidence. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate the Windows QML preflight, its guidance and IUC layout evidence. 2026-12-07 — Revalidate changed toolchain integration inputs and retain prior acceptance. 2026-12-08 — Revalidate the affected dependency inputs; preserve the prior acceptance. 2026-12-08 — Validate the separate CodeQL reports and retain the prior source-bound evidence. 2026-12-08 — Revalidate the interpreter selection change and preserve the previous result. 2026-12-08 — Revalidate changed documentation fingerprints under DOCS-02 and retain the prior evidence. 2026-12-08 — Refresh documentation and QA fingerprints for DOCS-SPHINX-01; retain prior evidence. 2026-12-16 — Reconcile shared footprint governance changes and retain the previous receipt. 2026-12-17 — Reconcile shared workflow inputs and retain the previous receipt. 2026-12-18 — Revalidate installer inputs for the migration and preserve prior evidence. 2026-12-19 — Verify v0.9.0 candidate metadata. 2026-12-19 — Revalidate affected delivery and QA inputs for optional caching. 2026-12-24 — Verify recoverable historical batches separately from current task acceptance. 2026-12-24 — Validate ARC history support and Python tooling on Linux. Historical results retain their original scope. 2026-12-24 — Preserve 18 superseded receipts in verified history to share repeated fingerprints.


<a id="arc-arc-02"></a>
## ARC-02 — Retrospective evidence and owner backfill

Status: Deferred
Acceptance: Review each historical assertion and outstanding feature disposition against actual owners/tests/evidence, preserving IDs and adding individual active tasks before claiming completion.
Architecture: [ARCH-AI](architecture.md#arc-arch-ai), [ARCH-ARC](architecture.md#arc-arch-arc), [ARCH-CORE](architecture.md#arc-arch-core), [ARCH-DELIVERY](architecture.md#arc-arch-delivery), [ARCH-DESKTOP](architecture.md#arc-arch-desktop), [ARCH-SCIENTIFIC](architecture.md#arc-arch-scientific)
Requirements: [REQ-PRODUCT-01](requirements.md#arc-req-product-01), [REQ-DESKTOP-01](requirements.md#arc-req-desktop-01), [REQ-OFFLINE-01](requirements.md#arc-req-offline-01), [REQ-PARSING-01](requirements.md#arc-req-parsing-01), [REQ-SCIENCE-01](requirements.md#arc-req-science-01), [REQ-DATA-01](requirements.md#arc-req-data-01), [REQ-OUTPUT-01](requirements.md#arc-req-output-01), [REQ-EVIDENCE-01](requirements.md#arc-req-evidence-01), [REQ-PLATFORMS-01](requirements.md#arc-req-platforms-01), [REQ-PACKAGING-01](requirements.md#arc-req-packaging-01), [REQ-SIZE-01](requirements.md#arc-req-size-01), [REQ-LICENSING-01](requirements.md#arc-req-licensing-01), [USMER-01](requirements.md#arc-usmer-01), [USMER-02](requirements.md#arc-usmer-02), [USMER-03](requirements.md#arc-usmer-03), [USMER-04](requirements.md#arc-usmer-04), [USMER-05](requirements.md#arc-usmer-05), [USMER-06](requirements.md#arc-usmer-06), [AI-01](requirements.md#arc-ai-01), [AI-02](requirements.md#arc-ai-02), [AI-03](requirements.md#arc-ai-03), [AI-04](requirements.md#arc-ai-04), [AI-05](requirements.md#arc-ai-05), [AI-06](requirements.md#arc-ai-06), [AI-07](requirements.md#arc-ai-07), [AI-08](requirements.md#arc-ai-08), [AI-09](requirements.md#arc-ai-09), [AI-10](requirements.md#arc-ai-10), [AI-11](requirements.md#arc-ai-11), [AI-12](requirements.md#arc-ai-12), [AI-13](requirements.md#arc-ai-13), [AI-14](requirements.md#arc-ai-14), [AI-15](requirements.md#arc-ai-15), [AI-16](requirements.md#arc-ai-16), [AI-17](requirements.md#arc-ai-17), [AI-18](requirements.md#arc-ai-18), [AI-19](requirements.md#arc-ai-19), [AI-20](requirements.md#arc-ai-20), [AI-21](requirements.md#arc-ai-21), [AI-22](requirements.md#arc-ai-22), [AI-23](requirements.md#arc-ai-23), [AI-24](requirements.md#arc-ai-24), [AI-25](requirements.md#arc-ai-25), [AI-27](requirements.md#arc-ai-27), [AI-28](requirements.md#arc-ai-28), [AI-29](requirements.md#arc-ai-29), [AI-26](requirements.md#arc-ai-26), [REQ-ARC-HISTORY-01](requirements.md#arc-req-arc-history-01)
Depends on: [ARC-01](checklist.md#arc-arc-01)
Code: [crates/core/src](../crates/core/src), [crates/cli/src](../crates/cli/src), [apps/viewer/src](../apps/viewer/src), [apps/qt](../apps/qt), [bindings/python](../bindings/python), [scripts](../scripts), [tools](../tools)
Tests: None
Evidence: None
Disposition: The 209 historical checklist marks and older feature plans have not been individually revalidated by this governance task. Their exact original text is retained. Existing implementation is not declared absent, and old marks are not fresh acceptance.
Changes: 2026-12-02 — Enroll original contracts and preserve historical evidence; keep the existing scope and disclose migration status.

<a id="arc-maint-clean-01"></a>
## MAINT-CLEAN-01 — Guarded manual cleanup acceptance

Status: Complete
Acceptance: The existing isolated safety cases and automatic disk-guard regressions pass; preview removes nothing and original cache policy remains unchanged.
Architecture: [ARCH-MAINT](architecture.md#arc-arch-maint)
Requirements: [REQ-MAINT-CLEAN-01](requirements.md#arc-req-maint-clean-01)
Depends on: None
Code: [cleanup guide](../docs/development/disk-cleanup.md), [tools/maintenance/disk_cleanup.py](../tools/maintenance/disk_cleanup.py), [scripts/tests/test_disk_cleanup.py](../scripts/tests/test_disk_cleanup.py)
Tests: [scripts/tests/test_disk_cleanup.py](../scripts/tests/test_disk_cleanup.py), [scripts/tests/test_disk_guard.py](../scripts/tests/test_disk_guard.py)
Historical evidence: [docs/development/disk-cleanup-validation.json](../docs/development/disk-cleanup-validation.json)
Evidence: [Platform policy revalidation](../docs/development/features/platform-support/revalidation/maint-clean-01.json)
Disposition: None
Changes: 2026-12-02 — Enroll original contracts and preserve historical evidence; keep the existing scope and disclose migration status. 2026-12-04 — Revalidate cleanup acceptance after v0.7.0 Ubuntu 24.04/26.04 failures exposed host-dependent test enumeration; preserve the production safety policy. 2026-12-04 — Accept 40 focused passing cases including controlled open-file and fail-closed permission-denial regressions; hosted patch validation remains a release gate. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence.


<a id="arc-dev-env-01"></a>
## DEV-ENV-01 — Checkout environment acceptance

Status: In progress
Acceptance: The existing fixture/installer and host evidence validates repeat/check/dry-run, startup preservation, explicit replacement and independent script root discovery. Check the common-command examples against current helpers, validate Bash syntax and links, preserve the old URL and verify available desktop-session access without launching the application.
Architecture: [ARCH-DEV-ENV](architecture.md#arc-arch-dev-env)
Requirements: [REQ-DEV-ENV-01](requirements.md#arc-req-dev-env-01)
Depends on: None
Code: [AGENTS.md](../AGENTS.md), [docs/development/README.md](../docs/development/README.md), [docs/development/ai-assistance.md](../docs/development/ai-assistance.md), [docs/development/git.md](../docs/development/git.md), [docs/development/releasing.md](../docs/development/releasing.md), [docs/development/rust.md](../docs/development/rust.md), [docs/development/screenshots.md](../docs/development/screenshots.md), [docs/install/development.md](../docs/install/development.md), [docs/release/versioning.md](../docs/release/versioning.md), [docs/ui/ai-assistance.md](../docs/ui/ai-assistance.md), [docs/ui/engineering-reports.md](../docs/ui/engineering-reports.md), [install.sh](../install.sh), [scripts/install-development.sh](../scripts/install-development.sh), [scripts/tests/test_install.py](../scripts/tests/test_install.py), [skills/coding-style/SKILL.md](../skills/coding-style/SKILL.md), [skills/raven-release/SKILL.md](../skills/raven-release/SKILL.md), [docs/development/commands.md](../docs/development/commands.md), [docs/development/project-environment-validation.json](../docs/development/project-environment-validation.json), [docs/development/project-environment.md](../docs/development/project-environment.md), [scripts/tests/test_project_environment.py](../scripts/tests/test_project_environment.py), [tools/development/project_environment.py](../tools/development/project_environment.py), [README.md](../README.md), [documentation index](../docs/README.md), [common command reference](../docs/development/common-command.md), [command validation](../docs/development/common-command-validation.json)
Tests: [scripts/tests/test_project_environment.py](../scripts/tests/test_project_environment.py), [scripts/tests/test_install.py](../scripts/tests/test_install.py), [ARC regressions](../tools/ci/test_arc.py)
Historical evidence: [docs/development/project-environment-validation.json](../docs/development/project-environment-validation.json), [command documentation validation](../docs/development/common-command-validation.json)
Archived evidence: [4 records](../docs/development/evidence-history/f56160ff1b18267b480378ee001d1137b58bd4da331da6afd20dad07f3295945.json)
Evidence: [Platform policy revalidation](../docs/development/features/platform-support/revalidation/dev-env-01.json)
Disposition: None
Changes: 2026-12-02 — Enroll original contracts and preserve historical evidence; keep the existing scope and disclose migration status. 2026-12-04 — Extend maintained command documentation for cleanup, routine development and VS Code VM launch; validate documentation only and retain original environment-registration evidence. 2026-12-04 — Accept 20 Bash/ShellCheck examples, 124 local links, seven help probes, 23 ARC regressions and read-only desktop access; application launch and command side effects remain unexecuted. 2026-12-04 — Implement the approved validation-performance plan; accept source-bound evidence only after focused and full local checks pass. 2026-12-04 — Revalidate the command guide after approved performance changes: 124 links, 21 Bash/ShellCheck examples and seven read-only help probes pass; retain original registration/display evidence. 2026-12-04 — Revalidate documentation-bound fingerprints for DOCS-01 before restoring acceptance. 2026-12-04 — Accept DOCS-01 documentation fingerprint revalidation after 62 CI tests (including 23 ARC and five docs cases), 36 skill paths, current command-guide links/examples and seven help probes; preserve earlier evidence and unchanged implementation. 2026-12-06 — Reopen installer/source-bound acceptance for pinned Python QA setup/check integration; preserve original environment registration evidence. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified. 2026-12-06 — Reopen affected documentation/skill receipt freshness for PYTHON-API-01; preserve prior acceptance pending actual revalidation. 2026-12-06 — Accept PYTHON-API-01 locally after the full gate passes 79 CI (31 ARC), 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and 23 installed-wheel cases; Ruff/mypy pass 22 source files and 36 skill paths validate. All eleven canonical byte/adapter fingerprints pass. Preserve all 143 protected assets, original ARC history and existing CMTS contracts. Revalidate affected parent receipts without replacing prior attestations. Other native Python targets and hosted CI remain unverified; verify the authorized local helper commit in Git handoff. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate current source/docs with full local checks and final Qt/native routing/FEC smokes; retain earlier evidence unchanged under Historical evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept executed final-source Rust/Python/Qt, native collection lifecycle/export, fixture fidelity and shared downstream regressions; preserve earlier receipts unchanged. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Reopen only the README-bound documentation fingerprint for the title/status-badge follow-up; environment/installer behavior and historical evidence are unchanged. Final receipt refresh remains pending the later save. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-24 — Preserve 4 superseded receipts in verified history to share repeated fingerprints.


<a id="arc-release-01"></a>
## RELEASE-01 — Existing gated release candidates

Status: In progress
Acceptance: Validate the exact candidate and preserve required native/installed publication gates; a candidate note never declares hosted completion. Verify the OFDMA IUC demo against its canonical fixtures and reject missing installed inputs. Exercise cached and uncached compiler selection and require independent five-platform and installed package evidence for the corrected revision.
Architecture: [ARCH-DELIVERY](architecture.md#arc-arch-delivery)
Requirements: [REQ-RELEASE-01](requirements.md#arc-req-release-01)
Depends on: [ARC-01](checklist.md#arc-arc-01)
Code: [candidate evidence preparation](../tools/release/candidate_evidence.py), [accepted handoff](../docs/development/features/direction-workspaces/design.md), [wheel provenance](../bindings/python/python/raven_pnm/license-provenance.json), [VERSION](../VERSION), [crates/core/Cargo.toml](../crates/core/Cargo.toml), [crates/logging/Cargo.toml](../crates/logging/Cargo.toml), [crates/cli/Cargo.toml](../crates/cli/Cargo.toml), [tests/fixtures/Cargo.toml](../tests/fixtures/Cargo.toml), [apps/viewer/Cargo.toml](../apps/viewer/Cargo.toml), [apps/qt/Cargo.toml](../apps/qt/Cargo.toml), [bindings/python/Cargo.toml](../bindings/python/Cargo.toml), [Cargo.lock](../Cargo.lock), [apps/qt/Cargo.lock](../apps/qt/Cargo.lock), [bindings/python/Cargo.lock](../bindings/python/Cargo.lock), [tools/git/push-release.py](../tools/git/push-release.py), [tools/release/versions.py](../tools/release/versions.py), [tools/release/bump-version.py](../tools/release/bump-version.py), [maturity policy](../docs/release/maturity.md), [candidate evidence](../docs/development/release-validation), [shared desktop demo packaging](../scripts/release/samples.py), [registered installer demos](../tests/fixtures/demos), [native checks](../.github/workflows/native-checks.yml), [compiler cache](../scripts/ci/compiler_cache.py), [qualification](../.github/workflows/ci.yml), [Ubuntu diagnostics](../.github/workflows/ubuntu-deb-temp.yml)
Tests: [Git helper tests](../tools/git/tests), [version tests](../tools/release), [installed demo validation](../tools/release/test_samples.py), [cache selection](../tools/ci/test_compiler_cache.py), [artifact checks](../tools/ci/test_native_cache.py)
Evidence: [Intel recovery and package review](../docs/development/release-validation/intel-cache/README.md)
Qualification evidence: [Development baseline and open gates](../docs/development/release-validation/qualification-2026-12-20/release-01.json)
Disposition: Existing versioning remains in progress until its actual per-release native evidence is available; automated notes record candidate intent only.
Changes: 2026-12-02 — Reuse existing version ownership and gates; append candidate notes to the original ARC before validation without certifying a release. 2026-12-04 — Prepare the authorized v0.7.0 development release and document stable maturity beginning at 1.0.0; hosted acceptance remains pending. 2026-12-04 — Prepare candidate v0.7.0; publication/installed acceptance is not asserted. 2026-12-04 — Prepare candidate v0.7.1; publication/installed acceptance is not asserted. 2026-12-06 — Prepare candidate v0.7.2; publication/installed acceptance is not asserted. 2026-12-06 — Prepare candidate v0.8.0; publication/installed acceptance is not asserted. 2026-12-06 — Add desktop demo coverage after confirming the three inputs were absent from the published v0.8.0 MSI. 2026-12-06 — Prepare candidate v0.8.1; publication/installed acceptance is not asserted. 2026-12-07 — Prepare candidate v0.8.2; publication/installed acceptance is not asserted. 2026-12-07 — Prepare candidate v0.8.3; publication/installed acceptance is not asserted. 2026-12-07 — Prepare candidate v0.8.4; publication/installed acceptance is not asserted. 2026-12-07 — Prepare candidate v0.8.5; publication/installed acceptance is not asserted. 2026-12-07 — Prepare candidate v0.8.6; publication/installed acceptance is not asserted. 2026-12-08 — Prepare candidate v0.8.7; publication/installed acceptance is not asserted. 2026-12-08 — Prepare candidate v0.8.8; publication/installed acceptance is not asserted. 2026-12-19 — Prepare candidate v0.9.0; publication/installed acceptance is not asserted. 2026-12-19 — Repair candidate evidence after the v0.9.0 version changes invalidated Cargo fingerprints. Preserve the original full release gate. 2026-12-19 — Retain v0.9.0 cancellation and recover Intel compiler setup. Hosted validation remains open. 2026-12-20 — Record pre-release checks on fdef745 without changing the version. Require platform installation evidence before stable acceptance. 2026-12-20 — Prepare candidate v1.0.0; publication/installed acceptance is not asserted. 2026-12-21 — Prepare candidate v1.0.1; publication/installed acceptance is not asserted. 2026-12-23 — Prepare candidate v1.0.2; publication/installed acceptance is not asserted. 2026-12-24 — Prepare candidate v1.0.3; publication/installed acceptance is not asserted. 2026-12-24 — Prepare candidate v1.0.4; publication/installed acceptance is not asserted.




<a id="arc-merlin-ds-review"></a>
## MERLIN-DS-REVIEW — Assess revised downstream API

Status: Complete
Acceptance: Record source baselines, full capability matrix, ownership gaps, actionable proposals, migration and scientific plans with executed review evidence.
Architecture: [ARCH-MERLIN-DS](architecture.md#arc-arch-merlin-ds)
Requirements: [REQ-MERLIN-DS-01](requirements.md#arc-req-merlin-ds-01)
Depends on: None
Code: [review artifacts](../docs/development/merlin-downstream-review)
Tests: [shared old/new probe](../docs/development/merlin-downstream-review/probe.rs), [probe runner](../docs/development/merlin-downstream-review/run_probe.py), [measured FEC display controls](../apps/viewer/tests/fec_summary.rs), [existing adapter contracts](../apps/viewer/tests/fec_simulation.rs), [workspace contracts](../apps/viewer/tests/fec_workspace.rs), [profile batch contracts](../apps/viewer/tests/fec_profile_batch.rs)
Evidence: [review validation](../docs/development/merlin-downstream-review/validation.json)
Disposition: Review only; runtime implementation and public dependency remain unchanged.
Changes: 2026-12-02 — Register review work and explicit future implementation/acceptance gates. 2026-12-02 — Accept the source-bound review: 21 pinned tests, 18 old/new scenario executions and 23 governance cases pass; recommend narrow upstream API additions and later RAVEN adaptation without production changes.

<a id="arc-merlin-ds-upstream"></a>
## MERLIN-DS-UPSTREAM — Resolve proposed public API gaps

Status: Deferred
Acceptance: A separately authorized MERLIN task resolves accepted public API proposals with its own ARC, scientific and paired-language evidence.
Architecture: [ARCH-MERLIN-DS](architecture.md#arc-arch-merlin-ds)
Requirements: [REQ-MERLIN-DS-04](requirements.md#arc-req-merlin-ds-04)
Depends on: [MERLIN-DS-REVIEW](checklist.md#arc-merlin-ds-review)
Code: [copyable MERLIN follow-up](../docs/development/merlin-v0.6.0/merlin-follow-up-prompt.md), [review artifacts](../docs/development/merlin-downstream-review)
Tests: [existing adapter contracts](../apps/viewer/tests/fec_simulation.rs), [workspace contracts](../apps/viewer/tests/fec_workspace.rs), [profile batch contracts](../apps/viewer/tests/fec_profile_batch.rs)
Evidence: None
Disposition: Requires separate upstream authorization; v0.6.0 still lacks the proposed facade projections. These are nonblocking refinements because the downstream facade plus one same-package public geometry reference preserves current functionality. This checkout cannot implement MERLIN changes.
Changes: 2026-12-02 — Register review work and explicit future implementation/acceptance gates. 2026-12-04 — Verify proposals against immutable v0.6.0 and retain them as optional follow-up after selecting supported Option B.

<a id="arc-merlin-ds-adapt"></a>
## MERLIN-DS-ADAPT — Migrate approved downstream adapter

Status: Complete
Acceptance: Validate the released public downstream contract, migrate the existing adapter with the documented same-package geometry exception, preserve worker/result behavior, pin both locks and legal provenance, and pass local implementation gates before committing.
Architecture: [ARCH-MERLIN-DS](architecture.md#arc-arch-merlin-ds)
Requirements: [REQ-MERLIN-DS-02](requirements.md#arc-req-merlin-ds-02)
Depends on: [MERLIN-DS-REVIEW](checklist.md#arc-merlin-ds-review)
Code: [native dependency profile](../apps/qt/Cargo.toml), [v0.6.0 integration and MERLIN handoff](../docs/development/merlin-v0.6.0), [viewer dependency](../apps/viewer/Cargo.toml), [root lock](../Cargo.lock), [Qt lock](../apps/qt/Cargo.lock), [update helper](../tools/development/update-merlin.py), [updater tests](../scripts/tests/test_update_merlin.py), [legal snapshots](../LICENSES/merlin), [adapter guide](../docs/development/merlin-fec.md), [workspace guide](../docs/development/ofdm-profile-performance.md), [existing adapter](../apps/viewer/src/simulation/fec), [Qt worker](../apps/qt/src/profile_performance.rs), [migration plan](../docs/development/merlin-downstream-review/migration-validation.md)
Tests: [existing adapter contracts](../apps/viewer/tests/fec_simulation.rs), [workspace contracts](../apps/viewer/tests/fec_workspace.rs), [profile batch contracts](../apps/viewer/tests/fec_profile_batch.rs)
Evidence: [Candidate v1.0.4](../docs/development/release-validation/v1.0.4/merlin-ds-adapt.json)
Historical evidence: [original acceptance](../docs/development/merlin-v0.6.0/integration-validation.json), [Candidate v1.0.2](../docs/development/release-validation/v1.0.2/merlin-ds-adapt.json), [Candidate v1.0.3](../docs/development/release-validation/v1.0.3/merlin-ds-adapt.json)
Archived evidence: [22 records](../docs/development/evidence-history/fb351bbdd4d7776c52ef38be3d3db2ddcaac4e77f1f2d07d6c3b5634272a5faa.json)
Disposition: The user authorized source migration, validation and one local commit; no push/tag/publication. Use merlin::downstream and one identical-revision existing public geometry call; preserve optional future facade proposals.
Changes: 2026-12-02 — Register review work and explicit future implementation/acceptance gates. 2026-12-04 — Start immutable v0.6.0 dependency/tooling/legal and typed result adaptation after approval; retain historical review acceptance and remove its optional upstream refinement dependency. 2026-12-04 — Include the user-requested copyable MERLIN follow-up prompt; immutable v0.6.0 remains the integration target and optional upstream refinements require a new release. 2026-12-04 — Accept the final DS-facade integration and public geometry exception after source, lock, license, typed-result, Rust/Qt/AI and scientific gates pass; local commit verification follows acceptance. 2026-12-04 — Revalidate the accepted version-bound metadata receipts for RAVEN v0.7.0; MERLIN scientific source and configuration remain unchanged. 2026-12-04 — Accept the v0.7.0 version-only metadata refresh after the full local gate passes; preserve prior receipt hashes and scientific evidence. 2026-12-04 — Revalidate version-only metadata for the authorized v0.7.1 cleanup-test patch; scientific code and MERLIN pin remain unchanged. 2026-12-04 — Accept the v0.7.1 metadata refresh after all local candidate checks pass; retain previous hashes and scientific evidence. 2026-12-06 — Reopen version-bound acceptance for the authorized RAVEN v0.7.2 candidate; preserve original receipts and scientific evidence while running current candidate checks. 2026-12-06 — Accept the v0.7.2 version-only metadata revalidation after all 814 local cases pass. Keep the original receipt unchanged as historical evidence and bind current acceptance to the new candidate receipt; hosted release gates remain separate. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate current source/docs with full local checks and final Qt/native routing/FEC smokes; retain earlier evidence unchanged under Historical evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Revalidate version-bound sources on v0.8.0 and preserve prior acceptance. 2026-12-06 — Revalidate version-bound sources on v0.8.1 and preserve prior acceptance. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the equation documentation changes and preserve prior evidence. 2026-12-07 — Revalidate v0.8.2 package metadata and retain the prior acceptance record. 2026-12-07 — Revalidate v0.8.3 package metadata and retain the prior acceptance record. 2026-12-07 — Revalidate on Rust 1.100; retain the prior validation. 2026-12-07 — Revalidate v0.8.4 package metadata and retain the prior acceptance record. 2026-12-07 — Validate the v0.8.5 candidate inputs and preserve the former evidence. 2026-12-07 — Validate the v0.8.6 candidate inputs and preserve the former evidence. 2026-12-08 — Revalidate the affected dependency inputs; preserve the prior acceptance. 2026-12-08 — Revalidate v0.8.7 package metadata and retain the prior acceptance record. 2026-12-08 — Revalidate v0.8.8 package metadata and retain the prior acceptance record. 2026-12-08 — Revalidate shared source fingerprints after downstream OFDM input drop support. 2026-12-19 — Refresh affected fingerprints for MERLIN v0.9.0 and retain prior evidence. 2026-12-19 — Verify v0.9.0 candidate metadata. 2026-12-20 — Revalidate shared inputs for the documentation and MERLIN v0.9.2 review. 2026-12-20 — Verify v1.0.0 candidate metadata. 2026-12-21 — Verify v1.0.1 candidate metadata. 2026-12-23 — Verify v1.0.2 candidate metadata. 2026-12-24 — Preserve 22 superseded receipts in verified history to share repeated fingerprints. 2026-12-24 — Verify v1.0.3 candidate metadata. 2026-12-24 — Verify v1.0.4 candidate metadata.



<a id="arc-merlin-ds-verify"></a>
## MERLIN-DS-VERIFY — Accept downstream scientific regression

Status: Complete
Acceptance: Run the approved same-scenario comparison and application/worker/report regressions, account for every numerical delta and verify future Python parity only if bindings are introduced.
Architecture: [ARCH-MERLIN-DS](architecture.md#arc-arch-merlin-ds)
Requirements: [REQ-MERLIN-DS-03](requirements.md#arc-req-merlin-ds-03)
Depends on: [MERLIN-DS-ADAPT](checklist.md#arc-merlin-ds-adapt)
Code: [current integration evidence](../docs/development/merlin-v0.6.0), [typed results](../apps/viewer/src/simulation/fec/results.rs), [historical review](../docs/development/merlin-downstream-review)
Tests: [existing adapter contracts](../apps/viewer/tests/fec_simulation.rs), [workspace contracts](../apps/viewer/tests/fec_workspace.rs), [profile batch contracts](../apps/viewer/tests/fec_profile_batch.rs)
Evidence: [Candidate v1.0.4](../docs/development/release-validation/v1.0.4/merlin-ds-verify.json)
Historical evidence: [original acceptance](../docs/development/merlin-v0.6.0/validation.json), [Candidate v1.0.2](../docs/development/release-validation/v1.0.2/merlin-ds-verify.json), [Candidate v1.0.3](../docs/development/release-validation/v1.0.3/merlin-ds-verify.json)
Archived evidence: [22 records](../docs/development/evidence-history/fb351bbdd4d7776c52ef38be3d3db2ddcaac4e77f1f2d07d6c3b5634272a5faa.json)
Disposition: Accept bounded local v0.6.0 regression; Windows/macOS installed runtime, release-package budget and optional upstream API refinements retain their existing separate gates. No broad field-interoperability claim.
Changes: 2026-12-02 — Register review work and explicit future implementation/acceptance gates. 2026-12-04 — Begin current pinned baseline, old/new deterministic scientific comparisons and full local Rust/Qt/AI validation before acceptance. 2026-12-04 — Validate the final facade-based dependency graph and both pinned aliases after the domain recheck; earlier direct-boundary results remain intermediate evidence, not final acceptance. 2026-12-04 — Accept 269 enabled/248 disabled Rust tests, 204 QML/6 Qt Rust cases, exact nine-pair old/new comparisons and native MCE/ignored/unity/offline-AI smoke; retain unexecuted platform/packaging boundaries. 2026-12-04 — Revalidate the accepted version-bound metadata receipts for RAVEN v0.7.0; MERLIN scientific source and configuration remain unchanged. 2026-12-04 — Accept the v0.7.0 version-only metadata refresh after the full local gate passes; preserve prior receipt hashes and scientific evidence. 2026-12-04 — Revalidate version-only metadata for the authorized v0.7.1 cleanup-test patch; scientific code and MERLIN pin remain unchanged. 2026-12-04 — Accept the v0.7.1 metadata refresh after all local candidate checks pass; retain previous hashes and scientific evidence. 2026-12-06 — Reopen version-bound acceptance for the authorized RAVEN v0.7.2 candidate; preserve original receipts and scientific evidence while running current candidate checks. 2026-12-06 — Accept the v0.7.2 version-only metadata revalidation after all 814 local cases pass. Keep the original receipt unchanged as historical evidence and bind current acceptance to the new candidate receipt; hosted release gates remain separate. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate current source/docs with full local checks and final Qt/native routing/FEC smokes; retain earlier evidence unchanged under Historical evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Revalidate version-bound sources on v0.8.0 and preserve prior acceptance. 2026-12-06 — Revalidate version-bound sources on v0.8.1 and preserve prior acceptance. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the equation documentation changes and preserve prior evidence. 2026-12-07 — Revalidate v0.8.2 package metadata and retain the prior acceptance record. 2026-12-07 — Revalidate v0.8.3 package metadata and retain the prior acceptance record. 2026-12-07 — Revalidate on Rust 1.100; retain the prior validation. 2026-12-07 — Revalidate v0.8.4 package metadata and retain the prior acceptance record. 2026-12-07 — Validate the v0.8.5 candidate inputs and preserve the former evidence. 2026-12-07 — Validate the v0.8.6 candidate inputs and preserve the former evidence. 2026-12-08 — Revalidate the affected dependency inputs; preserve the prior acceptance. 2026-12-08 — Revalidate v0.8.7 package metadata and retain the prior acceptance record. 2026-12-08 — Revalidate v0.8.8 package metadata and retain the prior acceptance record. 2026-12-08 — Revalidate shared source fingerprints after downstream OFDM input drop support. 2026-12-19 — Refresh affected fingerprints for MERLIN v0.9.0 and retain prior evidence. 2026-12-19 — Verify v0.9.0 candidate metadata. 2026-12-20 — Revalidate shared inputs for the documentation and MERLIN v0.9.2 review. 2026-12-20 — Verify v1.0.0 candidate metadata. 2026-12-21 — Verify v1.0.1 candidate metadata. 2026-12-23 — Verify v1.0.2 candidate metadata. 2026-12-24 — Preserve 22 superseded receipts in verified history to share repeated fingerprints. 2026-12-24 — Verify v1.0.3 candidate metadata. 2026-12-24 — Verify v1.0.4 candidate metadata.

<a id="arc-validation-perf-01"></a>
## VALIDATION-PERF-01 — Reduce validation overhead

Status: In progress
Acceptance: After implementation approval, benchmark warm, cold and documentation/source-change runs; prove strict classification over complete Git/input ranges, all failure exits, unchanged scientific/QML/native coverage and correct feature/profile/cache isolation before accepting a speedup. Preserve the full release matrix and verified publication. Verify a clean pinned Rust setup, failed-install handling, branch preflight scheduling and final rejection of a failed CodeQL check. Verify separate language uploads and rejection of missing, mismatched, errored and empty tag analyses before accepting hosted coverage.
Architecture: [ARCH-DELIVERY](architecture.md#arc-arch-delivery)
Requirements: [REQ-VALIDATION-PERF-01](requirements.md#arc-req-validation-perf-01)
Depends on: [ARC-01](checklist.md#arc-arc-01)
Code: [tool package boundary](../tools/__init__.py), [Cargo wrapper](../scripts/cargo-local.sh), [release transaction](../tools/git/push-release.py), [validation modules](../tools/validation), [validation tests](../tools/ci/test_validation.py), [policy](../AGENTS.md), [core profiles](../Cargo.toml), [Git guide](../docs/development/git.md), [Qt guide](../docs/development/qt.md), [CI guide](../docs/development/ci.md), [common commands](../docs/development/common-command.md), [release skill](../skills/raven-release/SKILL.md), [performance design and results](../docs/development/validation-performance-plan.md), [push owner](../tools/git/git-push.sh), [local gate](../scripts/check-before-push.sh), [Qt check owner](../scripts/qt-sdk.py), [release owner](../scripts/release/build.py), [native cache owner](../scripts/ci/native_cache.py), [CI owners](../.github/workflows), [hosted CI](../.github/workflows/ci.yml), [security scan verification](../tools/validation/codeql.py)
Tests: [push/release contracts](../tools/git/tests), [Qt and installer contracts](../scripts/tests), [ARC/native-cache contracts](../tools/ci)
Historical evidence: [local validation and measurements](../docs/development/validation-performance-validation.json)
Archived evidence: [4 records](../docs/development/evidence-history/f56160ff1b18267b480378ee001d1137b58bd4da331da6afd20dad07f3295945.json)
Evidence: [Platform policy revalidation](../docs/development/features/platform-support/revalidation/validation-perf-01.json)
Disposition: Local implementation and regression coverage pass: docs push 2.66 s, no-op 0.16 s, zero compiler invocations; warm full gates 55.77–64.29 s and unchanged fixed FEC tests execute in 26.10 s versus 88.30 s before profile tuning. Keep In progress for isolated cold-workspace measurements and hosted six-target/native package acceptance after a separately authorized push; no hosted speedup or publication claim.
Changes: 2026-12-04 — Inspect current execution owners and existing timing logs, then record a staged proposal; do not run new builds, clear caches, install tools, commit, push or publish for planning. 2026-12-04 — Implement the approved validation-performance plan; accept source-bound evidence only after focused and full local checks pass. 2026-12-04 — Accept 275 Rust, 204 QML, 56 CI, 62 release, 30 Git, 92 script and ten hygiene cases, plus 248 feature-off Rust cases. Workflow YAML and 35 Bash bodies pass locally. Preserve the full native/release matrix and pending native acceptance. 2026-12-04 — Reproduce the push-only test failure: the exported real-checkout baseline leaked into disposable Git fixtures. Isolate only fixture validation inputs and add a nested test under the real push environment; retain production baseline and full-release guards. 2026-12-04 — Accept the push-environment fixture fix after reproducing the original failure, passing 22 focused and 57 CI cases with the outer baseline exported, and passing the full gate (275 Rust, 204 QML, all helpers) in 69.97 s. Production selectors and native acceptance boundaries remain unchanged. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified. 2026-12-06 — Add regression checks for the isolated code-check toolchain and overlapping desktop preflight. Compare hosted timings after a subsequent push. 2026-12-06 — Revalidate hosted workflow source and retain prior acceptance. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the equation documentation changes and preserve prior evidence. 2026-12-07 — Revalidate the tracked ignore rules and workflow guidance and preserve prior evidence. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Add an executed CP1252 console regression for Cargo Unicode diagnostics and original failure status. 2026-12-08 — Track per-language scan acceptance and the v0.8.7 upload failure. Hosted acceptance of the workflow change is pending. 2026-12-24 — Preserve 4 superseded receipts in verified history to share repeated fingerprints.


<a id="arc-docs-01"></a>
## DOCS-01 — Review and organize documentation

Status: In progress
Acceptance: Inventory every docs file and document audience, proposed path, inbound references and evidence constraints before moves. Execute the justified migrations and consolidation; retain old anchors, original ARC history and protected assets. Pass whole-tree documentation links/navigation, targeted regressions, ARC/history/source freshness, skill/discovery checks and applicable tooling suites. Inspect all pending files, commit through the verified helper and verify its full SHA/message. No push, tag, merge or publication. Verify edited equations in context using the publishing renderer, record review evidence and cover detectable delimiter regressions.
Architecture: [ARCH-DOCS](architecture.md#arc-arch-docs)
Requirements: [REQ-DOCS-01](requirements.md#arc-req-docs-01)
Depends on: [ARC-01](checklist.md#arc-arc-01)
Code: [docs](../docs), [README](../README.md), [AGENTS](../AGENTS.md), [development skill](../skills/raven-development/SKILL.md), [tests](../tools/ci/test_documentation.py), [documentation checker](../tools/validation/documentation.py)
Tests: [documentation regressions](../tools/ci/test_documentation.py), [ARC regressions](../tools/ci/test_arc.py), [validation tests](../tools/ci/test_validation.py)
Historical evidence: [documentation validation and inventory](../docs/development/documentation-validation.json)
Archived evidence: [8 records](../docs/development/evidence-history/428dc98c2432efe9bff166f645d340c9c3e8ff861f6d0b73c6cd053c16529ee2.json)
Evidence: [Platform policy revalidation](../docs/development/features/platform-support/revalidation/docs-01.json)
Disposition: User explicitly authorizes the local commit only. Source-bound parent receipts will be revalidated; hosted platforms and publication remain outside this task.
Review evidence: [Preservation and numerical review](../docs/development/features/direction-workspaces/v092/docs-01.json)
Changes: 2026-12-04 — Begin the reviewed documentation map, ownership/navigation changes and conservative evidence-preserving execution. 2026-12-04 — Accept two mapped moves with legacy anchors, 83 navigable Markdown pages, unchanged 143 protected files and all original ARC history; full gate passes 275 Rust, 204 QML and all helper suites. Finish with the explicitly authorized local helper commit and verify its actual SHA/message; no push or publication. 2026-12-04 — Revalidate affected instruction/release-helper and parent-receipt fingerprints for the newly authorized release-message requirement. 2026-12-04 — Reaccept affected source fingerprints after 32 Git, 62 CI, 275 Rust and 204 QML cases plus full local validation of the newly authorized release-message change; retain the verified d929d2a documentation commit and unchanged protected evidence. 2026-12-06 — Reopen source-bound instruction and QA wiring acceptance for CODING-QA-01; preserve earlier attestations pending actual revalidation. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified. 2026-12-06 — Reopen affected source-bound acceptance for PYTHON-API-01; preserve original attestations pending actual revalidation. 2026-12-06 — Accept PYTHON-API-01 locally after the full gate passes 79 CI (31 ARC), 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and 23 installed-wheel cases; Ruff/mypy pass 22 source files and 36 skill paths validate. All eleven canonical byte/adapter fingerprints pass. Preserve all 143 protected assets, original ARC history and existing CMTS contracts. Revalidate affected parent receipts without replacing prior attestations. Other native Python targets and hosted CI remain unverified; verify the authorized local helper commit in Git handoff. 2026-12-06 — Reopen affected codec/API/Git documentation and source freshness for the explicit codec extension; preserve original attestations pending current execution. 2026-12-06 — Accept executed local codec work after full gate success (814 cases), optimized native and standalone-wheel parity, independent goldens, gate failures, private smoke/full measurements and 36 skill paths. Preserve all 143 assets and original history; native Windows/macOS execution remains deferred. Verify the authorized helper commit in the final Git handoff; no push/tag/publication. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate current source/docs with full local checks and final Qt/native routing/FEC smokes; retain earlier evidence unchanged under Historical evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept executed final-source Rust/Python/Qt, native collection lifecycle/export, fixture fidelity and shared downstream regressions; preserve earlier receipts unchanged. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-06 — Reopen README-bound acceptance for the local title, descriptive heading, redundant-prose removal and status-badge follow-up. Validate links and ARC, retain historical receipts unchanged and defer source-fingerprint acceptance/commit to the later authorized save. 2026-12-07 — Adopt current RAVEN naming and retain upstream attribution and historical identities. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Verify the updated RAVEN development skill and preserve its prior acceptance. 2026-12-07 — Extend the existing development skill and review guide to cover mathematical documentation. Check GitHub delimiters and numerical owners in the spectrum, OFDM profile and channel-estimation guides. 2026-12-07 — Revalidate the equation documentation changes and preserve prior evidence. 2026-12-07 — Revalidate the tracked ignore rules and workflow guidance and preserve prior evidence. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-20 — Consolidate the public workflow in place and compare against the December 19 preservation baseline. 2026-12-24 — Separate private working output from published documentation and durable acceptance records. 2026-12-24 — Preserve 8 superseded receipts in verified history to share repeated fingerprints. 2026-12-24 — Keep only active artwork in the checkout. Preserve nine unused originals in ignored storage and document exact recovery from Git.


<a id="arc-release-msg-01"></a>
## RELEASE-MSG-01 — Adopt release commit messages

Status: Complete
Acceptance: Test exact header/body/tag identity, hook-modified message rejection before tagging/pushing, current and legacy no-tag recovery, and unchanged existing-tag retries and release gates in disposable repositories. Validate docs/skills/ARC/source fingerprints and applicable full local checks; provide the reviewed commit/master-push command. Do not bump, tag or publish for this change.
Architecture: [ARCH-DELIVERY](architecture.md#arc-arch-delivery)
Requirements: [REQ-RELEASE-MSG-01](requirements.md#arc-req-release-msg-01)
Depends on: [ARC-01](checklist.md#arc-arc-01)
Code: [release transaction](../tools/git/push-release.py), [release tests](../tools/git/tests/test_release.py), [release skill](../skills/raven-release/SKILL.md), [instructions](../AGENTS.md), [release preparation](../docs/development/releasing.md), [versioning](../docs/release/versioning.md)
Tests: [disposable release transactions](../tools/git/tests/test_release.py), [ARC regressions](../tools/ci/test_arc.py)
Historical evidence: [message and recovery validation](../docs/development/release-message-validation.json)
Archived evidence: [5 records](../docs/development/evidence-history/f56160ff1b18267b480378ee001d1137b58bd4da331da6afd20dad07f3295945.json)
Evidence: [Candidate v0.9.0](../docs/development/release-validation/v0.9.0/release-msg-01.json)
Disposition: Supply commit and master-push commands as requested; no real release transaction, version bump, tag or publication is authorized by adding this requirement.
Changes: 2026-12-04 — Implement the reviewed convention in the existing RAVEN owner; retain all normal branch/release validation and recovery guards. 2026-12-04 — Accept exact generated message/tag identity, hook modification rejection, new/legacy prepared-header recovery and unchanged existing-tag retries in 26 local release transactions; 32 Git, 62 CI, 275 Rust and 204 QML cases pass. No actual version bump or release; supply reviewed commit/master commands. 2026-12-06 — Reopen source-bound instruction and QA wiring acceptance for CODING-QA-01; preserve earlier attestations pending actual revalidation. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified. 2026-12-06 — Reopen affected documentation/skill receipt freshness for PYTHON-API-01; preserve prior acceptance pending actual revalidation. 2026-12-06 — Accept PYTHON-API-01 locally after the full gate passes 79 CI (31 ARC), 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and 23 installed-wheel cases; Ruff/mypy pass 22 source files and 36 skill paths validate. All eleven canonical byte/adapter fingerprints pass. Preserve all 143 protected assets, original ARC history and existing CMTS contracts. Revalidate affected parent receipts without replacing prior attestations. Other native Python targets and hosted CI remain unverified; verify the authorized local helper commit in Git handoff. 2026-12-06 — Reopen affected codec/API/Git documentation and source freshness for the explicit codec extension; preserve original attestations pending current execution. 2026-12-06 — Accept executed local codec work after full gate success (814 cases), optimized native and standalone-wheel parity, independent goldens, gate failures, private smoke/full measurements and 36 skill paths. Preserve all 143 assets and original history; native Windows/macOS execution remains deferred. Verify the authorized helper commit in the final Git handoff; no push/tag/publication. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the tracked ignore rules and workflow guidance and preserve prior evidence. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate the Windows QML preflight, its guidance and IUC layout evidence. 2026-12-16 — Reconcile shared footprint governance changes and retain the previous receipt. 2026-12-19 — Verify v0.9.0 candidate metadata. 2026-12-24 — Preserve 5 superseded receipts in verified history to share repeated fingerprints.


<a id="arc-coding-qa-01"></a>
## CODING-QA-01 — Enforce coding standards and Python QA

Status: Complete
Acceptance: Document the inspected baseline and scoped tool decisions; make existing skills discoverable and mandatory. Prove actual Ruff/mypy execution, missing/failing tool rejection, immutable full/docs routing, retained failure evidence and required Rust/Qt stages. Validate installed native imports/exports, structured errors and CLI numerical parity on supported Ubuntu. Preserve public/scientific behavior, original ARC history and evidence. Pass applicable local gate, inspect every changed/untracked file and create/verify the explicitly authorized local helper commit; no push, tag, merge or publication. Verify first-party naming across source, install guides, licensing and skill discovery. Compare SPDX identifiers and imported notices to the prior revision. Distinguish Cargo pins from copied resources and adapted tools. Validate the PyPNM QAM directory against its recorded file set and upstream hashes, including licensing material. Review the effect of a source update on local modifications. Prove shared ignore coverage with Git in a clean repository and inspect the real index for tracked caches. Check root and nested outputs and representative visible source, configuration, fixtures and ARC.
Architecture: [ARCH-CODING-QA](architecture.md#arc-arch-coding-qa)
Requirements: [REQ-CODING-QA-01](requirements.md#arc-req-coding-qa-01), [REQ-CODING-QA-02](requirements.md#arc-req-coding-qa-02), [REQ-CODING-QA-03](requirements.md#arc-req-coding-qa-03)
Depends on: None
Code: [standards](../skills), [instructions](../AGENTS.md), [configuration](../pyproject.toml), [Python API](../bindings/python), [validation](../tools/validation), [CI tests](../tools/ci), [workflows](../.github/workflows), [documentation](../docs/development), [setup](../scripts/install-development.sh), [license](../LICENSE), [notices](../NOTICE), [installer](../install.sh), [workflow configuration](../.github), [Codex discovery](../.agents/skills), [Claude discovery](../.claude/skills), [project scripts](../scripts), [logging crate](../crates/logging), [QAM resources](../crates/core/resources/qam-table), [checkout attributes](../.gitattributes), [shared Git rules](../.gitignore), [Git workflow](../docs/development/git.md)
Tests: [CI regressions](../tools/ci), [native Python tests](../bindings/python/tests), [installer tests](../scripts/tests), [Git ignore regressions](../tools/git/tests)
Historical evidence: [coding and Python QA acceptance](../docs/development/coding-qa-validation.json)
Archived evidence: [25 records](../docs/development/evidence-history/f56160ff1b18267b480378ee001d1137b58bd4da331da6afd20dad07f3295945.json)
Evidence: [SID G](../docs/development/features/fbc-spectrum-impairment-detection/expansion-g-coding-qa-01.json)
Disposition: Local commit is explicitly authorized by this task; cross-platform execution, publication and other repositories are outside scope.
Changes: 2026-12-06 — Begin permanent standards and enforceable QA with focused repairs only; no completion without actual source-bound validation. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified. 2026-12-06 — Clarify the original encoded RxMER member with a semantic byte alias and member documentation; retain the public raw field, native scaling and unavailable semantics. Revalidate the affected source-bound acceptance after targeted documentation/static checks; no new commit execution is authorized by this follow-up. 2026-12-06 — Accept the member-documentation follow-up after Ruff and strict mypy pass eleven files and 23 ARC regressions pass. Retain previous full/native evidence separately; decoding, runtime field names and scientific algorithms remain unchanged. Supply the reviewed local commit command without executing it. 2026-12-06 — Reopen affected source-bound acceptance for PYTHON-API-01; preserve original attestations pending actual revalidation. 2026-12-06 — Accept PYTHON-API-01 locally after the full gate passes 79 CI (31 ARC), 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and 23 installed-wheel cases; Ruff/mypy pass 22 source files and 36 skill paths validate. All eleven canonical byte/adapter fingerprints pass. Preserve all 143 protected assets, original ARC history and existing CMTS contracts. Revalidate affected parent receipts without replacing prior attestations. Other native Python targets and hosted CI remain unverified; verify the authorized local helper commit in Git handoff. 2026-12-06 — Reopen affected codec/API/Git documentation and source freshness for the explicit codec extension; preserve original attestations pending current execution. 2026-12-06 — Accept executed local codec work after full gate success (814 cases), optimized native and standalone-wheel parity, independent goldens, gate failures, private smoke/full measurements and 36 skill paths. Preserve all 143 assets and original history; native Windows/macOS execution remains deferred. Verify the authorized helper commit in the final Git handoff; no push/tag/publication. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-06 — Revalidate hosted workflow source and retain prior acceptance. 2026-12-07 — Adopt current RAVEN naming and retain upstream attribution and historical identities. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Adopt third-party integration rules for RAVEN and bind QA to its existing QAM provenance. 2026-12-07 — Verify the updated RAVEN development skill and preserve its prior acceptance. 2026-12-07 — Revalidate the equation documentation changes and preserve prior evidence. 2026-12-07 — Extend the Git workflow skill and implementation acceptance to verify generated outputs, directory scope and existing tracking. 2026-12-07 — Revalidate the tracked ignore rules and workflow guidance and preserve prior evidence. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate the Windows QML preflight, its guidance and IUC layout evidence. 2026-12-07 — Revalidate changed toolchain integration inputs and retain prior acceptance. 2026-12-07 — Validate the v0.8.5 candidate inputs and preserve the former evidence. 2026-12-07 — Validate the v0.8.6 candidate inputs and preserve the former evidence. 2026-12-08 — Revalidate the affected dependency inputs; preserve the prior acceptance. 2026-12-08 — Validate the separate CodeQL reports and retain the prior source-bound evidence. 2026-12-08 — Revalidate the interpreter selection change and preserve the previous result. 2026-12-08 — Revalidate changed documentation fingerprints under DOCS-02 and retain the prior evidence. 2026-12-08 — Refresh documentation and QA fingerprints for DOCS-SPHINX-01; retain prior evidence. 2026-12-08 — Revalidate the Rust baseline documentation and preserve the prior receipt. 2026-12-16 — Reconcile shared footprint governance changes and retain the previous receipt. 2026-12-17 — Reconcile shared workflow inputs and retain the previous receipt. 2026-12-18 — Revalidate installer inputs for the migration and preserve prior evidence. 2026-12-19 — Revalidate affected delivery and QA inputs for optional caching. 2026-12-20 — Revalidate shared inputs for the documentation and MERLIN v0.9.2 review. 2026-12-23 — Recheck the installed Python wheel, directional contracts, toolchain and Sphinx after SID integration on Linux. 2026-12-24 — Revalidate affected Linux contracts for experimental SID checkpoint C. 2026-12-24 — Revalidate affected Linux contracts for experimental SID checkpoint G. 2026-12-24 — Preserve 25 superseded receipts in verified history to share repeated fingerprints.


<a id="arc-python-api-01"></a>
## PYTHON-API-01 — Complete unified Python PNM API

Status: Complete
Acceptance: Inventory owners and local PDE guidance first; implement generic Rust-backed identification/dispatch and typed usable metadata/records for eleven measurement identities. Preserve existing CMTS imports and raw-member clarification, canonical JSON/science and unsupported Symbol Capture. Pass installed-wheel/CLI parity, negative/lifetime/resource tests, native Rustfmt/Clippy/tests, strict Python QA, documentation/skill/ARC checks and full applicable validation. Keep one subordinate feature owner with reciprocal guide links and a verified family matrix. Review every changed/untracked file, preserve related pending documentation, create the explicitly authorized local helper commit and report its full SHA/message. No push/tag/merge/publication.
Architecture: [ARCH-PYTHON-API](architecture.md#arc-arch-python-api)
Requirements: [REQ-PYTHON-API-01](requirements.md#arc-req-python-api-01), [REQ-PYTHON-API-02](requirements.md#arc-req-python-api-02), [REQ-PYTHON-API-03](requirements.md#arc-req-python-api-03), [REQ-PYTHON-API-04](requirements.md#arc-req-python-api-04)
Depends on: None
Code: [binding](../bindings/python), [validation owner](../tools/validation/python_qa.py), [skills](../skills), [developer index](../docs/development/README.md), [feature docs](../docs/development/features), [ARC validator](../tools/development/arc.py), [documentation regressions](../tools/ci), [Python QA guide](../docs/development/python-qa.md)
Tests: [native Python tests](../bindings/python/tests), [CI/ARC regressions](../tools/ci), [existing Rust tests](../crates/core/tests), [Candidate v1.0.1](../docs/development/release-validation/v1.0.1/python-api-01.json)
Historical evidence: [Archive validation](../docs/development/arc-evidence/python-api-01.json), [Candidate v1.0.3](../docs/development/release-validation/v1.0.3/python-api-01.json)
Evidence: [Candidate v1.0.4](../docs/development/release-validation/v1.0.4/python-api-01.json)
Archived evidence: [38 records](../docs/development/evidence-history/428dc98c2432efe9bff166f645d340c9c3e8ff861f6d0b73c6cd053c16529ee2.json)
Feature documentation: [design](../docs/development/features/python-pnm-api/design.md)
Disposition: Carry forward the related five-file raw-member documentation changes already requested by the user. Only RAVEN source is writable; PDE and all other repositories remain read-only. Hosted/native-platform publication is not authorized.
Changes: 2026-12-06 — Begin complete API implementation with scoped owners, preserved pending work, explicit limits and evidence-based acceptance. 2026-12-06 — Integrate the all-family typed-serialization review, named complex options, direct metadata bridge, compatible projection snapshots and reviewed current PDE working guidance; retain one implementation task and original ARC. 2026-12-06 — Accept PYTHON-API-01 locally after the full gate passes 79 CI (31 ARC), 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and 23 installed-wheel cases; Ruff/mypy pass 22 source files and 36 skill paths validate. All eleven canonical byte/adapter fingerprints pass. Preserve all 143 protected assets, original ARC history and existing CMTS contracts. Revalidate affected parent receipts without replacing prior attestations. Other native Python targets and hosted CI remain unverified; verify the authorized local helper commit in Git handoff. 2026-12-06 — Reopen affected codec/API/Git documentation and source freshness for the explicit codec extension; preserve original attestations pending current execution. 2026-12-06 — Accept executed local codec work after full gate success (814 cases), optimized native and standalone-wheel parity, independent goldens, gate failures, private smoke/full measurements and 36 skill paths. Preserve all 143 assets and original history; native Windows/macOS execution remains deferred. Verify the authorized helper commit in the final Git handoff; no push/tag/publication. 2026-12-06 — Reopen version-bound acceptance for the authorized RAVEN v0.7.2 candidate; preserve original receipts and scientific evidence while running current candidate checks. 2026-12-06 — Accept the v0.7.2 version-only metadata revalidation after all 814 local cases pass. Keep the original receipt unchanged as historical evidence and bind current acceptance to the new candidate receipt; hosted release gates remain separate. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate current source/docs with full local checks and final Qt/native routing/FEC smokes; retain earlier evidence unchanged under Historical evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept executed full cross-direction regression, native singles/report checks and existing optimized Rust/Python benchmarks. Retain prior immutable receipts, explicit desktop JSON extensions and unestablished performance baseline. Verify the mandatory local helper commit before Phase 6. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the source-reviewed feature-completeness assessment and full local regression. Preserve the exact existing incomplete/deferred dispositions and scientific/platform/API limits; P7 remains next, and no v1 readiness or publication is authorized. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-06 — Revalidate version-bound sources on v0.8.0 and preserve prior acceptance. 2026-12-06 — Revalidate version-bound sources on v0.8.1 and preserve prior acceptance. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Verify the updated RAVEN development skill and preserve its prior acceptance. 2026-12-07 — Revalidate the equation documentation changes and preserve prior evidence. 2026-12-07 — Revalidate the tracked ignore rules and workflow guidance and preserve prior evidence. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate v0.8.2 package metadata and retain the prior acceptance record. 2026-12-07 — Revalidate v0.8.3 package metadata and retain the prior acceptance record. 2026-12-07 — Revalidate changed toolchain integration inputs and retain prior acceptance. 2026-12-07 — Revalidate v0.8.4 package metadata and retain the prior acceptance record. 2026-12-07 — Validate the v0.8.5 candidate inputs and preserve the former evidence. 2026-12-07 — Validate the v0.8.6 candidate inputs and preserve the former evidence. 2026-12-08 — Revalidate the affected dependency inputs; preserve the prior acceptance. 2026-12-08 — Revalidate v0.8.7 package metadata and retain the prior acceptance record. 2026-12-08 — Revalidate changed documentation fingerprints under DOCS-02 and retain the prior evidence. 2026-12-08 — Refresh documentation and QA fingerprints for DOCS-SPHINX-01; retain prior evidence. 2026-12-08 — Revalidate v0.8.8 package metadata and retain the prior acceptance record. 2026-12-08 — Revalidate the Rust baseline documentation and preserve the prior receipt. 2026-12-16 — Reconcile shared footprint governance changes and retain the previous receipt. 2026-12-17 — Reconcile shared workflow inputs and retain the previous receipt. 2026-12-19 — Verify the updated topic index and retain previous evidence. 2026-12-19 — Refresh affected fingerprints for MERLIN v0.9.0 and retain prior evidence. 2026-12-19 — Verify v0.9.0 candidate metadata. 2026-12-19 — Revalidate affected delivery and QA inputs for optional caching. 2026-12-20 — Revalidate shared inputs for the documentation and MERLIN v0.9.2 review. 2026-12-20 — Verify v1.0.0 candidate metadata. 2026-12-21 — Verify v1.0.1 candidate metadata. 2026-12-23 — Recheck the installed Python wheel, directional contracts, toolchain and Sphinx after SID integration on Linux. 2026-12-23 — Verify v1.0.2 candidate metadata. 2026-12-24 — Revalidate affected Linux contracts for experimental SID checkpoint C. 2026-12-24 — Revalidate affected Linux contracts for experimental SID checkpoint G. 2026-12-24 — Validate ARC history support and Python tooling on Linux. Historical results retain their original scope. 2026-12-24 — Preserve 38 superseded receipts in verified history to share repeated fingerprints. 2026-12-24 — Verify v1.0.3 candidate metadata. 2026-12-24 — Verify v1.0.4 candidate metadata.


<a id="arc-codec-01"></a>
## CODEC-01 — Lossless typed binary contract

Status: Complete
Acceptance: Rust MUST encode verified supported PNM formats from explicit typed protocol fields and raw values using checked widths, lengths, counts, padding and output limits. Preserve existing decoders, canonical analysis JSON, scientific results and Python compatibility. Expose equivalent Rust/Python lossless text/encoding and structured errors. Independently verified golden fixtures MUST prove B0=B1=B2, typed reconstruction/semantic equality and T1=T2 in memory. Unsupported/unverified formats remain explicit. Pass mandatory QA and source-bound evidence, inspect all changes and verify the local helper commit; never push/tag/publish.
Architecture: [ARCH-CODEC](architecture.md#arc-arch-codec)
Requirements: [REQ-CODEC-01](requirements.md#arc-req-codec-01)
Depends on: None
Code: [core](../crates/core), [CLI](../crates/cli), [binding](../bindings/python), [golden fixtures](../tests/fixtures), [validation](../tools/validation), [Git](../tools/git), [skills](../skills), [guidance](../AGENTS.md), [configuration](../pyproject.toml), [documentation](../docs), [fixture hygiene](../tools/security)
Tests: [core tests](../crates/core/tests), [installed tests](../bindings/python/tests), [gate regressions](../tools/ci), [Git tests](../tools/git/tests)
Historical evidence: [local validation](../docs/development/features/pnm-codec/codec-validation.json)
Archived evidence: [8 records](../docs/development/evidence-history/fb351bbdd4d7776c52ef38be3d3db2ddcaac4e77f1f2d07d6c3b5634272a5faa.json)
Evidence: [Documentation and integration revalidation](../docs/development/features/direction-workspaces/v092/codec-01.json)
Feature documentation: [design](../docs/development/features/pnm-codec/design.md)
Changes: 2026-12-06 — Begin after clean baseline and local standards/specification inventory; completion requires actual execution. 2026-12-06 — Accept executed local codec work after full gate success (814 cases), optimized native and standalone-wheel parity, independent goldens, gate failures, private smoke/full measurements and 36 skill paths. Preserve all 143 assets and original history; native Windows/macOS execution remains deferred. Verify the authorized helper commit in the final Git handoff; no push/tag/publication. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate unchanged implementation against current supporting documents/fixture ownership with the full local gate and native upstream smokes; retain previous acceptance receipts unchanged. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept executed final-source Rust/Python/Qt, native collection lifecycle/export, fixture fidelity and shared downstream regressions; preserve earlier receipts unchanged. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Validate the v0.8.6 candidate inputs and preserve the former evidence. 2026-12-08 — Revalidate changed documentation fingerprints under DOCS-02 and retain the prior evidence. 2026-12-20 — Revalidate shared inputs for the documentation and MERLIN v0.9.2 review. 2026-12-20 — Freeze the Rust pnm 1.0.0 candidate with unchanged binary and JSON contracts. See the [source and contract fingerprints](../docs/development/release-validation/v1.0.0/pnm-freeze.json). 2026-12-24 — Preserve 8 superseded receipts in verified history to share repeated fingerprints.


<a id="arc-codec-gates-01"></a>
## CODEC-GATES-01 — Mandatory source-bound codec gates

Status: Complete
Acceptance: Every relevant git-save MUST run fast golden/error/limit and installed Python parity checks before committing, preserving hygiene and message behavior. git-push MUST retain the central correctness gate and run bounded performance smoke for codec-related changes. Use the same authoritative tests and reject missing tools, failures, unknown classifier states and stale source receipts. Preserve docs routing and never stage private benchmark history. Test success/failure/stale/no-network behavior in isolated repositories. Pass mandatory QA and source-bound evidence, inspect all changes and verify the local helper commit; never push/tag/publish.
Architecture: [ARCH-CODEC](architecture.md#arc-arch-codec)
Requirements: [REQ-CODEC-02](requirements.md#arc-req-codec-02)
Depends on: None
Code: [core](../crates/core), [CLI](../crates/cli), [binding](../bindings/python), [golden fixtures](../tests/fixtures), [validation](../tools/validation), [Git](../tools/git), [skills](../skills), [guidance](../AGENTS.md), [configuration](../pyproject.toml), [documentation](../docs), [fixture hygiene](../tools/security), [validation interpreter](../scripts/validation-python.sh), [push gate entry](../scripts/check-before-push.sh)
Tests: [core tests](../crates/core/tests), [installed tests](../bindings/python/tests), [gate regressions](../tools/ci), [Git tests](../tools/git/tests)
Historical evidence: [local validation](../docs/development/features/pnm-codec/gates-validation.json)
Archived evidence: [20 records](../docs/development/evidence-history/fb351bbdd4d7776c52ef38be3d3db2ddcaac4e77f1f2d07d6c3b5634272a5faa.json)
Evidence: [Documentation and integration revalidation](../docs/development/features/direction-workspaces/v092/codec-gates-01.json)
Feature documentation: [design](../docs/development/features/pnm-codec/design.md)
Changes: 2026-12-06 — Begin after clean baseline and local standards/specification inventory; completion requires actual execution. 2026-12-06 — Accept executed local codec work after full gate success (814 cases), optimized native and standalone-wheel parity, independent goldens, gate failures, private smoke/full measurements and 36 skill paths. Preserve all 143 assets and original history; native Windows/macOS execution remains deferred. Verify the authorized helper commit in the final Git handoff; no push/tag/publication. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-06 — Revalidate hosted workflow source and retain prior acceptance. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Verify the updated RAVEN development skill and preserve its prior acceptance. 2026-12-07 — Revalidate the equation documentation changes and preserve prior evidence. 2026-12-07 — Revalidate the tracked ignore rules and workflow guidance and preserve prior evidence. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate the Windows QML preflight, its guidance and IUC layout evidence. 2026-12-07 — Revalidate changed toolchain integration inputs and retain prior acceptance. 2026-12-07 — Validate the v0.8.5 candidate inputs and preserve the former evidence. 2026-12-07 — Validate the v0.8.6 candidate inputs and preserve the former evidence. 2026-12-08 — Validate the separate CodeQL reports and retain the prior source-bound evidence. 2026-12-08 — Select the checkout QA interpreter for Git validation after reproducing an Ubuntu shell selecting CPython 3.10. 2026-12-08 — Revalidate the interpreter selection change and preserve the previous result. 2026-12-08 — Revalidate changed documentation fingerprints under DOCS-02 and retain the prior evidence. 2026-12-08 — Refresh documentation and QA fingerprints for DOCS-SPHINX-01; retain prior evidence. 2026-12-16 — Reconcile shared footprint governance changes and retain the previous receipt. 2026-12-17 — Reconcile shared workflow inputs and retain the previous receipt. 2026-12-18 — Revalidate installer inputs for the migration and preserve prior evidence. 2026-12-19 — Revalidate affected delivery and QA inputs for optional caching. 2026-12-20 — Revalidate shared inputs for the documentation and MERLIN v0.9.2 review. 2026-12-24 — Preserve 20 superseded receipts in verified history to share repeated fingerprints.


<a id="arc-codec-perf-01"></a>
## CODEC-PERF-01 — Local equivalent performance evidence

Status: Complete
Acceptance: Rust/Python benchmarks MUST use equivalent operations, identical golden inputs and optimized builds, excluding build/loading/setup from timing. Measure warm multiple-sample latency, throughput, meaningful quantiles and repeated memory behavior; document unsupported allocation measurements and allocator effects. Compare only compatible accepted local baselines; absent/noisy baselines are unestablished/inconclusive. Keep all machine-specific results ignored/local, never publish them or require private artifacts in fresh clones. Pass mandatory QA and source-bound evidence, inspect all changes and verify the local helper commit; never push/tag/publish.
Architecture: [ARCH-CODEC](architecture.md#arc-arch-codec)
Requirements: [REQ-CODEC-03](requirements.md#arc-req-codec-03)
Depends on: None
Code: [core](../crates/core), [CLI](../crates/cli), [binding](../bindings/python), [golden fixtures](../tests/fixtures), [validation](../tools/validation), [Git](../tools/git), [skills](../skills), [guidance](../AGENTS.md), [configuration](../pyproject.toml), [documentation](../docs), [fixture hygiene](../tools/security)
Tests: [core tests](../crates/core/tests), [installed tests](../bindings/python/tests), [gate regressions](../tools/ci), [Git tests](../tools/git/tests)
Historical evidence: [local validation](../docs/development/features/pnm-codec/performance-validation.json)
Archived evidence: [8 records](../docs/development/evidence-history/fb351bbdd4d7776c52ef38be3d3db2ddcaac4e77f1f2d07d6c3b5634272a5faa.json)
Evidence: [Documentation and integration revalidation](../docs/development/features/direction-workspaces/v092/codec-perf-01.json)
Feature documentation: [design](../docs/development/features/pnm-codec/design.md)
Changes: 2026-12-06 — Begin after clean baseline and local standards/specification inventory; completion requires actual execution. 2026-12-06 — Accept executed local codec work after full gate success (814 cases), optimized native and standalone-wheel parity, independent goldens, gate failures, private smoke/full measurements and 36 skill paths. Preserve all 143 assets and original history; native Windows/macOS execution remains deferred. Verify the authorized helper commit in the final Git handoff; no push/tag/publication. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Validate the v0.8.6 candidate inputs and preserve the former evidence. 2026-12-08 — Revalidate the interpreter selection change and preserve the previous result. 2026-12-08 — Revalidate changed documentation fingerprints under DOCS-02 and retain the prior evidence. 2026-12-18 — Revalidate installer inputs for the migration and preserve prior evidence. 2026-12-19 — Revalidate affected delivery and QA inputs for optional caching. 2026-12-20 — Revalidate shared inputs for the documentation and MERLIN v0.9.2 review. 2026-12-24 — Preserve 8 superseded receipts in verified history to share repeated fingerprints.


<a id="arc-codec-package-01"></a>
## CODEC-PACKAGE-01 — Standalone native Python distribution

Status: Complete
Acceptance: Prepare standalone stable-ABI wheels and strict no-desktop content checks with build-only native OS jobs; test Ubuntu native installation/imports and document all unexecuted platform boundaries. No push, tag, upload to a registry or release publication.
Architecture: [ARCH-CODEC](architecture.md#arc-arch-codec)
Requirements: [REQ-CODEC-04](requirements.md#arc-req-codec-04)
Depends on: None
Code: [Python package](../bindings/python), [package and QA owner](../tools/validation), [workflows](../.github/workflows), [docs](../docs)
Tests: [installed tests](../bindings/python/tests), [package regressions](../tools/ci), [Candidate v1.0.1](../docs/development/release-validation/v1.0.1/codec-package-01.json)
Evidence: [Candidate v1.0.4](../docs/development/release-validation/v1.0.4/codec-package-01.json)
Historical evidence: [original acceptance](../docs/development/features/pnm-codec/package-validation.json), [SID G](../docs/development/features/fbc-spectrum-impairment-detection/expansion-g-codec-package-01.json), [Candidate v1.0.3](../docs/development/release-validation/v1.0.3/codec-package-01.json)
Archived evidence: [25 records](../docs/development/evidence-history/fb351bbdd4d7776c52ef38be3d3db2ddcaac4e77f1f2d07d6c3b5634272a5faa.json)
Feature documentation: [design](../docs/development/features/pnm-codec/design.md)
Changes: 2026-12-06 — Register standalone distribution after user clarification; no UI controls or publication. 2026-12-06 — Accept executed local codec work after full gate success (814 cases), optimized native and standalone-wheel parity, independent goldens, gate failures, private smoke/full measurements and 36 skill paths. Preserve all 143 assets and original history; native Windows/macOS execution remains deferred. Verify the authorized helper commit in the final Git handoff; no push/tag/publication. 2026-12-06 — Reopen version-bound acceptance for the authorized RAVEN v0.7.2 candidate; preserve original receipts and scientific evidence while running current candidate checks. 2026-12-06 — Accept the v0.7.2 version-only metadata revalidation after all 814 local cases pass. Keep the original receipt unchanged as historical evidence and bind current acceptance to the new candidate receipt; hosted release gates remain separate. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Revalidate version-bound sources on v0.8.0 and preserve prior acceptance. 2026-12-06 — Revalidate version-bound sources on v0.8.1 and preserve prior acceptance. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate v0.8.2 package metadata and retain the prior acceptance record. 2026-12-07 — Revalidate v0.8.3 package metadata and retain the prior acceptance record. 2026-12-07 — Revalidate changed toolchain integration inputs and retain prior acceptance. 2026-12-07 — Revalidate v0.8.4 package metadata and retain the prior acceptance record. 2026-12-07 — Validate the v0.8.5 candidate inputs and preserve the former evidence. 2026-12-07 — Reproduce the Windows Git filter mismatch and test the wheel license under automatic CRLF checkout. 2026-12-07 — Validate the v0.8.6 candidate inputs and preserve the former evidence. 2026-12-08 — Revalidate the affected dependency inputs; preserve the prior acceptance. 2026-12-08 — Revalidate v0.8.7 package metadata and retain the prior acceptance record. 2026-12-08 — Revalidate changed documentation fingerprints under DOCS-02 and retain the prior evidence. 2026-12-08 — Refresh documentation and QA fingerprints for DOCS-SPHINX-01; retain prior evidence. 2026-12-08 — Revalidate v0.8.8 package metadata and retain the prior acceptance record. 2026-12-08 — Revalidate the Rust baseline documentation and preserve the prior receipt. 2026-12-19 — Refresh affected fingerprints for MERLIN v0.9.0 and retain prior evidence. 2026-12-19 — Verify v0.9.0 candidate metadata. 2026-12-20 — Revalidate shared inputs for the documentation and MERLIN v0.9.2 review. 2026-12-20 — Verify v1.0.0 candidate metadata. 2026-12-21 — Verify v1.0.1 candidate metadata. 2026-12-23 — Recheck the installed Python wheel, directional contracts, toolchain and Sphinx after SID integration on Linux. 2026-12-23 — Verify v1.0.2 candidate metadata. 2026-12-24 — Revalidate affected Linux contracts for experimental SID checkpoint C. 2026-12-24 — Revalidate affected Linux contracts for experimental SID checkpoint G. 2026-12-24 — Preserve 25 superseded receipts in verified history to share repeated fingerprints. 2026-12-24 — Verify v1.0.3 candidate metadata. 2026-12-24 — Verify v1.0.4 candidate metadata.


<a id="arc-codec-package-02"></a>
## CODEC-PACKAGE-02 — Native Windows and macOS wheel acceptance

Status: Deferred
Acceptance: Execute the prepared native Windows x64 and macOS arm64/x64 build jobs, retain their actual wheel/import/parity evidence, and review platform-specific runtime prerequisites before claiming distribution support. No source configuration alone establishes execution.
Architecture: [ARCH-CODEC](architecture.md#arc-arch-codec)
Requirements: [REQ-CODEC-04](requirements.md#arc-req-codec-04)
Depends on: [CODEC-PACKAGE-01](checklist.md#arc-codec-package-01)
Code: [native wheel workflow](../.github/workflows/python-package.yml), [package](../bindings/python), [builder](../tools/validation/python_package.py)
Tests: [installed codec tests](../bindings/python/tests/test_codec.py)
Evidence: None
Feature documentation: [design](../docs/development/features/pnm-codec/design.md)
Disposition: This task forbids pushes/publication and no native Windows/macOS host is available in this run. Prepare the jobs and validate Ubuntu locally; dispatch/execution and public wheel delivery require a later authorized native run.
Changes: 2026-12-06 — Retain the user-requested platform delivery boundary explicitly instead of claiming unexecuted native results complete.


<a id="arc-raven-p1"></a>
## RAVEN-P1 — Direction workspaces

Status: Complete
Milestone commit: b415f18702c60cb951fa1ff1fb395eac83d96ced — local, unpushed
Acceptance: Route by Rust identity, distinguish RF direction from collection point, preserve neutral fallback and loaded sessions, and relocate downstream FEC to the sidebar without changing the simulator. Pass applicable native/static/documentation/ARC/hygiene checks with source-bound evidence and verify a local git-save commit before the next phase. Verify downstream OFDM input drops in any order, including incremental selection, compatibility failures and isolation from Single Capture.
Architecture: [ARCH-DIRECTION](architecture.md#arc-arch-direction)
Requirements: [REQ-DIRECTION-01](requirements.md#arc-req-direction-01)
Depends on: None
Code: [core](../crates/core), [viewer](../apps/viewer), [Qt](../apps/qt), [fixtures](../tests/fixtures), [bindings](../bindings/python), [tools](../tools), [documentation](../docs)
Tests: [core](../crates/core/tests), [viewer](../apps/viewer/tests), [Qt](../apps/qt/tests), [Python](../bindings/python/tests), [tooling](../tools/ci)
Archived evidence: [35 records](../docs/development/evidence-history/146d6133a498657106bba39f99cc3e764a96931670a58b1f8def3b6bb8b20f92.json)
Historical evidence: [SID H](../docs/development/features/fbc-spectrum-impairment-detection/expansion-h-raven-p1.json), [Candidate v1.0.3](../docs/development/release-validation/v1.0.3/raven-p1.json)
Evidence: [Candidate v1.0.4](../docs/development/release-validation/v1.0.4/raven-p1.json)
Feature documentation: [design](../docs/development/features/direction-workspaces/design.md)
Changes: 2026-12-06 — Register dependency-ordered roadmap milestone; completion requires executed evidence and a verified local commit. 2026-12-06 — Accept executed local navigation/FEC regression evidence; full SHA is verified immediately after the mandatory helper commit, before Phase 2. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate unchanged implementation against current supporting documents/fixture ownership with the full local gate and native upstream smokes; retain previous acceptance receipts unchanged. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept executed final-source Rust/Python/Qt, native collection lifecycle/export, fixture fidelity and shared downstream regressions; preserve earlier receipts unchanged. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept executed full cross-direction regression, native singles/report checks and existing optimized Rust/Python benchmarks. Retain prior immutable receipts, explicit desktop JSON extensions and unestablished performance baseline. Verify the mandatory local helper commit before Phase 6. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the source-reviewed feature-completeness assessment and full local regression. Preserve the exact existing incomplete/deferred dispositions and scientific/platform/API limits; P7 remains next, and no v1 readiness or publication is authorized. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate README-only freshness with unchanged accepted runtime/source and 36 documentation/ARC cases. Retain the verified local milestone and immutable historical evidence; original branding follow-up remains uncommitted. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate current sources with the full local gate, admitted IUC chart and receiver tests, native screenshots and unchanged per-carrier simulation results. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Verify source-aware IUC drops, atomic compatibility checks and native dialog delivery. Revalidate shared owners with the full gate and retain the earlier evidence. 2026-12-06 — Accept the per-IUC traffic and About identity regression with source-bound local evidence. 2026-12-06 — Accept the IUC run controls and lifecycle regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the IUC modulation labels, FEC popup and regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the simultaneous IUC comparison and per-chip modulation tooltips with source-bound local evidence. 2026-12-06 — Revalidate the guide with packaged IUC inputs and retain earlier evidence. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the equation documentation changes and preserve prior evidence. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate the directional workspace documentation and responsive IUC header. 2026-12-07 — Revalidate narrow-window IUC actions and preserve the earlier record. 2026-12-08 — Revalidate changed documentation fingerprints under DOCS-02 and retain the prior evidence. 2026-12-08 — Refresh documentation and QA fingerprints for DOCS-SPHINX-01; retain prior evidence. 2026-12-08 — Add incremental drag-and-drop to downstream OFDM Profile Performance inputs. 2026-12-16 — Reconcile shared footprint governance changes and retain the previous receipt. 2026-12-17 — Reconcile shared workflow inputs and retain the previous receipt. 2026-12-19 — Verify the updated topic index and retain previous evidence. 2026-12-19 — Refresh affected fingerprints for MERLIN v0.9.0 and retain prior evidence. 2026-12-19 — Verify v0.9.0 candidate metadata. 2026-12-20 — Revalidate shared inputs for the documentation and MERLIN v0.9.2 review. 2026-12-20 — Verify v1.0.0 candidate metadata. 2026-12-21 — Verify v1.0.1 candidate metadata. 2026-12-22 — Revalidate the README after the badge update. 2026-12-23 — Check Qt, viewer and directional ownership after connecting automatic SID to the spectrum display on Linux. 2026-12-23 — Recheck applicable Linux desktop, installer demo, documentation and platform contracts for the SID catalog. 2026-12-23 — Verify v1.0.2 candidate metadata. 2026-12-24 — Revalidate affected Linux contracts for experimental SID checkpoint H. 2026-12-24 — Preserve 35 superseded receipts in verified history to share repeated fingerprints. 2026-12-24 — Verify v1.0.3 candidate metadata. 2026-12-24 — Verify v1.0.4 candidate metadata.


<a id="arc-raven-p2"></a>
## RAVEN-P2 — Synthetic upstream measurements

Status: Complete
Milestone commit: 1d5b22a321502d36e4c97bac255ad6959563aad0 — local, unpushed
Acceptance: Generate specification-backed deterministic aligned PNN105 and current PNN6 fixtures, mean 36 dB and population SD 0.75 dB within quarter-dB quantization, with raw provenance and exact codec/Python parity. Pass applicable native/static/documentation/ARC/hygiene checks with source-bound evidence and verify a local git-save commit before the next phase.
Architecture: [ARCH-DIRECTION](architecture.md#arc-arch-direction)
Requirements: [REQ-DIRECTION-02](requirements.md#arc-req-direction-02)
Depends on: [RAVEN-P1](checklist.md#arc-raven-p1)
Code: [core](../crates/core), [viewer](../apps/viewer), [Qt](../apps/qt), [fixtures](../tests/fixtures), [bindings](../bindings/python), [tools](../tools), [documentation](../docs)
Tests: [core](../crates/core/tests), [viewer](../apps/viewer/tests), [Qt](../apps/qt/tests), [Python](../bindings/python/tests), [tooling](../tools/ci)
Archived evidence: [23 records](../docs/development/evidence-history/146d6133a498657106bba39f99cc3e764a96931670a58b1f8def3b6bb8b20f92.json)
Historical evidence: [Candidate v1.0.2](../docs/development/release-validation/v1.0.2/raven-p2.json), [Candidate v1.0.3](../docs/development/release-validation/v1.0.3/raven-p2.json)
Evidence: [Candidate v1.0.4](../docs/development/release-validation/v1.0.4/raven-p2.json)
Feature documentation: [design](../docs/development/features/direction-workspaces/design.md)
Changes: 2026-12-06 — Register dependency-ordered roadmap milestone; completion requires executed evidence and a verified local commit. 2026-12-06 — Begin after verified Phase 1 local commit b415f18702c60cb951fa1ff1fb395eac83d96ced; add aligned current/last fixtures and executed golden/native parity evidence. 2026-12-06 — Accept actual specification-backed raw/statistical, lossless, installed-parity, full-gate and native rendering evidence; verify the mandatory local helper commit before Phase 3. 2026-12-06 — Record the verified local milestone before starting its dependent collection work. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept executed final-source Rust/Python/Qt, native collection lifecycle/export, fixture fidelity and shared downstream regressions; preserve earlier receipts unchanged. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept executed full cross-direction regression, native singles/report checks and existing optimized Rust/Python benchmarks. Retain prior immutable receipts, explicit desktop JSON extensions and unestablished performance baseline. Verify the mandatory local helper commit before Phase 6. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the source-reviewed feature-completeness assessment and full local regression. Preserve the exact existing incomplete/deferred dispositions and scientific/platform/API limits; P7 remains next, and no v1 readiness or publication is authorized. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate README-only freshness with unchanged accepted runtime/source and 36 documentation/ARC cases. Retain the verified local milestone and immutable historical evidence; original branding follow-up remains uncommitted. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate current sources with the full local gate, admitted IUC chart and receiver tests, native screenshots and unchanged per-carrier simulation results. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Verify source-aware IUC drops, atomic compatibility checks and native dialog delivery. Revalidate shared owners with the full gate and retain the earlier evidence. 2026-12-06 — Accept the per-IUC traffic and About identity regression with source-bound local evidence. 2026-12-06 — Accept the IUC run controls and lifecycle regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the IUC modulation labels, FEC popup and regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the simultaneous IUC comparison and per-chip modulation tooltips with source-bound local evidence. 2026-12-06 — Revalidate the guide with packaged IUC inputs and retain earlier evidence. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the directional workspace documentation and responsive IUC header. 2026-12-07 — Revalidate narrow-window IUC actions and preserve the earlier record. 2026-12-19 — Refresh affected fingerprints for MERLIN v0.9.0 and retain prior evidence. 2026-12-19 — Verify v0.9.0 candidate metadata. 2026-12-20 — Revalidate shared inputs for the documentation and MERLIN v0.9.2 review. 2026-12-20 — Verify the two upstream fixture equations with GitHub math delimiters and preserve the original inputs and numerical expectations. 2026-12-20 — Verify v1.0.0 candidate metadata. 2026-12-21 — Verify v1.0.1 candidate metadata. 2026-12-23 — Verify v1.0.2 candidate metadata. 2026-12-24 — Preserve 23 superseded receipts in verified history to share repeated fingerprints. 2026-12-24 — Verify v1.0.3 candidate metadata. 2026-12-24 — Verify v1.0.4 candidate metadata.


<a id="arc-raven-p3"></a>
## RAVEN-P3 — CMTS RxMER collections

Status: Complete
Milestone commit: 38c3a73c5d268c4d8b8c5f9cd3bf87635530117c — local, unpushed
Acceptance: Reuse bounded import, aggregation, decimation and playback; isolate upstream source/interface/grid identities, preserve missing values, and provide native import, zoom, export, reports and prepared questions. Pass applicable native/static/documentation/ARC/hygiene checks with source-bound evidence and verify a local git-save commit before the next phase.
Architecture: [ARCH-DIRECTION](architecture.md#arc-arch-direction)
Requirements: [REQ-DIRECTION-03](requirements.md#arc-req-direction-03), [REQ-DIRECTION-07](requirements.md#arc-req-direction-07)
Depends on: [RAVEN-P2](checklist.md#arc-raven-p2)
Code: [core](../crates/core), [viewer](../apps/viewer), [Qt](../apps/qt), [fixtures](../tests/fixtures), [bindings](../bindings/python), [tools](../tools), [documentation](../docs)
Tests: [core](../crates/core/tests), [viewer](../apps/viewer/tests), [Qt](../apps/qt/tests), [Python](../bindings/python/tests), [tooling](../tools/ci)
Archived evidence: [28 records](../docs/development/evidence-history/146d6133a498657106bba39f99cc3e764a96931670a58b1f8def3b6bb8b20f92.json)
Historical evidence: [SID H](../docs/development/features/fbc-spectrum-impairment-detection/expansion-h-raven-p3.json), [Candidate v1.0.3](../docs/development/release-validation/v1.0.3/raven-p3.json)
Evidence: [Candidate v1.0.4](../docs/development/release-validation/v1.0.4/raven-p3.json)
Feature documentation: [design](../docs/development/features/direction-workspaces/design.md)
Changes: 2026-12-06 — Register dependency-ordered roadmap milestone; completion requires executed evidence and a verified local commit. 2026-12-06 — Begin after verified Phase 2 local commit 1d5b22a321502d36e4c97bac255ad6959563aad0; validate source/grid isolation, complete exports, cancellation, playback, native rendering and downstream regressions. 2026-12-06 — Apply new-code directional ownership now; defer the remaining legacy-file migration to RAVEN-P7. 2026-12-06 — Accept executed final-source Rust/Python/Qt, native collection lifecycle/export, fixture fidelity and shared downstream regressions; preserve earlier receipts unchanged. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept executed full cross-direction regression, native singles/report checks and existing optimized Rust/Python benchmarks. Retain prior immutable receipts, explicit desktop JSON extensions and unestablished performance baseline. Verify the mandatory local helper commit before Phase 6. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the source-reviewed feature-completeness assessment and full local regression. Preserve the exact existing incomplete/deferred dispositions and scientific/platform/API limits; P7 remains next, and no v1 readiness or publication is authorized. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate README-only freshness with unchanged accepted runtime/source and 36 documentation/ARC cases. Retain the verified local milestone and immutable historical evidence; original branding follow-up remains uncommitted. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate current sources with the full local gate, admitted IUC chart and receiver tests, native screenshots and unchanged per-carrier simulation results. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Verify source-aware IUC drops, atomic compatibility checks and native dialog delivery. Revalidate shared owners with the full gate and retain the earlier evidence. 2026-12-06 — Accept the per-IUC traffic and About identity regression with source-bound local evidence. 2026-12-06 — Accept the IUC run controls and lifecycle regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the IUC modulation labels, FEC popup and regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the simultaneous IUC comparison and per-chip modulation tooltips with source-bound local evidence. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate the directional workspace documentation and responsive IUC header. 2026-12-07 — Revalidate on Rust 1.100; retain the prior validation. 2026-12-07 — Revalidate narrow-window IUC actions and preserve the earlier record. 2026-12-08 — Revalidate changed documentation fingerprints under DOCS-02 and retain the prior evidence. 2026-12-08 — Refresh documentation and QA fingerprints for DOCS-SPHINX-01; retain prior evidence. 2026-12-19 — Refresh affected fingerprints for MERLIN v0.9.0 and retain prior evidence. 2026-12-19 — Verify v0.9.0 candidate metadata. 2026-12-20 — Revalidate shared inputs for the documentation and MERLIN v0.9.2 review. 2026-12-20 — Verify v1.0.0 candidate metadata. 2026-12-21 — Verify v1.0.1 candidate metadata. 2026-12-22 — Revalidate the README after the badge update. 2026-12-23 — Check Qt, viewer and directional ownership after connecting automatic SID to the spectrum display on Linux. 2026-12-23 — Recheck applicable Linux desktop, installer demo, documentation and platform contracts for the SID catalog. 2026-12-23 — Verify v1.0.2 candidate metadata. 2026-12-24 — Revalidate affected Linux contracts for experimental SID checkpoint H. 2026-12-24 — Preserve 28 superseded receipts in verified history to share repeated fingerprints. 2026-12-24 — Verify v1.0.3 candidate metadata. 2026-12-24 — Verify v1.0.4 candidate metadata.


<a id="arc-raven-p4"></a>
## RAVEN-P4 — Upstream IUC performance

Status: Complete
Milestone commit: a943b3db1669fd5fcaec3ab0fecf42ac01ed35ed — local, unpushed
Acceptance: Review and pin an immutable public MERLIN upstream API only when this phase starts; validate associations and delegate all OFDMA/FEC science, cancellation and results. Record precise upstream blockers instead of duplicating algorithms. Pass applicable native/static/documentation/ARC/hygiene checks with source-bound evidence and verify a local git-save commit before the next phase. Verify allocation and custom per-IUC payloads with real MERLIN execution, original-source provenance, input validation and the Qt controls. Verify the About identity against the dependency pin. Verify button placement and eligibility through preparation, execution, stop acknowledgement and reuse of the configured session. Verify simultaneous comparison beyond two IUCs, per-chip modulation on hover and a fixed workspace chart height. Check the results label and position, and render selected values and menu options against their actual backgrounds in light and dark modes.
Architecture: [ARCH-DIRECTION](architecture.md#arc-arch-direction)
Requirements: [REQ-DIRECTION-04](requirements.md#arc-req-direction-04), [REQ-DIRECTION-07](requirements.md#arc-req-direction-07)
Depends on: [RAVEN-P3](checklist.md#arc-raven-p3)
Code: [core](../crates/core), [viewer](../apps/viewer), [Qt](../apps/qt), [fixtures](../tests/fixtures), [bindings](../bindings/python), [tools](../tools), [documentation](../docs), [root lock](../Cargo.lock), [CI](../.github), [notices](../NOTICE), [skills](../skills)
Tests: [core](../crates/core/tests), [viewer](../apps/viewer/tests), [Qt](../apps/qt/tests), [Python](../bindings/python/tests), [tooling](../tools/ci)
Archived evidence: [47 records](../docs/development/evidence-history/5baf76cc06273265c7a534d40095281fcfa9e9da825e7b7ce39ae5bac0dbb9c8.json)
Historical evidence: [SID H](../docs/development/features/fbc-spectrum-impairment-detection/expansion-h-raven-p4.json), [Candidate v1.0.3](../docs/development/release-validation/v1.0.3/raven-p4.json)
Evidence: [Candidate v1.0.4](../docs/development/release-validation/v1.0.4/raven-p4.json)
Feature documentation: [design](../docs/development/features/direction-workspaces/design.md)
Changes: 2026-12-06 — Register dependency-ordered roadmap milestone; completion requires executed evidence and a verified local commit. 2026-12-06 — Apply new-code directional ownership now; defer the remaining legacy-file migration to RAVEN-P7. 2026-12-06 — Begin after verified Phase 3 commit 38c3a73c5d268c4d8b8c5f9cd3bf87635530117c. Review the already-approved immutable MERLIN v0.6.0 source before enabling its optional upstream/native-input surface; keep scientific settings and reports direction-specific. 2026-12-06 — Qualify core Cargo selectors and local version references because the accepted native-input feature introduces a distinct pinned Git PNM decoder; retain foreign versions and existing Rust import identities. Add per-IUC resource/provenance/report controls and validate generated CXX symbols with native builds. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept executed full cross-direction regression, native singles/report checks and existing optimized Rust/Python benchmarks. Retain prior immutable receipts, explicit desktop JSON extensions and unestablished performance baseline. Verify the mandatory local helper commit before Phase 6. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the source-reviewed feature-completeness assessment and full local regression. Preserve the exact existing incomplete/deferred dispositions and scientific/platform/API limits; P7 remains next, and no v1 readiness or publication is authorized. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate README-only freshness with unchanged accepted runtime/source and 36 documentation/ARC cases. Retain the verified local milestone and immutable historical evidence; original branding follow-up remains uncommitted. 2026-12-06 — Verify loading transitions, unassigned carriers, both receiver estimators, zoom and native chart display for the IUC follow-up. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Check the seven counters at wide and narrow workspace widths. 2026-12-06 — Revalidate current sources with the full local gate, admitted IUC chart and receiver tests, native screenshots and unchanged per-carrier simulation results. 2026-12-06 — Add bounded multi-file drop to the input dialog. Verify content routing, pending versus compatible status, atomic rollback for source-association errors, local copy actions and native preparation with the demo files. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Verify source-aware IUC drops, atomic compatibility checks and native dialog delivery. Revalidate shared owners with the full gate and retain the earlier evidence. 2026-12-06 — Reopen traffic control for native verification. 2026-12-06 — Accept the per-IUC traffic and About identity regression with source-bound local evidence. 2026-12-06 — Track the requested IUC Start/Stop controls and native activity indication. 2026-12-06 — Accept the IUC run controls and lifecycle regression with source-bound local evidence. 2026-12-06 — Track full-profile IUC hover labels and a selectable FEC results dialog. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the IUC modulation labels, FEC popup and regression with source-bound local evidence. 2026-12-06 — Supersede the paged FEC view with simultaneous IUC rows and chip modulation tooltips. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the simultaneous IUC comparison and per-chip modulation tooltips with source-bound local evidence. 2026-12-06 — Revalidate version-bound sources on v0.8.0 and preserve prior acceptance. 2026-12-06 — Revalidate the guide with packaged IUC inputs and retain earlier evidence. 2026-12-06 — Revalidate version-bound sources on v0.8.1 and preserve prior acceptance. 2026-12-06 — Track IUC result placement and dropdown contrast. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate v0.8.2 package metadata and retain the prior acceptance record. 2026-12-07 — Correct the native narrow-window run toolbar and verify action placement against the workspace bounds. 2026-12-07 — Revalidate v0.8.3 package metadata and retain the prior acceptance record. 2026-12-07 — Anchor the action row and verify its settled geometry on wide and narrow windows with normal and enlarged labels. 2026-12-07 — Revalidate changed toolchain integration inputs and retain prior acceptance. 2026-12-07 — Revalidate v0.8.4 package metadata and retain the prior acceptance record. 2026-12-07 — Reproduce the Windows preflight overflow with a constrained viewport and cover the full results label and both run controls. 2026-12-07 — Revalidate narrow-window IUC actions and preserve the earlier record. 2026-12-07 — Validate the v0.8.5 candidate inputs and preserve the former evidence. 2026-12-07 — Validate the v0.8.6 candidate inputs and preserve the former evidence. 2026-12-08 — Revalidate the affected dependency inputs; preserve the prior acceptance. 2026-12-08 — Revalidate v0.8.7 package metadata and retain the prior acceptance record. 2026-12-08 — Revalidate the interpreter selection change and preserve the previous result. 2026-12-08 — Revalidate changed documentation fingerprints under DOCS-02 and retain the prior evidence. 2026-12-08 — Refresh documentation and QA fingerprints for DOCS-SPHINX-01; retain prior evidence. 2026-12-08 — Revalidate v0.8.8 package metadata and retain the prior acceptance record. 2026-12-08 — Revalidate the Rust baseline documentation and preserve the prior receipt. 2026-12-16 — Reconcile shared footprint governance changes and retain the previous receipt. 2026-12-17 — Reconcile shared workflow inputs and retain the previous receipt. 2026-12-18 — Revalidate installer inputs for the migration and preserve prior evidence. 2026-12-19 — Verify the updated Rust guide and retain previous evidence. 2026-12-19 — Refresh affected fingerprints for MERLIN v0.9.0 and retain prior evidence. 2026-12-19 — Verify v0.9.0 candidate metadata. 2026-12-19 — Revalidate affected delivery and QA inputs for optional caching. 2026-12-20 — Revalidate shared inputs for the documentation and MERLIN v0.9.2 review. 2026-12-20 — Verify v1.0.0 candidate metadata. 2026-12-21 — Verify v1.0.1 candidate metadata. 2026-12-22 — Revalidate the README after the badge update. 2026-12-23 — Check Qt, viewer and directional ownership after connecting automatic SID to the spectrum display on Linux. 2026-12-23 — Recheck applicable Linux desktop, installer demo, documentation and platform contracts for the SID catalog. 2026-12-23 — Verify v1.0.2 candidate metadata. 2026-12-24 — Revalidate affected Linux contracts for experimental SID checkpoint H. 2026-12-24 — Preserve 47 superseded receipts in verified history to share repeated fingerprints. 2026-12-24 — Verify v1.0.3 candidate metadata. 2026-12-24 — Verify v1.0.4 candidate metadata.


<a id="arc-raven-p5"></a>
## RAVEN-P5 — Cross-direction validation

Status: Complete
Milestone commit: ee3a64818dd7db68f15f544695d712083002afa5 — local, unpushed
Acceptance: Execute scientific, codec, installed Python, Qt, report, cancellation and resource regressions plus existing local optimized benchmarks; preserve historical evidence and keep machine histories ignored. Pass applicable native/static/documentation/ARC/hygiene checks with source-bound evidence and verify a local git-save commit before the next phase.
Architecture: [ARCH-DIRECTION](architecture.md#arc-arch-direction)
Requirements: [REQ-DIRECTION-05](requirements.md#arc-req-direction-05)
Depends on: [RAVEN-P4](checklist.md#arc-raven-p4)
Code: [core](../crates/core), [viewer](../apps/viewer), [Qt](../apps/qt), [fixtures](../tests/fixtures), [bindings](../bindings/python), [tools](../tools), [documentation](../docs)
Tests: [core](../crates/core/tests), [viewer](../apps/viewer/tests), [Qt](../apps/qt/tests), [Python](../bindings/python/tests), [tooling](../tools/ci)
Archived evidence: [22 records](../docs/development/evidence-history/5baf76cc06273265c7a534d40095281fcfa9e9da825e7b7ce39ae5bac0dbb9c8.json)
Historical evidence: [Candidate v1.0.2](../docs/development/release-validation/v1.0.2/raven-p5.json), [Candidate v1.0.3](../docs/development/release-validation/v1.0.3/raven-p5.json)
Evidence: [Candidate v1.0.4](../docs/development/release-validation/v1.0.4/raven-p5.json)
Feature documentation: [design](../docs/development/features/direction-workspaces/design.md)
Changes: 2026-12-06 — Register dependency-ordered roadmap milestone; completion requires executed evidence and a verified local commit. 2026-12-06 — Begin Phase 5 after verified local predecessor a943b3db1669fd5fcaec3ab0fecf42ac01ed35ed; preserve source-bound history, direction-specific ownership and external acceptance limits. 2026-12-06 — Accept executed full cross-direction regression, native singles/report checks and existing optimized Rust/Python benchmarks. Retain prior immutable receipts, explicit desktop JSON extensions and unestablished performance baseline. Verify the mandatory local helper commit before Phase 6. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the source-reviewed feature-completeness assessment and full local regression. Preserve the exact existing incomplete/deferred dispositions and scientific/platform/API limits; P7 remains next, and no v1 readiness or publication is authorized. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate README-only freshness with unchanged accepted runtime/source and 36 documentation/ARC cases. Retain the verified local milestone and immutable historical evidence; original branding follow-up remains uncommitted. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate current sources with the full local gate, admitted IUC chart and receiver tests, native screenshots and unchanged per-carrier simulation results. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Verify source-aware IUC drops, atomic compatibility checks and native dialog delivery. Revalidate shared owners with the full gate and retain the earlier evidence. 2026-12-06 — Accept the per-IUC traffic and About identity regression with source-bound local evidence. 2026-12-06 — Accept the IUC run controls and lifecycle regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the IUC modulation labels, FEC popup and regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the simultaneous IUC comparison and per-chip modulation tooltips with source-bound local evidence. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate the directional workspace documentation and responsive IUC header. 2026-12-07 — Revalidate narrow-window IUC actions and preserve the earlier record. 2026-12-08 — Revalidate changed documentation fingerprints under DOCS-02 and retain the prior evidence. 2026-12-16 — Reconcile shared footprint governance changes and retain the previous receipt. 2026-12-17 — Reconcile shared workflow inputs and retain the previous receipt. 2026-12-19 — Verify the updated topic index and retain previous evidence. 2026-12-19 — Refresh affected fingerprints for MERLIN v0.9.0 and retain prior evidence. 2026-12-19 — Verify v0.9.0 candidate metadata. 2026-12-20 — Revalidate shared inputs for the documentation and MERLIN v0.9.2 review. 2026-12-20 — Verify v1.0.0 candidate metadata. 2026-12-21 — Verify v1.0.1 candidate metadata. 2026-12-23 — Verify v1.0.2 candidate metadata. 2026-12-24 — Preserve 22 superseded receipts in verified history to share repeated fingerprints. 2026-12-24 — Verify v1.0.3 candidate metadata. 2026-12-24 — Verify v1.0.4 candidate metadata.


<a id="arc-raven-p6"></a>
## RAVEN-P6 — Feature-completeness assessment

Status: Complete
Milestone commit: 455317689d7150e857095062973d7a2f38bca7a6 — local, unpushed
Acceptance: Assess verified, insufficiently validated, in-progress, deferred and blocked capabilities against original ARC, scientific, API, platform, documentation and release gaps. Do not claim v1 readiness or publish. Pass applicable native/static/documentation/ARC/hygiene checks with source-bound evidence and verify a local git-save commit before the next phase.
Architecture: [ARCH-DIRECTION](architecture.md#arc-arch-direction)
Requirements: [REQ-DIRECTION-06](requirements.md#arc-req-direction-06)
Depends on: [RAVEN-P5](checklist.md#arc-raven-p5)
Code: [core](../crates/core), [viewer](../apps/viewer), [Qt](../apps/qt), [fixtures](../tests/fixtures), [bindings](../bindings/python), [tools](../tools), [documentation](../docs)
Tests: [core](../crates/core/tests), [viewer](../apps/viewer/tests), [Qt](../apps/qt/tests), [Python](../bindings/python/tests), [tooling](../tools/ci)
Archived evidence: [21 records](../docs/development/evidence-history/5baf76cc06273265c7a534d40095281fcfa9e9da825e7b7ce39ae5bac0dbb9c8.json)
Historical evidence: [Candidate v1.0.2](../docs/development/release-validation/v1.0.2/raven-p6.json), [Candidate v1.0.3](../docs/development/release-validation/v1.0.3/raven-p6.json)
Evidence: [Candidate v1.0.4](../docs/development/release-validation/v1.0.4/raven-p6.json)
Feature documentation: [design](../docs/development/features/direction-workspaces/design.md)
Changes: 2026-12-06 — Register dependency-ordered roadmap milestone; completion requires executed evidence and a verified local commit. 2026-12-06 — Begin Phase 6 after verified local predecessor ee3a64818dd7db68f15f544695d712083002afa5; preserve source-bound history, direction-specific ownership and external acceptance limits. 2026-12-06 — Accept the source-reviewed feature-completeness assessment and full local regression. Preserve the exact existing incomplete/deferred dispositions and scientific/platform/API limits; P7 remains next, and no v1 readiness or publication is authorized. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate README-only freshness with unchanged accepted runtime/source and 36 documentation/ARC cases. Retain the verified local milestone and immutable historical evidence; original branding follow-up remains uncommitted. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate current sources with the full local gate, admitted IUC chart and receiver tests, native screenshots and unchanged per-carrier simulation results. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Verify source-aware IUC drops, atomic compatibility checks and native dialog delivery. Revalidate shared owners with the full gate and retain the earlier evidence. 2026-12-06 — Accept the per-IUC traffic and About identity regression with source-bound local evidence. 2026-12-06 — Accept the IUC run controls and lifecycle regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the IUC modulation labels, FEC popup and regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the simultaneous IUC comparison and per-chip modulation tooltips with source-bound local evidence. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate the directional workspace documentation and responsive IUC header. 2026-12-07 — Revalidate narrow-window IUC actions and preserve the earlier record. 2026-12-08 — Revalidate changed documentation fingerprints under DOCS-02 and retain the prior evidence. 2026-12-16 — Reconcile shared footprint governance changes and retain the previous receipt. 2026-12-17 — Reconcile shared workflow inputs and retain the previous receipt. 2026-12-19 — Verify the updated topic index and retain previous evidence. 2026-12-19 — Refresh affected fingerprints for MERLIN v0.9.0 and retain prior evidence. 2026-12-19 — Verify v0.9.0 candidate metadata. 2026-12-20 — Revalidate shared inputs for the documentation and MERLIN v0.9.2 review. 2026-12-20 — Verify v1.0.0 candidate metadata. 2026-12-21 — Verify v1.0.1 candidate metadata. 2026-12-23 — Verify v1.0.2 candidate metadata. 2026-12-24 — Preserve 21 superseded receipts in verified history to share repeated fingerprints. 2026-12-24 — Verify v1.0.3 candidate metadata. 2026-12-24 — Verify v1.0.4 candidate metadata.


<a id="arc-raven-p7"></a>
## RAVEN-P7 — Existing-code directional reorganization

Status: Complete
Milestone commit: 1715c6f4cee2f8d787ff4b19aa3a5283568b7bd6 — local, unpushed
Acceptance: After the Phase 6 assessment, inventory and migrate remaining legacy analysis/presentation files to their downstream, upstream, neutral/common and shell owners. Preserve Rust/Python public paths, Qt type registrations, compatibility imports, scientific results and behavior. Update all source/resource/test/documentation references, run applicable full Rust/Python/QML/SW-QA and compatibility regressions, record source-bound evidence and verify the local helper commit. No empty scaffolds, mirrored duplicate algorithms, push, tag or release.
Architecture: [ARCH-DIRECTION](architecture.md#arc-arch-direction)
Requirements: [REQ-DIRECTION-07](requirements.md#arc-req-direction-07)
Depends on: [RAVEN-P6](checklist.md#arc-raven-p6)
Code: [core analysis](../crates/core/src/pnm/analysis), [viewer](../apps/viewer/src), [Qt](../apps/qt), [bindings](../bindings/python), [documentation](../docs)
Tests: [core](../crates/core/tests), [viewer](../apps/viewer/tests), [Qt](../apps/qt/tests), [Python](../bindings/python/tests), [QA](../tools/ci)
Historical evidence: [SID downstream module regression](../docs/development/features/fbc-spectrum-impairment-detection/direction-regression.json), [detector-direction](../docs/development/features/fbc-spectrum-impairment-detection/detector-direction.json), [SID H](../docs/development/features/fbc-spectrum-impairment-detection/expansion-h-raven-p7.json), [Candidate v1.0.3](../docs/development/release-validation/v1.0.3/raven-p7.json)
Archived evidence: [36 records](../docs/development/evidence-history/7147290e4de58114be77e6901890b78172ca7bf616db114747fe71782468cd5a.json)
Evidence: [Candidate v1.0.4](../docs/development/release-validation/v1.0.4/raven-p7.json)
Feature documentation: [design](../docs/development/features/direction-workspaces/design.md)
Changes: 2026-12-06 — Register the user's seventh migration milestone after Phase 6, separate from Phase 3 new-code ownership establishment. 2026-12-06 — Begin Phase 7 after verified local predecessor 455317689d7150e857095062973d7a2f38bca7a6; preserve source-bound history, direction-specific ownership and external acceptance limits. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-06 — Verify final Phase 7 local helper commit 1715c6f4cee2f8d787ff4b19aa3a5283568b7bd6; all seven milestone SHAs are recoverable from the original checklist and Git history. No remote or release operation occurred. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate README-only freshness with unchanged accepted runtime/source and 36 documentation/ARC cases. Retain the verified local milestone and immutable historical evidence; original branding follow-up remains uncommitted. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate current sources with the full local gate, admitted IUC chart and receiver tests, native screenshots and unchanged per-carrier simulation results. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Verify source-aware IUC drops, atomic compatibility checks and native dialog delivery. Revalidate shared owners with the full gate and retain the earlier evidence. 2026-12-06 — Accept the per-IUC traffic and About identity regression with source-bound local evidence. 2026-12-06 — Accept the IUC run controls and lifecycle regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the IUC modulation labels, FEC popup and regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the simultaneous IUC comparison and per-chip modulation tooltips with source-bound local evidence. 2026-12-06 — Revalidate the shared dropdown used by the directional workspaces. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the equation documentation changes and preserve prior evidence. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate the directional workspace documentation and responsive IUC header. 2026-12-07 — Revalidate the Windows QML preflight, its guidance and IUC layout evidence. 2026-12-07 — Revalidate changed toolchain integration inputs and retain prior acceptance. 2026-12-07 — Revalidate narrow-window IUC actions and preserve the earlier record. 2026-12-08 — Revalidate the affected dependency inputs; preserve the prior acceptance. 2026-12-08 — Revalidate changed documentation fingerprints under DOCS-02 and retain the prior evidence. 2026-12-08 — Refresh documentation and QA fingerprints for DOCS-SPHINX-01; retain prior evidence. 2026-12-08 — Revalidate the Rust baseline documentation and preserve the prior receipt. 2026-12-08 — Revalidate shared source fingerprints after downstream OFDM input drop support. 2026-12-16 — Reconcile shared footprint governance changes and retain the previous receipt. 2026-12-17 — Reconcile shared workflow inputs and retain the previous receipt. 2026-12-19 — Verify the updated Rust guide and retain previous evidence. 2026-12-19 — Refresh affected fingerprints for MERLIN v0.9.0 and retain prior evidence. 2026-12-19 — Verify v0.9.0 candidate metadata. 2026-12-19 — Revalidate affected delivery and QA inputs for optional caching. 2026-12-20 — Revalidate shared inputs for the documentation and MERLIN v0.9.2 review. 2026-12-20 — Verify v1.0.0 candidate metadata. 2026-12-21 — Verify v1.0.1 candidate metadata. 2026-12-23 — Recheck the downstream registration after adding experimental spectrum preparation. Preserve the v1.0.1 receipt. 2026-12-23 — Verify downstream registration and simulation compatibility after adding Rust SID. 2026-12-23 — Recheck the installed Python wheel, directional contracts, toolchain and Sphinx after SID integration on Linux. 2026-12-23 — Check Qt, viewer and directional ownership after connecting automatic SID to the spectrum display on Linux. 2026-12-23 — Recheck applicable Linux desktop, installer demo, documentation and platform contracts for the SID catalog. 2026-12-23 — Verify v1.0.2 candidate metadata. 2026-12-24 — Revalidate affected Linux contracts for experimental SID checkpoint C. 2026-12-24 — Revalidate affected Linux contracts for experimental SID checkpoint G. 2026-12-24 — Revalidate affected Linux contracts for experimental SID checkpoint H. 2026-12-24 — Preserve 36 superseded receipts in verified history to share repeated fingerprints. 2026-12-24 — Verify v1.0.3 candidate metadata. 2026-12-24 — Verify v1.0.4 candidate metadata.

<a id="arc-platform-01"></a>
## PLATFORM-01 — Adopt the platform and runtime lifecycle

Status: Complete
Acceptance: Reject retired and unvalidated versions before provisioning, keep wheel and native declarations aligned with the policy, and distinguish local checks from hosted acceptance.
Architecture: [ARCH-DELIVERY](architecture.md#arc-arch-delivery)
Requirements: [REQ-PLATFORMS-01](requirements.md#arc-req-platforms-01)
Depends on: None
Code: [policy](../platform-support.json), [scripts](../scripts), [tooling](../tools), [workflows](../.github/workflows), [binding](../bindings/python), [static settings](../pyproject.toml), [development guides](../docs), [skills](../skills), [instructions](../AGENTS.md), [project guide](../README.md)
Tests: [policy contracts](../tools/ci/test_platform_support.py), [installer](../scripts/tests/test_install.py), [native release](../tools/release)
Feature documentation: [design](../docs/development/features/platform-support/design.md)
Historical evidence: [local platform and runtime validation](../docs/development/features/platform-support/validation.json), [Optional cache revalidation](../docs/development/release-validation/intel-cache/platform-01.json), [Candidate v1.0.2](../docs/development/release-validation/v1.0.2/platform-01.json), [Candidate v1.0.3](../docs/development/release-validation/v1.0.3/platform-01.json)
Archived evidence: [26 records](../docs/development/evidence-history/f56160ff1b18267b480378ee001d1137b58bd4da331da6afd20dad07f3295945.json)
Evidence: [Candidate v1.0.4](../docs/development/release-validation/v1.0.4/platform-01.json)
Changes: 2026-12-07 — Adopt the project-local policy and validate supported platform selection, native declarations and Python packaging. Hosted acceptance belongs to the tagged workflow. 2026-12-07 — Accept local policy adoption after the full gate, cross-version installed wheels and identical Ubuntu DEB tests. Keep hosted release acceptance separate. 2026-12-07 — Revalidate v0.8.2 package metadata and retain the prior acceptance record. 2026-12-07 — Revalidate v0.8.3 package metadata and retain the prior acceptance record. 2026-12-07 — Include the Windows platform in the shared QML preflight and retain its report. 2026-12-07 — Revalidate changed toolchain integration inputs and retain prior acceptance. 2026-12-07 — Revalidate v0.8.4 package metadata and retain the prior acceptance record. 2026-12-07 — Validate the v0.8.5 candidate inputs and preserve the former evidence. 2026-12-07 — Validate the v0.8.6 candidate inputs and preserve the former evidence. 2026-12-08 — Revalidate the affected dependency inputs; preserve the prior acceptance. 2026-12-08 — Revalidate v0.8.7 package metadata and retain the prior acceptance record. 2026-12-08 — Validate the separate CodeQL reports and retain the prior source-bound evidence. 2026-12-08 — Revalidate the interpreter selection change and preserve the previous result. 2026-12-08 — Revalidate changed documentation fingerprints under DOCS-02 and retain the prior evidence. 2026-12-08 — Refresh documentation and QA fingerprints for DOCS-SPHINX-01; retain prior evidence. 2026-12-08 — Revalidate v0.8.8 package metadata and retain the prior acceptance record. 2026-12-08 — Revalidate the Rust baseline documentation and preserve the prior receipt. 2026-12-16 — Reconcile shared footprint governance changes and retain the previous receipt. 2026-12-17 — Reconcile shared workflow inputs and retain the previous receipt. 2026-12-18 — Keep Ubuntu 22.04 retired by default and scope the development exception to the approved VM. 2026-12-18 — Revalidate installer inputs for the migration and preserve prior evidence. 2026-12-19 — Verify the updated topic index and retain previous evidence. 2026-12-19 — Refresh affected fingerprints for MERLIN v0.9.0 and retain prior evidence. 2026-12-19 — Verify v0.9.0 candidate metadata. 2026-12-19 — Revalidate affected delivery and QA inputs for optional caching. 2026-12-20 — Revalidate shared inputs for the documentation and MERLIN v0.9.2 review. 2026-12-20 — Verify v1.0.0 candidate metadata. 2026-12-21 — Verify v1.0.1 candidate metadata. 2026-12-22 — Revalidate the README after the badge update. 2026-12-23 — Recheck applicable Linux desktop, installer demo, documentation and platform contracts for the SID catalog. 2026-12-23 — Verify v1.0.2 candidate metadata. 2026-12-24 — Preserve 26 superseded receipts in verified history to share repeated fingerprints. 2026-12-24 — Verify v1.0.3 candidate metadata. 2026-12-24 — Verify v1.0.4 candidate metadata.

<a id="arc-toolchain-01"></a>
## TOOLCHAIN-01 — Align native toolchains with the lifecycle policy

Status: Complete
Acceptance: Compare minimum, development and release versions at their native owners, reject drifting tools, run native interface and scientific regressions, and record actual platform coverage separately. Verify exact equality between the selected compiler, first-party MSRVs and current source-build guidance.
Architecture: [ARCH-DELIVERY](architecture.md#arc-arch-delivery)
Requirements: [REQ-PLATFORMS-01](requirements.md#arc-req-platforms-01)
Depends on: [PLATFORM-01](checklist.md#arc-platform-01)
Code: [contract probes](../tools/validation/toolchain.py), [full gate](../tools/validation/check.py), [QA tool scope](../tools/validation/python_qa.py), [installer](../scripts/install-development.sh), [locked prefetch](../scripts/fetch-development-dependencies.sh), [SDK](../scripts/qt-sdk.py), [launcher](../scripts/qt-desktop.sh), [build workflows](../.github/workflows), [development guidance](../skills/raven-development/SKILL.md), [developer index](../docs/development/README.md), [installation guide](../docs/install/development.md), [feature and validation](../docs/development/features/toolchain-lifecycle), [Rust selection](../rust-toolchain.toml), [workspace minimum](../Cargo.toml), [core crate](../crates/core), [logging manifest](../crates/logging/Cargo.toml), [CLI manifest](../crates/cli/Cargo.toml), [fixture manifest](../tests/fixtures/Cargo.toml), [viewer manifest](../apps/viewer/Cargo.toml), [Qt crate](../apps/qt), [standalone binding](../bindings/python), [source installer](../scripts/install-cli.sh), [package Cargo commands](../scripts/release/common.py), [wheel producer](../tools/validation/python_package.py), [Rust guide](../docs/development/rust.md), [Qt guide](../docs/development/qt.md), [source install](../docs/install/source.md), [release packaging](../docs/release/packaging.md), [dependency alignment](../docs/development/features/dependency-version-alignment/design.md), [public API review](../docs/development/features/python-pnm-api/public-api-review.md), [Python reference sources](../docs/python-api), [generated reference](../docs/generated/python-api), [local Cargo](../scripts/cargo-local.sh)
Tests: [version contracts](../tools/ci/test_toolchain.py), [installer](../scripts/tests/test_install.py), [launcher](../scripts/tests/test_qt_desktop.py), [platforms](../tools/ci/test_platform_support.py), [wheel production](../tools/ci/test_python_package.py), [native QA orchestration](../tools/ci/test_python_qa.py), [native packaging](../tools/release/test_packages.py), [Linux Qt linker](../scripts/tests/test_qt_linker.py)
Feature documentation: [toolchain lifecycle](../docs/development/features/toolchain-lifecycle/design.md)
Historical evidence: [Toolchain lifecycle validation](../docs/development/features/toolchain-lifecycle/validation.json), [SID G](../docs/development/features/fbc-spectrum-impairment-detection/expansion-g-toolchain-01.json), [Candidate v1.0.3](../docs/development/release-validation/v1.0.3/toolchain-01.json)
Archived evidence: [26 records](../docs/development/evidence-history/f56160ff1b18267b480378ee001d1137b58bd4da331da6afd20dad07f3295945.json)
Evidence: [Candidate v1.0.4](../docs/development/release-validation/v1.0.4/toolchain-01.json)
Changes: 2026-12-07 — Adopt the reviewed local PDE policy for existing toolchain selections and native build contracts. Apply the approved Rust 1.100 compiler floor and 1.100.1 release selection to development, CI, source installation, native packages and standalone wheels. Preserve historical platform and scientific evidence. 2026-12-07 — Revalidate v0.8.4 package metadata and retain the prior acceptance record. 2026-12-07 — Validate the v0.8.5 candidate inputs and preserve the former evidence. 2026-12-07 — Validate the v0.8.6 candidate inputs and preserve the former evidence. 2026-12-08 — Review pre-v1 dependency alignment against pinned MERLIN and canonical JSON. 2026-12-08 — Revalidate the affected dependency inputs; preserve the prior acceptance. 2026-12-08 — Revalidate v0.8.7 package metadata and retain the prior acceptance record. 2026-12-08 — Validate the separate CodeQL reports and retain the prior source-bound evidence. 2026-12-08 — Revalidate the interpreter selection change and preserve the previous result. 2026-12-08 — Revalidate changed documentation fingerprints under DOCS-02 and retain the prior evidence. 2026-12-08 — Refresh documentation and QA fingerprints for DOCS-SPHINX-01; retain prior evidence. 2026-12-08 — Revalidate v0.8.8 package metadata and retain the prior acceptance record. 2026-12-08 — Revalidate the Rust baseline documentation and preserve the prior receipt. 2026-12-16 — Reconcile shared footprint governance changes and retain the previous receipt. 2026-12-17 — Reconcile shared workflow inputs and retain the previous receipt. 2026-12-18 — Revalidate installer inputs for the migration and preserve prior evidence. 2026-12-19 — Verify the updated Rust guide and retain previous evidence. 2026-12-19 — Refresh affected fingerprints for MERLIN v0.9.0 and retain prior evidence. 2026-12-19 — Verify v0.9.0 candidate metadata. 2026-12-19 — Revalidate affected delivery and QA inputs for optional caching. 2026-12-20 — Revalidate shared inputs for the documentation and MERLIN v0.9.2 review. 2026-12-20 — Verify v1.0.0 candidate metadata. 2026-12-21 — Verify v1.0.1 candidate metadata. 2026-12-23 — Recheck the installed Python wheel, directional contracts, toolchain and Sphinx after SID integration on Linux. 2026-12-23 — Check Qt, viewer and directional ownership after connecting automatic SID to the spectrum display on Linux. 2026-12-23 — Verify v1.0.2 candidate metadata. 2026-12-23 — Prefer the pinned Rust LLD for native Linux Qt builds missing system LLD. Preserve explicit linker choices and unrelated Cargo targets. 2026-12-24 — Revalidate affected Linux contracts for experimental SID checkpoint C. 2026-12-24 — Revalidate affected Linux contracts for experimental SID checkpoint G. 2026-12-24 — Preserve 26 superseded receipts in verified history to share repeated fingerprints. 2026-12-24 — Verify v1.0.3 candidate metadata. 2026-12-24 — Verify v1.0.4 candidate metadata.


<a id="arc-docs-02"></a>
## DOCS-02 — Document and validate the existing external APIs

Status: Complete
Acceptance: Verify the v0.8.7 availability matrix, install a matching artifact in an independent environment, execute documented examples, generate Rustdoc and installed Python reference, verify unchanged public interfaces and run local SW-QA. Preserve existing scientific and historical evidence.
Architecture: [ARCH-DOCS](architecture.md#arc-arch-docs)
Requirements: [REQ-DOCS-01](requirements.md#arc-req-docs-01)
Depends on: [ARC-01](checklist.md#arc-arc-01)
Code: [navigation](../README.md), [documentation](../docs), [Python guide](../bindings/python/README.md), [standalone example](../bindings/python/examples/inspect_capture.py), [crate documentation](../crates/core/src/lib.rs), [viewer Rustdoc](../apps/viewer/src/measurements/spectrum_analysis/collection/session.rs)
Tests: [installed documentation tests](../bindings/python/tests/test_public_guide.py), [documentation regressions](../tools/ci/test_documentation.py), [Rust parser examples](../crates/core/examples)
Archived evidence: [11 records](../docs/development/evidence-history/428dc98c2432efe9bff166f645d340c9c3e8ff861f6d0b73c6cd053c16529ee2.json)
Evidence: [sid-demo-docs-02](../docs/development/features/fbc-spectrum-impairment-detection/sid-demo-docs-02.json)
Changes: 2026-12-08 — Record the pre-implementation gap assessment and verify public integration without modifying runtime contracts or reopening directional development. 2026-12-08 — Accept the independent Rust and installed-wheel examples, 11-format parity, generated references and unchanged public surfaces after the full local gate; retain all prior receipts. 2026-12-08 — Refresh documentation and QA fingerprints for DOCS-SPHINX-01; retain prior evidence. 2026-12-08 — Revalidate the Rust baseline documentation and preserve the prior receipt. 2026-12-16 — Reconcile shared footprint governance changes and retain the previous receipt. 2026-12-17 — Reconcile shared workflow inputs and retain the previous receipt. 2026-12-19 — Verify the updated Rust guide and retain previous evidence. 2026-12-19 — Refresh affected fingerprints for MERLIN v0.9.0 and retain prior evidence. 2026-12-19 — Revalidate affected delivery and QA inputs for optional caching. 2026-12-20 — Revalidate shared inputs for the documentation and MERLIN v0.9.2 review. 2026-12-21 — Verify v1.0.1 candidate metadata. 2026-12-22 — Replace the obsolete development badge with supported CPython versions and the minimum Rust compiler for library users. 2026-12-23 — Recheck applicable Linux desktop, installer demo, documentation and platform contracts for the SID catalog. 2026-12-24 — Preserve 11 superseded receipts in verified history to share repeated fingerprints.


<a id="arc-docs-sphinx-01"></a>
## DOCS-SPHINX-01 — Public generated Python API documentation

Status: Complete
Acceptance: Generate searchable public HTML from the installed native wheel, verify source provenance, all public exports, links, deterministic output, isolated dependencies and stale-content failure. Exercise the shared script through full QA, preserve scientific/API contracts and commit verified output locally.
Architecture: [ARCH-DOCS](architecture.md#arc-arch-docs)
Requirements: [REQ-DOCS-01](requirements.md#arc-req-docs-01)
Depends on: [DOCS-02](checklist.md#arc-docs-02)
Code: [documentation](../docs), [Python guide](../bindings/python/README.md), [entry](../README.md), [standalone generator](../scripts/generate-api-docs.sh), [validation owners](../tools/validation), [CI](../.github/workflows), [checkout filters](../.gitattributes), [development installer](../scripts/install-development.sh)
Tests: [documentation tooling regressions](../tools/ci/test_sphinx_docs.py), [SW-QA routing](../tools/ci/test_python_qa.py), [installed guide tests](../bindings/python/tests/test_public_guide.py)
Archived evidence: [11 records](../docs/development/evidence-history/428dc98c2432efe9bff166f645d340c9c3e8ff861f6d0b73c6cd053c16529ee2.json)
Evidence: [SID G](../docs/development/features/fbc-spectrum-impairment-detection/expansion-g-docs-sphinx-01.json)
Changes: 2026-12-08 — Adopt a single Sphinx publisher and shared local/CI verification under existing documentation ownership. 2026-12-08 — Validate the installed surface, three-interpreter reproducibility, offline search and full SW-QA; retain all previous evidence. 2026-12-08 — Revalidate the Rust baseline documentation and preserve the prior receipt. 2026-12-16 — Reconcile shared footprint governance changes and retain the previous receipt. 2026-12-17 — Reconcile shared workflow inputs and retain the previous receipt. 2026-12-18 — Revalidate installer inputs for the migration and preserve prior evidence. 2026-12-19 — Revalidate affected delivery and QA inputs for optional caching. 2026-12-20 — Revalidate shared inputs for the documentation and MERLIN v0.9.2 review. 2026-12-22 — Revalidate the README after the badge update. 2026-12-23 — Recheck the installed Python wheel, directional contracts, toolchain and Sphinx after SID integration on Linux. 2026-12-23 — Recheck applicable Linux desktop, installer demo, documentation and platform contracts for the SID catalog. 2026-12-24 — Revalidate affected Linux contracts for experimental SID checkpoint C. 2026-12-24 — Revalidate affected Linux contracts for experimental SID checkpoint G. 2026-12-24 — Preserve 11 superseded receipts in verified history to share repeated fingerprints.

<a id="arc-resource-footprint-01"></a>
## RESOURCE-FOOTPRINT-01 — Adopt software and resource footprint management

Status: Complete
Acceptance: Register the template, ownership and measurement guidance, a compact adoption record and two fictional examples. Exercise structural, candidate and negative checks through SW-QA. Preserve prior evidence and budgets. Record local validation and a verified local Git-save checkpoint.
Architecture: [ARCH-ARC](architecture.md#arc-arch-arc)
Requirements: [REQ-FOOTPRINT-01](requirements.md#arc-req-footprint-01)
Depends on: [ARC-01](checklist.md#arc-arc-01)
Code: [method and records](../docs/development/features/resource-footprint), [template](../docs/development/templates), [feature index](../docs/development/features/README.md), [developer index](../docs/development/README.md), [release guide](../docs/development/releasing.md), [skill index](../skills/README.md), [development skill](../skills/raven-development), [release skill](../skills/raven-release), [coding skill](../skills/coding-style), [validation](../tools/validation), [candidate check](../scripts/release/verify.py)
Tests: [gate routing](../tools/ci/test_validation.py), [footprint cases](../tools/ci/test_resource_footprint.py)
Archived evidence: [4 records](../docs/development/evidence-history/f56160ff1b18267b480378ee001d1137b58bd4da331da6afd20dad07f3295945.json)
Evidence: [Optional cache revalidation](../docs/development/release-validation/intel-cache/resource-footprint-01.json)
Feature documentation: [design](../docs/development/features/resource-footprint/design.md)
Changes: 2026-12-16 — Adopt the methodology and qualify deterministic governance checks on this Linux VM. 2026-12-16 — Complete the full local gate and scoped adoption checks. Preserve existing budgets and target-specific measurement gaps. 2026-12-17 — Reconcile shared workflow inputs and retain the previous receipt. 2026-12-19 — Verify the updated topic index and retain previous evidence. 2026-12-19 — Refresh affected fingerprints for MERLIN v0.9.0 and retain prior evidence. 2026-12-19 — Revalidate affected delivery and QA inputs for optional caching. 2026-12-24 — Require experimental classification evidence and separate cause attribution from measured features. 2026-12-24 — Preserve 4 superseded receipts in verified history to share repeated fingerprints.

<a id="arc-dev-workflow-01"></a>
## DEV-WORKFLOW-01 — Incremental development and persistent handoff

Status: In progress
Acceptance: Extend the existing development skill with progressive discovery, scope and permission checks, reuse, focused validation and concise progress. Validate one current feature handoff against ARC. Rehearse Git patch recovery, including interrupted and duplicate states. Pass workflow, documentation, skills, Git and full local SW-QA checks. Verify the single authorized local Git-save commit.
Architecture: [ARCH-ARC](architecture.md#arc-arch-arc)
Requirements: [REQ-ARC-04](requirements.md#arc-req-arc-04)
Depends on: [ARC-01](checklist.md#arc-arc-01), [RESOURCE-FOOTPRINT-01](checklist.md#arc-resource-footprint-01)
Code: [development workflow](../skills/raven-development), [skill catalog](../skills/README.md), [feature index](../docs/development/features/README.md), [feature records](../docs/development/features/incremental-development), [handoff template](../docs/development/templates/checkpoint-handoff.md), [ARC validation](../tools/development/arc.py), [static scope](../tools/validation/python_qa.py), [historical input index](../docs/history/README.md), [preserved workflow input](../docs/development/ai-prompt/0000-RAVEN-Credit-Efficient%20Incremental%20Development%20and%20Persistent%20Agent%20Handoff.md)
Tests: [ARC regressions](../tools/ci/test_arc.py), [patch rehearsal](../tools/ci/test_checkpoint_recovery.py), [QA selection](../tools/ci/test_validation.py), [Git workflow](../tools/git/tests)
Evidence: None
Feature documentation: [checkpoint](../docs/development/features/incremental-development/design.md#current-handoff)
Changes: 2026-12-17 — Enroll the workflow itself and preserve historical adoption and separate release authority. 2026-12-17 — Repair original prompt navigation for migration publication; retain the unfinished feature acceptance state and rerun documentation/ARC gates.

<a id="arc-pnm-rust-accept-01"></a>
## PNM-RUST-ACCEPT-01 — Independent authoritative PNM Rust library acceptance

Status: Complete
Acceptance: Run the documented Git consumer at Rust 1.100.1 for typed downstream and CMTS major-2 RxMER, both JSON contracts, exact reconstruction and errors. Check dependency isolation, resource evidence, all golden families, installed Python parity, Rustdoc and applicable local QA. Report the final local revision separately.
Architecture: [ARCH-CODEC](architecture.md#arc-arch-codec), [ARCH-DOCS](architecture.md#arc-arch-docs)
Requirements: [REQ-CODEC-01](requirements.md#arc-req-codec-01), [REQ-DOCS-01](requirements.md#arc-req-docs-01)
Depends on: [CODEC-01](checklist.md#arc-codec-01), [DOCS-02](checklist.md#arc-docs-02)
Code: [core](../crates/core), [consumer](../docs/development/rust.md), [resources](../docs/development/features/pnm-codec/footprint.md)
Tests: [parser and codec](../crates/core/tests), [wheel](../bindings/python/tests), [goldens](../tests/fixtures/codec/golden.json)
Archived evidence: [6 records](../docs/development/evidence-history/fb351bbdd4d7776c52ef38be3d3db2ddcaac4e77f1f2d07d6c3b5634272a5faa.json)
Historical evidence: [Candidate v1.0.2](../docs/development/release-validation/v1.0.2/pnm-rust-accept-01.json), [Candidate v1.0.3](../docs/development/release-validation/v1.0.3/pnm-rust-accept-01.json)
Evidence: [Candidate v1.0.4](../docs/development/release-validation/v1.0.4/pnm-rust-accept-01.json)
Changes: 2026-12-19 — Existing decoder, encoder and typed API implemented. DOCS-02 covers an earlier release. Independent current Git consumption, footprint and two-direction parity need fresh evidence. Preserve scientific and public contracts. 2026-12-19 — Accepted the local Git baseline, typed RxMER, 11 golden families, installed parity and full Linux gate. Vendor interoperability and remote availability remain unverified. 2026-12-19 — Refresh affected fingerprints for MERLIN v0.9.0 and retain prior evidence. 2026-12-19 — Verify v0.9.0 candidate metadata. 2026-12-20 — Revalidate shared inputs for the documentation and MERLIN v0.9.2 review. 2026-12-20 — Verify v1.0.0 candidate metadata. 2026-12-21 — Verify v1.0.1 candidate metadata. 2026-12-23 — Verify v1.0.2 candidate metadata. 2026-12-24 — Preserve 6 superseded receipts in verified history to share repeated fingerprints. 2026-12-24 — Verify v1.0.3 candidate metadata. 2026-12-24 — Verify v1.0.4 candidate metadata.

<a id="arc-merlin-v090-01"></a>
## MERLIN-V090-01 — Adopt MERLIN v0.9.0 and validate simulation integration

Status: Complete
Acceptance: Verify tag, release and workflows, compare the two package identities, preserve independent PNM consumption and require explicit consent for changed JSON bytes. Validate fixed downstream and upstream cases independently, codec and wheel parity, viewer features, desktop and resource evidence before adoption.
Architecture: [ARCH-MERLIN-DS](architecture.md#arc-arch-merlin-ds), [ARCH-DIRECTION](architecture.md#arc-arch-direction)
Requirements: [REQ-MERLIN-DS-01](requirements.md#arc-req-merlin-ds-01), [REQ-MERLIN-DS-03](requirements.md#arc-req-merlin-ds-03), [REQ-DIRECTION-04](requirements.md#arc-req-direction-04)
Depends on: [MERLIN-DS-VERIFY](checklist.md#arc-merlin-ds-verify), [RAVEN-P4](checklist.md#arc-raven-p4), [PNM-RUST-ACCEPT-01](checklist.md#arc-pnm-rust-accept-01)
Code: [manifest](../apps/viewer/Cargo.toml), [root](../Cargo.lock), [Qt](../apps/qt/Cargo.lock), [adapters](../apps/viewer/src/simulation), [binding](../bindings/python), [core](../crates/core)
Tests: [downstream](../apps/viewer/tests/fec_simulation.rs), [upstream](../apps/viewer/tests/iuc_simulation.rs), [codec](../crates/core/tests/test_pnm_codec.rs), [wheel](../bindings/python/tests), [desktop](../apps/qt/tests)
Historical checkpoint: [checkpoint](../docs/development/features/direction-workspaces/design.md#current-handoff)
Feature documentation: [v0.9.0](../docs/development/features/direction-workspaces/design.md#merlin-v090)
Historical evidence: [Integration acceptance](../docs/development/features/direction-workspaces/v090/acceptance.json), [Candidate v0.9.0](../docs/development/release-validation/v0.9.0/merlin-v090-01.json), [Candidate v1.0.2](../docs/development/release-validation/v1.0.2/merlin-v090-01.json), [Candidate v1.0.3](../docs/development/release-validation/v1.0.3/merlin-v090-01.json)
Archived evidence: [3 records](../docs/development/evidence-history/fb351bbdd4d7776c52ef38be3d3db2ddcaac4e77f1f2d07d6c3b5634272a5faa.json)
Evidence: [Candidate v1.0.4](../docs/development/release-validation/v1.0.4/merlin-v090-01.json)
Changes: 2026-12-19 — Start from 2e144403 with MERLIN v0.6.0. Both proposed graphs reject the exact serializer constraint. Check the byte-level impact before changing production manifests. 2026-12-19 — User approved explicit positive exponents. Accept local scientific parity and application checks. Native release qualification remains separate. 2026-12-19 — Verify v0.9.0 candidate metadata. 2026-12-20 — Revalidate shared inputs for the documentation and MERLIN v0.9.2 review. 2026-12-20 — Verify v1.0.0 candidate metadata. 2026-12-21 — Verify v1.0.1 candidate metadata. 2026-12-23 — Verify v1.0.2 candidate metadata. 2026-12-24 — Preserve 3 superseded receipts in verified history to share repeated fingerprints. 2026-12-24 — Verify v1.0.3 candidate metadata. 2026-12-24 — Verify v1.0.4 candidate metadata.

<a id="arc-merlin-v092-01"></a>
## MERLIN-V092-01 — Adopt the verified MERLIN v0.9.2 revision

Status: Complete
Acceptance: Verify the peeled upstream tag, both Cargo resolutions, notices and runtime identity. Compare the public facade with both RAVEN workflows, run regressions and keep native distribution qualification separate.
Architecture: [ARCH-MERLIN-DS](architecture.md#arc-arch-merlin-ds), [ARCH-DIRECTION](architecture.md#arc-arch-direction)
Requirements: [REQ-MERLIN-DS-01](requirements.md#arc-req-merlin-ds-01), [REQ-MERLIN-DS-03](requirements.md#arc-req-merlin-ds-03), [REQ-DIRECTION-04](requirements.md#arc-req-direction-04)
Depends on: [MERLIN-V090-01](checklist.md#arc-merlin-v090-01)
Code: [viewer](../apps/viewer/Cargo.toml), [adapter](../apps/viewer/src/simulation), [root lock](../Cargo.lock), [Qt lock](../apps/qt/Cargo.lock), [notices](../LICENSES/merlin)
Tests: [direct comparison](../docs/development/features/direction-workspaces/v090/compare.rs), [viewer](../apps/viewer/tests), [desktop](../apps/qt/tests)
Historical checkpoint: [integration](../docs/development/features/direction-workspaces/design.md#current-handoff)
Feature documentation: [MERLIN v0.9.2](../docs/development/features/direction-workspaces/design.md#merlin-v092)
Historical evidence: [Candidate v1.0.0](../docs/development/release-validation/v1.0.0/merlin-v092-01.json), [Candidate v1.0.2](../docs/development/release-validation/v1.0.2/merlin-v092-01.json), [Candidate v1.0.3](../docs/development/release-validation/v1.0.3/merlin-v092-01.json)
Archived evidence: [2 records](../docs/development/evidence-history/fb351bbdd4d7776c52ef38be3d3db2ddcaac4e77f1f2d07d6c3b5634272a5faa.json)
Evidence: [Candidate v1.0.4](../docs/development/release-validation/v1.0.4/merlin-v092-01.json)
Changes: 2026-12-20 — Review and validate the requested upstream patch without advancing RAVEN. 2026-12-20 — Verify v1.0.0 candidate metadata. 2026-12-21 — Verify v1.0.1 candidate metadata. 2026-12-23 — Verify v1.0.2 candidate metadata. 2026-12-24 — Preserve 2 superseded receipts in verified history to share repeated fingerprints. 2026-12-24 — Verify v1.0.3 candidate metadata. 2026-12-24 — Verify v1.0.4 candidate metadata.

<a id="arc-merlin-v101-01"></a>
## MERLIN-V101-01 — Adopt the verified MERLIN v1.0.1 revision

Status: Complete
Acceptance: Verify the peeled upstream tag, both Cargo resolutions, notices and runtime identity. Compare the public facade with both RAVEN workflows, run regressions and keep native distribution qualification separate.
Architecture: [ARCH-MERLIN-DS](architecture.md#arc-arch-merlin-ds), [ARCH-DIRECTION](architecture.md#arc-arch-direction)
Requirements: [REQ-MERLIN-DS-01](requirements.md#arc-req-merlin-ds-01), [REQ-MERLIN-DS-03](requirements.md#arc-req-merlin-ds-03), [REQ-DIRECTION-04](requirements.md#arc-req-direction-04)
Depends on: [MERLIN-V092-01](checklist.md#arc-merlin-v092-01)
Code: [viewer](../apps/viewer/Cargo.toml), [adapter](../apps/viewer/src/simulation), [root lock](../Cargo.lock), [Qt lock](../apps/qt/Cargo.lock), [notices](../LICENSES/merlin)
Tests: [direct comparison](../docs/development/features/direction-workspaces/v090/compare.rs), [viewer](../apps/viewer/tests), [desktop](../apps/qt/tests)
Feature documentation: [integration](../docs/development/features/direction-workspaces/design.md#current-handoff)
Archived evidence: [1 record](../docs/development/evidence-history/fb351bbdd4d7776c52ef38be3d3db2ddcaac4e77f1f2d07d6c3b5634272a5faa.json)
Historical evidence: [Candidate v1.0.2](../docs/development/release-validation/v1.0.2/merlin-v101-01.json), [Candidate v1.0.3](../docs/development/release-validation/v1.0.3/merlin-v101-01.json)
Evidence: [Candidate v1.0.4](../docs/development/release-validation/v1.0.4/merlin-v101-01.json)
Changes: 2026-12-21 — Verify both release pins, the retained codec and production parity for RAVEN v1.0.1. 2026-12-23 — Verify v1.0.2 candidate metadata. 2026-12-24 — Preserve 1 superseded receipt in verified history to share repeated fingerprints. 2026-12-24 — Verify v1.0.3 candidate metadata. 2026-12-24 — Verify v1.0.4 candidate metadata.

<a id="arc-sid-01"></a>
## SID-01 — FBC acquisition and preprocessing

Status: In progress
Acceptance: Check fractional spacing, partial segments, malformed or unsupported inputs, missing bins, gaps, window and RBW changes. Prove no cross-gap smoothing, invented observations or source mutation.
Architecture: [ARCH-SID](architecture.md#arc-arch-sid)
Requirements: [REQ-SID-01](requirements.md#arc-req-sid-01)
Depends on: [SID-06](checklist.md#arc-sid-06)
Code: [downstream](../crates/core/src/pnm/analysis/downstream), [design](../docs/development/features/fbc-spectrum-impairment-detection/design.md)
Tests: [input invariants](../crates/core/tests/test_sid_preparation.rs)
Archived evidence: [1 record](../docs/development/evidence-history/7147290e4de58114be77e6901890b78172ca7bf616db114747fe71782468cd5a.json)
Evidence: [detector-preparation](../docs/development/features/fbc-spectrum-impairment-detection/detector-preparation.json)
Feature documentation: [SID design](../docs/development/features/fbc-spectrum-impairment-detection/design.md)
Changes: 2026-12-23 — Plan independent verification. Begin input preparation with independent numerical vectors. Keep corpus acceptance open pending human review. 2026-12-23 — Retain validated preparation evidence and pass the handoff to detection. 2026-12-23 — Preserve preparation behavior against expanded synthetic and detector checks. 2026-12-24 — Preserve 1 superseded receipt in verified history to share repeated fingerprints.

<a id="arc-sid-02"></a>
## SID-02 — Spectral features and localization

Status: In progress
Acceptance: Compare slopes, edges, extrema, depths, periodicities, frequency bounds and exact indices with independent injections. Include compound and masked cases, legitimate boundaries and absent references.
Architecture: [ARCH-SID](architecture.md#arc-arch-sid)
Requirements: [REQ-SID-02](requirements.md#arc-req-sid-02)
Depends on: [SID-01](checklist.md#arc-sid-01)
Code: [Rust detection](../crates/core/src/pnm/analysis/downstream), [design](../docs/development/features/fbc-spectrum-impairment-detection/design.md), [Spectrum Analyzer](../docs/ui/measurements/spectrum-analyzer), [theory](../docs/reference/fbc-impairments.md)
Tests: [detector vectors](../crates/core/tests/test_sid_detection.rs), [corpus](../crates/core/examples/generate_sid)
Evidence: [detector-validation](../docs/development/features/fbc-spectrum-impairment-detection/detector-validation.json)
Feature documentation: [SID design](../docs/development/features/fbc-spectrum-impairment-detection/design.md)
Changes: 2026-12-23 — Plan independent verification. Acceptance remains open. 2026-12-23 — Implement experimental spectral candidates, robust evidence and the separate Rust report contract. Keep field accuracy and visual review open. 2026-12-23 — Check analytical localization and controlled cases. No independent field validation. 2026-12-23 — Document the experimental SID equations, decision rules, reproducible examples and limits. 2026-12-23 — Pass the implementation handoff to the Python interface.

<a id="arc-sid-03"></a>
## SID-03 — Explainable statistical classification

Status: In progress
Acceptance: Compare with deterministic detection on held-out captures. Test outlier score direction, degenerate inputs, seed repeatability, simultaneous labels and insufficient evidence. Document method selection and limitations.
Architecture: [ARCH-SID](architecture.md#arc-arch-sid)
Requirements: [REQ-SID-03](requirements.md#arc-req-sid-03)
Depends on: [SID-02](checklist.md#arc-sid-02)
Code: [Rust detection](../crates/core/src/pnm/analysis/downstream), [design](../docs/development/features/fbc-spectrum-impairment-detection/design.md)
Tests: [detector vectors](../crates/core/tests/test_sid_detection.rs), [corpus](../crates/core/examples/generate_sid), [independent comparison](../crates/core/tests/test_sid_comparison.rs)
Evidence: [independent-intervals](../docs/development/features/fbc-spectrum-impairment-detection/independent-intervals.json)
Feature documentation: [SID design](../docs/development/features/fbc-spectrum-impairment-detection/design.md)
Changes: 2026-12-23 — Plan independent verification. Acceptance remains open. 2026-12-23 — Implement experimental spectral candidates, robust evidence and the separate Rust report contract. Keep field accuracy and visual review open. 2026-12-23 — Compare the frozen detector with a deterministic two-means baseline on new fractional-grid unit vectors. 2026-12-23 — Evaluate frozen SID filter-like support against deterministic two-means on 24 new numerical pairs. No independent field labels. 2026-12-24 — Require experimental classification evidence and separate cause attribution from measured features.

<a id="arc-sid-04"></a>
## SID-04 — Independent Rust API and analysis JSON

Status: In progress
Acceptance: Exercise an external Rust caller, documented examples, deterministic Serde round trips, nulls, nonfinite values, unknown versions, overlap counts and independent expected reports. Recheck codec goldens and Rust/Python parity.
Architecture: [ARCH-SID](architecture.md#arc-arch-sid)
Requirements: [REQ-SID-04](requirements.md#arc-req-sid-04)
Depends on: [SID-03](checklist.md#arc-sid-03)
Code: [Rust analysis](../crates/core/src/pnm/analysis/downstream/impairments), [Rust example](../crates/core/examples/sid_report.rs)
Tests: [detector vectors](../crates/core/tests/test_sid_detection.rs), [corpus](../crates/core/examples/generate_sid)
Evidence: None
Feature documentation: [SID design](../docs/development/features/fbc-spectrum-impairment-detection/design.md)
Changes: 2026-12-23 — Plan independent verification. Acceptance remains open. 2026-12-23 — Implement experimental spectral candidates, robust evidence and the separate Rust report contract. Keep field accuracy and visual review open. 2026-12-23 — Expose a runnable caller for the analysis report.

<a id="arc-sid-05"></a>
## SID-05 — Automatic Spectrum Analyzer analysis and reporting

Status: In progress
Acceptance: Exercise every state, rapid replacement, cancellation, failure, overlap isolation, export collisions and teardown. Compare chart, table and report to the same Rust result. Retain controls, collection behavior and source rendering.
Architecture: [ARCH-SID](architecture.md#arc-arch-sid)
Requirements: [REQ-SID-05](requirements.md#arc-req-sid-05)
Depends on: [SID-04](checklist.md#arc-sid-04)
Code: [desktop](../apps/qt), [viewer](../apps/viewer), [design](../docs/development/features/fbc-spectrum-impairment-detection/design.md), [guide](../docs/ui/measurements/spectrum-analyzer)
Tests: [Qt](../apps/qt/tests), [viewer](../apps/viewer/tests)
Archived evidence: [1 record](../docs/development/evidence-history/7147290e4de58114be77e6901890b78172ca7bf616db114747fe71782468cd5a.json)
Evidence: [sid-demo-sid-05](../docs/development/features/fbc-spectrum-impairment-detection/sid-demo-sid-05.json)
Feature documentation: [SID design](../docs/development/features/fbc-spectrum-impairment-detection/design.md)
Changes: 2026-12-23 — Plan independent verification. Acceptance remains open. 2026-12-23 — Connect the original spectrum to asynchronous experimental SID, chart overlays, engineering reports and separate JSON export. 2026-12-23 — Check experimental overlay states, isolation, zoom, cancellation, capture binding and exclusive export on Linux. User acceptance remains open. 2026-12-23 — Retain desktop evidence and pass the handoff to the demo catalog. 2026-12-23 — Recheck applicable Linux desktop, installer demo, documentation and platform contracts for the SID catalog. 2026-12-24 — Preserve 1 superseded receipt in verified history to share repeated fingerprints.

<a id="arc-sid-06"></a>
## SID-06 — Independent synthetic corpus and demonstrations

Status: In progress
Acceptance: Record separate human review for every native synthetic render. Compare fixture derivatives against the untouched source, including all acquisition fields and out-of-range bins. Regenerate all injection and control families twice. Compare bytes and independent manifests, decode through the normal path and verify quantization and source indices. Record format limits before using test-only inputs.
Architecture: [ARCH-SID](architecture.md#arc-arch-sid)
Requirements: [REQ-SID-06](requirements.md#arc-req-sid-06)
Depends on: None
Code: [generator](../crates/core/examples/generate_sid), [design](../docs/development/features/fbc-spectrum-impairment-detection/design.md), [spectrum guide](../docs/ui/measurements/spectrum-analyzer/README.md)
Tests: [generator checks](../crates/core/examples/generate_sid/tests.rs), [spectrum regressions](../crates/core/tests), [demo conventions](../tests/fixtures/demos)
Evidence: None
Feature documentation: [SID design](../docs/development/features/fbc-spectrum-impairment-detection/design.md)
Changes: 2026-12-23 — Plan independent verification. Acceptance remains open.

<a id="arc-sid-07"></a>
## SID-07 — Scientific validation and resource acceptance

Status: In progress
Acceptance: Verify Experimental labeling across the surfaces listed in the SID design and confirm unchanged codec documentation. Publish reproducible metrics, denominators, misses, false alarms, ambiguities, repeatability, resource comparisons and open gaps. Run applicable scientific, codec, viewer, Qt, documentation, SW-QA and ARC gates with source-bound evidence.
Architecture: [ARCH-SID](architecture.md#arc-arch-sid)
Requirements: [REQ-SID-07](requirements.md#arc-req-sid-07)
Depends on: [SID-DEMO](checklist.md#arc-sid-demo), [SID-PY](checklist.md#arc-sid-py)
Code: [design](../docs/development/features/fbc-spectrum-impairment-detection), [spectrum guide](../docs/ui/measurements/spectrum-analyzer), [reference](../docs/reference)
Tests: [corpus](../crates/core/examples/generate_sid), [vectors](../crates/core/tests/test_sid_detection.rs)
Evidence: [catalog-validation](../docs/development/features/fbc-spectrum-impairment-detection/catalog-validation.json)
Feature documentation: [SID design](../docs/development/features/fbc-spectrum-impairment-detection/design.md)
Changes: 2026-12-23 — Plan independent verification. Acceptance remains open. 2026-12-23 — Package versioned experimental spectrum examples with injection truth and compare automatic and context-aware performance. 2026-12-23 — Characterize revision 1 on the development catalog. No field accuracy or resource acceptance claim. 2026-12-24 — Require experimental classification evidence and separate cause attribution from measured features.

<a id="arc-sid-demo"></a>
## SID-DEMO — Desktop demonstrations and guide

Status: In progress
Acceptance: Open packaged demos through the normal viewer. Compare truth and detector regions for each class. Capture the six required running-app examples in supported themes and verify guide instructions and exported JSON.
Architecture: [ARCH-SID](architecture.md#arc-arch-sid)
Requirements: [REQ-SID-06](requirements.md#arc-req-sid-06)
Depends on: [SID-05](checklist.md#arc-sid-05), [SID-06](checklist.md#arc-sid-06)
Code: [installer demos](../tests/fixtures/demos), [sample bundler](../scripts/release/samples.py), [entry](../README.md), [design](../docs/development/features/fbc-spectrum-impairment-detection), [spectrum guide](../docs/ui/measurements/spectrum-analyzer), [reference](../docs/reference)
Tests: [packaging](../tools/release/test_samples.py)
Evidence: [demo-validation](../docs/development/features/fbc-spectrum-impairment-detection/demo-validation.json)
Feature documentation: [SID design](../docs/development/features/fbc-spectrum-impairment-detection/design.md)
Changes: 2026-12-23 — Plan independent verification. Acceptance remains open. 2026-12-23 — Package versioned experimental spectrum examples with injection truth and compare automatic and context-aware performance. 2026-12-23 — Compare 21 bundled examples and 16 measured-background examples with Rust through the Linux file picker in both themes. Human review remains open. 2026-12-23 — Link the experimental overview to the public entry point. 2026-12-23 — Retain the packaged demonstration evidence and pass the handoff to statistical evaluation. 2026-12-24 — Require experimental classification evidence and separate cause attribution from measured features.

<a id="arc-sid-08"></a>
## SID-08 — Expanded classification and corroboration

Status: In progress
Acceptance: Freeze the original 21 results. Test development and held-out controls separately with inclusive interval metrics, deterministic repeats and no cross-mask matching. Verify Rust and installed Python parity, native overlays, reports, exports, resource comparison and full local gate. Field acceptance requires independent labels.
Architecture: [ARCH-SID](architecture.md#arc-arch-sid)
Requirements: [REQ-SID-08](requirements.md#arc-req-sid-08)
Depends on: [SID-03](checklist.md#arc-sid-03)
Code: [Rust SID](../crates/core/src/pnm/analysis/downstream/impairments), [generator](../crates/core/examples/generate_sid), [examples](../crates/core/examples), [bindings](../bindings/python), [desktop](../apps/qt), [viewer](../apps/viewer), [design](../docs/development/features/fbc-spectrum-impairment-detection), [guide](../docs/reference), [Sphinx](../docs/python-api), [HTML](../docs/generated/python-api), [demos](../tests/fixtures/demos)
Tests: [Rust](../crates/core/tests), [Qt](../apps/qt/tests), [viewer](../apps/viewer/tests), [packaging](../tools/release/test_samples.py), [scorer](../bindings/python/examples/score_sid.py)
Evidence: [Split evaluation](../docs/development/features/fbc-spectrum-impairment-detection/split-validation.json)
Feature documentation: [SID design](../docs/development/features/fbc-spectrum-impairment-detection/design.md#current-handoff)
Changes: 2026-12-24 — Require experimental classification evidence and separate cause attribution from measured features. 2026-12-24 — Freeze the development catalog and register the evidence matrix. 2026-12-24 — Build independent development, withheld and measured FBC injection plans. 2026-12-24 — Measure varying ripple amplitude and period on contiguous original-bin runs. 2026-12-24 — Measure excess bands and reference-relative floor changes without service attribution. 2026-12-24 — Test harmonic and intermodulation coincidences against a linear waveform control. 2026-12-24 — Distinguish sampled filter responses from supplied adjacent level expectations. 2026-12-24 — Expose versioned Rust evidence through the installed native Python module. 2026-12-24 — Use the existing Qt SID worker, report path and demo catalog for schema 2. 2026-12-24 — Evaluate frozen detectors on independent splits, verify original bytes and record resource costs. 2026-12-24 — Retain measured-background misses and leave independent field and human acceptance open. 2026-12-24 — Use the installer manifest path rules for nested SID truth files and references so Windows preflight checks the same entries as Linux and macOS.

<a id="arc-sid-py"></a>
## SID-PY — Experimental Python bindings and cross-language parity

Status: In progress
Acceptance: Install a built wheel in an isolated environment without Qt. Run the documented typed Python example and compare against direct Rust calls on identical captures and configurations. Check exact JSON bytes, typed metrics, original ranges, status, limitations, provenance and error mappings. Include clean, overlapping, insufficient, unsupported and malformed cases. Run existing binding and codec regressions and verify Experimental labeling in Sphinx.
Architecture: [ARCH-SID](architecture.md#arc-arch-sid)
Requirements: [REQ-SID-PY](requirements.md#arc-req-sid-py)
Depends on: [SID-04](checklist.md#arc-sid-04)
Code: [Python](../bindings/python), [Sphinx](../docs/python-api), [member checks](../tools/validation/sphinx_html.py), [HTML](../docs/generated/python-api), [design](../docs/development/features/fbc-spectrum-impairment-detection/design.md)
Tests: [binding tests](../bindings/python/tests), [Rust reference](../crates/core/tests)
Feature documentation: [SID design](../docs/development/features/fbc-spectrum-impairment-detection/design.md)
Evidence: [wheel-validation](../docs/development/features/fbc-spectrum-impairment-detection/wheel-validation.json)
Changes: 2026-12-23 — Require installed-wheel parity before scientific acceptance. 2026-12-23 — Expose experimental SID through the typed Python package and compare installed results with Rust. 2026-12-23 — Verify the installed Python analysis and exact Rust report parity on 37 generated inputs on Linux. 2026-12-23 — Pass the implementation handoff to the Spectrum Analyzer. 2026-12-24 — Require experimental classification evidence and separate cause attribution from measured features.
