# Feature-completeness assessment

Assessment of the locally validated RAVEN 0.7.2 roadmap work, 2026-12-06.
[Direction design](design.md) and original
[RAVEN-P6](../../../../development/checklist.md#arc-raven-p6) own this review.
The original ARC is the sole status baseline. This report records findings and
limits; it neither certifies v1.0 nor authorizes a release.

## Implemented and locally verified

| Capability | Evidence and scope |
| --- | --- |
| Direction/source routing and independent workspaces | Typed native registry, actual reopen/replacement, collapsed folders, neutral/shared routing and independent simulation/collection sessions; [navigation guide](../../../ui/direction-workspaces.md) |
| Existing downstream analysis | RxMER, channel estimation/group delay/IQ, profiles, constellation/MER/EVM, histogram, FEC summary, spectrum and existing collections retain their Rust scientific owners and regression tests |
| Downstream simulation | Existing pinned MERLIN integration, selected-profile batches, channel/MCE, scoped FEC/BER/LDPC and read-only reports/AI evidence; native four-profile MCE smoke passes |
| Upstream measurement foundation | Deterministic 3800-carrier 4K/25 kHz PNN105 at 36 dB mean and 0.75 dB population SD; aligned current A/B Pre-EQ and distinct last-update fixture; independent raw/Q-format/geometry and exact codec tests |
| Upstream temporal RxMER | Shared bounded importer/math/viewport/playback with distinct CM/CCAP/RPD/ifIndex/grid keys, raw quarter-dB gaps, deduplication, no-clobber full export and offline report |
| Upstream IUC Performance | Reviewed immutable MERLIN v0.6.0 public API; explicit setup/association, current Pre-EQ or retained Ignore, independent selected-IUC FEC/BER/LDPC, cancellation, full-carrier export and source provenance |
| Standalone native Python file API and codec | Installed Ubuntu wheel, all supported file families, actual Rust CLI parity and lossless raw binary/text cycles; no Qt/UI dependency |
| Regression infrastructure | Full gate passes 863 cases; strict enrolled Python QA, native Qt/QML, codec goldens, hygiene, ARC and documentation; [validation review](validation-review.md) maps owners and boundaries |

Phases 1–5 have separately verified local commits linked from their original
checklist records. Earlier scientific evidence and MERLIN migration findings are
retained unchanged. Code coverage and fixture self-consistency do not establish
universal DOCSIS compliance or compatibility with unobserved exporters.

## Implemented but not sufficiently validated here

| Area | Missing acceptance |
| --- | --- |
| Windows and macOS desktop | Native runtime, dialogs, appearance, worker/cancellation and installed lifecycle checks for this changed source; Linux offscreen results cannot substitute |
| New OFDMA integration distribution | Exact installer bytes, installed footprint and the 75,000,000-byte primary artifact gate on native package hosts; no current package-budget result is asserted |
| Standalone Python beyond Ubuntu | Prepared native Windows x64 and macOS arm64/x64 wheels still require actual installation/import/parity execution under CODEC-PACKAGE-02 |
| Real upstream source association | Exporter evidence for raw probe PreEq/measurement plane and explicit CMTS-ifIndex/CM-channel/time mapping; synthetic model statements are not real-device evidence |
| Scientific interoperability | Independent transmitted-bit/instrument truth and representative real captures for IUC/PNN105; synthetic closed loops demonstrate the tested model only |
| Performance and memory | Codec smoke/full distributions exist, but no compatible accepted baseline; native allocation counts, long GUI/simulation soak and simulation throughput/retention are not established |
| Usability | Actual synthetic native dialog/theme/zoom/cancel checks pass; physical setup is loaded as a documented JSON, with no complete graphical configuration editor or new installed upstream demo claim |

## Existing incomplete and deferred original work

As reviewed after Phase 5, original non-roadmap task dispositions remain:

- [ARC-02](../../../../development/checklist.md#arc-arc-02): deferred retrospective
  linkage of historical feature assertions; old check marks are not blanket acceptance.
- [RELEASE-01](../../../../development/checklist.md#arc-release-01): in progress;
  candidate notes do not prove native packaging, hosted completion or publication.
- [VALIDATION-PERF-01](../../../../development/checklist.md#arc-validation-perf-01):
  in progress; local implementation/regressions exist, but controlled cold-workspace
  and hosted six-target/package measurements remain outstanding.
- [MERLIN-DS-UPSTREAM](../../../../development/checklist.md#arc-merlin-ds-upstream):
  deferred optional public API refinements, not a blocker to the accepted v0.6.0
  downstream adapter; changes belong in separately authorized MERLIN work.
- [CODEC-PACKAGE-02](../../../../development/checklist.md#arc-codec-package-02):
  deferred native wheel evidence on Windows and both macOS architectures.

[RAVEN-P7](../../../../development/checklist.md#arc-raven-p7) follows this review:
remaining legacy Rust analysis and Qt implementations still need their directional
or shared physical owners, with compatibility facades/resource imports and full
regression evidence. Phase 3 introduced only new-code ownership. The pending
migration is not silently certified by this assessment.

## Format and API limitations

The [format inventory](../../../reference/formats.md) remains authoritative.
PNN1 Symbol Capture has a header-only stub and unsupported semantic payload.
Legacy PNM105 is recognized but its layout is unsupported; CMTS RxMER support is
the separately evidenced PNN105 major-2 profile. Latency has synthetic validation
and needs a real capture. Unsupported versions/identities must continue returning
structured errors and retaining original bytes.

Supported Rust and Python import paths and canonical analysis/lossless schemas
remain compatible. The pre-1.0 API still requires explicit compatibility review
for future changes; current typed snapshots are not a promise to freeze every
internal module. No new Python temporal-aggregation or simulation API is claimed.
IUC setup uses MERLIN's pinned nested contracts and explicit external association.

AI remains optional and read-only. Existing OFDM live requests retain exact
approval/evidence contracts; new upstream reports provide prepared questions
without enabling live providers. No credential or provider action occurred.

## Stabilization priorities

1. Complete the approved P7 physical ownership migration and compatibility tests.
2. Review representative real upstream captures and association evidence; add
   independent truth where available rather than weakening native admission.
3. Run native desktop/package lifecycle and standalone wheel gates on all targets;
   measure current sizes, install/uninstall/update behavior and appearance.
4. Establish reviewed compatible performance baselines, then run controlled cold
   checks and bounded longer GUI/simulation retention tests.
5. Prioritize a graphical upstream settings editor and curated installed demos
   only as separately governed feature work; preserve the existing setup contract.
6. Perform a separately authorized release-readiness review before any stable
   version decision. Signing/notarization and publication retain their own scope.

No new critical regression was observed in the executed local suites. This is a
bounded result, not proof that no defects remain. Private specifications,
customer data and detailed machine performance histories remain outside Git.
