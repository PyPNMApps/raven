# RAVEN canonical architecture

This is the original authoritative ARC record at its established path. Active
records follow the preserved history. Read [the ARC workflow](../docs/development/arc.md).

The pre-governance content is retained verbatim, including superseded statements
and historical check marks. It is not fresh acceptance evidence. Its private
working-document links can be unavailable in a fresh clone. ARC-02 explicitly
defers retrospective ownership/evidence backfill; do not certify those marks.

<details>
<summary>Preserved pre-ARC record — historical, not current acceptance</summary>

<!-- ARC-HISTORY sha256=fa6566a665f05439277b1a4851ab0803304f1f540039243cb86a0d9e66f9a3fc -->
# RAVEN architecture

This is the single current architecture narrative. It describes the checked-out
Rust and Qt implementation, then separates future work from what exists today.
The project remains in the dev phase. Historical plans are retained under
[archive/](archive/README.md); feature notes supply evidence and decisions rather
than competing architecture definitions. Start with the [development index](README.md).

## Purpose and boundaries

RAVEN opens an existing binary PNM capture and turns it into typed
measurement data, a desktop chart and an explicit JSON export. The desktop is
native Qt Quick/QML with a Rust backend. The standalone `pnm-decode` command uses
the same core file recognition and parsers without requiring Qt.

Local viewing works without a server. There is no Python runtime, browser UI,
HTTP backend, SNMP, TFTP, modem control or capture initiation. PyPNM supplies the
reference design and licensed test captures; it is not a runtime dependency.
Optional retrieval of existing remote files remains future work, not an installed
network feature. The retired Tauri prototype is historical material only.

## Code organization and ownership

The core follows PyPNM's recognizable measurement names and module hierarchy.
Rust package boundaries separate reusable decoding from desktop behavior:

```text
PNM-Viewer-Toolkit/
├── crates/
│   ├── core/                     # Cargo library pnm, Apache-2.0
│   │   └── src/
│   │       ├── common/           # Byte reader, JSON limits, signal_processing/
│   │       └── pnm/
│   │           ├── data_type/    # Domain aliases, units, modulation vocabulary
│   │           ├── parser/       # Identity, common header, concrete decoders
│   │           ├── analysis/     # Measurement-specific scientific analysis
│   │           └── lib/          # Fixed-point decoding
│   ├── cli/                      # pnm-decode, Apache-2.0
│   └── logging/                  # tracing subscriber setup, Apache-2.0
├── apps/
│   ├── viewer/                   # Capture ownership and Rust chart/export adapters
│   └── qt/                       # Native Qt shell, CXX-Qt bridge, QML components
├── tests/fixtures/               # Shared fixture package, captures and provenance
├── scripts/                      # Local setup/checks, Qt SDK and packaging
├── tools/                        # Git and version/release helpers
├── docs/                         # Distributed user and contributor documentation
└── development/                  # Ignored local architecture and evidence
```

The root Cargo workspace includes core, CLI, logging, shared fixtures and viewer.
`apps/qt` has its own Cargo workspace and lockfile. The desktop crates are
GPL-3.0-only; reusable libraries and tooling retain Apache-2.0. The parser library
depends on neither Qt nor the desktop adapter. The CLI depends on core. Qt depends
on the viewer adapter, which depends on core; this direction must stay acyclic.
See [the Rust API guide](../docs/development/rust.md) for exact entry points.

## A capture's path through the system

A CLI invocation or native file-open/drop event supplies a local path. The caller
reads a bounded original byte buffer. `PnmFile::from_bytes` borrows that buffer,
recognizes the file and attempts common-header parsing. It retains access to the
original bytes even if recognition or parsing fails.

`pnm/parser/pnm_file_type.rs` is the central identity registry. It owns signatures,
canonical display tags, supported versions, header layouts and decoder routes.
File extensions and UI labels never select a parser. PNN, legacy PNM and LLD
identities must follow their explicit registry policies; a similar-looking
prefix does not prove a shared layout or supported decoder.

`PnmHeader` holds the common metadata and a borrowed slice of the remaining
payload. Its layout comes from the registry: capture time is optional, and FEC
and latency do not acquire a timestamp by assumption. `PnmFile::decode` dispatches
the parsed header to one measurement parser's `from_header` method. That parser
reads its own fields and payload with the checked `Reader`, preserving offsets
relative to the complete input file.

```text
Caller-owned capture bytes
        ↓ borrowed by
PnmFile → central identity registry → PnmHeader + remaining payload
                                           ↓ dispatch
                                   concrete typed parser
                                      ↙           ↘
                           Rust analysis       bounded JSON export
                                 ↓
                      Rust chart/presentation data
                                 ↓
                         CXX-Qt bridge → QML
```

This preserves the PyPNM base-header pattern through composition. Concrete
captures contain `PnmHeader` and implement `HasPnmHeader` for common access.
Rust does not use class inheritance or a `super()` constructor. Header parsing is
shared; measurement parsers decode only their remaining bytes. JSON is an output
representation, never the transfer format between the two parsing tiers.

## Ownership, memory and failure behavior

A desktop `Capture` owns one `Vec<u8>` of original bytes. Qt retains it through
`Arc<Capture>`; cloning the Arc shares ownership rather than copying the file.
Parser objects borrow the buffer and can be reconstructed for later queries.
This avoids storing a self-referential owning parser. Within one decode, the
common header is handed to the payload parser; future queries may decode again.

Samples are borrowed/lazy where the format allows; compact profile schemes and
latency records use bounded metadata. Chart points, analysis arrays and JSON
strings are additional derived allocations. One original byte buffer does not
mean zero allocations or no additional copies of derived data.

Current application policies cap input and JSON at 16 MiB and default parsed work
to 65,536 items. Nested records also consume the parse budget. These are caller
policies, not DOCSIS maxima. Checked indexing, arithmetic and length validation
reject truncation, overflow, inconsistent lengths and unsupported versions.
Unknown identity, unsupported decoder and malformed data remain distinct errors.
Structured diagnostics retain field names and original-file byte offsets.

Raw-file access exists in core; a general-purpose desktop hex viewer is still
future work. Missing measurements stay null or gaps rather than fabricated zeroes.
Exports preserve the source and refuse existing destinations. Logs belong on
stderr so CLI JSON on stdout remains usable.

## Scientific processing and the JSON contract

`common/signal_processing/` owns reusable DSP operations such as channel response,
OFDM timing, spectrum bandwidth, QAM reference data and decision boundaries.
`pnm/lib/fixed_point_decoder.rs` handles encoded numeric conversion; shared unit
constants and domain aliases live in `pnm/data_type/`. FrequencyHz uses u32 with
checked calculations. Measurement-specific analysis lives in `pnm/analysis/`.

Rust owns all measurement math. QML controls layout, selection, themes and chart
rendering. It must not compute an alternate scientific result or modify exported
measurement fields. Prefer core serializers or shared Rust analysis helpers for
new JSON fields so CLI and desktop consumers use one definition.

The current implementation has an important boundary: modulation-profile,
constellation and upstream pre-EQ analysis is included by core serialization.
Spectrum and channel-estimation desktop exports currently use additional Rust
export adapters in `apps/viewer`; the CLI depends only on core. Complete derived
JSON parity for these two families needs a deliberate shared-core consolidation.
Do not describe their current exports as universally identical or duplicate the
formulas in QML. See [format contracts](../docs/reference/formats.md) and
[JSON examples](../docs/cli/usage.md#json-examples-by-file-type).

Constellation resources are copied with provenance under
`crates/core/resources/qam-table/`. The Rust build validates and embeds normalized
reference tables and decision boundaries; runtime viewing requires neither a
resource-file database nor repeated text-file loading. Original measured I/Q
samples remain unchanged. Capacity estimates from modulation profiles describe
ideal useful-symbol gross rate, not observed application throughput.

## Native desktop behavior

`apps/viewer` owns bounded file reads, capture validation, measurement-specific
chart queries and full-resolution export. `apps/qt/src/backend.rs` manages native
application state and queues worker results onto the Qt thread through CXX-Qt.
One operation runs while the backend is busy; a destroyed Qt object rejects queued
results. Opening a capture replaces state after successful validation.
General cancellation/progress infrastructure remains planned.

The bridge exposes small metadata/status strings and Rust-prepared chart data.
Some bridge payloads use JSON strings as presentation DTOs; those are distinct
from the complete measurement export and do not replace typed parser objects.
Charts request ranges or decimated data rather than moving the original binary
file into QML. Full-resolution exports bypass viewport selection and filters.

The shell supports local file open and drop, System/Light/Dark appearance,
measurement-specific controls and chart interactions. Supported views are RxMER,
spectrum, channel estimation, histogram, FEC summary, modulation profile,
constellation, and current/last-update upstream pre-EQ. See the
[measurement guide](../docs/ui/measurements.md) for current controls and screenshots.

## Format support and evidence

The registry recognizes the following supported 1.0 header families. Recognition,
payload decoding and having a desktop view are separate capabilities.

| File tag | Measurement | Current boundary |
| --- | --- | --- |
| PNN1 | Downstream symbol capture | Header-only stub |
| PNN2 | Downstream channel estimate | Decoder and desktop view |
| PNN3 | Downstream constellation display | Decoder and desktop view |
| PNN4 | Downstream RxMER | Decoder and desktop view |
| PNN5 | Downstream histogram | Decoder and desktop view |
| PNN6 | Current upstream pre-EQ | Decoder and desktop view; s2.13 |
| PNN7 | Last upstream pre-EQ update | Decoder and desktop view; s1.14 |
| PNN8 | Downstream FEC summary | Decoder and desktop view |
| PNN9 | Spectrum analysis | Decoder and desktop view |
| PNN10 | Downstream modulation profile | Decoder and desktop view |
| LLD01 | Upstream latency summary | Decoder, synthetic tests only; no desktop view |

Layouts are traced to authorized DOCSIS 3.1 I27 and 4.0 I13 OSSI text extracts,
with separate applicability and version records. Clear text evidence is allowed;
ambiguous layouts require the original PDF. Neither rendered-PDF verification,
latest-issue verification nor blanket DOCSIS compliance is implied. Preserve
[specification evidence](specs/measurement-formats.md), field provenance, hashes
and coverage under `specs/`; do not move these local paths. PyPNM is a read-only,
pinned implementation reference. Real fixtures, independent numeric checks and
malformed-input tests complement specification evidence.

## Build, validation and delivery

Rust 1.85.1, Qt 6.8.3 and CXX-Qt 0.7.3 are pinned by the current setup. Local
setup uses ignored `local/` dependencies; Cargo manifests and lockfiles are
tracked. Use [the development guide](development-guide.md) for commands rather
than maintaining another command inventory here.

The preserved full CI mode shares CodeQL/code checks followed by native workspace,
CLI and Qt checks on Ubuntu 22.04/24.04/26.04, Windows x64, and macOS arm64/x64.
QML presentation checks run before expensive native compilation, with explicit
text/JUnit/process reports retained even on failure. An isolated qml-test action
runs the complete QML suite without recompiling Rust.
Caches reduce repeated SDK/dependency work without skipping builds or tests.
Windows jobs pin Cargo's absolute MSVC linker before Cargo steps so Git Bash's
unrelated link.exe cannot shadow it. Required checks reject failures and canceled
or skipped jobs. Configured platforms are not proof of a successful hosted run.

`VERSION` is the source of truth. The combined Git patch/minor/major helpers
synchronize Cargo metadata, validate the candidate, commit version files, create
an annotated tag and atomically push the branch and selected tag when invoked.
A tag matching VERSION and master ancestry gates native packaging and installed
lifecycle checks. Ubuntu uses a 22.04-built package tested on all three Ubuntu
versions; Windows and both macOS architectures use native packages. A complete,
verified artifact set produces a draft release with install instructions and
checksums. Public publication remains explicit. Each primary distributable must
fit the 50,000,000-byte limit; unmeasured size/runtime results remain unverified.
See [CI](../docs/development/ci.md), [packaging](../docs/release/packaging.md) and
[versioning](../docs/release/versioning.md).

## Future work and how this document evolves

Outstanding capabilities include existing-file retrieval, compatible multi-capture
aggregation, broader storage/history, raw-byte desktop inspection and generalized
job cancellation/progress. Their requirements do not imply they are implemented.
Symbol payload decoding needs evidence and implementation; latency needs a real
capture and independent validation before stronger support claims.

Use the [checklist](checklist.md) to distinguish completed foundations from these
gaps. New work gets a focused note under `features/<name>/` or `delivery/<name>/`.
Update this narrative when ownership or data flow changes; keep supporting notes
for sources, decisions, tests and open questions. Do not append another competing
architecture or retain obsolete frameworks in the current design.

## Application release updates

The desktop owns an independent Rust update service and CXX-Qt controller.
A quiet bounded startup check and About/manual retries share one state; a green
Update chip appears only for a newer published stable release. No published
release is a normal state. Parser libraries and CLI stay free of update networking.
Initial delivery opens release notes/downloads only; installer handoff remains
future work. See [the design](features/application-updates/design.md).

## Temporary Ubuntu-only tag delivery

Automatic native matrices are paused by explicit user request. Master/PR CI
keeps CodeQL/static checks; tag pushes build and lifecycle-test Ubuntu 22.04
DEBs only through ubuntu-deb-temp.yml. A dependent job verifies the artifacts
and creates an explicitly Ubuntu-only draft release, without public publication; upgrade validation needs two successful package versions. Full
matrices and draft-release gates remain manual-only. See
[the temporary design](delivery/ubuntu-deb-temp/design.md).

## Viewer source ownership

The viewer crate groups capture ownership/diagnostics/shared chart code under
capture/, adapters under measurements/<name>/, and HTTP release discovery under
updates/release.rs. lib.rs is only module wiring plus established capture-type
convenience exports. New implementations use a relevant responsibility folder.
See [the organization record](features/viewer-organization/design.md) and the
viewer-module-organization skill.

## Ubuntu in-app updates and automatic publication (2026-11-04)

See [implementation design](features/ubuntu-in-app-update/design.md).
Rust services under `apps/viewer/src/updates/ubuntu/` own metadata, downloads,
root-staged verification and apt. Qt exposes progress and download cancellation.
After successful installation, About schedules automatic restart even if hidden,
waiting for the capture backend to become idle. Rust launches the new installed
executable and marks restarting; only then QML requests normal Qt application
quit. On launch failure the old viewer remains and exposes a retry button. No
restart follows install errors or cancellation. Capture files are not modified.
See [handoff design](features/update-auto-restart/design.md).
User authorized automatic publication after existing checks and remote-byte
verification; the temporary Ubuntu-only scope remains. No publication occurred
from this local work. Hosted upgrade/Polkit confirmation remains pending.


## Multi-OS installer delivery (2026-11-04)

User selected installers and automatic multi-OS releases first; Windows/macOS
in-app installers and MSP patches remain deferred. See
[release design](features/multi-os-releases/design.md). One tag workflow requires
CodeQL/static, six native Rust/Qt test jobs, package generation and native MSI/DMG
lifecycle tests in the same hosts, the same Ubuntu baseline installed on 22/24/26,
complete-set integrity/50 MB checks and verified publication. Windows x64 uses
WiX MSI, macOS arm64/x64 use native sliced DMGs. No duplicate automatic Ubuntu-only
workflow. Branch CI stays lean; full native matrix is manual or tag-required.
Windows native Open/Save stays enabled and qwindows.dll is required; Windows 11
security/Explorer UI testing remains distinct from Server 2022 CI. Ubuntu docs
lead with manual downloads/APT; per-OS release links follow OSCAR-UI's layout.
Local Linux tests/builds cannot certify native Windows/macOS installers.

## Installer branding and examples (2026-11-05)

See [feature design](features/installer-branding-examples/design.md). Windows uses
the existing navy/teal branding in its ICO, WiX artwork and shell entries, with
an unchecked pre-install desktop shortcut choice. macOS bundles the ICNS and
uses a user-created Finder desktop alias. `scripts/release/samples.py` owns the
approved nine-capture distribution allowlist and credits/provenance. Viewer
packages include those examples; CLI-only archives do not. Rust
`apps/viewer/src/resources/` locates executable-relative assets; Qt exposes the
initial Open folder, with Home fallback for unpackaged builds. Installed smoke
uses packaged captures and checks that folder. Exports remain user-selected.

The first full hosted matrix and all native/Ubuntu lifecycle gates passed in
v0.2.2, followed by successful publication-only retry. This new icon/shortcut/
example package revision still needs its own native hosted validation.

## Release build latency

See [latency design](features/release-latency/design.md). Packaged Ubuntu 22.04
uses a separate call to the shared native workflow. Its three installed DEB
checks start after its native job, concurrently with the other five native
hosts. Required checks covers both calls; final platform selection verifies each
Ubuntu native/lifecycle result. Both Mac hosts and Linux use validated ccache
compiler wrappers with bounded cross-tag native artifacts. No tests are removed;
new scheduling and cache benefits need evidence from a future tagged run.

## Explicit button appearance

[Windows contrast design](features/windows-button-contrast/design.md) records
v0.2.7 screenshot evidence that Fusion/palette bindings alone left pale buttons
in dark mode. Shared ThemeButton paints text/background on Basic.Button for
About actions and Open capture, including highlighted/disabled colors. The title
bar uses the project name. About keeps identity/version and update actions/status;
verbose description/license/acknowledgment and update-instruction text is removed.
Required distribution notices remain shipped and native file dialogs stay native.

## Estimated constellation MER

[MER design](features/constellation-mer/design.md) records source representation
and limits. Core analysis uses all original s2.13 samples and normalized table
symbols to calculate decision-directed MER/power sums and explicit statuses.
Parser JSON and CLI/desktop exports share the result. The viewport carries that
small result independently of bounded point sampling/zoom. A QML overlay paints
MER and RMS EVM in the plotting area's lower-right corner without input handlers
or layout changes. This is not modem per-subcarrier RxMER; wrong hard decisions
can make the nearest-symbol estimate optimistic.

The MER / EVM toggle hides/shows that lower-right badge without changing Rust
analysis. MER uses one decimal dB and RMS EVM uses two decimal percent; the
shortened MER label retains the documented decision-directed interpretation.

## Spectrum window averaging

[Spectrum design](features/spectrum-window-average/design.md) records approved
linear-power N-point averaging and reflected boundaries. Shared Rust DSP owns
antilog/mean/log conversion; the spectrum view computes over all source bins
before zoom and bounds raw/red traces to the shared point budget. A typed view
retains N across zoom. Qt WindowAvg validates a positive integer; Show average
is disabled until generated and only toggles visibility. PNG guide updates use
actual native Qt captures for Spectrum and the current constellation MER/EVM.

## Spectrum range integration and tabs

See features/spectrum-range-power/design.md and the tracked technical document
../docs/development/spectrum-power.md. Rust integrates original bins into dBmV
using ENBW and fractional overlap. Frequency tabs retain bounded presentation
state over one shared capture; Qt handles selection, dialog and tab presentation.

## Coefficient I/Q display modes

DS channel estimation and both US pre-EQ identities share IqDensity viewport
data: Rust bins all valid coefficients into a 32-by-32 grid and provides up to
1024 evenly selected original valid I/Q coordinates, including endpoints.
Qt defaults to Dots and offers Density with blue sparse/red dense cells and
a relative-count legend. Same symmetric axes, no normalization or fake cell-center
points. Original exports/CLI remain full resolution and unchanged.

## RxMER range bit-loading analysis

Implementation and source evidence: [range bit-loading plan](features/rxmer-bit-loading/plan.md).
The native right-click popup for the current visible RxMER range, a per-carrier
bits/symbol trace and a uniform-modulation line limited by the weakest measured
carrier. Shared Rust analysis owns models, math, full-resolution JSON and CLI;
QML renders bounded results. Distinguish the pinned WebUI threshold heuristic
from the ideal Shannon bound and actual configured/validated DOCSIS profiles.
Preserve unknown carrier roles, missing measurements and raw capture export.

The RxMER popup also includes a large estimated gross throughput chip
and uniform-modulation scenario grid. Reuse Rust's useful_symbol_rate with
N × uniform bits × spacing. Mark assumed data-carrier roles and exclude coding,
CP, pilot and MAC overhead from the gross estimate. Initial analysis cap is
8192-QAM / 13 bits by user choice, not the DOCSIS 3.1 maximum. Keep OSSI candidate
MER defaults distinct from the WebUI heuristic and ideal Shannon model.

Implementation: core `common/signal_processing/bit_loading` owns policies;
`pnm/analysis/rxmer` owns calculations/JSON. CLI `analysis/` and viewer
`measurements/rxmer` share it. Qt `backend/rxmer` owns snapshot generations,
worker completion and no-clobber export; QML renders bounded representative
points with explicit gap markers. Main capture bytes remain shared by Arc.

Measurement guides and their dark/light screenshots now live together under
`docs/ui/measurements/<file-type>/`; the root README table links each guide.

RxMER popup is now named Modulation & Capacity. Its initial policy is OSSI
candidate defaults by user choice, covering lower QAM orders for full capture.
CLI preserves its existing WebUI default; explicit --model ossi_candidate_defaults
selects identical Rust calculations. A below-model result remains valid and
gets a prominent completion explanation; no thresholds or missing values are invented.

## US Pre-EQ correction prediction and delta

See [comparison plan](features/us-pre-eq-correction/plan.md). Current PNN6 is the
baseline; attach a compatible, strictly later PNN7 in the left gutter. Require
user-selected Adjust/Set because it is absent from the PNM file. Core Rust
computes predicted coefficients (multiply/replace), then predicted-minus-original
delta and defined magnitude/delay changes. Bounded native Qt presentation and
full-resolution JSON/CLI share that analysis. Timestamp ordering is viewer
policy and does not establish actual update sequence or application status.
Status: implemented after subsequent user approval; see the current component
map and validation notes in the linked feature plan.

Pre-EQ comparison presentation proposal: default original/predicted magnitude
overlay with shaded separation and optional zero-referenced delta view. Shading
shows relative gain change; a separate Rust coefficient-power sum ratio may
provide an equal-input-power estimate. Never integrate the dB shaded area and
label it measured RF power. Use joint sampling and preserve gaps for both traces.

Lab-pair Pre-EQ planning proof distinguishes raw coefficient gain from flatness.
Proposed optional Level-aligned display subtracts each curve’s Rust-calculated
mean-coefficient-power reference; export preserves raw prediction/delta and
explicit alignment metadata. This is presentation, not claimed CM normalization.
See us-pre-eq-correction/plan.md for selected-pair results and reference shifts.

Pre-EQ comparison now implements mandatory CM/CMTS MAC and exact header/grid
precheck, strict newer-only policy, explicit Adjust/Set, raw and level-aligned
paired plots plus delta, group delay/IQ, full JSON export and shared CLI.
Source snapshots remain Rust-owned, with generation/capture-identity stale-job
rejection. Global drop routing consumes an attachment-zone drop exactly once.

## RxMER Playback

See [feature architecture](features/rxmer-playback/architecture.md). Reuse the
header-ordered collection for RxMER → Playback and clickable epoch leaves.
Rust owns single-frame results, full-resolution analysis and bounded plots;
QML owns cadence/transport. Keep source zoom stable across frames.

## Default workspace navigation

Start with the left gutter open; retain the transient hide/show toggle.
See [workspace navigation](features/workspace-navigation/architecture.md).

## Windows About uninstall shortcut

See [Windows About uninstall design](features/windows-about-uninstall/architecture.md).

## Example hygiene and issue reporting

- [Demo MAC hygiene](features/demo-mac-hygiene/architecture.md): sequential aliases,
  binary/archive/metadata rewriting and the shared read-only push/CI gate.
- [Report issue](features/report-issue/architecture.md): Rust-built, allowlisted
  GitHub issue draft opened from About for user review.

- [Installer demo archives](features/installer-demo-archives/architecture.md):
  expanded sources → hygiene → deterministic ZIPs → native payload.


## Analysis workspace navigation

The [spectrum collection design](features/spectrum-collections/plan.md) reserves
Single Capture for individual PNM files. Left-gutter workflows are RxMER
(Min-Avg-Max, Playback), Spectrum Analyzer (Min-Avg-Max, Playback), and US Pre-EQ
(Compare). Collections use header metadata, with Spectrum grouping by exact
capture settings and then ascending epoch. No private SNMP payload format is
supported. The independent pre-EQ workflow provides original/update selectors
without requiring a preloaded single file. All scientific calculations and full
exports remain Rust-owned. Source-only demos pass hygiene before ZIP generation.

RAVEN identity migration: see docs/development/rebranding.md and development/raven-rebrand/assessment.md. Public APIs and scientific algorithms are preserved; native installer lifecycle evidence remains platform-specific.

## Optional MERLIN FEC adapter

RAVEN owns `apps/viewer/src/simulation/fec/` behind `viewer/merlin-fec`.
It calls a revision-pinned MERLIN public Rust API with existing core-parser JSON
and retained original binary sources. MERLIN alone owns all channel/FEC/DSP.
Preparation and explicit cancellable worker execution are separate. Current
Qt builds do not enable this optional dependency or expose controls yet.
See [tracked adapter design](../docs/development/merlin-fec.md).

## OFDM Profile Performance

- [x] Independent left-gutter workspace and native input selection.
- [x] Required modulation profile/RxMER and optional CH-EST with MCE.
- [x] Rust preflight, profile IDs, explicit capture-time tolerance.
- [x] Bounded dB overlay, PLC shading, zoom, worker-owned FEC and cancellation.
- [x] Scoped compact FEC/LDPC results and user/design documentation.
- [ ] Hosted Windows/macOS runtime and installer-size evidence for this feature.

See docs/development/ofdm-profile-performance.md for maintained design and validation.

OFDM Profile Performance now uses simulation/fec/batch.rs for profile selection,
independent preflight and sequential tests. QML checkbox state is validated in
Rust; each selected profile has independent scoped FEC/LDPC counters.


## AI Assistance setup groundwork

The optional OFDM AI extension currently has offline, session-only setup controls.
Rust owns bounded provider/model/key state; Qt presents one popup via the top-bar
chip and Settings → System → AI. No capture data or requests leave this module.
See [component design](../docs/development/ai-assistance.md) and
[remaining protected analysis stages](features/ai-analysis/plan.md).


## Optional OFDM AI review

The first OpenAI path is implemented behind explicit configuration, preview and
approval. Native Rust builds strict evidence from MERLIN-owned counters/settings;
provider commentary is read-only and validated against approved metric IDs.
See [current design](../docs/development/ai-assistance.md) and the
[remaining stage plan](features/ai-analysis/plan.md). No AI dependency enters core
parsers or MERLIN. No live provider validation is implied.


## Demo AI slice — 2026-11-17

Add a credential-free local mode without changing the seven-stage plan or
scientific requirements. The independent Rust DemoRequest has no transport or
key; it validates the same evidence/references and marks reports/log/export as
simulated. No arbitrary question interpretation is claimed. The desktop's private
`--ai-demo` launch lock blocks live Analyze/Test operations even if QML flags are
changed. A normal-session checkbox invalidates approval before switching modes.

Coverage extends AI-T06/T11/T12/T14/T19/T21/T25: no-key flow, cross-mode approval
rejection, no implicit network/fallback, replay/cancel/stale protection, labels,
null token usage, mode lock and native both-theme report/log demonstration. No
existing provider credentials are read from Codex or external settings, and no
provider call or billable request is used in development checks. Normal GitHub
release checks remain separate from the AI lock. 

Local validation passed: 212 workspace Rust tests, 174 QML tests and six Qt adapter Rust tests; workspace and Qt Clippy with warnings denied; Bash syntax and ShellCheck; SW-QA hygiene. Native offscreen runs returned `AI_DEMO_OK` and `AI_PREVIEW_OK`. Demo report screenshots were reviewed in dark and light themes. No live AI provider request was made.


## ChatGPT browser access

See [the AI design](features/ai-analysis/architecture.md) and the tracked
[AI architecture](../docs/development/ai-assistance.md#chatgpt-browser-sign-in-architecture).
ChatGPT sign-in and Requests remain Rust-owned, with exact outbound approval.

## Complete Ubuntu desktop packaging

The desktop DEB bundles its own CLI/manual under `/opt/raven`; the optional
standalone CLI DEB owns the global command/manual independently. From 0.4.2,
Rust update plans download only the complete desktop DEB. Older releases retain
the verified pair, and legacy installed clients can still consume both published
assets. See [packaging design](features/ubuntu-complete-desktop/design.md).

## Multi-capture channel estimation

The DS Channel Estimation gutter exposes Multi Capture and Playback.
Playback selects individual captures by header time using the same Rust analysis;
the shared playback controls provide step, speed, pause and UTC capture time. The core channel-estimation
analysis owns complex-coefficient averaging and delay from mean phase; the viewer
collection owns bounded import/grouping/viewport selection, and an independent Qt
backend owns generation-guarded workers and create-new export. No PLC shading or
new live AI route is added. Shared MeasurementChart provides source zoom/reset and
trace controls. See [feature design](features/multi-channel-estimation/design.md)
and the tracked developer/user documentation for math and examples.

## Native build reuse and DMG reliability

Qt build resource tracking filters empty paths from the pinned resource helper,
tracks actual branding inputs and links the resource initializer before QML.
The Qt gate retains all checks and requires a fresh artifact on an unchanged
offline build. Native DMG creation retries only transient Resource busy errors
with fresh temporary images. See
[design](features/native-build-reliability/design.md).

## CMTS upstream OFDMA RxMER

Keep CCAP PNN105 major2 separate from CM downstream PNN4. Extend the existing
PnmHeader/FileDescriptor/DecodedPnm path, immutable borrowed upstream metadata
and a core descriptive-statistics owner. Shared Capture/MeasurementChart and
local report rendering serve single captures. Optional standalone PyO3 bindings
depend only on core; Python is not a native desktop prerequisite.
See [design](features/cmts-upstream-rxmer/design.md).

## Guarded manual disk cleanup

`tools/maintenance/disk_cleanup.py` owns explicit-scope Linux cache previews and
opt-in removal; `skills/disk-cleanup/SKILL.md` supplies agent guidance. The existing
`rust_clean.py` remains the automatic 95% build guard and Cargo-clean owner.
The manual tool is independent of parsers, Qt, setup and other checkouts. It
preserves source/Git state, profile-root executables, toolchains and recognized
deliverables/evidence, checks active use and Cargo locks, and records skips and
partial failures. See [design](features/disk-cleanup/design.md),
[requirement](requirements.md#req-maint-clean-01) and
[task](checklist.md#maint-clean-01).

## Development checkout environment

`tools/development/project_environment.py` owns RAVEN_PROJECT_ROOT exports and
managed Bash blocks; install.sh routes environment-only requests. Post-success
development registration preserves all unrelated startup content with backups.
See [design](features/project-environment/design.md).
<!-- /ARC-HISTORY -->

</details>

<a id="arc-arch-core"></a>
## ARCH-CORE — Capture and API ownership

Status: Active
Owner: Core pnm owns content routing, composed headers, safe borrowed typed parsing, checked arithmetic and canonical serialization. CLI and optional Python are adapters; Qt/HTTP/application crates MUST NOT become core dependencies.
Code: [crates/core/src/pnm/parser](../crates/core/src/pnm/parser), [crates/cli/src](../crates/cli/src), [bindings/python/src](../bindings/python/src)
Requirements: [REQ-PRODUCT-01](requirements.md#arc-req-product-01), [REQ-OFFLINE-01](requirements.md#arc-req-offline-01), [REQ-PARSING-01](requirements.md#arc-req-parsing-01), [REQ-DATA-01](requirements.md#arc-req-data-01), [REQ-OUTPUT-01](requirements.md#arc-req-output-01)
Changes: 2026-12-02 — Enroll the existing owner in the original canonical record; preserve all pre-ARC text above.

<a id="arc-arch-scientific"></a>
## ARCH-SCIENTIFIC — Scientific and DOCSIS interpretation

Status: Active
Owner: Existing Rust DSP/measurement-analysis owners retain all math and source interpretation. No duplicate parser, numerical API, UI reconstruction or unsupported DOCSIS assumption is introduced by governance.
Code: [crates/core/src/pnm/analysis](../crates/core/src/pnm/analysis), [crates/core/src/common/signal_processing](../crates/core/src/common/signal_processing)
Requirements: [REQ-SCIENCE-01](requirements.md#arc-req-science-01), [REQ-EVIDENCE-01](requirements.md#arc-req-evidence-01), [USMER-01](requirements.md#arc-usmer-01), [USMER-02](requirements.md#arc-usmer-02), [USMER-03](requirements.md#arc-usmer-03), [USMER-04](requirements.md#arc-usmer-04), [USMER-05](requirements.md#arc-usmer-05), [USMER-06](requirements.md#arc-usmer-06)
Changes: 2026-12-02 — Enroll the existing owner in the original canonical record; preserve all pre-ARC text above.

<a id="arc-arch-desktop"></a>
## ARCH-DESKTOP — Native visualization

Status: Active
Owner: apps/viewer owns capture state, imports/exports and chart queries; apps/qt owns the native bridge/QML presentation. Preserve native dialogs, bounded source-based charts, provenance and offline viewing.
Code: [apps/viewer/src](../apps/viewer/src), [apps/qt](../apps/qt)
Requirements: [REQ-DESKTOP-01](requirements.md#arc-req-desktop-01)
Changes: 2026-12-02 — Enroll the existing owner in the original canonical record; preserve all pre-ARC text above.

<a id="arc-arch-ai"></a>
## ARCH-AI — Optional read-only AI

Status: Active
Owner: Rust owns provider configuration, native vault/session boundaries, bounded evidence and exact outbound approval; AI is optional/read-only and cannot replace MERLIN/Rust numerical owners. Existing staged delivery remains subordinate technical planning.
Code: [apps/viewer/src/ai](../apps/viewer/src/ai), [apps/viewer/src/reports](../apps/viewer/src/reports)
Requirements: [AI-01](requirements.md#arc-ai-01), [AI-02](requirements.md#arc-ai-02), [AI-03](requirements.md#arc-ai-03), [AI-04](requirements.md#arc-ai-04), [AI-05](requirements.md#arc-ai-05), [AI-06](requirements.md#arc-ai-06), [AI-07](requirements.md#arc-ai-07), [AI-08](requirements.md#arc-ai-08), [AI-09](requirements.md#arc-ai-09), [AI-10](requirements.md#arc-ai-10), [AI-11](requirements.md#arc-ai-11), [AI-12](requirements.md#arc-ai-12), [AI-13](requirements.md#arc-ai-13), [AI-14](requirements.md#arc-ai-14), [AI-15](requirements.md#arc-ai-15), [AI-16](requirements.md#arc-ai-16), [AI-17](requirements.md#arc-ai-17), [AI-18](requirements.md#arc-ai-18), [AI-19](requirements.md#arc-ai-19), [AI-20](requirements.md#arc-ai-20), [AI-21](requirements.md#arc-ai-21), [AI-22](requirements.md#arc-ai-22), [AI-23](requirements.md#arc-ai-23), [AI-24](requirements.md#arc-ai-24), [AI-25](requirements.md#arc-ai-25), [AI-27](requirements.md#arc-ai-27), [AI-28](requirements.md#arc-ai-28), [AI-29](requirements.md#arc-ai-29), [AI-26](requirements.md#arc-ai-26)
Changes: 2026-12-02 — Enroll the existing owner in the original canonical record; preserve all pre-ARC text above.

<a id="arc-arch-delivery"></a>
## ARCH-DELIVERY — Native delivery and lifecycle

Status: Active
Owner: Existing version/Git/CI/packaging owners retain multi-OS checks, independent CLI, complete desktop, 75,000,000-byte budget and publication/immutability guards. Historical Ubuntu-only, separate-CLI and draft-first rules are superseded where noted. Product versions below 1.0.0 are development; 1.0.0 onward are stable. The maturity policy is documented separately from GitHub release/prerelease state. The existing gate delegates to focused change/documentation/execution owners under tools/validation: approved allowlisted documentation can omit application compilation; unknown/source and releases remain full. One Cargo lane can overlap temporary-fixture tooling checks, followed by Qt rendering after both join. Git retains exact-ref/input stability. Native package jobs validate their release-profile normal UI; no scientific, workspace, cache-budget or publication boundary changes. The shared desktop demo catalog owns the OFDMA IUC Performance input set and verifies installed bytes against the reviewed manifest. The Ubuntu code-check job installs the repository-pinned Rust components in a fresh runner directory. Branch desktop preflight waits for code checks and can overlap CodeQL. Required checks joins both before release. Rust, Python and Actions each upload an independent CodeQL report. The stable CodeQL job joins those scans for branch protection and package eligibility. The root [platform policy](../platform-support.json) sets environment admission, ABI and baseline packaging. Native acceptance remains per artifact. Native manifests, the Qt SDK resolver and the full validation gate own the selected toolchains and their checks. The wheel and all three Cargo graphs follow the reviewed [dependency alignment](../docs/development/features/dependency-version-alignment/design.md); the PNM serializer must agree across consumers. The [selected Rust compiler](../rust-toolchain.toml) also owns the first-party MSRV. The [toolchain check](../tools/validation/toolchain.py) compares all Cargo graphs against it.
Code: [local validation owners](../tools/validation), [Git push](../tools/git/git-push.sh), [Qt owner](../scripts/qt-sdk.py), [tools/release](../tools/release), [scripts/release](../scripts/release), [.github/workflows](../.github/workflows)
Requirements: [REQ-PLATFORMS-01](requirements.md#arc-req-platforms-01), [REQ-PACKAGING-01](requirements.md#arc-req-packaging-01), [REQ-SIZE-01](requirements.md#arc-req-size-01), [REQ-LICENSING-01](requirements.md#arc-req-licensing-01), [REQ-RELEASE-01](requirements.md#arc-req-release-01), [REQ-SIZE-LEGACY](requirements.md#arc-req-size-legacy), [REQ-PACKAGING-LEGACY](requirements.md#arc-req-packaging-legacy), [REQ-RELEASE-LEGACY](requirements.md#arc-req-release-legacy), [REQ-VALIDATION-PERF-01](requirements.md#arc-req-validation-perf-01), [REQ-RELEASE-MSG-01](requirements.md#arc-req-release-msg-01)
Changes: 2026-12-02 — Enroll the existing owner in the original canonical record; preserve all pre-ARC text above. 2026-12-04 — Record the user-confirmed development/stable maturity boundary before the v0.7.0 minor release. 2026-12-04 — Prepare candidate v0.7.0; publication/installed acceptance is not asserted. 2026-12-04 — Prepare candidate v0.7.1; publication/installed acceptance is not asserted. 2026-12-04 — Record a proposed validation-performance plan under existing gate/cache owners; docs-only eligibility and scheduling changes remain unimplemented pending approval. 2026-12-04 — Implement the approved validation-performance plan; accept source-bound evidence only after focused and full local checks pass. 2026-12-04 — Accept the implemented local routes, matched numerical profiles, immutable-baseline/input checks and bounded joined execution after full local validation; retain hosted timing and native package acceptance as unexecuted release gates. 2026-12-04 — Reproduce the push-only test failure: the exported real-checkout baseline leaked into disposable Git fixtures. Isolate only fixture validation inputs and add a nested test under the real push environment; retain production baseline and full-release guards. 2026-12-04 — Accept the push-environment fixture fix after reproducing the original failure, passing 22 focused and 57 CI cases with the outer baseline exported, and passing the full gate (275 Rust, 204 QML, all helpers) in 69.97 s. Production selectors and native acceptance boundaries remain unchanged. 2026-12-04 — Adopt the user-reviewed PDE release-message convention through the existing RAVEN helper: exact uppercase product/tag subject, populated body and final executed-tests line. Verify before new tags; preserve branch-only commits, legacy recovery and immutable published history. 2026-12-04 — Accept exact generated message/tag identity, hook modification rejection, new/legacy prepared-header recovery and unchanged existing-tag retries in 26 local release transactions; 32 Git, 62 CI, 275 Rust and 204 QML cases pass. No actual version bump or release; supply reviewed commit/master commands. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified. 2026-12-06 — Prepare candidate v0.7.2; publication/installed acceptance is not asserted. 2026-12-06 — Prepare candidate v0.8.0; publication/installed acceptance is not asserted. 2026-12-06 — Record the missing v0.8.0 MSI demo and its shared desktop packaging owner. 2026-12-06 — Prepare candidate v0.8.1; publication/installed acceptance is not asserted. 2026-12-06 — Isolate hosted Rust setup and allow independent branch preflight to overlap security analysis. 2026-12-07 — Adopt the RAVEN platform lifecycle for installers, tooling and release eligibility. 2026-12-07 — Prepare candidate v0.8.2; publication/installed acceptance is not asserted. 2026-12-07 — Prepare candidate v0.8.3; publication/installed acceptance is not asserted. 2026-12-07 — Exercise the desktop QML suite on Windows as well as both macOS architectures before tagging. 2026-12-07 — Establish toolchain selection, reproducible provisioning and explicit modernization review under native delivery. Select Rust 1.100.1 for builds and 1.100.0 for the shared compiler floor. 2026-12-07 — Prepare candidate v0.8.4; publication/installed acceptance is not asserted. 2026-12-07 — Prepare candidate v0.8.5; publication/installed acceptance is not asserted. 2026-12-07 — Preserve native compiler diagnostics and child exit status on Windows consoles. 2026-12-07 — Prepare candidate v0.8.6; publication/installed acceptance is not asserted. 2026-12-08 — Review pre-v1 dependency alignment against pinned MERLIN and canonical JSON. 2026-12-08 — Prepare candidate v0.8.7; publication/installed acceptance is not asserted. 2026-12-08 — Separate the three CodeQL reports and retain the aggregate check consumed by release eligibility. 2026-12-08 — Prepare candidate v0.8.8; publication/installed acceptance is not asserted. 2026-12-08 — Tie the first-party compiler floor to the selected patch across all three Cargo graphs. 2026-12-18 — Keep Ubuntu 22.04 retired by default and scope the development exception to the approved VM. Preserve package and release baselines. 2026-12-19 — Prepare candidate v0.9.0; publication/installed acceptance is not asserted. 2026-12-19 — Repair candidate evidence after the v0.9.0 version changes invalidated Cargo fingerprints. Preserve the original full release gate. 2026-12-19 — Keep native compiler caching optional. Bound binary-only setup and select ordinary compilers before mandatory builds if the cache is unavailable. 2026-12-20 — Record pre-release checks on fdef745 without changing the version. Require platform installation evidence before stable acceptance. 2026-12-20 — Prepare candidate v1.0.0; publication/installed acceptance is not asserted. 2026-12-21 — Prepare candidate v1.0.1; publication/installed acceptance is not asserted. 2026-12-23 — Prepare candidate v1.0.2; publication/installed acceptance is not asserted. 2026-12-23 — Prefer the pinned Rust LLD for native Linux Qt builds missing system LLD. Preserve explicit linker choices and unrelated Cargo targets. 2026-12-24 — Prepare candidate v1.0.3; publication/installed acceptance is not asserted. 2026-12-24 — Prepare candidate v1.0.4; publication/installed acceptance is not asserted.


<a id="arc-arch-maint"></a>
## ARCH-MAINT — Guarded manual maintenance

Status: Active
Owner: tools/maintenance/disk_cleanup.py owns explicit manual cache preview/removal. rust_clean.py remains the existing automatic Cargo owner; neither policy gains another implementation or cross-repository dependency.
Code: [tools/maintenance/disk_cleanup.py](../tools/maintenance/disk_cleanup.py)
Requirements: [REQ-MAINT-CLEAN-01](requirements.md#arc-req-maint-clean-01)
Changes: 2026-12-02 — Enroll the existing owner in the original canonical record; preserve all pre-ARC text above. 2026-12-04 — Keep fail-closed process inspection unchanged; isolate cleanup acceptance tests from unrelated protected runner processes.


<a id="arc-arch-dev-env"></a>
## ARCH-DEV-ENV — Development checkout root

Status: Active
Owner: tools/development/project_environment.py owns nonsecret RAVEN_PROJECT_ROOT registration and safe managed Bash blocks; installer orchestration delegates to it and user command examples consume the loaded root. The maintained common-command guide gathers existing Qt, Cargo, cleanup and Git owners without adding wrappers; VM launches reuse the current desktop session through qt-desktop.sh.
Code: [tools/development/project_environment.py](../tools/development/project_environment.py), [install.sh](../install.sh), [common command reference](../docs/development/common-command.md)
Requirements: [REQ-DEV-ENV-01](requirements.md#arc-req-dev-env-01)
Changes: 2026-12-02 — Enroll the existing owner in the original canonical record; preserve all pre-ARC text above. 2026-12-04 — Expand the existing command reference into common-command.md with guarded cleanup and VS Code VM launch instructions; retain commands.md as a forwarding page. 2026-12-04 — Revalidate the command guide after approved performance changes: 124 links, 21 Bash/ShellCheck examples and seven read-only help probes pass; retain original registration/display evidence. 2026-12-04 — Accept DOCS-01 documentation fingerprint revalidation after 62 CI tests (including 23 ARC and five docs cases), 36 skill paths, current command-guide links/examples and seven help probes; preserve earlier evidence and unchanged implementation. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified.


<a id="arc-arch-arc"></a>
## ARCH-ARC — Original Markdown governance

Status: Active
Owner: The three original development/*.md records are the sole ARC. The lead alone edits canonical acceptance, specialists report IDs/paths/tests/evidence/dispositions, and tools/development/arc.py validates those same Markdown records and Git history without a tracking database or another checkout. Feature owners account for their incremental resource use from planning through release. Runtime and dependency ownership stays with each implementation. Requirements own approved limits and the canonical checklist owns acceptance. The feature owner keeps one current checkpoint in its existing design. Git preserves approved changes and the original checklist owns acceptance.
Code: [tools/development/arc.py](../tools/development/arc.py), [skills/raven-development/SKILL.md](../skills/raven-development/SKILL.md), [history format](../tools/development/evidence_history.py)
Requirements: [REQ-ARC-01](requirements.md#arc-req-arc-01), [REQ-ARC-02](requirements.md#arc-req-arc-02), [REQ-ARC-03](requirements.md#arc-req-arc-03), [REQ-ARC-HISTORY-01](requirements.md#arc-req-arc-history-01), [REQ-FOOTPRINT-01](requirements.md#arc-req-footprint-01), [REQ-ARC-04](requirements.md#arc-req-arc-04)
Changes: 2026-12-02 — Enroll the existing owner in the original canonical record; preserve all pre-ARC text above. 2026-12-04 — Revalidate the developer-index documentation fingerprint after adding the common-command reference, 124 local-link checks and 23 passing ARC regressions; governance implementation is unchanged. 2026-12-04 — Revalidate changed mandatory gate/release wiring with 56 CI, 30 Git, 62 release and 92 script regressions plus the passing full Rust/QML gate; refresh only tested fingerprints and retain historical evidence. 2026-12-04 — Accept DOCS-01 documentation fingerprint revalidation after 62 CI tests (including 23 ARC and five docs cases), 36 skill paths, current command-guide links/examples and seven help probes; preserve earlier evidence and unchanged implementation. 2026-12-04 — Reaccept affected source fingerprints after 32 Git, 62 CI, 275 Rust and 204 QML cases plus full local validation of the newly authorized release-message change; retain the verified d929d2a documentation commit and unchanged protected evidence. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified. 2026-12-07 — Adopt current RAVEN naming and retain upstream attribution and historical identities. 2026-12-16 — Assign footprint ownership and candidate reconciliation to the existing ARC. 2026-12-17 — Connect bounded execution and recovery to the existing feature owner and validation gates. 2026-12-17 — Link the preserved incremental-development input through the historical index; retain feature and acceptance ownership. 2026-12-24 — Verify recoverable historical batches separately from current task acceptance. 2026-12-24 — Consolidate historical receipts with lossless source sharing and independent Git verification.


<a id="arc-arch-merlin-ds"></a>
## ARCH-MERLIN-DS — Downstream simulation integration

Status: Active
Owner: RAVEN owns binary decoding, measurement provenance, user configuration, Qt workers and presentation. MERLIN owns downstream PHY, FEC, channel/receiver science and scoped outcomes through its public downstream API. The historical review remains preserved. The v0.9.0 integration retains merlin::downstream for configuration, execution and reporting, with default features disabled. The single merlin-geometry alias references the identical transitive docsis-ofdm-fec package for its existing public protected PLC-neighborhood method only; it adds no engine copy or upstream PHY. Do not duplicate geometry or parsing. Supporting review/migration artifacts do not replace this ARC. Admit MERLIN upgrades through both Cargo graphs, preserving the local PNM owner and comparing the same scientific inputs through independent and viewer calls.
Code: [existing adapter](../apps/viewer/src/simulation/fec), [Qt worker](../apps/qt/src/profile_performance.rs), [review](../docs/development/merlin-downstream-review)
Requirements: [REQ-MERLIN-DS-01](requirements.md#arc-req-merlin-ds-01), [REQ-MERLIN-DS-02](requirements.md#arc-req-merlin-ds-02), [REQ-MERLIN-DS-03](requirements.md#arc-req-merlin-ds-03), [REQ-MERLIN-DS-04](requirements.md#arc-req-merlin-ds-04)
Changes: 2026-12-02 — Enroll the existing downstream integration for a read-only MERLIN API assessment; preserve the production pin and require a separate migration decision. 2026-12-02 — Record HYBRID disposition: retain the public directional evaluation workflow; request owner-projected decoder statistics and protected PLC geometry before the preferred facade migration. 2026-12-02 — Include typed recorded construction/execution failure access as the third public-boundary proposal. 2026-12-04 — Authorize implementation against immutable v0.6.0 commit d01235446557061d7587243eaab303aad099fa88 using the complete direct public downstream boundary; retain facade refinements as nonblocking proposals. 2026-12-04 — Recheck all released downstream exports after user domain guidance; adopt the organized downstream facade and isolate one existing public geometry call, with both aliases pinned to the same commit. 2026-12-04 — Accept the final downstream facade ownership with immutable release, one existing geometry owner and unchanged Qt/parser/AI boundaries after local validation. 2026-12-04 — Revalidate release-version metadata for the v0.7.0 candidate without changing the scientific dependency pin or accepted DS domain. 2026-12-04 — Revalidate version-only metadata for the authorized v0.7.1 cleanup-test patch; scientific code and MERLIN pin remain unchanged. 2026-12-19 — Assess MERLIN v0.9.0 against the accepted adapter and independent PNM boundaries. 2026-12-20 — Align both simulation pins with MERLIN v0.9.2 and connect measured inputs to reproducible results without changing numerical ownership. 2026-12-21 — Align both simulation paths to MERLIN v1.0.1 while preserving the frozen RAVEN v1.0.0 codec source.

<a id="arc-arch-docs"></a>
## ARCH-DOCS — Audience-oriented documentation

Status: Active
Owner: docs/README.md routes users, developers and reference consumers to topic indexes. Existing guides own their subject; dated reviews and source-bound evidence keep their original identities. The three original development/*.md files remain the sole ARC. Small document moves retain old URLs/section anchors and preserve scientific content; documentation tests reuse the existing ARC link/anchor owner. The documentation ownership guide governs mathematical notation, target-renderer review and source equivalence.
Code: [documentation tree](../docs), [project entry](../README.md), [permanent guidance](../AGENTS.md), [development skill](../skills/raven-development/SKILL.md), [documentation tests](../tools/ci/test_documentation.py), [public API capability inventory](../docs/reference/api-capabilities.md), [Sphinx sources](../docs/python-api)
Requirements: [REQ-DOCS-01](requirements.md#arc-req-docs-01)
Changes: 2026-12-04 — Inventory all 210 docs files and compare actual repeated content before selecting two moves, compatibility pages, audience indexes and narrow duplicate/stale-link corrections; preserve original ARC and scientific records. 2026-12-04 — Accept two mapped moves with legacy anchors, 83 navigable Markdown pages, unchanged 143 protected files and all original ARC history; full gate passes 275 Rust, 204 QML and all helper suites. Finish with the explicitly authorized local helper commit and verify its actual SHA/message; no push or publication. 2026-12-04 — Reaccept affected source fingerprints after 32 Git, 62 CI, 275 Rust and 204 QML cases plus full local validation of the newly authorized release-message change; retain the verified d929d2a documentation commit and unchanged protected evidence. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified. 2026-12-06 — Move the README tagline into its title, enlarge the descriptive heading, remove redundant toolkit prose and use a development-status badge; keep this documentation-only follow-up local for the user's later push. 2026-12-07 — Adopt current RAVEN naming and retain upstream attribution and historical identities. 2026-12-07 — Route equation authoring and review to the existing documentation owner. 2026-12-08 — Assign pre-v1 external integration guides, surface inventory and installed reference validation to the existing documentation owner. 2026-12-08 — Extend external API documentation to tracked Sphinx output and installed-wheel freshness verification. 2026-12-20 — Align both simulation pins with MERLIN v0.9.2 and connect measured inputs to reproducible results without changing numerical ownership. 2026-12-22 — Replace the obsolete development badge with supported CPython versions and the minimum Rust compiler for library users. 2026-12-24 — Separate private working output from published documentation and durable acceptance records. 2026-12-24 — Consolidate historical receipts with lossless source sharing and independent Git verification. 2026-12-24 — Keep only active artwork in the checkout. Preserve nine unused originals in ignored storage and document exact recovery from Git.


<a id="arc-arch-coding-qa"></a>
## ARCH-CODING-QA — Coding standards and Python assurance

Status: Active
Owner: The existing coding-style skill owns permanent Python/Rust conventions. tools/validation/check.py remains the sole local gate; its focused Python QA module runs pinned Ruff/mypy and builds/tests the optional PyO3 wheel serially with Cargo. Rust pnm and MERLIN retain scientific ownership; Python owns typed presentation only. The existing CI quality/native jobs consume the same checks, without a desktop Python dependency or a second QA database. Product-owned copyright banners and notice templates use the RAVEN contributor name. Imported notices keep their source attribution. The RAVEN development skill owns the import and update procedure. Cargo owns linked dependencies; each directly imported component has a distinct source boundary and a local provenance owner. The tracked Git ignore rules own shared exclusions for project-local outputs. The Git workflow guide owns the output review and index checks.
Code: [coding style](../skills/coding-style/SKILL.md), [validation](../tools/validation), [native Python](../bindings/python), [CI](../.github/workflows)
Requirements: [REQ-CODING-QA-01](requirements.md#arc-req-coding-qa-01), [REQ-CODING-QA-02](requirements.md#arc-req-coding-qa-02), [REQ-CODING-QA-03](requirements.md#arc-req-coding-qa-03)
Changes: 2026-12-06 — Inspect existing standards, native ownership and validation before adding mandatory scoped Python tooling, evidence and adversarial failure tests; retain all existing Rust/Qt/release gates. 2026-12-06 — Accept CODING-QA-01 after the full local gate passes 71 CI, 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and five installed-wheel tests; Ruff/mypy pass eleven enrolled files and 36 skill paths validate. Preserve earlier attestations, original ARC history and scientific assets; revalidate the affected live setup receipt without rewriting its prior assertions. Hosted CI and other native Python targets remain unverified. 2026-12-06 — Clarify the original encoded RxMER member with a semantic byte alias and member documentation; retain the public raw field, native scaling and unavailable semantics. Revalidate the affected source-bound acceptance after targeted documentation/static checks; no new commit execution is authorized by this follow-up. 2026-12-06 — Accept the member-documentation follow-up after Ruff and strict mypy pass eleven files and 23 ARC regressions pass. Retain previous full/native evidence separately; decoding, runtime field names and scientific algorithms remain unchanged. Supply the reviewed local commit command without executing it. 2026-12-07 — Adopt current RAVEN naming and retain upstream attribution and historical identities. 2026-12-07 — Adopt third-party integration rules for RAVEN and bind QA to its existing QAM provenance. 2026-12-07 — Enroll generated-directory coverage in the existing Git and coding review workflow.


<a id="arc-arch-python-api"></a>
## ARCH-PYTHON-API — Unified native Python PNM decoding

Status: Active
Owner: Rust pnm PnmFile/PnmHeader/DecodedPnm and FILE_TYPES retain identification, layouts, parsing, units, scientific analysis and canonical Serde JSON. The existing PyO3 extension adds an owned original-byte container and immutable typed projections with bounded record pages. Python owns named presentation models, concise public imports and structured exception adaptation. Existing CmtsUsOfdmaRxMer imports/semantics remain compatible. No Python desktop dependency, new scientific algorithm, encoder, simulation, Qt or AI changes.
Code: [Rust dispatch](../crates/core/src/pnm/parser/pnm_file.rs), [native/Python binding](../bindings/python), [shared validation](../tools/validation/python_qa.py)
Requirements: [REQ-PYTHON-API-01](requirements.md#arc-req-python-api-01), [REQ-PYTHON-API-02](requirements.md#arc-req-python-api-02), [REQ-PYTHON-API-03](requirements.md#arc-req-python-api-03), [REQ-PYTHON-API-04](requirements.md#arc-req-python-api-04)
Feature documentation: [design and inventory](../docs/development/features/python-pnm-api/design.md)
Changes: 2026-12-06 — Inspect the existing ten Rust routes/eleven identities and manual compatibility surface. Review clean local PDE dd6df3b8d23d34940bff6dff453b036aebf4d60e read-only through its registered environment; adapt generic typing, hierarchy and feature-documentation principles without copying private files or replacing RAVEN governance. 2026-12-06 — Integrate the all-family typed-serialization review, named complex options, direct metadata bridge, compatible projection snapshots and reviewed current PDE working guidance; retain one implementation task and original ARC. 2026-12-06 — Accept PYTHON-API-01 locally after the full gate passes 79 CI (31 ARC), 275 Rust, 204 QML, 62 release, 32 Git, 93 installer/SDK, 10 hygiene and 23 installed-wheel cases; Ruff/mypy pass 22 source files and 36 skill paths validate. All eleven canonical byte/adapter fingerprints pass. Preserve all 143 protected assets, original ARC history and existing CMTS contracts. Revalidate affected parent receipts without replacing prior attestations. Other native Python targets and hosted CI remain unverified; verify the authorized local helper commit in Git handoff.


<a id="arc-arch-codec"></a>
## ARCH-CODEC — Lossless PNM binary codec and validation

Status: Active
Owner: Rust pnm owns existing parsing, scientific interpretation and a distinct typed lossless wire model with checked encoders. Existing PyO3 exposes the same codec; analysis JSON and desktop behavior remain unchanged. Existing central validation owns golden suites and mandatory save/push checks; benchmark infrastructure records machine results only in ignored local storage. The local Git save and push validation entry points select the checkout QA interpreter before launching validation workers. RAVEN alone owns offline PNM identification, versions, metadata, units, typed measurements, diagnostics, wire reconstruction and serialization in pnm. MERLIN retains simulation configuration, execution, results, RF, OFDM/OFDMA transmitter and receiver models and BCH/LDPC FEC.
Code: [core](../crates/core), [binding](../bindings/python), [validation](../tools/validation), [Git helpers](../tools/git)
Requirements: [REQ-CODEC-04](requirements.md#arc-req-codec-04), [REQ-CODEC-01](requirements.md#arc-req-codec-01), [REQ-CODEC-02](requirements.md#arc-req-codec-02), [REQ-CODEC-03](requirements.md#arc-req-codec-03)
Feature documentation: [design](../docs/development/features/pnm-codec/design.md)
Changes: 2026-12-06 — Register the user-authorized codec, source-bound Git gates and local benchmark infrastructure after clean baseline/PDE review; preserve original ARC/history and existing API. 2026-12-07 — Keep the reviewed native dependency license bundle byte-identical through platform checkout and wheel packaging. 2026-12-08 — Select the checkout QA interpreter for Git validation after reproducing an Ubuntu shell selecting CPython 3.10. 2026-12-19 — Scope independent Rust acceptance at efb533c without reopening earlier milestones. 2026-12-20 — Freeze the Rust pnm 1.0.0 candidate with unchanged binary and JSON contracts.


<a id="arc-arch-direction"></a>
## ARCH-DIRECTION — Direction workspaces and upstream integration

Status: Active
Owner: Extend the existing Rust identity registry, viewer measurements/collection and MERLIN simulation adapters, Qt shell and shared report renderer. RF direction and collection source are independent typed concepts. One shell preserves sessions across navigation; no filename routing, duplicated DSP or alternative collection framework. Six implementation/assessment phases followed by a seventh migration milestone remain below v1.0 and require independently verified local helper commits. PDE and MERLIN are read-only references; no push/tag/publication. The IUC workspace passes per-case traffic intent to the pinned MERLIN execution-policy API. About identifies the linked MERLIN release and revision. The IUC workspace derives its Start, Stop and activity display from the native run lifecycle. The Rust IUC adapter summarizes the accepted setup’s complete advertised modulation groups. Qt presents all native FEC summaries together in one comparison dialog. Each row identifies its IUC with a chip that exposes the full-profile modulation. The IUC toolbar groups performance results with Start and Stop. Shared Qt dropdowns own the colors of the selected value, indicator and menu across desktop themes. Downstream OFDM Profile Performance routes local file drops inside its input dialog to the Rust capture classifier and MERLIN compatibility check. Admit MERLIN upgrades through both Cargo graphs, preserving the local PNM owner and comparing the same scientific inputs through independent and viewer calls.
Code: [identity](../crates/core/src/pnm/parser), [viewer](../apps/viewer/src), [Qt](../apps/qt), [fixtures](../tests/fixtures), [bindings](../bindings/python), [validation](../tools/validation)
Requirements: [REQ-DIRECTION-01](requirements.md#arc-req-direction-01), [REQ-DIRECTION-02](requirements.md#arc-req-direction-02), [REQ-DIRECTION-03](requirements.md#arc-req-direction-03), [REQ-DIRECTION-04](requirements.md#arc-req-direction-04), [REQ-DIRECTION-05](requirements.md#arc-req-direction-05), [REQ-DIRECTION-06](requirements.md#arc-req-direction-06), [REQ-DIRECTION-07](requirements.md#arc-req-direction-07)
Feature documentation: [design](../docs/development/features/direction-workspaces/design.md)
Changes: 2026-12-06 — Establish the user-authorized six-phase roadmap after inspecting current owners, accepted v0.7.2 and local PDE guidance; preserve existing history and pending branding edits. 2026-12-06 — Begin the synthetic foundation using verified upstream 4K/25 kHz numerology, existing codec and fixture-generation owners. 2026-12-06 — Extend the existing RxMER collection framework with a semantic upstream key, shared arithmetic kernel/viewport and worker lifecycle; preserve downstream public models and wire output. 2026-12-06 — Apply the user-mandated direction/common ownership tree for new Phase 3/4 work; schedule existing-file migration only in Phase 7 and preserve compatibility paths. 2026-12-06 — Review and reuse the existing MERLIN v0.6.0 upstream facade; add a thin optional IUC simulation adapter with explicit setup/association rather than inferring assignments or copying PHY/FEC science. 2026-12-06 — Preserve both path and foreign decoder identities with explicit core manifest selectors and source-aware local version propagation. Retain native full-carrier IUC outcomes separately from heavy decoder/waveform histories; preserve bypassed-bank hashes and bounded offline report scope. 2026-12-06 — Begin Phase 5 after verified local predecessor a943b3db1669fd5fcaec3ab0fecf42ac01ed35ed; preserve source-bound history, direction-specific ownership and external acceptance limits. 2026-12-06 — Begin Phase 6 after verified local predecessor ee3a64818dd7db68f15f544695d712083002afa5; preserve source-bound history, direction-specific ownership and external acceptance limits. 2026-12-06 — Begin Phase 7 after verified local predecessor 455317689d7150e857095062973d7a2f38bca7a6; preserve source-bound history, direction-specific ownership and external acceptance limits. 2026-12-06 — Verify final Phase 7 local helper commit 1715c6f4cee2f8d787ff4b19aa3a5283568b7bd6; all seven milestone SHAs are recoverable from the original checklist and Git history. No remote or release operation occurred. 2026-12-06 — Project admitted MERLIN minislot loading and effective CMTS receiver settings in the IUC workspace. Share the existing ideal Shannon conversion and carrier viewport. 2026-12-06 — Use one responsive grid for each IUC’s BER and LDPC counters. 2026-12-06 — Reuse the shared local-file copy drop target inside the IUC input dialog. The Rust IUC adapter classifies sources by content, checks complete candidate inputs with MERLIN on the worker and publishes a selection atomically. 2026-12-06 — Keep upstream traffic conversion, grant planning and execution in MERLIN. 2026-12-06 — Track the requested IUC Start/Stop controls and native activity indication. 2026-12-06 — Track full-profile IUC hover labels and a selectable FEC results dialog. 2026-12-06 — Supersede the paged FEC view with simultaneous IUC rows and chip modulation tooltips. 2026-12-06 — Track IUC result placement and dropdown contrast. 2026-12-07 — Keep the IUC header actions together when native font metrics require a second row. 2026-12-07 — Anchor the IUC action group to the visible header boundary during resize and font changes. 2026-12-07 — Bound the IUC action row to the workspace and wrap the results label when native font metrics exceed the available space. 2026-12-08 — Add incremental drag-and-drop to downstream OFDM Profile Performance inputs. 2026-12-19 — Assess MERLIN v0.9.0 against the accepted adapter and independent PNM boundaries. 2026-12-20 — Align both simulation pins with MERLIN v0.9.2 and connect measured inputs to reproducible results without changing numerical ownership. 2026-12-20 — Verify the two upstream fixture equations with GitHub math delimiters and preserve the original inputs and numerical expectations. 2026-12-21 — Align both simulation paths to MERLIN v1.0.1 while preserving the frozen RAVEN v1.0.0 codec source.

<a id="arc-arch-sid"></a>
## ARCH-SID — Downstream full-band capture impairment analysis

Status: Active
Owner: Rust core owns immutable measurement adaptation, DSP, classification and typed reports. The viewer shares results with engineering reports. The Qt adapter owns worker lifetime and source identity. QML presents results on the existing Spectrum Analyzer. The optional raven_pnm PyO3 adapter exposes the same experimental Rust service and serializer to Python.
Code: [downstream preparation](../crates/core/src/pnm/analysis/downstream/sid.rs), [development-only synthesis](../crates/core/examples/generate_sid), [sanitized spectrum source](../tests/fixtures/pypnm/tests/files/spectrum_analyzer.bin), [spectrum](../crates/core/src/pnm/analysis/common/spectrum), [DSP](../crates/core/src/common/signal_processing), [viewer](../apps/viewer/src/measurements/spectrum_analysis), [reports](../apps/viewer/src/reports), [Qt](../apps/qt/src/backend/spectrum.rs), [controls](../apps/qt/qml/spectrum), [Python](../bindings/python)
Requirements: [REQ-SID-01](requirements.md#arc-req-sid-01), [REQ-SID-02](requirements.md#arc-req-sid-02), [REQ-SID-03](requirements.md#arc-req-sid-03), [REQ-SID-04](requirements.md#arc-req-sid-04), [REQ-SID-05](requirements.md#arc-req-sid-05), [REQ-SID-06](requirements.md#arc-req-sid-06), [REQ-SID-07](requirements.md#arc-req-sid-07), [REQ-SID-PY](requirements.md#arc-req-sid-py), [REQ-SID-08](requirements.md#arc-req-sid-08)
Feature documentation: [SID design](../docs/development/features/fbc-spectrum-impairment-detection/design.md)
Changes: 2026-12-23 — Assign integrated downstream spectrum analysis to existing owners. Include the requested experimental Python interface over Rust. Reuse checked spectrum grids and linear-power DSP for masked preparation. 2026-12-23 — Implement experimental spectral candidates, robust evidence and the separate Rust report contract. Keep field accuracy and visual review open. 2026-12-23 — Document the experimental SID equations, decision rules, reproducible examples and limits. 2026-12-23 — Expose experimental SID through the typed Python package and compare installed results with Rust. 2026-12-23 — Connect the original spectrum to asynchronous experimental SID, chart overlays, engineering reports and separate JSON export. 2026-12-23 — Package versioned experimental spectrum examples with injection truth and compare automatic and context-aware performance. 2026-12-23 — Compare the frozen detector with a deterministic two-means baseline on new fractional-grid unit vectors. 2026-12-24 — Require experimental classification evidence and separate cause attribution from measured features. 2026-12-24 — Freeze the development catalog and register the evidence matrix. 2026-12-24 — Build independent development, withheld and measured FBC injection plans. 2026-12-24 — Measure varying ripple amplitude and period on contiguous original-bin runs. 2026-12-24 — Measure excess bands and reference-relative floor changes without service attribution. 2026-12-24 — Test harmonic and intermodulation coincidences against a linear waveform control. 2026-12-24 — Distinguish sampled filter responses from supplied adjacent level expectations. 2026-12-24 — Expose versioned Rust evidence through the installed native Python module. 2026-12-24 — Use the existing Qt SID worker, report path and demo catalog for schema 2. 2026-12-24 — Evaluate frozen detectors on independent splits, verify original bytes and record resource costs. 2026-12-24 — Use the installer manifest path rules for nested SID truth files and references so Windows preflight checks the same entries as Linux and macOS.
