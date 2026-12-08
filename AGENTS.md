# Permanent project guidance

Build RAVEN with a Rust backend and native Qt Quick/QML desktop
under apps/qt/. Qt is the sole desktop UI; do not reintroduce a web frontend.

- Work only in this viewer repository. PyPNM is read-only reference material. Do not change its files, configuration, dependencies or services, or run capture/startup code.
- No SNMP, TFTP, modem controls, capture initiation, Python sidecars, Node production runtime or automatic remote analysis. AI Assistance is an optional OFDM-only extension: credentials are session-only by default, with explicitly authorized opt-in native OS-vault storage; explicit OpenAI/ChatGPT OFDM analysis requires the strict evidence, exact outbound-payload approval and read-only contracts in development/features/ai-analysis/. Never send capture data on startup, setup or sign-in. Explicit ChatGPT browser sign-in may contact fixed authentication and model-catalog endpoints; persist nonsecret host/client registration metadata and, only with Remember consent, credentials in the native OS vault. Never use plaintext secret-file fallback. Optional PyPNM HTTP retrieval runs in Rust and retrieves existing files only.
- QML renders charts, navigation and transient interaction state. Rust owns filesystem access, parsing, scientific interpretation, analysis, aggregation, persistence, downloads, exports and decimation.
- Domain/parser libraries must not depend on Qt, HTTP or app crates. Separate decoding from analysis, aggregation, storage and transport. Keep Cargo dependencies acyclic.
- Reusable libraries are Apache-2.0. Desktop shell and UI are GPL-3.0-only. Set package licenses explicitly; preserve third-party licenses, copyrights and applicable NOTICE content.
- Use separate project skills for DOCSIS 3.1 and 4.0 OSSI work. The user authorized clear versioned text extracts for RxMER; request PDFs for ambiguous layouts and never claim rendered-PDF verification. Do not substitute MULPI configuration TLVs, MIB objects or API JSON schemas for PNM binary layouts.
- Never invent file identifiers, offsets, widths, byte order, scaling, sentinels or version equivalence. Trace implemented fields to pinned PDF evidence or explicitly labeled implementation evidence. Protocol version and file-format version are separate.
- Missing evidence blocks affected semantic decoders, not the generic bootstrap. Unknown files remain viewable as bytes with structured diagnostics. Do not label unsupported formats complete.
- Bound external-input allocations, arithmetic, archive expansion and work. Return structured errors with offsets; preserve original capture bytes and never overwrite inputs.
- Keep large datasets in Rust behind opaque sessions. Use bounded typed IPC queries, cancellation, progress and cleanup; do not serialize whole captures for a viewport.
- Aggregate compatible device/channel/type/unit/format and frequency grids only. Preserve invalid samples and gaps. Document and test any explicit alignment transformation.
- Offline viewing must work without a server or network. Feature-gate the HTTP adapter and test offline-only and retrieval-enabled builds.
- Pin toolchains and lockfiles. Run Rust formatting, Clippy and tests; Qt adapter and QML tests and native builds. Verify IPC contracts and installed application behavior.
- CI builds Windows, macOS Intel/Apple Silicon and Ubuntu packages on suitable native runners. Report unverified targets honestly; a successful cross-compile is not runtime validation.
- Each primary architecture-specific distributable must be at most 75,000,000 bytes, counting bundled prerequisites and assets. Fail the release gate when exceeded. Report installer bytes, installed footprint and external prerequisites separately.
- Offline viewing after setup and offline installation on a pristine OS are different promises. Do not claim both fit the budget without measurement.
- Produce local artifacts and checksums. Publishing, external signing/notarization and system-wide installation require user authorization. Keep credentials, private PDFs and customer captures out of Git and release bundles.

## Project naming

Display name: RAVEN (RF Analysis, Visualization & Engineering Navigator).
GitHub repository: `PyPNMApps/raven`; local directory: `raven`.
Root product.json owns the active repository identity. Keep repository links,
updater endpoints and release tooling aligned with product.json. Historical
cutover context lives in docs/history/raven-rebranding.md.
Desktop package: `raven-desktop`; executable: `raven`. Preserve the core/CLI names.
Standalone CLI: `pnm-decode` (`pnm-decode.exe` on Windows); manual: `pnm-decode.1`.
Use RAVEN for the product and RAVEN contributors for project-owned copyright banners. Preserve existing years, SPDX license identifiers, Cargo library names and upstream attributions. Retain historical identities needed for upgrades and provenance.

## Project status and guidance

The user selected Qt as the sole desktop UI on 2026-11-04, superseding the
original bootstrap stack and the parallel-prototype period.
Shared GPL desktop capture behavior lives under apps/viewer; Qt uses CXX-Qt at
the adapter boundary only. Core parsers remain safe Rust.
The project remains in the dev phase. Qt supports the measurement views listed
in docs/ui/measurements.md. Native packaging is configured; hosted platform
validation and release publication require their own evidence.
The original tracked ARC is development/architecture.md,
development/requirements.md and development/checklist.md. Apply
skills/raven-development/SKILL.md for every addition, modification or removal:
Architecture → Requirements → Checklist → Implementation → Tests → Validation Evidence.
Update those originals, retain IDs/history, and maintain reciprocal ownership,
code/test/evidence links and explicit deferred or retired dispositions. No parallel
feature ARC and no Complete status without successful source-bound evidence.
The integration lead alone accepts checklist completion and edits canonical ARC;
specialists report architecture/requirement/task IDs, changes, tests, evidence,
supersessions and remaining work. Do not edit canonical documents concurrently.
Original bootstrap references live in skills/raven-development/references/;
they are historical guidance, not generated app source.

Keep canonical skills under skills/ and relative links under both .agents/skills/
and .claude/skills/. Use docsis-cm-ossi-3-1-i27 and docsis-cm-ossi-4-0-i13 for OSSI lookup
and field-evidence work. Both link to one shared PNM evidence workflow; text
extractions do not establish rendered-PDF validation.
Validate changed skills and discovery links. The redundant root ZIP and extracted
bootstrap directory have been consolidated into the canonical skills.
Only the three original ARC files are tracked under development/. Other working
notes and private specification evidence remain ignored; they are subordinate,
never replacement architecture/requirements/checklists. Preserve the exact
pre-ARC history and its explicit retrospective-backfill disposition. Run
python3 tools/development/arc.py --check-changes before saving/pushing; CI checks
the incoming Git baseline. See docs/development/arc.md for record/evidence rules.

## Git workflow

- Use `tools/git/git-save.sh --commit-msg "..."` for local commits and
  `tools/git/git-push.sh` for pushes. Inspect the helpers before constructing commands.
- Save must pass the original ARC and applicable shared codec golden/native
  correctness suites against the exact staged/working source. Verify that
  fingerprint again before commit. Missing tools, failures or stale evidence
  block saving; save runs no benchmark or sustained-memory workload.
- Codec-related full pushes also run bounded optimized performance smoke tests
  through the existing central runner. Keep detailed measurements, host identity,
  baselines and histories under ignored local/benchmarks/pnm-codec/. Unknown
  changes select validation conservatively; never add a correctness bypass.
- Supply copy/paste commands unless the user explicitly asks to execute a commit
  or push. Begin command blocks with `cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&`.
- Before writing a commit message, inspect `git status --short`, `git diff --stat`,
  `git diff`, staged changes, and every untracked file. The save helper stages all
  non-ignored changes, so the message must describe the complete scope.
- Ordinary commits use `Feature:`, `BugFix:`, or `Documentation:` followed by an imperative summary,
  then `- ` detail lines including validation. Keep each message line at most
  60 characters. Pass multiline messages as one double-quoted argument.
- New tagged release commits use the exact subject `Release RAVEN vMAJOR.MINOR.PATCH`,
  a blank line, change-detail bullets and a final nonempty `- Tests:` line for
  executed local validation. The release helper checks the committed message
  before tagging. Preserve existing-tag retries and historical commit identities.
- Branch push requires clean main/master and origin; never force-push.
- Explicit --tag-patch, --tag-minor and --tag-major push modes require master,
  bump VERSION/Cargo metadata, validate the candidate, commit, annotate and
  atomically push master and that tag. --tag TAG retries an existing matching
  tag at HEAD without bumping. Supply commands unless asked to execute.
- The push helper must run scripts/check-before-push.sh successfully and push
  only validated commits/tags. The entry point automatically selects conservative
  documentation validation for allowlisted human docs/receipts and canonical ARC;
  source, policy, runtime/packaged content and unknown inputs require the full gate.
  Classify the complete incoming range plus working inputs, verify input stability,
  and default to full when the baseline cannot be verified. No general skip flag.
  Release transactions explicitly request --release and always run the full gate.
  An exact clean remote/HEAD match returns without validation because no push occurs.
- Explicit `--force` with a version-bump mode permits a fresh release from an
  already published clean HEAD; retain every validation and normal push guard.
  It is not Git force-push and cannot bypass pending local release recovery.
- See docs/development/git.md for commands and helper behavior.

## Versioning

- Use the `raven-release` skill for version bumps and release work.
- Keep VERSION in MAJOR.MINOR.PATCH format; use tools/bump-version.sh.
- See docs/release/versioning.md. Version bumps do not authorize commits, tags, or pushes.

## AI integration guidance

Apply `skills/ai-assistance-integration/SKILL.md` when changing AI connections,
streaming, approval or diagnostics. Maintain its reusable lessons from confirmed
failures; keep provider assumptions and RAVEN-specific limits clearly labeled.

## Viewer source organization

Apply skills/viewer-module-organization/SKILL.md when adding or moving
implementations under apps/viewer/src. Group them in relevant responsibility
or feature folders; keep lib.rs focused on module wiring. Update affected
imports, tests and current source references when moving files.

## Coding style

Before adding or changing code, review and apply the canonical skills relevant
to the task, including their documentation and validation requirements. Identify
newly applied skills in the progress update. Keep changes scoped to the task;
do not load or apply unrelated skills merely because they are available.

- Apply skills/coding-style/SKILL.md for source, tests and scripts. It is the
  single Python/Rust standard for public documentation, strict typing, semantic
  model ownership, enums, scientific authority and resource lifetime.
- Full validation requires configured Python QA as well as Rust/Qt checks; missing
  tools or failures cannot pass. Use tools/validation/python_qa.py through the
  central runner, with repository-local pinned tools. Coverage and narrowly
  justified baseline exceptions: docs/development/python-qa.md. Preserve the
  docs-only route and report native-wheel evidence separately from static checks.
- Use the full multiline copyright/SPDX file banner from coding-style, not a
  standalone SPDX line. Preserve upstream notices and the component license.
- Project-owned development tooling uses Apache-2.0; desktop/UI uses GPL-3.0-only.

- Introduce readable domain types incrementally for meaningful fields/APIs. Use
  primitives underneath; aliases name concepts, newtypes enforce separation,
  and structs group related fields. Follow coding-style for placement and reuse.

- Use meaningful identifiers and lifetimes (for example `capture_bytes` and
  `'input`); reserve single letters for obvious, simple local counters.

## Local specification evidence

Keep field provenance, coverage, source hashes, manifests and private PDFs under
`development/specs/`. This directory is ignored and local-only. Tracked docs may
reference it but must state that evidence files are absent from fresh clones.
Use the versioned specification skills and parser tests to reconstruct evidence
when needed; do not assume those local records are distributed with the project.

## Measurement displays

Apply `skills/measurement-visualization/SKILL.md` when adding or changing a
measurement display, including zoom/reset, units, trace controls, examples and
reporting requirements.

## Testing

Apply `skills/pnm-testing/SKILL.md` for Rust parser and numeric work. Keep one
integration-test file per concrete parser and independent math/Q-format tests.

Lossless PNM encoding belongs in the existing Rust core; Python and CLI adapters
delegate to it. Preserve analysis JSON separately from the versioned lossless
wire representation, immutable golden provenance, exact binary cycles and raw
missing/reserved states. Include CMTS RxMER file-layer tests without requiring
a desktop view. Standalone Python wheels must not depend on Qt or the desktop;
native OS acceptance requires actual installed-wheel evidence. See
docs/reference/pnm-codec.md and its linked feature design.

## Documentation layout

Use docs/README.md as the index. Group user setup under docs/install/, CLI usage
under docs/cli/, format contracts under docs/reference/, contributor and UI
plans under docs/development/, packaging/versioning under docs/release/, and
historical investigations under docs/history/. Keep root development/ ignored
for working plans. Update relative links whenever documents move.

Use docs/development/documentation.md for audience/owner placement. Keep the
three canonical ARC files at their original root paths. Distinguish current
implementation guides from dated reviews; retain source-bound evidence in place
and preserve old URLs/anchors for justified moves. Compare actual content before
consolidating, and update the relevant audience/topic indexes.

Native CI/release ordering: docs/development/ci.md. Keep master and tag validation
shared; require Ubuntu 24.04/26.04, Windows x64 and macOS arm64/x64 checks.
Every desktop installer must bundle the same-version CLI/manual and install without a separate CLI package. Keep the standalone CLI independently installable with no desktop dependency or file conflicts. Tag packaging targets Qt and includes the same-version CLI/manual. Native package lifecycle tests run on disposable CI runners;
local builds do not authorize system installation or publication.

Qt setup and validation: docs/development/qt.md. Run scripts/qt-desktop.sh check
for Qt changes and capture-layer changes.

## Multi-OS release delivery

User instruction on 2026-11-04 restores automatic multi-OS tag releases, superseding
the earlier Ubuntu-only pause. release.yml requires CodeQL/static checks, all five
native test jobs, MSI/DMG packaging and installed lifecycle checks, baseline DEBs
on Ubuntu 24.04/26.04, complete assets, budgets and verified publication.
Tests and packaging share native hosts to avoid a second cold compilation matrix.
The old Ubuntu-only workflow is manual troubleshooting only; never trigger both
for an automatic tag. Source/unknown Master/PR runs CodeQL/static checks plus lightweight
Windows/macOS packaging and QML preflight without Rust compilation. Use
offscreen Qt on Windows and native Cocoa on both Macs.
Allowlisted documentation-only branch/PR changes keep CodeQL, ARC, hygiene,
version/script and documentation checks; omit application compilation and desktop
preflight. Required checks must verify the route and the expected selected jobs.
Full native checks remain available manually. No failing native tests may be skipped to make CI pass.
User authorization on 2026-11-05 permits a clearly labeled partial prerelease
from successful same-run platforms when another platform fails. Global identity,
CodeQL and code checks must pass. Each published platform must pass its native
and installed lifecycle checks; Linux requires both Ubuntu versions. Keep
the workflow failed, omit failed targets and never mark a partial release latest.
Complete stable publication still requires the full matrix. Public assets remain
immutable; missing platforms require a new tag rather than modifying a release.
Windows x64 uses MSI; macOS arm64/x64 use DMGs. Windows/macOS in-app install and
restart are deferred by explicit user choice; Ubuntu keeps automatic restart.
Follow OSCAR-UI's Windows security guidance without disabling OS protections,
execution-policy bypasses, blanket unblock or elevated application launches.
Native hosted results and Windows 11/macOS interactive approvals require evidence.
Never modify an already public release. Signing/notarization remain separate.

## Build disk maintenance

Use tools/maintenance/rust_clean.py as the automatic Rust build-cleanup owner.
Build helpers call its 95% filesystem-usage check before compilation. It calls
cargo clean for marked checkout target directories only; preserve SDKs, Cargo
downloads, toolchains, custom/external target directories and other repositories.
Reject redirects/tracked files before cleanup and stop if disk usage stays high.
See docs/development/maintenance.md for manual and dry-run commands. Never clean
active outputs by deleting directories directly; let Cargo own build locking.

For explicitly requested manual cache cleanup, apply
skills/disk-cleanup/SKILL.md and tools/maintenance/disk_cleanup.py. Preview first;
the manual tool preserves profile-root binaries and checks the existing Cargo
lock before removal. It does not replace or change the automatic 95% guard.
See docs/development/disk-cleanup.md for scope, keep paths and Linux limitations.

## Fixture MAC hygiene

Imported single-fixture CM and CMTS MAC fields use 00ca.0000.0001, serialized
as 00:ca:00:00:00:01. Collections retain distinct sequential modem aliases. Run the read-only
`python3 tools/security/pnm-mac-updater.py` check before staging. Use its explicit
--write mode for fixture identity changes, preserve original/current provenance
hashes, and regenerate JSON examples and affected screenshots. See
`tools/security/README.md`. Do not rewrite arbitrary binary/text files or alter
upstream PyPNM. This policy concerns development fixtures, not user captures.

## Installed branding and examples

Desktop installers include nine single captures, generated RxMER collection ZIPs
and the sanitized pre-EQ comparison pair, with applicable license/NOTICE and
provenance. Expanded sources are registered in tests/fixtures/demos/installer-demos.json.
Install demos under files/demo beside Windows/Linux executables and under
Contents/Resources/files/demo on macOS. Initialize all capture file/folder/archive
pickers from that demo root; exports use a user-selected writable destination.
Use scripts/release/samples.py to check hygiene before creating ZIPs; never use
prebuilt demo archives as installer sources. Apply skills/sw-qa-hygiene/SKILL.md; do not ship Python tests,
private evidence or arbitrary customer captures. Standalone CLI archives stay
capture-free. Installed Open starts in the examples folder and exports target
user-selected writable locations. Test installed sample bytes and default folder.

Use packaging/ native icons and navy/teal WiX artwork derived from the existing
desktop PNG. Windows must offer a checked-by-default desktop-shortcut choice before
installation; macOS uses its bundle icon and standard user-created Finder alias.
Keep tools/branding/generate.py reproducible and development-only. Add new host
build/conversion prerequisites to --development and its docs; do not install
packages merely to validate script syntax or argument handling.

## Example and demo hygiene

Apply skills/sw-qa-hygiene/SKILL.md for capture examples and demo collections.
Use the standalone MAC sanitizer and retain distinct modem identities.
The read-only SW-QA hygiene gate is required before pushes and in CI.

## Engineering reports and new analyses

Apply `skills/pnm-analysis-assistance/SKILL.md` for every new PNM analysis or
left-gutter test. Reuse `apps/viewer/src/reports` and `qml/ai/report` for local
reports, prepared AI questions and bounded evidence. Reports are native/offline;
AI credentials, approved outbound payloads and numerical owners remain separate.
No report-supplied QML paths, HTML, remote images, executable actions or unapproved
file/network navigation. Preserve the verified plain-text AI fallback. Extend
`docs/development/engineering-reports.md` and the analysis/prompt coverage matrix.

## Development checkout root

Use `RAVEN_PROJECT_ROOT` in user-facing cd commands, for example
`cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&`.
`install.sh --register-env` registers the current physical checkout without
dependency setup. Successful development setup does the same. Preserve unrelated
Bash startup content and distinguish registration from loading the current shell.
See [docs/development/project-environment.md](docs/development/project-environment.md); helper scripts still derive their own roots.

## Validation performance

Use tools/validation/check.py through scripts/check-before-push.sh as the single
local gate. Changes, documentation lint and timed execution have focused owners
under tools/validation/. Keep one Cargo writer lane; independent temporary-fixture
Python/shell checks may overlap, and must stop/join on failure. Run QML rendering
after the lanes join. Preserve explicit caller build settings; defaults match CI
(zero dev/test debug info, incremental off), with the existing numerical opt-level
3 settings in both Cargo workspaces. Keep the workspaces/features separate.
Package-producing native hosts validate the optimized normal UI and reuse that
profile in packaging; all debug Rust tests, Clippy, QML, freshness and installed
checks remain. Keep the five native targets and automatic 95% cleanup policy.
See docs/development/validation-performance-plan.md for measured results and scope.

Consult [Platform and runtime lifecycle](docs/development/features/platform-support/design.md) before choosing a development interpreter, Ubuntu dependency, runner, deployment floor or release producer.
