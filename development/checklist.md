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
Code: [docs/development/releasing.md](../docs/development/releasing.md), [tools/git/push-release.py](../tools/git/push-release.py), [skills/raven-release/SKILL.md](../skills/raven-release/SKILL.md), [AGENTS.md](../AGENTS.md), [.gitignore](../.gitignore), [skills/raven-development/SKILL.md](../skills/raven-development/SKILL.md), [docs/development/arc.md](../docs/development/arc.md), [docs/development/README.md](../docs/development/README.md), [tools/development/arc.py](../tools/development/arc.py), [tools/ci/test_arc.py](../tools/ci/test_arc.py), [scripts/check-before-push.sh](../scripts/check-before-push.sh), [.github/workflows/ci.yml](../.github/workflows/ci.yml)
Tests: [tools/git/tests/test_release.py](../tools/git/tests/test_release.py), [tools/ci/test_arc.py](../tools/ci/test_arc.py)
Historical evidence: [docs/development/arc-validation.json](../docs/development/arc-validation.json), [CI preflight regression validation](../docs/development/ci-preflight-validation/arc-01.json), [RAVEN attribution regression](../docs/development/raven-attribution/arc-01.json), [Third-party reuse regression](../docs/development/third-party-validation/arc-01.json), [Math documentation regression](../docs/development/math-validation/arc-01.json), [Git ignore verification](../docs/development/git-ignore-validation/arc-01.json), [Platform policy revalidation](../docs/development/features/platform-support/revalidation/arc-01.json), [Windows QML preflight validation](../docs/development/ci-preflight-validation/windows-iuc/arc-01.json)
Evidence: [Toolchain lifecycle revalidation](../docs/development/features/toolchain-lifecycle/revalidation/arc-01.json)
Disposition: None
Changes: 2026-12-02 — Enroll original contracts and preserve historical evidence; add governance enforcement without altering scientific behavior. 2026-12-04 — Revalidate the developer-index documentation fingerprint after adding the common-command reference, 124 local-link checks and 23 passing ARC regressions; governance implementation is unchanged. 2026-12-04 — Implement the approved validation-performance plan; accept source-bound evidence only after focused and full local checks pass. 2026-12-04 — Revalidate changed mandatory gate/release wiring with 56 CI, 30 Git, 62 release and 92 script regressions plus the passing full Rust/QML gate; refresh only tested fingerprints and retain historical evidence. 2026-12-04 — Revalidate documentation-bound fingerprints for DOCS-01 before restoring acceptance. 2026-12-04 — Accept DOCS-01 documentation fingerprint revalidation after 62 CI tests (including 23 ARC and five docs cases), 36 skill paths, current command-guide links/examples and seven help probes; preserve earlier evidence and unchanged implementation. 2026-12-04 — Revalidate affected instruction/release-helper and parent-receipt fingerprints for the newly authorized release-message requirement. 2026-12-04 — Reaccept affected source fingerprints after 32 Git, 62 CI, 275 Rust and 204 QML cases plus full local validation of the newly authorized release-message change; retain the verified d929d2a documentation commit and unchanged protected evidence. 2026-12-06 — Reopen source-bound instruction and QA wiring acceptance for CODING-QA-01; preserve earlier attestations pending actual revalidation. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified. 2026-12-06 — Reopen affected source-bound acceptance for PYTHON-API-01; preserve original attestations pending actual revalidation. 2026-12-06 — Accept PYTHON-API-01 locally after the full gate passes 79 CI (31 ARC), 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and 23 installed-wheel cases; Ruff/mypy pass 22 source files and 36 skill paths validate. All eleven canonical byte/adapter fingerprints pass. Preserve all 143 protected assets, original ARC history and existing CMTS contracts. Revalidate affected parent receipts without replacing prior attestations. Other native Python targets and hosted CI remain unverified; verify the authorized local helper commit in Git handoff. 2026-12-06 — Reopen affected codec/API/Git documentation and source freshness for the explicit codec extension; preserve original attestations pending current execution. 2026-12-06 — Accept executed local codec work after full gate success (814 cases), optimized native and standalone-wheel parity, independent goldens, gate failures, private smoke/full measurements and 36 skill paths. Preserve all 143 assets and original history; native Windows/macOS execution remains deferred. Verify the authorized helper commit in the final Git handoff; no push/tag/publication. 2026-12-06 — Revalidate hosted workflow source and retain prior acceptance. 2026-12-07 — Adopt current RAVEN naming and retain upstream attribution and historical identities. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Verify the updated RAVEN development skill and preserve its prior acceptance. 2026-12-07 — Revalidate the equation documentation changes and preserve prior evidence. 2026-12-07 — Revalidate the tracked ignore rules and workflow guidance and preserve prior evidence. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate the Windows QML preflight, its guidance and IUC layout evidence. 2026-12-07 — Revalidate changed toolchain integration inputs and retain prior acceptance.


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
Historical evidence: [docs/development/project-environment-validation.json](../docs/development/project-environment-validation.json), [command documentation validation](../docs/development/common-command-validation.json), [current local revalidation](../docs/development/features/direction-workspaces/phase1-dev-env-01.json), [current local acceptance](../docs/development/features/direction-workspaces/phase3-dev-env-01.json), [current local acceptance](../docs/development/features/direction-workspaces/phase4-dev-env-01.json), [RAVEN attribution regression](../docs/development/raven-attribution/dev-env-01.json)
Evidence: [Platform policy revalidation](../docs/development/features/platform-support/revalidation/dev-env-01.json)
Disposition: None
Changes: 2026-12-02 — Enroll original contracts and preserve historical evidence; keep the existing scope and disclose migration status. 2026-12-04 — Extend maintained command documentation for cleanup, routine development and VS Code VM launch; validate documentation only and retain original environment-registration evidence. 2026-12-04 — Accept 20 Bash/ShellCheck examples, 124 local links, seven help probes, 23 ARC regressions and read-only desktop access; application launch and command side effects remain unexecuted. 2026-12-04 — Implement the approved validation-performance plan; accept source-bound evidence only after focused and full local checks pass. 2026-12-04 — Revalidate the command guide after approved performance changes: 124 links, 21 Bash/ShellCheck examples and seven read-only help probes pass; retain original registration/display evidence. 2026-12-04 — Revalidate documentation-bound fingerprints for DOCS-01 before restoring acceptance. 2026-12-04 — Accept DOCS-01 documentation fingerprint revalidation after 62 CI tests (including 23 ARC and five docs cases), 36 skill paths, current command-guide links/examples and seven help probes; preserve earlier evidence and unchanged implementation. 2026-12-06 — Reopen installer/source-bound acceptance for pinned Python QA setup/check integration; preserve original environment registration evidence. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified. 2026-12-06 — Reopen affected documentation/skill receipt freshness for PYTHON-API-01; preserve prior acceptance pending actual revalidation. 2026-12-06 — Accept PYTHON-API-01 locally after the full gate passes 79 CI (31 ARC), 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and 23 installed-wheel cases; Ruff/mypy pass 22 source files and 36 skill paths validate. All eleven canonical byte/adapter fingerprints pass. Preserve all 143 protected assets, original ARC history and existing CMTS contracts. Revalidate affected parent receipts without replacing prior attestations. Other native Python targets and hosted CI remain unverified; verify the authorized local helper commit in Git handoff. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate current source/docs with full local checks and final Qt/native routing/FEC smokes; retain earlier evidence unchanged under Historical evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept executed final-source Rust/Python/Qt, native collection lifecycle/export, fixture fidelity and shared downstream regressions; preserve earlier receipts unchanged. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Reopen only the README-bound documentation fingerprint for the title/status-badge follow-up; environment/installer behavior and historical evidence are unchanged. Final receipt refresh remains pending the later save. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence.


<a id="arc-release-01"></a>
## RELEASE-01 — Existing gated release candidates

Status: In progress
Acceptance: Validate the exact candidate and preserve required native/installed publication gates; a candidate note never declares hosted completion. Verify the OFDMA IUC demo against its canonical fixtures and reject missing installed inputs.
Architecture: [ARCH-DELIVERY](architecture.md#arc-arch-delivery)
Requirements: [REQ-RELEASE-01](requirements.md#arc-req-release-01)
Depends on: [ARC-01](checklist.md#arc-arc-01)
Code: [VERSION](../VERSION), [crates/core/Cargo.toml](../crates/core/Cargo.toml), [crates/logging/Cargo.toml](../crates/logging/Cargo.toml), [crates/cli/Cargo.toml](../crates/cli/Cargo.toml), [tests/fixtures/Cargo.toml](../tests/fixtures/Cargo.toml), [apps/viewer/Cargo.toml](../apps/viewer/Cargo.toml), [apps/qt/Cargo.toml](../apps/qt/Cargo.toml), [bindings/python/Cargo.toml](../bindings/python/Cargo.toml), [Cargo.lock](../Cargo.lock), [apps/qt/Cargo.lock](../apps/qt/Cargo.lock), [bindings/python/Cargo.lock](../bindings/python/Cargo.lock), [tools/git/push-release.py](../tools/git/push-release.py), [tools/release/versions.py](../tools/release/versions.py), [tools/release/bump-version.py](../tools/release/bump-version.py), [maturity policy](../docs/release/maturity.md), [candidate evidence](../docs/development/release-validation), [shared desktop demo packaging](../scripts/release/samples.py), [registered installer demos](../tests/fixtures/demos)
Tests: [Git helper tests](../tools/git/tests), [version tests](../tools/release), [installed demo validation](../tools/release/test_samples.py)
Evidence: None
Disposition: Existing versioning remains in progress until its actual per-release native evidence is available; automated notes record candidate intent only.
Changes: 2026-12-02 — Reuse existing version ownership and gates; append candidate notes to the original ARC before validation without certifying a release. 2026-12-04 — Prepare the authorized v0.7.0 development release and document stable maturity beginning at 1.0.0; hosted acceptance remains pending. 2026-12-04 — Prepare candidate v0.7.0; publication/installed acceptance is not asserted. 2026-12-04 — Prepare candidate v0.7.1; publication/installed acceptance is not asserted. 2026-12-06 — Prepare candidate v0.7.2; publication/installed acceptance is not asserted. 2026-12-06 — Prepare candidate v0.8.0; publication/installed acceptance is not asserted. 2026-12-06 — Add desktop demo coverage after confirming the three inputs were absent from the published v0.8.0 MSI. 2026-12-06 — Prepare candidate v0.8.1; publication/installed acceptance is not asserted. 2026-12-07 — Prepare candidate v0.8.2; publication/installed acceptance is not asserted. 2026-12-07 — Prepare candidate v0.8.3; publication/installed acceptance is not asserted. 2026-12-07 — Prepare candidate v0.8.4; publication/installed acceptance is not asserted.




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
Evidence: [v0.8.4 candidate validation](../docs/development/release-validation/v0.8.4/merlin-ds-adapt.json)
Historical evidence: [original acceptance](../docs/development/merlin-v0.6.0/integration-validation.json), [v0.7.2 candidate validation](../docs/development/release-validation/v0.7.2/merlin-ds-adapt.json), [current local revalidation](../docs/development/features/direction-workspaces/phase1-merlin-ds-adapt.json), [current local acceptance](../docs/development/features/direction-workspaces/phase4-merlin-ds-adapt.json), [v0.8.0 candidate validation](../docs/development/release-validation/v0.8.0/merlin-ds-adapt.json), [v0.8.1 candidate validation](../docs/development/release-validation/v0.8.1/merlin-ds-adapt.json), [RAVEN attribution regression](../docs/development/raven-attribution/merlin-ds-adapt.json), [Math documentation regression](../docs/development/math-validation/merlin-ds-adapt.json), [v0.8.2 candidate validation](../docs/development/release-validation/v0.8.2/merlin-ds-adapt.json), [v0.8.3 candidate validation](../docs/development/release-validation/v0.8.3/merlin-ds-adapt.json), [Rust 1.100 revalidation](../docs/development/features/toolchain-lifecycle/revalidation/merlin-ds-adapt.json)
Disposition: The user authorized source migration, validation and one local commit; no push/tag/publication. Use merlin::downstream and one identical-revision existing public geometry call; preserve optional future facade proposals.
Changes: 2026-12-02 — Register review work and explicit future implementation/acceptance gates. 2026-12-04 — Start immutable v0.6.0 dependency/tooling/legal and typed result adaptation after approval; retain historical review acceptance and remove its optional upstream refinement dependency. 2026-12-04 — Include the user-requested copyable MERLIN follow-up prompt; immutable v0.6.0 remains the integration target and optional upstream refinements require a new release. 2026-12-04 — Accept the final DS-facade integration and public geometry exception after source, lock, license, typed-result, Rust/Qt/AI and scientific gates pass; local commit verification follows acceptance. 2026-12-04 — Revalidate the accepted version-bound metadata receipts for RAVEN v0.7.0; MERLIN scientific source and configuration remain unchanged. 2026-12-04 — Accept the v0.7.0 version-only metadata refresh after the full local gate passes; preserve prior receipt hashes and scientific evidence. 2026-12-04 — Revalidate version-only metadata for the authorized v0.7.1 cleanup-test patch; scientific code and MERLIN pin remain unchanged. 2026-12-04 — Accept the v0.7.1 metadata refresh after all local candidate checks pass; retain previous hashes and scientific evidence. 2026-12-06 — Reopen version-bound acceptance for the authorized RAVEN v0.7.2 candidate; preserve original receipts and scientific evidence while running current candidate checks. 2026-12-06 — Accept the v0.7.2 version-only metadata revalidation after all 814 local cases pass. Keep the original receipt unchanged as historical evidence and bind current acceptance to the new candidate receipt; hosted release gates remain separate. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate current source/docs with full local checks and final Qt/native routing/FEC smokes; retain earlier evidence unchanged under Historical evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Revalidate version-bound sources on v0.8.0 and preserve prior acceptance. 2026-12-06 — Revalidate version-bound sources on v0.8.1 and preserve prior acceptance. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the equation documentation changes and preserve prior evidence. 2026-12-07 — Revalidate v0.8.2 package metadata and retain the prior acceptance record. 2026-12-07 — Revalidate v0.8.3 package metadata and retain the prior acceptance record. 2026-12-07 — Revalidate on Rust 1.100; retain the prior validation. 2026-12-07 — Revalidate v0.8.4 package metadata and retain the prior acceptance record.



<a id="arc-merlin-ds-verify"></a>
## MERLIN-DS-VERIFY — Accept downstream scientific regression

Status: Complete
Acceptance: Run the approved same-scenario comparison and application/worker/report regressions, account for every numerical delta and verify future Python parity only if bindings are introduced.
Architecture: [ARCH-MERLIN-DS](architecture.md#arc-arch-merlin-ds)
Requirements: [REQ-MERLIN-DS-03](requirements.md#arc-req-merlin-ds-03)
Depends on: [MERLIN-DS-ADAPT](checklist.md#arc-merlin-ds-adapt)
Code: [current integration evidence](../docs/development/merlin-v0.6.0), [typed results](../apps/viewer/src/simulation/fec/results.rs), [historical review](../docs/development/merlin-downstream-review)
Tests: [existing adapter contracts](../apps/viewer/tests/fec_simulation.rs), [workspace contracts](../apps/viewer/tests/fec_workspace.rs), [profile batch contracts](../apps/viewer/tests/fec_profile_batch.rs)
Evidence: [v0.8.4 candidate validation](../docs/development/release-validation/v0.8.4/merlin-ds-verify.json)
Historical evidence: [original acceptance](../docs/development/merlin-v0.6.0/validation.json), [v0.7.2 candidate validation](../docs/development/release-validation/v0.7.2/merlin-ds-verify.json), [current local revalidation](../docs/development/features/direction-workspaces/phase1-merlin-ds-verify.json), [current local acceptance](../docs/development/features/direction-workspaces/phase4-merlin-ds-verify.json), [v0.8.0 candidate validation](../docs/development/release-validation/v0.8.0/merlin-ds-verify.json), [v0.8.1 candidate validation](../docs/development/release-validation/v0.8.1/merlin-ds-verify.json), [RAVEN attribution regression](../docs/development/raven-attribution/merlin-ds-verify.json), [Math documentation regression](../docs/development/math-validation/merlin-ds-verify.json), [v0.8.2 candidate validation](../docs/development/release-validation/v0.8.2/merlin-ds-verify.json), [v0.8.3 candidate validation](../docs/development/release-validation/v0.8.3/merlin-ds-verify.json), [Rust 1.100 revalidation](../docs/development/features/toolchain-lifecycle/revalidation/merlin-ds-verify.json)
Disposition: Accept bounded local v0.6.0 regression; Windows/macOS installed runtime, release-package budget and optional upstream API refinements retain their existing separate gates. No broad field-interoperability claim.
Changes: 2026-12-02 — Register review work and explicit future implementation/acceptance gates. 2026-12-04 — Begin current pinned baseline, old/new deterministic scientific comparisons and full local Rust/Qt/AI validation before acceptance. 2026-12-04 — Validate the final facade-based dependency graph and both pinned aliases after the domain recheck; earlier direct-boundary results remain intermediate evidence, not final acceptance. 2026-12-04 — Accept 269 enabled/248 disabled Rust tests, 204 QML/6 Qt Rust cases, exact nine-pair old/new comparisons and native MCE/ignored/unity/offline-AI smoke; retain unexecuted platform/packaging boundaries. 2026-12-04 — Revalidate the accepted version-bound metadata receipts for RAVEN v0.7.0; MERLIN scientific source and configuration remain unchanged. 2026-12-04 — Accept the v0.7.0 version-only metadata refresh after the full local gate passes; preserve prior receipt hashes and scientific evidence. 2026-12-04 — Revalidate version-only metadata for the authorized v0.7.1 cleanup-test patch; scientific code and MERLIN pin remain unchanged. 2026-12-04 — Accept the v0.7.1 metadata refresh after all local candidate checks pass; retain previous hashes and scientific evidence. 2026-12-06 — Reopen version-bound acceptance for the authorized RAVEN v0.7.2 candidate; preserve original receipts and scientific evidence while running current candidate checks. 2026-12-06 — Accept the v0.7.2 version-only metadata revalidation after all 814 local cases pass. Keep the original receipt unchanged as historical evidence and bind current acceptance to the new candidate receipt; hosted release gates remain separate. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate current source/docs with full local checks and final Qt/native routing/FEC smokes; retain earlier evidence unchanged under Historical evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Revalidate version-bound sources on v0.8.0 and preserve prior acceptance. 2026-12-06 — Revalidate version-bound sources on v0.8.1 and preserve prior acceptance. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the equation documentation changes and preserve prior evidence. 2026-12-07 — Revalidate v0.8.2 package metadata and retain the prior acceptance record. 2026-12-07 — Revalidate v0.8.3 package metadata and retain the prior acceptance record. 2026-12-07 — Revalidate on Rust 1.100; retain the prior validation. 2026-12-07 — Revalidate v0.8.4 package metadata and retain the prior acceptance record.

<a id="arc-validation-perf-01"></a>
## VALIDATION-PERF-01 — Reduce validation overhead

Status: In progress
Acceptance: After implementation approval, benchmark warm, cold and documentation/source-change runs; prove strict classification over complete Git/input ranges, all failure exits, unchanged scientific/QML/native coverage and correct feature/profile/cache isolation before accepting a speedup. Preserve the full release matrix and verified publication. Verify a clean pinned Rust setup, failed-install handling, branch preflight scheduling and final rejection of a failed CodeQL check.
Architecture: [ARCH-DELIVERY](architecture.md#arc-arch-delivery)
Requirements: [REQ-VALIDATION-PERF-01](requirements.md#arc-req-validation-perf-01)
Depends on: [ARC-01](checklist.md#arc-arc-01)
Code: [tool package boundary](../tools/__init__.py), [Cargo wrapper](../scripts/cargo-local.sh), [release transaction](../tools/git/push-release.py), [validation modules](../tools/validation), [validation tests](../tools/ci/test_validation.py), [policy](../AGENTS.md), [core profiles](../Cargo.toml), [Git guide](../docs/development/git.md), [Qt guide](../docs/development/qt.md), [CI guide](../docs/development/ci.md), [common commands](../docs/development/common-command.md), [release skill](../skills/raven-release/SKILL.md), [performance design and results](../docs/development/validation-performance-plan.md), [push owner](../tools/git/git-push.sh), [local gate](../scripts/check-before-push.sh), [Qt check owner](../scripts/qt-sdk.py), [release owner](../scripts/release/build.py), [native cache owner](../scripts/ci/native_cache.py), [CI owners](../.github/workflows), [hosted CI](../.github/workflows/ci.yml)
Tests: [push/release contracts](../tools/git/tests), [Qt and installer contracts](../scripts/tests), [ARC/native-cache contracts](../tools/ci)
Historical evidence: [local validation and measurements](../docs/development/validation-performance-validation.json), [CI preflight regression validation](../docs/development/ci-preflight-validation/validation-perf-01.json), [RAVEN attribution regression](../docs/development/raven-attribution/validation-perf-01.json), [Math documentation regression](../docs/development/math-validation/validation-perf-01.json), [Git ignore verification](../docs/development/git-ignore-validation/validation-perf-01.json)
Evidence: [Platform policy revalidation](../docs/development/features/platform-support/revalidation/validation-perf-01.json)
Disposition: Local implementation and regression coverage pass: docs push 2.66 s, no-op 0.16 s, zero compiler invocations; warm full gates 55.77–64.29 s and unchanged fixed FEC tests execute in 26.10 s versus 88.30 s before profile tuning. Keep In progress for isolated cold-workspace measurements and hosted six-target/native package acceptance after a separately authorized push; no hosted speedup or publication claim.
Changes: 2026-12-04 — Inspect current execution owners and existing timing logs, then record a staged proposal; do not run new builds, clear caches, install tools, commit, push or publish for planning. 2026-12-04 — Implement the approved validation-performance plan; accept source-bound evidence only after focused and full local checks pass. 2026-12-04 — Accept 275 Rust, 204 QML, 56 CI, 62 release, 30 Git, 92 script and ten hygiene cases, plus 248 feature-off Rust cases. Workflow YAML and 35 Bash bodies pass locally. Preserve the full native/release matrix and pending native acceptance. 2026-12-04 — Reproduce the push-only test failure: the exported real-checkout baseline leaked into disposable Git fixtures. Isolate only fixture validation inputs and add a nested test under the real push environment; retain production baseline and full-release guards. 2026-12-04 — Accept the push-environment fixture fix after reproducing the original failure, passing 22 focused and 57 CI cases with the outer baseline exported, and passing the full gate (275 Rust, 204 QML, all helpers) in 69.97 s. Production selectors and native acceptance boundaries remain unchanged. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified. 2026-12-06 — Add regression checks for the isolated code-check toolchain and overlapping desktop preflight. Compare hosted timings after a subsequent push. 2026-12-06 — Revalidate hosted workflow source and retain prior acceptance. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the equation documentation changes and preserve prior evidence. 2026-12-07 — Revalidate the tracked ignore rules and workflow guidance and preserve prior evidence. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence.


<a id="arc-docs-01"></a>
## DOCS-01 — Review and organize documentation

Status: In progress
Acceptance: Inventory every docs file and document audience, proposed path, inbound references and evidence constraints before moves. Execute the justified migrations and consolidation; retain old anchors, original ARC history and protected assets. Pass whole-tree documentation links/navigation, targeted regressions, ARC/history/source freshness, skill/discovery checks and applicable tooling suites. Inspect all pending files, commit through the verified helper and verify its full SHA/message. No push, tag, merge or publication. Verify edited equations in context using the publishing renderer, record review evidence and cover detectable delimiter regressions.
Architecture: [ARCH-DOCS](architecture.md#arc-arch-docs)
Requirements: [REQ-DOCS-01](requirements.md#arc-req-docs-01)
Depends on: [ARC-01](checklist.md#arc-arc-01)
Code: [docs](../docs), [README](../README.md), [AGENTS](../AGENTS.md), [development skill](../skills/raven-development/SKILL.md), [tests](../tools/ci/test_documentation.py), [documentation checker](../tools/validation/documentation.py)
Tests: [documentation regressions](../tools/ci/test_documentation.py), [ARC regressions](../tools/ci/test_arc.py), [validation tests](../tools/ci/test_validation.py)
Historical evidence: [documentation validation and inventory](../docs/development/documentation-validation.json), [current local revalidation](../docs/development/features/direction-workspaces/phase1-docs-01.json), [current local acceptance](../docs/development/features/direction-workspaces/phase3-docs-01.json), [current local acceptance](../docs/development/features/direction-workspaces/phase4-docs-01.json), [current local acceptance](../docs/development/features/direction-workspaces/phase7-docs-01.json), [RAVEN attribution regression](../docs/development/raven-attribution/docs-01.json), [Third-party reuse regression](../docs/development/third-party-validation/docs-01.json), [Math documentation regression](../docs/development/math-validation/docs-01.json), [Git ignore verification](../docs/development/git-ignore-validation/docs-01.json)
Evidence: [Platform policy revalidation](../docs/development/features/platform-support/revalidation/docs-01.json)
Disposition: User explicitly authorizes the local commit only. Source-bound parent receipts will be revalidated; hosted platforms and publication remain outside this task.
Changes: 2026-12-04 — Begin the reviewed documentation map, ownership/navigation changes and conservative evidence-preserving execution. 2026-12-04 — Accept two mapped moves with legacy anchors, 83 navigable Markdown pages, unchanged 143 protected files and all original ARC history; full gate passes 275 Rust, 204 QML and all helper suites. Finish with the explicitly authorized local helper commit and verify its actual SHA/message; no push or publication. 2026-12-04 — Revalidate affected instruction/release-helper and parent-receipt fingerprints for the newly authorized release-message requirement. 2026-12-04 — Reaccept affected source fingerprints after 32 Git, 62 CI, 275 Rust and 204 QML cases plus full local validation of the newly authorized release-message change; retain the verified d929d2a documentation commit and unchanged protected evidence. 2026-12-06 — Reopen source-bound instruction and QA wiring acceptance for CODING-QA-01; preserve earlier attestations pending actual revalidation. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified. 2026-12-06 — Reopen affected source-bound acceptance for PYTHON-API-01; preserve original attestations pending actual revalidation. 2026-12-06 — Accept PYTHON-API-01 locally after the full gate passes 79 CI (31 ARC), 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and 23 installed-wheel cases; Ruff/mypy pass 22 source files and 36 skill paths validate. All eleven canonical byte/adapter fingerprints pass. Preserve all 143 protected assets, original ARC history and existing CMTS contracts. Revalidate affected parent receipts without replacing prior attestations. Other native Python targets and hosted CI remain unverified; verify the authorized local helper commit in Git handoff. 2026-12-06 — Reopen affected codec/API/Git documentation and source freshness for the explicit codec extension; preserve original attestations pending current execution. 2026-12-06 — Accept executed local codec work after full gate success (814 cases), optimized native and standalone-wheel parity, independent goldens, gate failures, private smoke/full measurements and 36 skill paths. Preserve all 143 assets and original history; native Windows/macOS execution remains deferred. Verify the authorized helper commit in the final Git handoff; no push/tag/publication. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate current source/docs with full local checks and final Qt/native routing/FEC smokes; retain earlier evidence unchanged under Historical evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept executed final-source Rust/Python/Qt, native collection lifecycle/export, fixture fidelity and shared downstream regressions; preserve earlier receipts unchanged. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-06 — Reopen README-bound acceptance for the local title, descriptive heading, redundant-prose removal and status-badge follow-up. Validate links and ARC, retain historical receipts unchanged and defer source-fingerprint acceptance/commit to the later authorized save. 2026-12-07 — Adopt current RAVEN naming and retain upstream attribution and historical identities. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Verify the updated RAVEN development skill and preserve its prior acceptance. 2026-12-07 — Extend the existing development skill and review guide to cover mathematical documentation. Check GitHub delimiters and numerical owners in the spectrum, OFDM profile and channel-estimation guides. 2026-12-07 — Revalidate the equation documentation changes and preserve prior evidence. 2026-12-07 — Revalidate the tracked ignore rules and workflow guidance and preserve prior evidence. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence.


<a id="arc-release-msg-01"></a>
## RELEASE-MSG-01 — Adopt release commit messages

Status: Complete
Acceptance: Test exact header/body/tag identity, hook-modified message rejection before tagging/pushing, current and legacy no-tag recovery, and unchanged existing-tag retries and release gates in disposable repositories. Validate docs/skills/ARC/source fingerprints and applicable full local checks; provide the reviewed commit/master-push command. Do not bump, tag or publish for this change.
Architecture: [ARCH-DELIVERY](architecture.md#arc-arch-delivery)
Requirements: [REQ-RELEASE-MSG-01](requirements.md#arc-req-release-msg-01)
Depends on: [ARC-01](checklist.md#arc-arc-01)
Code: [release transaction](../tools/git/push-release.py), [release tests](../tools/git/tests/test_release.py), [release skill](../skills/raven-release/SKILL.md), [instructions](../AGENTS.md), [release preparation](../docs/development/releasing.md), [versioning](../docs/release/versioning.md)
Tests: [disposable release transactions](../tools/git/tests/test_release.py), [ARC regressions](../tools/ci/test_arc.py)
Historical evidence: [message and recovery validation](../docs/development/release-message-validation.json), [RAVEN attribution regression](../docs/development/raven-attribution/release-msg-01.json), [Git ignore verification](../docs/development/git-ignore-validation/release-msg-01.json), [Platform policy revalidation](../docs/development/features/platform-support/revalidation/release-msg-01.json)
Evidence: [Windows QML preflight validation](../docs/development/ci-preflight-validation/windows-iuc/release-msg-01.json)
Disposition: Supply commit and master-push commands as requested; no real release transaction, version bump, tag or publication is authorized by adding this requirement.
Changes: 2026-12-04 — Implement the reviewed convention in the existing RAVEN owner; retain all normal branch/release validation and recovery guards. 2026-12-04 — Accept exact generated message/tag identity, hook modification rejection, new/legacy prepared-header recovery and unchanged existing-tag retries in 26 local release transactions; 32 Git, 62 CI, 275 Rust and 204 QML cases pass. No actual version bump or release; supply reviewed commit/master commands. 2026-12-06 — Reopen source-bound instruction and QA wiring acceptance for CODING-QA-01; preserve earlier attestations pending actual revalidation. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified. 2026-12-06 — Reopen affected documentation/skill receipt freshness for PYTHON-API-01; preserve prior acceptance pending actual revalidation. 2026-12-06 — Accept PYTHON-API-01 locally after the full gate passes 79 CI (31 ARC), 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and 23 installed-wheel cases; Ruff/mypy pass 22 source files and 36 skill paths validate. All eleven canonical byte/adapter fingerprints pass. Preserve all 143 protected assets, original ARC history and existing CMTS contracts. Revalidate affected parent receipts without replacing prior attestations. Other native Python targets and hosted CI remain unverified; verify the authorized local helper commit in Git handoff. 2026-12-06 — Reopen affected codec/API/Git documentation and source freshness for the explicit codec extension; preserve original attestations pending current execution. 2026-12-06 — Accept executed local codec work after full gate success (814 cases), optimized native and standalone-wheel parity, independent goldens, gate failures, private smoke/full measurements and 36 skill paths. Preserve all 143 assets and original history; native Windows/macOS execution remains deferred. Verify the authorized helper commit in the final Git handoff; no push/tag/publication. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the tracked ignore rules and workflow guidance and preserve prior evidence. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate the Windows QML preflight, its guidance and IUC layout evidence.


<a id="arc-coding-qa-01"></a>
## CODING-QA-01 — Enforce coding standards and Python QA

Status: Complete
Acceptance: Document the inspected baseline and scoped tool decisions; make existing skills discoverable and mandatory. Prove actual Ruff/mypy execution, missing/failing tool rejection, immutable full/docs routing, retained failure evidence and required Rust/Qt stages. Validate installed native imports/exports, structured errors and CLI numerical parity on supported Ubuntu. Preserve public/scientific behavior, original ARC history and evidence. Pass applicable local gate, inspect every changed/untracked file and create/verify the explicitly authorized local helper commit; no push, tag, merge or publication. Verify first-party naming across source, install guides, licensing and skill discovery. Compare SPDX identifiers and imported notices to the prior revision. Distinguish Cargo pins from copied resources and adapted tools. Validate the PyPNM QAM directory against its recorded file set and upstream hashes, including licensing material. Review the effect of a source update on local modifications. Prove shared ignore coverage with Git in a clean repository and inspect the real index for tracked caches. Check root and nested outputs and representative visible source, configuration, fixtures and ARC.
Architecture: [ARCH-CODING-QA](architecture.md#arc-arch-coding-qa)
Requirements: [REQ-CODING-QA-01](requirements.md#arc-req-coding-qa-01), [REQ-CODING-QA-02](requirements.md#arc-req-coding-qa-02), [REQ-CODING-QA-03](requirements.md#arc-req-coding-qa-03)
Depends on: None
Code: [standards](../skills), [instructions](../AGENTS.md), [configuration](../pyproject.toml), [Python API](../bindings/python), [validation](../tools/validation), [CI tests](../tools/ci), [workflows](../.github/workflows), [documentation](../docs/development), [setup](../scripts/install-development.sh), [license](../LICENSE), [notices](../NOTICE), [installer](../install.sh), [workflow configuration](../.github), [Codex discovery](../.agents/skills), [Claude discovery](../.claude/skills), [project scripts](../scripts), [logging crate](../crates/logging), [QAM resources](../crates/core/resources/qam-table), [checkout attributes](../.gitattributes), [shared Git rules](../.gitignore), [Git workflow](../docs/development/git.md)
Tests: [CI regressions](../tools/ci), [native Python tests](../bindings/python/tests), [installer tests](../scripts/tests), [Git ignore regressions](../tools/git/tests)
Historical evidence: [coding and Python QA acceptance](../docs/development/coding-qa-validation.json), [current local acceptance](../docs/development/features/direction-workspaces/phase4-coding-qa-01.json), [current local acceptance](../docs/development/features/direction-workspaces/phase7-coding-qa-01.json), [CI preflight regression validation](../docs/development/ci-preflight-validation/coding-qa-01.json), [RAVEN attribution regression](../docs/development/raven-attribution/coding-qa-01.json), [Third-party reuse regression](../docs/development/third-party-validation/coding-qa-01.json), [Math documentation regression](../docs/development/math-validation/coding-qa-01.json), [Git ignore verification](../docs/development/git-ignore-validation/coding-qa-01.json), [Platform policy revalidation](../docs/development/features/platform-support/revalidation/coding-qa-01.json), [Windows QML preflight validation](../docs/development/ci-preflight-validation/windows-iuc/coding-qa-01.json)
Evidence: [Toolchain lifecycle revalidation](../docs/development/features/toolchain-lifecycle/revalidation/coding-qa-01.json)
Disposition: Local commit is explicitly authorized by this task; cross-platform execution, publication and other repositories are outside scope.
Changes: 2026-12-06 — Begin permanent standards and enforceable QA with focused repairs only; no completion without actual source-bound validation. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified. 2026-12-06 — Clarify the original encoded RxMER member with a semantic byte alias and member documentation; retain the public raw field, native scaling and unavailable semantics. Revalidate the affected source-bound acceptance after targeted documentation/static checks; no new commit execution is authorized by this follow-up. 2026-12-06 — Accept the member-documentation follow-up after Ruff and strict mypy pass eleven files and 23 ARC regressions pass. Retain previous full/native evidence separately; decoding, runtime field names and scientific algorithms remain unchanged. Supply the reviewed local commit command without executing it. 2026-12-06 — Reopen affected source-bound acceptance for PYTHON-API-01; preserve original attestations pending actual revalidation. 2026-12-06 — Accept PYTHON-API-01 locally after the full gate passes 79 CI (31 ARC), 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and 23 installed-wheel cases; Ruff/mypy pass 22 source files and 36 skill paths validate. All eleven canonical byte/adapter fingerprints pass. Preserve all 143 protected assets, original ARC history and existing CMTS contracts. Revalidate affected parent receipts without replacing prior attestations. Other native Python targets and hosted CI remain unverified; verify the authorized local helper commit in Git handoff. 2026-12-06 — Reopen affected codec/API/Git documentation and source freshness for the explicit codec extension; preserve original attestations pending current execution. 2026-12-06 — Accept executed local codec work after full gate success (814 cases), optimized native and standalone-wheel parity, independent goldens, gate failures, private smoke/full measurements and 36 skill paths. Preserve all 143 assets and original history; native Windows/macOS execution remains deferred. Verify the authorized helper commit in the final Git handoff; no push/tag/publication. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-06 — Revalidate hosted workflow source and retain prior acceptance. 2026-12-07 — Adopt current RAVEN naming and retain upstream attribution and historical identities. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Adopt third-party integration rules for RAVEN and bind QA to its existing QAM provenance. 2026-12-07 — Verify the updated RAVEN development skill and preserve its prior acceptance. 2026-12-07 — Revalidate the equation documentation changes and preserve prior evidence. 2026-12-07 — Extend the Git workflow skill and implementation acceptance to verify generated outputs, directory scope and existing tracking. 2026-12-07 — Revalidate the tracked ignore rules and workflow guidance and preserve prior evidence. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate the Windows QML preflight, its guidance and IUC layout evidence. 2026-12-07 — Revalidate changed toolchain integration inputs and retain prior acceptance.


<a id="arc-python-api-01"></a>
## PYTHON-API-01 — Complete unified Python PNM API

Status: Complete
Acceptance: Inventory owners and local PDE guidance first; implement generic Rust-backed identification/dispatch and typed usable metadata/records for eleven measurement identities. Preserve existing CMTS imports and raw-member clarification, canonical JSON/science and unsupported Symbol Capture. Pass installed-wheel/CLI parity, negative/lifetime/resource tests, native Rustfmt/Clippy/tests, strict Python QA, documentation/skill/ARC checks and full applicable validation. Keep one subordinate feature owner with reciprocal guide links and a verified family matrix. Review every changed/untracked file, preserve related pending documentation, create the explicitly authorized local helper commit and report its full SHA/message. No push/tag/merge/publication.
Architecture: [ARCH-PYTHON-API](architecture.md#arc-arch-python-api)
Requirements: [REQ-PYTHON-API-01](requirements.md#arc-req-python-api-01), [REQ-PYTHON-API-02](requirements.md#arc-req-python-api-02), [REQ-PYTHON-API-03](requirements.md#arc-req-python-api-03), [REQ-PYTHON-API-04](requirements.md#arc-req-python-api-04)
Depends on: None
Code: [binding](../bindings/python), [validation owner](../tools/validation/python_qa.py), [skills](../skills), [developer index](../docs/development/README.md), [feature docs](../docs/development/features), [ARC validator](../tools/development/arc.py), [documentation regressions](../tools/ci), [Python QA guide](../docs/development/python-qa.md)
Tests: [native Python tests](../bindings/python/tests), [CI/ARC regressions](../tools/ci), [existing Rust tests](../crates/core/tests)
Evidence: [v0.8.4 candidate validation](../docs/development/release-validation/v0.8.4/python-api-01.json)
Historical evidence: [original acceptance](../docs/development/features/python-pnm-api/validation.json), [v0.7.2 candidate validation](../docs/development/release-validation/v0.7.2/python-api-01.json), [current local revalidation](../docs/development/features/direction-workspaces/phase1-python-api-01.json), [current local acceptance](../docs/development/features/direction-workspaces/phase4-python-api-01.json), [current local acceptance](../docs/development/features/direction-workspaces/phase5-python-api-01.json), [current local acceptance](../docs/development/features/direction-workspaces/phase6-python-api-01.json), [current local acceptance](../docs/development/features/direction-workspaces/phase7-python-api-01.json), [v0.8.0 candidate validation](../docs/development/release-validation/v0.8.0/python-api-01.json), [v0.8.1 candidate validation](../docs/development/release-validation/v0.8.1/python-api-01.json), [RAVEN attribution regression](../docs/development/raven-attribution/python-api-01.json), [Third-party reuse regression](../docs/development/third-party-validation/python-api-01.json), [Math documentation regression](../docs/development/math-validation/python-api-01.json), [Git ignore verification](../docs/development/git-ignore-validation/python-api-01.json), [Platform policy revalidation](../docs/development/features/platform-support/revalidation/python-api-01.json), [v0.8.2 candidate validation](../docs/development/release-validation/v0.8.2/python-api-01.json), [v0.8.3 candidate validation](../docs/development/release-validation/v0.8.3/python-api-01.json), [Toolchain lifecycle revalidation](../docs/development/features/toolchain-lifecycle/revalidation/python-api-01.json)
Feature documentation: [design](../docs/development/features/python-pnm-api/design.md)
Disposition: Carry forward the related five-file raw-member documentation changes already requested by the user. Only RAVEN source is writable; PDE and all other repositories remain read-only. Hosted/native-platform publication is not authorized.
Changes: 2026-12-06 — Begin complete API implementation with scoped owners, preserved pending work, explicit limits and evidence-based acceptance. 2026-12-06 — Integrate the all-family typed-serialization review, named complex options, direct metadata bridge, compatible projection snapshots and reviewed current PDE working guidance; retain one implementation task and original ARC. 2026-12-06 — Accept PYTHON-API-01 locally after the full gate passes 79 CI (31 ARC), 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and 23 installed-wheel cases; Ruff/mypy pass 22 source files and 36 skill paths validate. All eleven canonical byte/adapter fingerprints pass. Preserve all 143 protected assets, original ARC history and existing CMTS contracts. Revalidate affected parent receipts without replacing prior attestations. Other native Python targets and hosted CI remain unverified; verify the authorized local helper commit in Git handoff. 2026-12-06 — Reopen affected codec/API/Git documentation and source freshness for the explicit codec extension; preserve original attestations pending current execution. 2026-12-06 — Accept executed local codec work after full gate success (814 cases), optimized native and standalone-wheel parity, independent goldens, gate failures, private smoke/full measurements and 36 skill paths. Preserve all 143 assets and original history; native Windows/macOS execution remains deferred. Verify the authorized helper commit in the final Git handoff; no push/tag/publication. 2026-12-06 — Reopen version-bound acceptance for the authorized RAVEN v0.7.2 candidate; preserve original receipts and scientific evidence while running current candidate checks. 2026-12-06 — Accept the v0.7.2 version-only metadata revalidation after all 814 local cases pass. Keep the original receipt unchanged as historical evidence and bind current acceptance to the new candidate receipt; hosted release gates remain separate. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate current source/docs with full local checks and final Qt/native routing/FEC smokes; retain earlier evidence unchanged under Historical evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept executed full cross-direction regression, native singles/report checks and existing optimized Rust/Python benchmarks. Retain prior immutable receipts, explicit desktop JSON extensions and unestablished performance baseline. Verify the mandatory local helper commit before Phase 6. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the source-reviewed feature-completeness assessment and full local regression. Preserve the exact existing incomplete/deferred dispositions and scientific/platform/API limits; P7 remains next, and no v1 readiness or publication is authorized. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-06 — Revalidate version-bound sources on v0.8.0 and preserve prior acceptance. 2026-12-06 — Revalidate version-bound sources on v0.8.1 and preserve prior acceptance. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Verify the updated RAVEN development skill and preserve its prior acceptance. 2026-12-07 — Revalidate the equation documentation changes and preserve prior evidence. 2026-12-07 — Revalidate the tracked ignore rules and workflow guidance and preserve prior evidence. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate v0.8.2 package metadata and retain the prior acceptance record. 2026-12-07 — Revalidate v0.8.3 package metadata and retain the prior acceptance record. 2026-12-07 — Revalidate changed toolchain integration inputs and retain prior acceptance. 2026-12-07 — Revalidate v0.8.4 package metadata and retain the prior acceptance record.


<a id="arc-codec-01"></a>
## CODEC-01 — Lossless typed binary contract

Status: Complete
Acceptance: Rust MUST encode verified supported PNM formats from explicit typed protocol fields and raw values using checked widths, lengths, counts, padding and output limits. Preserve existing decoders, canonical analysis JSON, scientific results and Python compatibility. Expose equivalent Rust/Python lossless text/encoding and structured errors. Independently verified golden fixtures MUST prove B0=B1=B2, typed reconstruction/semantic equality and T1=T2 in memory. Unsupported/unverified formats remain explicit. Pass mandatory QA and source-bound evidence, inspect all changes and verify the local helper commit; never push/tag/publish.
Architecture: [ARCH-CODEC](architecture.md#arc-arch-codec)
Requirements: [REQ-CODEC-01](requirements.md#arc-req-codec-01)
Depends on: None
Code: [core](../crates/core), [CLI](../crates/cli), [binding](../bindings/python), [golden fixtures](../tests/fixtures), [validation](../tools/validation), [Git](../tools/git), [skills](../skills), [guidance](../AGENTS.md), [configuration](../pyproject.toml), [documentation](../docs), [fixture hygiene](../tools/security)
Tests: [core tests](../crates/core/tests), [installed tests](../bindings/python/tests), [gate regressions](../tools/ci), [Git tests](../tools/git/tests)
Historical evidence: [local validation](../docs/development/features/pnm-codec/codec-validation.json), [current local revalidation](../docs/development/features/direction-workspaces/phase2-codec-01.json), [current local acceptance](../docs/development/features/direction-workspaces/phase3-codec-01.json), [current local acceptance](../docs/development/features/direction-workspaces/phase4-codec-01.json), [current local acceptance](../docs/development/features/direction-workspaces/phase7-codec-01.json), [RAVEN attribution regression](../docs/development/raven-attribution/codec-01.json)
Evidence: [Platform policy revalidation](../docs/development/features/platform-support/revalidation/codec-01.json)
Feature documentation: [design](../docs/development/features/pnm-codec/design.md)
Changes: 2026-12-06 — Begin after clean baseline and local standards/specification inventory; completion requires actual execution. 2026-12-06 — Accept executed local codec work after full gate success (814 cases), optimized native and standalone-wheel parity, independent goldens, gate failures, private smoke/full measurements and 36 skill paths. Preserve all 143 assets and original history; native Windows/macOS execution remains deferred. Verify the authorized helper commit in the final Git handoff; no push/tag/publication. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate unchanged implementation against current supporting documents/fixture ownership with the full local gate and native upstream smokes; retain previous acceptance receipts unchanged. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept executed final-source Rust/Python/Qt, native collection lifecycle/export, fixture fidelity and shared downstream regressions; preserve earlier receipts unchanged. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence.


<a id="arc-codec-gates-01"></a>
## CODEC-GATES-01 — Mandatory source-bound codec gates

Status: Complete
Acceptance: Every relevant git-save MUST run fast golden/error/limit and installed Python parity checks before committing, preserving hygiene and message behavior. git-push MUST retain the central correctness gate and run bounded performance smoke for codec-related changes. Use the same authoritative tests and reject missing tools, failures, unknown classifier states and stale source receipts. Preserve docs routing and never stage private benchmark history. Test success/failure/stale/no-network behavior in isolated repositories. Pass mandatory QA and source-bound evidence, inspect all changes and verify the local helper commit; never push/tag/publish.
Architecture: [ARCH-CODEC](architecture.md#arc-arch-codec)
Requirements: [REQ-CODEC-02](requirements.md#arc-req-codec-02)
Depends on: None
Code: [core](../crates/core), [CLI](../crates/cli), [binding](../bindings/python), [golden fixtures](../tests/fixtures), [validation](../tools/validation), [Git](../tools/git), [skills](../skills), [guidance](../AGENTS.md), [configuration](../pyproject.toml), [documentation](../docs), [fixture hygiene](../tools/security)
Tests: [core tests](../crates/core/tests), [installed tests](../bindings/python/tests), [gate regressions](../tools/ci), [Git tests](../tools/git/tests)
Historical evidence: [local validation](../docs/development/features/pnm-codec/gates-validation.json), [current local acceptance](../docs/development/features/direction-workspaces/phase4-codec-gates-01.json), [current local acceptance](../docs/development/features/direction-workspaces/phase7-codec-gates-01.json), [CI preflight regression validation](../docs/development/ci-preflight-validation/codec-gates-01.json), [RAVEN attribution regression](../docs/development/raven-attribution/codec-gates-01.json), [Third-party reuse regression](../docs/development/third-party-validation/codec-gates-01.json), [Math documentation regression](../docs/development/math-validation/codec-gates-01.json), [Git ignore verification](../docs/development/git-ignore-validation/codec-gates-01.json), [Platform policy revalidation](../docs/development/features/platform-support/revalidation/codec-gates-01.json), [Windows QML preflight validation](../docs/development/ci-preflight-validation/windows-iuc/codec-gates-01.json)
Evidence: [Toolchain lifecycle revalidation](../docs/development/features/toolchain-lifecycle/revalidation/codec-gates-01.json)
Feature documentation: [design](../docs/development/features/pnm-codec/design.md)
Changes: 2026-12-06 — Begin after clean baseline and local standards/specification inventory; completion requires actual execution. 2026-12-06 — Accept executed local codec work after full gate success (814 cases), optimized native and standalone-wheel parity, independent goldens, gate failures, private smoke/full measurements and 36 skill paths. Preserve all 143 assets and original history; native Windows/macOS execution remains deferred. Verify the authorized helper commit in the final Git handoff; no push/tag/publication. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-06 — Revalidate hosted workflow source and retain prior acceptance. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Verify the updated RAVEN development skill and preserve its prior acceptance. 2026-12-07 — Revalidate the equation documentation changes and preserve prior evidence. 2026-12-07 — Revalidate the tracked ignore rules and workflow guidance and preserve prior evidence. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate the Windows QML preflight, its guidance and IUC layout evidence. 2026-12-07 — Revalidate changed toolchain integration inputs and retain prior acceptance.


<a id="arc-codec-perf-01"></a>
## CODEC-PERF-01 — Local equivalent performance evidence

Status: Complete
Acceptance: Rust/Python benchmarks MUST use equivalent operations, identical golden inputs and optimized builds, excluding build/loading/setup from timing. Measure warm multiple-sample latency, throughput, meaningful quantiles and repeated memory behavior; document unsupported allocation measurements and allocator effects. Compare only compatible accepted local baselines; absent/noisy baselines are unestablished/inconclusive. Keep all machine-specific results ignored/local, never publish them or require private artifacts in fresh clones. Pass mandatory QA and source-bound evidence, inspect all changes and verify the local helper commit; never push/tag/publish.
Architecture: [ARCH-CODEC](architecture.md#arc-arch-codec)
Requirements: [REQ-CODEC-03](requirements.md#arc-req-codec-03)
Depends on: None
Code: [core](../crates/core), [CLI](../crates/cli), [binding](../bindings/python), [golden fixtures](../tests/fixtures), [validation](../tools/validation), [Git](../tools/git), [skills](../skills), [guidance](../AGENTS.md), [configuration](../pyproject.toml), [documentation](../docs), [fixture hygiene](../tools/security)
Tests: [core tests](../crates/core/tests), [installed tests](../bindings/python/tests), [gate regressions](../tools/ci), [Git tests](../tools/git/tests)
Historical evidence: [local validation](../docs/development/features/pnm-codec/performance-validation.json), [current local acceptance](../docs/development/features/direction-workspaces/phase4-codec-perf-01.json), [RAVEN attribution regression](../docs/development/raven-attribution/codec-perf-01.json)
Evidence: [Platform policy revalidation](../docs/development/features/platform-support/revalidation/codec-perf-01.json)
Feature documentation: [design](../docs/development/features/pnm-codec/design.md)
Changes: 2026-12-06 — Begin after clean baseline and local standards/specification inventory; completion requires actual execution. 2026-12-06 — Accept executed local codec work after full gate success (814 cases), optimized native and standalone-wheel parity, independent goldens, gate failures, private smoke/full measurements and 36 skill paths. Preserve all 143 assets and original history; native Windows/macOS execution remains deferred. Verify the authorized helper commit in the final Git handoff; no push/tag/publication. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence.


<a id="arc-codec-package-01"></a>
## CODEC-PACKAGE-01 — Standalone native Python distribution

Status: Complete
Acceptance: Prepare standalone stable-ABI wheels and strict no-desktop content checks with build-only native OS jobs; test Ubuntu native installation/imports and document all unexecuted platform boundaries. No push, tag, upload to a registry or release publication.
Architecture: [ARCH-CODEC](architecture.md#arc-arch-codec)
Requirements: [REQ-CODEC-04](requirements.md#arc-req-codec-04)
Depends on: None
Code: [Python package](../bindings/python), [package and QA owner](../tools/validation), [workflows](../.github/workflows), [docs](../docs)
Tests: [installed tests](../bindings/python/tests), [package regressions](../tools/ci)
Evidence: [v0.8.4 candidate validation](../docs/development/release-validation/v0.8.4/codec-package-01.json)
Historical evidence: [original acceptance](../docs/development/features/pnm-codec/package-validation.json), [v0.7.2 candidate validation](../docs/development/release-validation/v0.7.2/codec-package-01.json), [current local acceptance](../docs/development/features/direction-workspaces/phase4-codec-package-01.json), [v0.8.0 candidate validation](../docs/development/release-validation/v0.8.0/codec-package-01.json), [v0.8.1 candidate validation](../docs/development/release-validation/v0.8.1/codec-package-01.json), [RAVEN attribution regression](../docs/development/raven-attribution/codec-package-01.json), [Platform policy revalidation](../docs/development/features/platform-support/revalidation/codec-package-01.json), [v0.8.2 candidate validation](../docs/development/release-validation/v0.8.2/codec-package-01.json), [v0.8.3 candidate validation](../docs/development/release-validation/v0.8.3/codec-package-01.json), [Toolchain lifecycle revalidation](../docs/development/features/toolchain-lifecycle/revalidation/codec-package-01.json)
Feature documentation: [design](../docs/development/features/pnm-codec/design.md)
Changes: 2026-12-06 — Register standalone distribution after user clarification; no UI controls or publication. 2026-12-06 — Accept executed local codec work after full gate success (814 cases), optimized native and standalone-wheel parity, independent goldens, gate failures, private smoke/full measurements and 36 skill paths. Preserve all 143 assets and original history; native Windows/macOS execution remains deferred. Verify the authorized helper commit in the final Git handoff; no push/tag/publication. 2026-12-06 — Reopen version-bound acceptance for the authorized RAVEN v0.7.2 candidate; preserve original receipts and scientific evidence while running current candidate checks. 2026-12-06 — Accept the v0.7.2 version-only metadata revalidation after all 814 local cases pass. Keep the original receipt unchanged as historical evidence and bind current acceptance to the new candidate receipt; hosted release gates remain separate. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Revalidate version-bound sources on v0.8.0 and preserve prior acceptance. 2026-12-06 — Revalidate version-bound sources on v0.8.1 and preserve prior acceptance. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate v0.8.2 package metadata and retain the prior acceptance record. 2026-12-07 — Revalidate v0.8.3 package metadata and retain the prior acceptance record. 2026-12-07 — Revalidate changed toolchain integration inputs and retain prior acceptance. 2026-12-07 — Revalidate v0.8.4 package metadata and retain the prior acceptance record.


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
Acceptance: Route by Rust identity, distinguish RF direction from collection point, preserve neutral fallback and loaded sessions, and relocate downstream FEC to the sidebar without changing the simulator. Pass applicable native/static/documentation/ARC/hygiene checks with source-bound evidence and verify a local git-save commit before the next phase.
Architecture: [ARCH-DIRECTION](architecture.md#arc-arch-direction)
Requirements: [REQ-DIRECTION-01](requirements.md#arc-req-direction-01)
Depends on: None
Code: [core](../crates/core), [viewer](../apps/viewer), [Qt](../apps/qt), [fixtures](../tests/fixtures), [bindings](../bindings/python), [tools](../tools), [documentation](../docs)
Tests: [core](../crates/core/tests), [viewer](../apps/viewer/tests), [Qt](../apps/qt/tests), [Python](../bindings/python/tests), [tooling](../tools/ci)
Historical evidence: [local acceptance](../docs/development/features/direction-workspaces/phase1-validation.json), [current local revalidation](../docs/development/features/direction-workspaces/phase2-raven-p1.json), [current local acceptance](../docs/development/features/direction-workspaces/phase3-raven-p1.json), [current local acceptance](../docs/development/features/direction-workspaces/phase4-raven-p1.json), [current local acceptance](../docs/development/features/direction-workspaces/phase5-raven-p1.json), [current local acceptance](../docs/development/features/direction-workspaces/phase6-raven-p1.json), [current local acceptance](../docs/development/features/direction-workspaces/phase7-raven-p1.json), [README-only freshness](../docs/development/features/direction-workspaces/branding-raven-p1-freshness.json), [IUC display regression](../docs/development/features/direction-workspaces/iuc-display-raven-p1-validation.json), [IUC drop validation](../docs/development/features/direction-workspaces/iuc-drop-raven-p1-validation.json), [IUC traffic and build identity](../docs/development/features/direction-workspaces/iuc-traffic-raven-p1-validation.json), [IUC run controls](../docs/development/features/direction-workspaces/iuc-controls-raven-p1-validation.json), [IUC modulation and FEC popup](../docs/development/features/direction-workspaces/iuc-fec-popup-raven-p1-validation.json), [IUC FEC comparison](../docs/development/features/direction-workspaces/iuc-fec-table-raven-p1-validation.json), [installed IUC demo validation](../docs/development/features/direction-workspaces/installed-iuc-demo-raven-p1-validation.json), [RAVEN attribution regression](../docs/development/raven-attribution/raven-p1.json), [Math documentation regression](../docs/development/math-validation/raven-p1.json), [Platform policy revalidation](../docs/development/features/platform-support/revalidation/raven-p1.json), [responsive IUC header checks](../docs/development/features/direction-workspaces/iuc-responsive-header-raven-p1.json)
Evidence: [IUC layout validation](../docs/development/release-validation/v0.8.4/iuc-layout/raven-p1.json)
Feature documentation: [design](../docs/development/features/direction-workspaces/design.md)
Changes: 2026-12-06 — Register dependency-ordered roadmap milestone; completion requires executed evidence and a verified local commit. 2026-12-06 — Accept executed local navigation/FEC regression evidence; full SHA is verified immediately after the mandatory helper commit, before Phase 2. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate unchanged implementation against current supporting documents/fixture ownership with the full local gate and native upstream smokes; retain previous acceptance receipts unchanged. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept executed final-source Rust/Python/Qt, native collection lifecycle/export, fixture fidelity and shared downstream regressions; preserve earlier receipts unchanged. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept executed full cross-direction regression, native singles/report checks and existing optimized Rust/Python benchmarks. Retain prior immutable receipts, explicit desktop JSON extensions and unestablished performance baseline. Verify the mandatory local helper commit before Phase 6. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the source-reviewed feature-completeness assessment and full local regression. Preserve the exact existing incomplete/deferred dispositions and scientific/platform/API limits; P7 remains next, and no v1 readiness or publication is authorized. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate README-only freshness with unchanged accepted runtime/source and 36 documentation/ARC cases. Retain the verified local milestone and immutable historical evidence; original branding follow-up remains uncommitted. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate current sources with the full local gate, admitted IUC chart and receiver tests, native screenshots and unchanged per-carrier simulation results. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Verify source-aware IUC drops, atomic compatibility checks and native dialog delivery. Revalidate shared owners with the full gate and retain the earlier evidence. 2026-12-06 — Accept the per-IUC traffic and About identity regression with source-bound local evidence. 2026-12-06 — Accept the IUC run controls and lifecycle regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the IUC modulation labels, FEC popup and regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the simultaneous IUC comparison and per-chip modulation tooltips with source-bound local evidence. 2026-12-06 — Revalidate the guide with packaged IUC inputs and retain earlier evidence. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the equation documentation changes and preserve prior evidence. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate the directional workspace documentation and responsive IUC header. 2026-12-07 — Revalidate narrow-window IUC actions and preserve the earlier record.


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
Historical evidence: [local acceptance](../docs/development/features/direction-workspaces/phase2-validation.json), [current local acceptance](../docs/development/features/direction-workspaces/phase3-raven-p2.json), [current local acceptance](../docs/development/features/direction-workspaces/phase4-raven-p2.json), [current local acceptance](../docs/development/features/direction-workspaces/phase5-raven-p2.json), [current local acceptance](../docs/development/features/direction-workspaces/phase6-raven-p2.json), [current local acceptance](../docs/development/features/direction-workspaces/phase7-raven-p2.json), [README-only freshness](../docs/development/features/direction-workspaces/branding-raven-p2-freshness.json), [IUC display regression](../docs/development/features/direction-workspaces/iuc-display-raven-p2-validation.json), [IUC drop validation](../docs/development/features/direction-workspaces/iuc-drop-raven-p2-validation.json), [IUC traffic and build identity](../docs/development/features/direction-workspaces/iuc-traffic-raven-p2-validation.json), [IUC run controls](../docs/development/features/direction-workspaces/iuc-controls-raven-p2-validation.json), [IUC modulation and FEC popup](../docs/development/features/direction-workspaces/iuc-fec-popup-raven-p2-validation.json), [IUC FEC comparison](../docs/development/features/direction-workspaces/iuc-fec-table-raven-p2-validation.json), [installed IUC demo validation](../docs/development/features/direction-workspaces/installed-iuc-demo-raven-p2-validation.json), [RAVEN attribution regression](../docs/development/raven-attribution/raven-p2.json), [responsive IUC header checks](../docs/development/features/direction-workspaces/iuc-responsive-header-raven-p2.json)
Evidence: [IUC layout validation](../docs/development/release-validation/v0.8.4/iuc-layout/raven-p2.json)
Feature documentation: [design](../docs/development/features/direction-workspaces/design.md)
Changes: 2026-12-06 — Register dependency-ordered roadmap milestone; completion requires executed evidence and a verified local commit. 2026-12-06 — Begin after verified Phase 1 local commit b415f18702c60cb951fa1ff1fb395eac83d96ced; add aligned current/last fixtures and executed golden/native parity evidence. 2026-12-06 — Accept actual specification-backed raw/statistical, lossless, installed-parity, full-gate and native rendering evidence; verify the mandatory local helper commit before Phase 3. 2026-12-06 — Record the verified local milestone before starting its dependent collection work. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept executed final-source Rust/Python/Qt, native collection lifecycle/export, fixture fidelity and shared downstream regressions; preserve earlier receipts unchanged. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept executed full cross-direction regression, native singles/report checks and existing optimized Rust/Python benchmarks. Retain prior immutable receipts, explicit desktop JSON extensions and unestablished performance baseline. Verify the mandatory local helper commit before Phase 6. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the source-reviewed feature-completeness assessment and full local regression. Preserve the exact existing incomplete/deferred dispositions and scientific/platform/API limits; P7 remains next, and no v1 readiness or publication is authorized. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate README-only freshness with unchanged accepted runtime/source and 36 documentation/ARC cases. Retain the verified local milestone and immutable historical evidence; original branding follow-up remains uncommitted. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate current sources with the full local gate, admitted IUC chart and receiver tests, native screenshots and unchanged per-carrier simulation results. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Verify source-aware IUC drops, atomic compatibility checks and native dialog delivery. Revalidate shared owners with the full gate and retain the earlier evidence. 2026-12-06 — Accept the per-IUC traffic and About identity regression with source-bound local evidence. 2026-12-06 — Accept the IUC run controls and lifecycle regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the IUC modulation labels, FEC popup and regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the simultaneous IUC comparison and per-chip modulation tooltips with source-bound local evidence. 2026-12-06 — Revalidate the guide with packaged IUC inputs and retain earlier evidence. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the directional workspace documentation and responsive IUC header. 2026-12-07 — Revalidate narrow-window IUC actions and preserve the earlier record.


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
Historical evidence: [current local acceptance](../docs/development/features/direction-workspaces/phase3-validation.json), [current local acceptance](../docs/development/features/direction-workspaces/phase4-raven-p3.json), [current local acceptance](../docs/development/features/direction-workspaces/phase5-raven-p3.json), [current local acceptance](../docs/development/features/direction-workspaces/phase6-raven-p3.json), [current local acceptance](../docs/development/features/direction-workspaces/phase7-raven-p3.json), [README-only freshness](../docs/development/features/direction-workspaces/branding-raven-p3-freshness.json), [IUC display regression](../docs/development/features/direction-workspaces/iuc-display-raven-p3-validation.json), [IUC drop validation](../docs/development/features/direction-workspaces/iuc-drop-raven-p3-validation.json), [IUC traffic and build identity](../docs/development/features/direction-workspaces/iuc-traffic-raven-p3-validation.json), [IUC run controls](../docs/development/features/direction-workspaces/iuc-controls-raven-p3-validation.json), [IUC modulation and FEC popup](../docs/development/features/direction-workspaces/iuc-fec-popup-raven-p3-validation.json), [IUC FEC comparison](../docs/development/features/direction-workspaces/iuc-fec-table-raven-p3-validation.json), [RAVEN attribution regression](../docs/development/raven-attribution/raven-p3.json), [Platform policy revalidation](../docs/development/features/platform-support/revalidation/raven-p3.json), [responsive IUC header checks](../docs/development/features/direction-workspaces/iuc-responsive-header-raven-p3.json), [Rust 1.100 revalidation](../docs/development/features/toolchain-lifecycle/revalidation/raven-p3.json)
Evidence: [IUC layout validation](../docs/development/release-validation/v0.8.4/iuc-layout/raven-p3.json)
Feature documentation: [design](../docs/development/features/direction-workspaces/design.md)
Changes: 2026-12-06 — Register dependency-ordered roadmap milestone; completion requires executed evidence and a verified local commit. 2026-12-06 — Begin after verified Phase 2 local commit 1d5b22a321502d36e4c97bac255ad6959563aad0; validate source/grid isolation, complete exports, cancellation, playback, native rendering and downstream regressions. 2026-12-06 — Apply new-code directional ownership now; defer the remaining legacy-file migration to RAVEN-P7. 2026-12-06 — Accept executed final-source Rust/Python/Qt, native collection lifecycle/export, fixture fidelity and shared downstream regressions; preserve earlier receipts unchanged. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept executed full cross-direction regression, native singles/report checks and existing optimized Rust/Python benchmarks. Retain prior immutable receipts, explicit desktop JSON extensions and unestablished performance baseline. Verify the mandatory local helper commit before Phase 6. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the source-reviewed feature-completeness assessment and full local regression. Preserve the exact existing incomplete/deferred dispositions and scientific/platform/API limits; P7 remains next, and no v1 readiness or publication is authorized. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate README-only freshness with unchanged accepted runtime/source and 36 documentation/ARC cases. Retain the verified local milestone and immutable historical evidence; original branding follow-up remains uncommitted. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate current sources with the full local gate, admitted IUC chart and receiver tests, native screenshots and unchanged per-carrier simulation results. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Verify source-aware IUC drops, atomic compatibility checks and native dialog delivery. Revalidate shared owners with the full gate and retain the earlier evidence. 2026-12-06 — Accept the per-IUC traffic and About identity regression with source-bound local evidence. 2026-12-06 — Accept the IUC run controls and lifecycle regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the IUC modulation labels, FEC popup and regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the simultaneous IUC comparison and per-chip modulation tooltips with source-bound local evidence. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate the directional workspace documentation and responsive IUC header. 2026-12-07 — Revalidate on Rust 1.100; retain the prior validation. 2026-12-07 — Revalidate narrow-window IUC actions and preserve the earlier record.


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
Historical evidence: [current local acceptance](../docs/development/features/direction-workspaces/phase4-validation.json), [current local acceptance](../docs/development/features/direction-workspaces/phase5-raven-p4.json), [current local acceptance](../docs/development/features/direction-workspaces/phase6-raven-p4.json), [current local acceptance](../docs/development/features/direction-workspaces/phase7-raven-p4.json), [README-only freshness](../docs/development/features/direction-workspaces/branding-raven-p4-freshness.json), [IUC display regression](../docs/development/features/direction-workspaces/iuc-display-raven-p4-validation.json), [IUC drop validation](../docs/development/features/direction-workspaces/iuc-drop-raven-p4-validation.json), [IUC traffic and build identity](../docs/development/features/direction-workspaces/iuc-traffic-raven-p4-validation.json), [IUC run controls](../docs/development/features/direction-workspaces/iuc-controls-raven-p4-validation.json), [IUC modulation and FEC popup](../docs/development/features/direction-workspaces/iuc-fec-popup-raven-p4-validation.json), [IUC FEC comparison](../docs/development/features/direction-workspaces/iuc-fec-table-raven-p4-validation.json), [v0.8.0 candidate validation](../docs/development/release-validation/v0.8.0/raven-p4.json), [installed IUC demo validation](../docs/development/features/direction-workspaces/installed-iuc-demo-raven-p4-validation.json), [v0.8.1 candidate validation](../docs/development/release-validation/v0.8.1/raven-p4.json), [IUC toolbar and dropdown validation](../docs/development/features/direction-workspaces/iuc-toolbar-raven-p4-validation.json), [RAVEN attribution regression](../docs/development/raven-attribution/raven-p4.json), [Platform policy revalidation](../docs/development/features/platform-support/revalidation/raven-p4.json), [v0.8.2 candidate validation](../docs/development/release-validation/v0.8.2/raven-p4.json), [responsive IUC header checks](../docs/development/features/direction-workspaces/iuc-responsive-header-raven-p4.json), [v0.8.3 candidate validation](../docs/development/release-validation/v0.8.3/raven-p4.json), [Windows QML preflight validation](../docs/development/ci-preflight-validation/windows-iuc/raven-p4.json), [Toolchain lifecycle revalidation](../docs/development/features/toolchain-lifecycle/revalidation/raven-p4.json), [v0.8.4 candidate validation](../docs/development/release-validation/v0.8.4/raven-p4.json)
Evidence: [IUC layout validation](../docs/development/release-validation/v0.8.4/iuc-layout/raven-p4.json)
Feature documentation: [design](../docs/development/features/direction-workspaces/design.md)
Changes: 2026-12-06 — Register dependency-ordered roadmap milestone; completion requires executed evidence and a verified local commit. 2026-12-06 — Apply new-code directional ownership now; defer the remaining legacy-file migration to RAVEN-P7. 2026-12-06 — Begin after verified Phase 3 commit 38c3a73c5d268c4d8b8c5f9cd3bf87635530117c. Review the already-approved immutable MERLIN v0.6.0 source before enabling its optional upstream/native-input surface; keep scientific settings and reports direction-specific. 2026-12-06 — Qualify core Cargo selectors and local version references because the accepted native-input feature introduces a distinct pinned Git PNM decoder; retain foreign versions and existing Rust import identities. Add per-IUC resource/provenance/report controls and validate generated CXX symbols with native builds. 2026-12-06 — Accept full current-source Rust/Python/Qt, source-aware IUC admission/execution/export/cancellation and downstream/CMTS native regression evidence; preserve original attestations and platform limits. Verify the local helper commit before proceeding. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept executed full cross-direction regression, native singles/report checks and existing optimized Rust/Python benchmarks. Retain prior immutable receipts, explicit desktop JSON extensions and unestablished performance baseline. Verify the mandatory local helper commit before Phase 6. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the source-reviewed feature-completeness assessment and full local regression. Preserve the exact existing incomplete/deferred dispositions and scientific/platform/API limits; P7 remains next, and no v1 readiness or publication is authorized. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate README-only freshness with unchanged accepted runtime/source and 36 documentation/ARC cases. Retain the verified local milestone and immutable historical evidence; original branding follow-up remains uncommitted. 2026-12-06 — Verify loading transitions, unassigned carriers, both receiver estimators, zoom and native chart display for the IUC follow-up. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Check the seven counters at wide and narrow workspace widths. 2026-12-06 — Revalidate current sources with the full local gate, admitted IUC chart and receiver tests, native screenshots and unchanged per-carrier simulation results. 2026-12-06 — Add bounded multi-file drop to the input dialog. Verify content routing, pending versus compatible status, atomic rollback for source-association errors, local copy actions and native preparation with the demo files. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Verify source-aware IUC drops, atomic compatibility checks and native dialog delivery. Revalidate shared owners with the full gate and retain the earlier evidence. 2026-12-06 — Reopen traffic control for native verification. 2026-12-06 — Accept the per-IUC traffic and About identity regression with source-bound local evidence. 2026-12-06 — Track the requested IUC Start/Stop controls and native activity indication. 2026-12-06 — Accept the IUC run controls and lifecycle regression with source-bound local evidence. 2026-12-06 — Track full-profile IUC hover labels and a selectable FEC results dialog. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the IUC modulation labels, FEC popup and regression with source-bound local evidence. 2026-12-06 — Supersede the paged FEC view with simultaneous IUC rows and chip modulation tooltips. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the simultaneous IUC comparison and per-chip modulation tooltips with source-bound local evidence. 2026-12-06 — Revalidate version-bound sources on v0.8.0 and preserve prior acceptance. 2026-12-06 — Revalidate the guide with packaged IUC inputs and retain earlier evidence. 2026-12-06 — Revalidate version-bound sources on v0.8.1 and preserve prior acceptance. 2026-12-06 — Track IUC result placement and dropdown contrast. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate v0.8.2 package metadata and retain the prior acceptance record. 2026-12-07 — Correct the native narrow-window run toolbar and verify action placement against the workspace bounds. 2026-12-07 — Revalidate v0.8.3 package metadata and retain the prior acceptance record. 2026-12-07 — Anchor the action row and verify its settled geometry on wide and narrow windows with normal and enlarged labels. 2026-12-07 — Revalidate changed toolchain integration inputs and retain prior acceptance. 2026-12-07 — Revalidate v0.8.4 package metadata and retain the prior acceptance record. 2026-12-07 — Reproduce the Windows preflight overflow with a constrained viewport and cover the full results label and both run controls. 2026-12-07 — Revalidate narrow-window IUC actions and preserve the earlier record.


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
Historical evidence: [current local acceptance](../docs/development/features/direction-workspaces/phase5-validation.json), [current local acceptance](../docs/development/features/direction-workspaces/phase6-raven-p5.json), [current local acceptance](../docs/development/features/direction-workspaces/phase7-raven-p5.json), [README-only freshness](../docs/development/features/direction-workspaces/branding-raven-p5-freshness.json), [IUC display regression](../docs/development/features/direction-workspaces/iuc-display-raven-p5-validation.json), [IUC drop validation](../docs/development/features/direction-workspaces/iuc-drop-raven-p5-validation.json), [IUC traffic and build identity](../docs/development/features/direction-workspaces/iuc-traffic-raven-p5-validation.json), [IUC run controls](../docs/development/features/direction-workspaces/iuc-controls-raven-p5-validation.json), [IUC modulation and FEC popup](../docs/development/features/direction-workspaces/iuc-fec-popup-raven-p5-validation.json), [IUC FEC comparison](../docs/development/features/direction-workspaces/iuc-fec-table-raven-p5-validation.json), [Platform policy revalidation](../docs/development/features/platform-support/revalidation/raven-p5.json), [responsive IUC header checks](../docs/development/features/direction-workspaces/iuc-responsive-header-raven-p5.json)
Evidence: [IUC layout validation](../docs/development/release-validation/v0.8.4/iuc-layout/raven-p5.json)
Feature documentation: [design](../docs/development/features/direction-workspaces/design.md)
Changes: 2026-12-06 — Register dependency-ordered roadmap milestone; completion requires executed evidence and a verified local commit. 2026-12-06 — Begin Phase 5 after verified local predecessor a943b3db1669fd5fcaec3ab0fecf42ac01ed35ed; preserve source-bound history, direction-specific ownership and external acceptance limits. 2026-12-06 — Accept executed full cross-direction regression, native singles/report checks and existing optimized Rust/Python benchmarks. Retain prior immutable receipts, explicit desktop JSON extensions and unestablished performance baseline. Verify the mandatory local helper commit before Phase 6. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the source-reviewed feature-completeness assessment and full local regression. Preserve the exact existing incomplete/deferred dispositions and scientific/platform/API limits; P7 remains next, and no v1 readiness or publication is authorized. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate README-only freshness with unchanged accepted runtime/source and 36 documentation/ARC cases. Retain the verified local milestone and immutable historical evidence; original branding follow-up remains uncommitted. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate current sources with the full local gate, admitted IUC chart and receiver tests, native screenshots and unchanged per-carrier simulation results. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Verify source-aware IUC drops, atomic compatibility checks and native dialog delivery. Revalidate shared owners with the full gate and retain the earlier evidence. 2026-12-06 — Accept the per-IUC traffic and About identity regression with source-bound local evidence. 2026-12-06 — Accept the IUC run controls and lifecycle regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the IUC modulation labels, FEC popup and regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the simultaneous IUC comparison and per-chip modulation tooltips with source-bound local evidence. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate the directional workspace documentation and responsive IUC header. 2026-12-07 — Revalidate narrow-window IUC actions and preserve the earlier record.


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
Historical evidence: [current local acceptance](../docs/development/features/direction-workspaces/phase6-validation.json), [current local acceptance](../docs/development/features/direction-workspaces/phase7-raven-p6.json), [README-only freshness](../docs/development/features/direction-workspaces/branding-raven-p6-freshness.json), [IUC display regression](../docs/development/features/direction-workspaces/iuc-display-raven-p6-validation.json), [IUC drop validation](../docs/development/features/direction-workspaces/iuc-drop-raven-p6-validation.json), [IUC traffic and build identity](../docs/development/features/direction-workspaces/iuc-traffic-raven-p6-validation.json), [IUC run controls](../docs/development/features/direction-workspaces/iuc-controls-raven-p6-validation.json), [IUC modulation and FEC popup](../docs/development/features/direction-workspaces/iuc-fec-popup-raven-p6-validation.json), [IUC FEC comparison](../docs/development/features/direction-workspaces/iuc-fec-table-raven-p6-validation.json), [Platform policy revalidation](../docs/development/features/platform-support/revalidation/raven-p6.json), [responsive IUC header checks](../docs/development/features/direction-workspaces/iuc-responsive-header-raven-p6.json)
Evidence: [IUC layout validation](../docs/development/release-validation/v0.8.4/iuc-layout/raven-p6.json)
Feature documentation: [design](../docs/development/features/direction-workspaces/design.md)
Changes: 2026-12-06 — Register dependency-ordered roadmap milestone; completion requires executed evidence and a verified local commit. 2026-12-06 — Begin Phase 6 after verified local predecessor ee3a64818dd7db68f15f544695d712083002afa5; preserve source-bound history, direction-specific ownership and external acceptance limits. 2026-12-06 — Accept the source-reviewed feature-completeness assessment and full local regression. Preserve the exact existing incomplete/deferred dispositions and scientific/platform/API limits; P7 remains next, and no v1 readiness or publication is authorized. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate README-only freshness with unchanged accepted runtime/source and 36 documentation/ARC cases. Retain the verified local milestone and immutable historical evidence; original branding follow-up remains uncommitted. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate current sources with the full local gate, admitted IUC chart and receiver tests, native screenshots and unchanged per-carrier simulation results. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Verify source-aware IUC drops, atomic compatibility checks and native dialog delivery. Revalidate shared owners with the full gate and retain the earlier evidence. 2026-12-06 — Accept the per-IUC traffic and About identity regression with source-bound local evidence. 2026-12-06 — Accept the IUC run controls and lifecycle regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the IUC modulation labels, FEC popup and regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the simultaneous IUC comparison and per-chip modulation tooltips with source-bound local evidence. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate the directional workspace documentation and responsive IUC header. 2026-12-07 — Revalidate narrow-window IUC actions and preserve the earlier record.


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
Historical evidence: [current local acceptance](../docs/development/features/direction-workspaces/phase7-validation.json), [README-only freshness](../docs/development/features/direction-workspaces/branding-raven-p7-freshness.json), [IUC display regression](../docs/development/features/direction-workspaces/iuc-display-raven-p7-validation.json), [IUC drop validation](../docs/development/features/direction-workspaces/iuc-drop-raven-p7-validation.json), [IUC traffic and build identity](../docs/development/features/direction-workspaces/iuc-traffic-raven-p7-validation.json), [IUC run controls](../docs/development/features/direction-workspaces/iuc-controls-raven-p7-validation.json), [IUC modulation and FEC popup](../docs/development/features/direction-workspaces/iuc-fec-popup-raven-p7-validation.json), [IUC FEC comparison](../docs/development/features/direction-workspaces/iuc-fec-table-raven-p7-validation.json), [IUC toolbar and dropdown validation](../docs/development/features/direction-workspaces/iuc-toolbar-raven-p7-validation.json), [RAVEN attribution regression](../docs/development/raven-attribution/raven-p7.json), [Math documentation regression](../docs/development/math-validation/raven-p7.json), [Platform policy revalidation](../docs/development/features/platform-support/revalidation/raven-p7.json), [responsive IUC header checks](../docs/development/features/direction-workspaces/iuc-responsive-header-raven-p7.json), [Windows QML preflight validation](../docs/development/ci-preflight-validation/windows-iuc/raven-p7.json), [Toolchain lifecycle revalidation](../docs/development/features/toolchain-lifecycle/revalidation/raven-p7.json)
Evidence: [IUC layout validation](../docs/development/release-validation/v0.8.4/iuc-layout/raven-p7.json)
Feature documentation: [design](../docs/development/features/direction-workspaces/design.md)
Changes: 2026-12-06 — Register the user's seventh migration milestone after Phase 6, separate from Phase 3 new-code ownership establishment. 2026-12-06 — Begin Phase 7 after verified local predecessor 455317689d7150e857095062973d7a2f38bca7a6; preserve source-bound history, direction-specific ownership and external acceptance limits. 2026-12-06 — Accept the Phase 7 directional/shared physical-owner migration after full current-source QA, public Rust/QML compatibility, unchanged native scientific exports, skill discovery and protected-history checks. Preserve original acceptance records and remaining native/platform/real-source limitations; verify the mandatory local helper commit. 2026-12-06 — Verify final Phase 7 local helper commit 1715c6f4cee2f8d787ff4b19aa3a5283568b7bd6; all seven milestone SHAs are recoverable from the original checklist and Git history. No remote or release operation occurred. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate README-only freshness with unchanged accepted runtime/source and 36 documentation/ARC cases. Retain the verified local milestone and immutable historical evidence; original branding follow-up remains uncommitted. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Revalidate current sources with the full local gate, admitted IUC chart and receiver tests, native screenshots and unchanged per-carrier simulation results. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Verify source-aware IUC drops, atomic compatibility checks and native dialog delivery. Revalidate shared owners with the full gate and retain the earlier evidence. 2026-12-06 — Accept the per-IUC traffic and About identity regression with source-bound local evidence. 2026-12-06 — Accept the IUC run controls and lifecycle regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the IUC modulation labels, FEC popup and regression with source-bound local evidence. 2026-12-06 — Reopen current source freshness for the direction-workspace roadmap; preserve previous receipts unchanged and require executed revalidation. 2026-12-06 — Accept the simultaneous IUC comparison and per-chip modulation tooltips with source-bound local evidence. 2026-12-06 — Revalidate the shared dropdown used by the directional workspaces. 2026-12-07 — Refresh source-bound evidence for the RAVEN attribution and naming changes after local validation. 2026-12-07 — Revalidate the equation documentation changes and preserve prior evidence. 2026-12-07 — Revalidate the platform policy and affected integration paths and preserve prior evidence. 2026-12-07 — Revalidate the directional workspace documentation and responsive IUC header. 2026-12-07 — Revalidate the Windows QML preflight, its guidance and IUC layout evidence. 2026-12-07 — Revalidate changed toolchain integration inputs and retain prior acceptance. 2026-12-07 — Revalidate narrow-window IUC actions and preserve the earlier record.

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
Historical evidence: [local platform and runtime validation](../docs/development/features/platform-support/validation.json), [v0.8.2 candidate validation](../docs/development/release-validation/v0.8.2/platform-01.json), [v0.8.3 candidate validation](../docs/development/release-validation/v0.8.3/platform-01.json), [Windows QML preflight validation](../docs/development/ci-preflight-validation/windows-iuc/platform-01.json), [Toolchain lifecycle revalidation](../docs/development/features/toolchain-lifecycle/revalidation/platform-01.json)
Evidence: [v0.8.4 candidate validation](../docs/development/release-validation/v0.8.4/platform-01.json)
Changes: 2026-12-07 — Adopt the project-local policy and validate supported platform selection, native declarations and Python packaging. Hosted acceptance belongs to the tagged workflow. 2026-12-07 — Accept local policy adoption after the full gate, cross-version installed wheels and identical Ubuntu DEB tests. Keep hosted release acceptance separate. 2026-12-07 — Revalidate v0.8.2 package metadata and retain the prior acceptance record. 2026-12-07 — Revalidate v0.8.3 package metadata and retain the prior acceptance record. 2026-12-07 — Include the Windows platform in the shared QML preflight and retain its report. 2026-12-07 — Revalidate changed toolchain integration inputs and retain prior acceptance. 2026-12-07 — Revalidate v0.8.4 package metadata and retain the prior acceptance record.

<a id="arc-toolchain-01"></a>
## TOOLCHAIN-01 — Align native toolchains with the lifecycle policy

Status: Complete
Acceptance: Compare minimum, development and release versions at their native owners, reject drifting tools, run native interface and scientific regressions, and record actual platform coverage separately.
Architecture: [ARCH-DELIVERY](architecture.md#arc-arch-delivery)
Requirements: [REQ-PLATFORMS-01](requirements.md#arc-req-platforms-01)
Depends on: [PLATFORM-01](checklist.md#arc-platform-01)
Code: [contract probes](../tools/validation/toolchain.py), [full gate](../tools/validation/check.py), [QA tool scope](../tools/validation/python_qa.py), [installer](../scripts/install-development.sh), [locked prefetch](../scripts/fetch-development-dependencies.sh), [SDK](../scripts/qt-sdk.py), [launcher](../scripts/qt-desktop.sh), [build workflows](../.github/workflows), [development guidance](../skills/raven-development/SKILL.md), [developer index](../docs/development/README.md), [installation guide](../docs/install/development.md), [feature and validation](../docs/development/features/toolchain-lifecycle), [Rust selection](../rust-toolchain.toml), [workspace minimum](../Cargo.toml), [core crate](../crates/core), [logging manifest](../crates/logging/Cargo.toml), [CLI manifest](../crates/cli/Cargo.toml), [fixture manifest](../tests/fixtures/Cargo.toml), [viewer manifest](../apps/viewer/Cargo.toml), [Qt crate](../apps/qt), [standalone binding](../bindings/python), [source installer](../scripts/install-cli.sh), [package Cargo commands](../scripts/release/common.py), [wheel producer](../tools/validation/python_package.py), [Rust guide](../docs/development/rust.md), [Qt guide](../docs/development/qt.md), [source install](../docs/install/source.md), [release packaging](../docs/release/packaging.md)
Tests: [version contracts](../tools/ci/test_toolchain.py), [installer](../scripts/tests/test_install.py), [launcher](../scripts/tests/test_qt_desktop.py), [platforms](../tools/ci/test_platform_support.py), [wheel production](../tools/ci/test_python_package.py), [native QA orchestration](../tools/ci/test_python_qa.py), [native packaging](../tools/release/test_packages.py)
Feature documentation: [toolchain lifecycle](../docs/development/features/toolchain-lifecycle/design.md)
Historical evidence: [Toolchain lifecycle validation](../docs/development/features/toolchain-lifecycle/validation.json)
Evidence: [v0.8.4 candidate validation](../docs/development/release-validation/v0.8.4/toolchain-01.json)
Changes: 2026-12-07 — Adopt the reviewed local PDE policy for existing toolchain selections and native build contracts. Apply the approved Rust 1.100 compiler floor and 1.100.1 release selection to development, CI, source installation, native packages and standalone wheels. Preserve historical platform and scientific evidence. 2026-12-07 — Revalidate v0.8.4 package metadata and retain the prior acceptance record.
