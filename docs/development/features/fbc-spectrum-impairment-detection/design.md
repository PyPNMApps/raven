# Downstream FBC spectrum impairment detection and classification

Index: [Spectrum Analyzer](../../../ui/measurements/spectrum-analyzer/README.md)
User documentation: Not applicable: The feature is planned. Publish a demo guide with the desktop integration.
Architecture: [ARCH-SID](../../../../development/architecture.md#arc-arch-sid)
Requirements: [REQ-SID-08](../../../../development/requirements.md#arc-req-sid-08), [REQ-SID-01](../../../../development/requirements.md#arc-req-sid-01), [REQ-SID-02](../../../../development/requirements.md#arc-req-sid-02), [REQ-SID-03](../../../../development/requirements.md#arc-req-sid-03), [REQ-SID-04](../../../../development/requirements.md#arc-req-sid-04), [REQ-SID-05](../../../../development/requirements.md#arc-req-sid-05), [REQ-SID-06](../../../../development/requirements.md#arc-req-sid-06), [REQ-SID-07](../../../../development/requirements.md#arc-req-sid-07), [REQ-SID-PY](../../../../development/requirements.md#arc-req-sid-py)
Tasks: [SID-08](../../../../development/checklist.md#arc-sid-08), [SID-06](../../../../development/checklist.md#arc-sid-06), [SID-01](../../../../development/checklist.md#arc-sid-01), [SID-02](../../../../development/checklist.md#arc-sid-02), [SID-03](../../../../development/checklist.md#arc-sid-03), [SID-04](../../../../development/checklist.md#arc-sid-04), [SID-PY](../../../../development/checklist.md#arc-sid-py), [SID-05](../../../../development/checklist.md#arc-sid-05), [SID-DEMO](../../../../development/checklist.md#arc-sid-demo), [SID-07](../../../../development/checklist.md#arc-sid-07)

## Decision and scope

Automatic downstream analysis is feasible as an additive Rust service in the
existing Spectrum Analyzer. The first test is whether a known injected notch
survives encoding, decoding and chart display at the same original indices.
A spectral shape supports a candidate interpretation. Independent corroboration
is required for a physical diagnosis. The scope excludes upstream detection, a separate workspace, collection,
MERLIN changes and version changes.

## Experimental status

Use **Experimental** at the first mention of SID in the README, user guide,
desktop help and results, Rustdoc, Python guide, Sphinx reference, examples,
demo captions and engineering reports. Include a separate maturity field
(`"maturity": "experimental"`) in SID JSON. A completed analysis can still
be experimental. Preserve this distinction for clean and inconclusive results.

Suggested public wording follows.

> **Experimental — Spectrum impairment detection.** RAVEN highlights spectral
> patterns that may indicate an impairment. Check the original measurements
> and independent evidence before drawing conclusions about a physical fault.
> Synthetic tests do not establish accuracy on field captures.

This designation covers SID only. Existing PNM decoding, encoding and lossless
JSON retain their production contracts. Changing the designation requires a
separate review of independent evidence and documented limits.

## Python API backed by Rust

The approved follow-up to prompt §7 requires Python parity. Extend the
[existing package](../../../../bindings/python/README.md) through its
[PyO3 boundary](../../../../bindings/python/src/lib.rs). Accept a decoded
`SpectrumAnalysis` and optional typed configuration. Mirror any validated
standalone input supported by Rust. Keep source bytes and acquisition precision
intact. Avoid a JSON round trip, chart rounding and Python reconstruction of
the frequency grid.

Expose typed read-only results and map Rust failures to documented Python
exceptions with stable error categories. A valid inconclusive result remains
a result. Delegate all detection, classification, metrics and report bytes
to the same Rust implementation used by the viewer. Keep Python optional for
Rust and desktop users. Add no Python scientific runtime or Qt dependency.

Use identical seeded inputs for a direct Rust caller and an installed wheel.
Compare typed fields including nulls, disjoint and overlapping ranges, unique
counts, units, evidence and error categories. Compare exported UTF-8 bytes
exactly. Check default and explicit settings, repeatability and invalid
configuration. Independently compare both interfaces with injection truth
so a shared Rust defect cannot pass scientific acceptance through parity alone.

Reviewed RAVEN 1.0.1 and local PDE coding guidance at
`610c50f376659fe90fb3b78dacc866dee6a827c7` read-only. Keep domain types,
units, errors and reusable signal processing in Rust. No external checkout is
needed to build the feature.

### Installed wheel comparison

The [Sphinx example](../../../generated/python-api/spectrum-latency.html)
uses the same Rust analysis on the retained native snapshot. The Python
adapter releases the interpreter lock for analysis. The 21 controlled and
16 measured-background files produced byte-identical reports in a Linux
wheel and the direct Rust example. Both callers used the same paired
references on cases 06 and 11 and otherwise used default exploratory
settings. This tests interoperability independently of the context-aware
class expectations. Other platforms remain unverified for this change.

## Measurement and report contract

1. Borrow decoded [CmSpectrumAnalysis](../../../../crates/core/src/pnm/parser/cm_spectrum_analysis.rs)
   data at original precision. Validate identity, direction and usable band from
   known context. Do not infer the upstream split from a fixed frequency or
   silently treat a collection average as a single capture.
2. Reuse [GroupKey](../../../../crates/core/src/pnm/analysis/common/spectrum/mod.rs)
   and its checked center calculation. For segment span S and N bins, spacing
   is S/N. The first bin center is the first segment center minus S/2 plus
   S/(2N). Use the existing integer-Hz convention for each center independently.
   Retain actual length, including a partial last segment. Never use noise
   bandwidth as spacing. Preserve capture identity, time, window, units and RBW.
3. Adapt validated bins and typed optional configuration into downstream
   analysis. Reuse [shared DSP](../../../../crates/core/src/common/signal_processing)
   and [power conventions](../../../reference/spectrum-power.md).
   Keep invalid, excluded, interpolated and smoothed samples distinguishable.
   Split at unknown or vacant regions. Any justified interpolation gets a
   separate mask and cannot contribute measured evidence.
4. Return typed Rust results or typed errors to library callers without Qt,
   JSON input or Python. Use a separate Serde schema with its own version,
   stable enum names, source and configuration identity, algorithm revision,
   seed, status, instances and summary. Each instance carries method, label,
   evidence, limitations, metrics with units and sorted inclusive original
   ranges paired with first and last bin centers in Hz. Preserve disjoint
   ranges. Sort instances by first index, class and full ranges with deterministic
   tie breaks. Represent unavailable metrics by null with a reason. Reject
   invalid numeric inputs before serialization.
5. For example, a notch covering 10–12 and 15–16 and a peak covering 12–14
   produce two instances and seven unique bins (10–16). Bin 12 belongs to
   both. If 13 is invalid, split the peak and reduce the union to six.
   Center span differs from occupied width. State the width convention for
   each metric and test one-bin cases.

## Research inventory and validation decisions

CableLabs, *Spectrum Impairment Detection and Classification*, research report
CM-GL-SID-V01-240404, 4 April 2024, supplied PDF, 104 pages.
SHA-256 `0739b8c409d71eedc8bcf7909c72c2cca396fc62954726d64ef8ff929cd4fa34`.
Searchable working text stays in ignored `local/fbc-review/guide.txt`.
Sections 4 and 5.2 (pp. 13–20, figures 2–6) guide the signature inventory
and processing order. Section 6 (p. 104) supplies research context.
Use the figures for qualitative comparison only. The examples establish
neither universal thresholds nor RAVEN accuracy.

| Report location | Input → proposed result | Reuse and new work | Independent check and limit |
| --- | --- | --- | --- |
| §5.3.1 pp. 21–28, figs. 9–12 | Raw levels and acquisition context → valid downstream runs and noise estimate | Extend spectrum validation with occupancy masks and descriptive statistics | Vary split, window, gaps and partial segments. Abstain on unknown direction. |
| §5.3.2 pp. 29–35, fig. 15 | Valid runs → robust baseline and residual | Evaluate bounded interpolation, median and Gaussian filters in separate DSP buffers | Sweep narrow injections and noise at different spacing and RBW. Compare against unsmoothed truth. Reject fixed 95-bin and sigma-50 defaults. |
| §5.3.2 pp. 35–56, figs. 18, 21, 24, 27, 29–33 | Baseline and levels → peaks, narrow and wide suckouts | Add extrema, first and second derivatives per Hz, fit residuals and contiguous segment merging | Compare depth in dB and edges in Hz against known curves. Retain separate regions across exclusions. Test legitimate edges. |
| §5.3.3 pp. 57–66, fig. 36 | Scaled frequency and level → signal, intermediate and floor groups | Compare seeded K-means and DBSCAN against simple segmentation. Record scaling, cluster count, radius and density parameters | Check sparse, constant and mixed plans. Silhouette measures separation and cannot validate a physical label. |
| §5.3.3 pp. 67–72, fig. 39, tables 33–34 | Within-group features → outlier scores and flags | Evaluate seeded Isolation Forest before adding dependencies. Retain flagged bins for analysis | Pages 68 and 70 disagree on score direction. Specify the score convention and feature dimension. Test isolated and identical points, valid split bounds and repeatability. |
| §5.3.4 pp. 73–85, figs. 45, 48, 51 | Level distributions → channel and floor blocks | Evaluate KDE bandwidth and mode stability alongside known plan boundaries | Vary SC-QAM levels, OFDM edges, exclusions and empty channels. A mode need not be a channel. |
| §5.3.4.2–3 pp. 86–89, fig. 54 | Matched reference and channel levels → flat loss in dB, signed tilt in dB/MHz | Use existing power integration where applicable and add regression over occupied regions | Test both slope signs and expected baseline tilt. Withhold absolute loss without a compatible reference. The example −17.1 dBmV is capture-specific. |
| §5.3.4.4–7 pp. 90–96, fig. 57 | Local floor, occupied edges and neighboring blocks → ingress, floor elevation, roll-on/off, filter and adjacency candidates | Add residual energy, edge and adjacent-level comparisons | Compare known injected widths, peaks and steps against normal gaps and occupied transitions. Keep water-wave-like ambiguity as a broad anomaly. |
| §5.3.4.8 pp. 97–99, table 52 | Detrended amplitude → single or compound ripple periods in Hz | Normalize consistently, convert to linear quantities where required and test periodicity on contiguous runs | Sweep periods, amplitudes, relative phases and short spans. No complex impulse response or distance from amplitude-only data. Corroborate only with compatible device, time and band in [channel estimation](../../../../crates/core/src/pnm/analysis/channel_estimation). |
| §5.3.5 pp. 100–103 | Original samples and region masks → per-instance descriptors | Reuse linear power calculations and add explicit spread, location and evidence summaries | Compare hand-computed vectors. Withhold temporal, phase and signal-to-noise claims without the requisite observations. |

## Desktop and evidence sequence

- **B, SID-06.** Extend the approach of the [moving spectrum demo](../../../../crates/core/examples/generate_spectrum_demo.rs).
  That example edits fixture bytes and supplies no SID truth. Prefer the
  supported encoder. Check signed hundredths quantization and representability
  before defining any test-only alternative. Write separate manifests from
  injection parameters with revision, seed, capture identity, acquisition,
  expected labels, exact bins, Hz bounds, metrics, tolerances and ambiguities.
  Include clean, both tilt signs, high roll-off, low roll-on, referenced flat
  loss, two notch widths, peaking, narrow ingress, elevated floor, single and
  compound ripple, filter, adjacency and simultaneous shapes. Vary location,
  width, depth, slope, period, noise, resolution, bin count and window.
  Keep controls from the table and missing-bin cases in a separate test split.
- **C–D, SID-01 through SID-04.** Verify preprocessing and deterministic
  features before statistical classification. Compare methods on held-out
  cases before selecting a Rust dependency. Exercise the public API, Rustdoc
  examples and JSON round trips independently of the binary and codec JSON
  [regressions](../../../../crates/core/tests).
- **D, SID-PY.** After SID-04, verify the Python interface on supported
  wheel targets, run [binding regressions](../../../../bindings/python/tests)
  and publish a runnable experimental example alongside the Rust example.
- **E, SID-05.** Route [viewer](../../../../apps/viewer/src/measurements/spectrum_analysis)
  data through the [Qt adapter](../../../../apps/qt/src/backend/spectrum.rs).
  Render first. Cancel prior work on load, close or configuration change and
  discard results whose source or configuration generation differs. Exercise
  pending, running, complete, no candidates, insufficient evidence, failed,
  canceled and unsupported states. Keep raw data visible on error.
  Toggle table and bands independently. Show class, limits in Hz, original
  first and last indices for each range, magnitude or slope, method and support.
  Select, isolate and zoom overlapping instances without changing the curve.
  Preserve axes, pan, cursor, overlays, themes, export and collection behavior.
  Feed the same typed result to [reports](../../../../apps/viewer/src/reports)
  and no-clobber export. Test with the [Qt suites](../../../../apps/qt/tests).
- **F, SID-DEMO.** Exercise [sample packaging](../../../../scripts/release/samples.py).
  Graph original spectra, injected and detected regions, class, bins, Hz and
  metrics for each family. Capture actual light and dark application views
  for clean, suckout, tilt, ingress, ripple and mixed cases. Document filenames,
  parameters, expected results, opening, inspection, export and limits.
- **G, SID-07.** Predeclare matching and tolerances per class and resolution
  before scoring held-out cases. Report precision, recall, false-positive and
  false-negative rates with evaluation units and counts, undefined denominators,
  bin intersection over union, center and width errors in Hz and depth error
  in dB. Separate implementation, synthetic pass, independent labeled capture
  pass and domain validation. Mark unsupported claims experimental.
  Compare matched builds for source, dependencies, binary and fixture sizes,
  time, CPU, peak memory, allocations, workers and retained UI buffers across
  repeated runs and cancellation. Follow the [footprint template](../../templates/arc-software-resource-footprint.md).
  Distinguish measured, calculated, estimated, open and inapplicable results.
  Stable RSS alone cannot exclude leaks. Bind evidence to the tested revision
  and run [pre-push validation](../../../../scripts/check-before-push.sh)
  before acceptance.

## Experimental fixture review

Run `scripts/cargo-local.sh run --locked -p pnm --example generate_sid -- local/sid-review-v1`
from the checkout with a **new** output directory. The [generator](../../../../crates/core/examples/generate_sid/main.rs)
refuses existing destinations. It reuses the sanitized spectrum fixture's
identity, timestamp, channel, window and encoded ENBW through the lossless
codec. See [fixture provenance](../../../../tests/fixtures/pypnm/README.md).
The example replaces the grid and all samples. The inherited timestamp
has no field interpretation. Identify a case by name and digest.

Open each binary separately through **Open** in RAVEN. Inspect both themes,
zoom into each indicated region and compare its direction, extent and level
with the paired `.truth.json`. Record a separate visual decision and any
corrections for each capture. A review checkbox does not validate a classifier.

The [injection plan](../../../../crates/core/examples/generate_sid/plan.rs)
defines support inclusively, including zero crossings and tapered endpoints.
Delta is relative to the baseline plus context. Overlaps add in dB for these
illustrative profiles. They do not simulate a physical sum of RF sources.
Uniform seeded variation precedes quantization to 0.01 dB. The signed wire
range is −327.68 to +327.67 dBmV. Out-of-range values fail generation.
Use 01 as the reference for 06, and 17 for 11. Compare 02 and 19 to see why
plan metadata matters even when the original bins are identical.

The [tests](../../../../crates/core/examples/generate_sid/tests.rs) exercise
native decode, codec JSON reconstruction, grid endpoints, injection landmarks
and overlapping components. The current decoder exposes no missing-bin marker.
Do not invent a sentinel. Exercise invalid masks separately at the typed input
boundary. The coarse control varies spacing and RBW together. Independent
window and ENBW variation needs a verified second acquisition configuration.

### Experimental comparison with the existing spectrum example

Run `scripts/cargo-local.sh run --locked -p pnm --example generate_sid -- local/sid-measured-v1 --measured`
to produce a separate set of 16 captures. The [measured-background plan](../../../../crates/core/examples/generate_sid/plan/measured.rs)
keeps case 01 byte-identical to the sanitized PNN9 example. Cases 02–16
start from that same source independently. The playback series already
contains moving peaks, so it is excluded. The original 21 controlled
cases remain available through the default command.

Compare each derivative to case 01 in the same theme. Check the amplitude
axis because the viewer can rescale it. Review whether the original gaps,
occupied blocks and background variation are still visible. All 20,736
bins keep their original indices, 29,296.875 Hz spacing, acquisition
metadata and ordering. The source-specific injection supports are inclusive.
The example sums deterministic dB offsets, rounds once to hundredths,
and rejects overflow. No random noise is added. The existing codec writes
the result. The paired manifest records the original grid, injected shapes
and expected parameters. It describes only the added changes. The original
capture has no independent diagnosis and cannot establish field accuracy.

## Experimental Rust preparation

[Downstream preparation](../../../../crates/core/src/pnm/analysis/downstream/sid.rs)
takes one decoded spectrum and a decision for every original bin. The caller
must establish downstream context. Unknown, excluded and unavailable samples
split the working trace. The method never treats a low level as a missing
marker or assumes that a file signature establishes direction.

The requested window span measures the distance between the two outer bin
centers. At 25 Hz spacing, a 50 Hz span uses three bins. A 51 Hz span needs
five bins to keep the center aligned. The minimum span is one RBW. The
[shared DSP](../../../../crates/core/src/common/signal_processing/spectrum.rs)
averages linear power inside each eligible run. Preparation drops all
reflected edge results and leaves the corresponding derived entries empty.
Original levels, including excluded values, remain available at their original
indices. Insufficient support is distinct from a completed negative finding.

[Analytical tests](../../../../crates/core/tests/test_sid_preparation.rs)
cover partial segments, fractional spacing, gaps, acquisition validation and
the allocation limit. Run `scripts/cargo-local.sh test -p pnm --locked --test test_sid_preparation`.
See the [directional regression receipt](direction-regression.json) for
compatibility checks. No classification or field accuracy is implied.

## Experimental candidate analysis

The [theory of operation](../../../reference/fbc-impairments.md) traces each
reported quantity to the acquisition grid and the actual Rust decision rules.

Run `scripts/cargo-local.sh run -p pnm --locked --example sid_report -- PATH [REFERENCE]`
with one PNN9 file and an optional caller-confirmed reference. The
[Rust example](../../../../crates/core/examples/sid_report.rs) uses the
[typed API](../../../../crates/core/src/pnm/analysis/downstream/impairments/mod.rs).
Match the device, channel, version, sample count, grid, ENBW and window before
subtraction. Reference time is recorded separately. The caller must establish
time relevance and expected channel levels. Without a mask the scan is exploratory.

The deterministic [detector](../../../../crates/core/src/pnm/analysis/downstream/impairments/detect.rs)
uses median absolute deviation of first differences to raise the change
threshold above the 3 dB experimental default. Adjacent block medians
distinguish steps from continuous edges. A 30 dB separation is a provisional
gap heuristic. Within a run the algorithm uses a local median, a median
pairwise slope of block levels and signed residual excursions. The
150 kHz default span is adjustable. A localized range starts and ends at
the one-third threshold crossings on original bins. It need not cover the
entire taper of an injected shape. Disjoint flat-loss support can share one
instance. The summary counts the union of inclusive intervals.

The [periodic fit](../../../../crates/core/src/pnm/analysis/downstream/impairments/periodic.rs)
searches a block-averaged level trace of at most 512 samples, requiring
at least four cycles and support in both halves. A second pass searches
the residual for a distinct period. This is a description of amplitude
variation versus frequency. Short runs, brief oscillations, band edges
and channel loading can bias the results. No reflection distance is inferred.
The report caps candidates at 128 and marks truncation explicitly.

The [analytical vectors](../../../../crates/core/tests/test_sid_detection.rs)
exercise masks, union counts, reference matching, known slopes and periods,
stable JSON, invalid inputs and cancellation. All 21 controlled cases
matched the expected class sets **with context** on this development corpus.
Cases 06 and 11 use paired references. Case 18 masks the known boundaries
and exclusion. Case 19 supplies expected slope. Without those last two
controls the automatic scan flags a step and a tilt respectively.
This is a development result. No held-out accuracy is established.
The measured background also produces unverified candidates before injection.
The [preparation recheck](detector-preparation.json) and
[directional recheck](detector-direction.json) preserve previous receipts.

## Desktop implementation

[Session](../../../../apps/qt/src/backend/sid.rs) maintains one worker per
viewer. A new request signals cancellation and replaces any pending minimum
change setting. The queued callback either starts the latest request or
publishes the uncanceled result. Closing a source or destroying the session
invalidates outstanding work. The worker shares immutable capture bytes.
[Reporting](../../../../apps/viewer/src/reports/adapter.rs) checks a source
digest and resolves derived tables separately from measured metadata.
[SID JSON](../../../../apps/viewer/src/measurements/spectrum_analysis/mod.rs)
uses the same exclusive file creation as raw JSON. Status and selection
remain local to the [spectrum panel](../../../../apps/qt/qml/spectrum/SidPanel.qml).
The report includes original center frequencies even when display bins
are decimated. Rapid native replacement under sustained load and human
review remain open.

## Evaluation protocol

Use the fixed revision 1 development catalog. It has already been used in
development and is unsuitable for estimating generalization. Score each of
the twelve shape labels once per capture. Expect a single compound label
for the two periodic components in case 13. Treat context-only controls
as negative. Require matching class and overlapping inclusive support for
a localized hit. Count unmatched predictions and missing labels separately.
Report intersection over union and signed center and width errors without
pass thresholds. Compare magnitude only for like quantities. Threshold
crossings and the full injection support describe different widths.
Withhold acceptance limits until independent labeled evidence is available.

## Linux validation and resource footprint

The [catalog results](../../../reference/fbc-validation.md) distinguish
automatic analysis from a supplied plan and references. See the
[packaged demo](../../../../tests/fixtures/demos/spectrum-sid/README.md)
for input parameters and automatic output. The normal file picker opened
all 21 bundled files. In the native mixed example, selecting the suckout,
isolating and zooming it, then saving SID JSON gave the same 1,686 bytes
as the default Rust example, excluding its terminal newline. Each of 37
inputs was opened in both themes. Presentation checks compared the count
or status against Rust. This is separate from human visual acceptance.

**Build.** The comparison starts at `8a222875f4c45d3a946e0169ffcdf210516e0832`.
Build its Git archive and the SID checkout offline with the same locked
Linux x86-64 dev profile, debug information disabled, Rust 1.100.1 and
Qt 6.8.3. The desktop ELF grew from 51,897,760 to 52,389,928 bytes
(+492,168 bytes, about 0.95%). Paths differ between checkouts. No lockfile
or runtime dependency changes. The new expanded demo occupies 191,447
bytes including 168,755 bytes of binary captures. Through `297d84d`, the source diff across
Rust, Python and QML adds 3,135 lines and removes 11. Of the additions,
724 are in test files, 702 in remaining examples and 1,709 in other files
including embedded tests and build wiring. This count excludes Markdown,
images, JSON, type stubs and generated API pages.

**Runtime.** The installed Linux Python wheel read case 16 in memory
for each corpus. Compare `SpectrumAnalysis.from_bytes(raw)` alone to that
same operation plus `analyze(source).to_json()` and exact equality with
the first result. Warm up ten times per mode, then time 200 repetitions
with the monotonic clock. P95 is the 190th sorted elapsed time. CPU is
process time divided by repetitions. These measurements include binding
and serialization costs. They do not isolate the Rust kernel.

| Input and operation | Median ms | P95 ms | Mean CPU ms |
|---|---:|---:|---:|
| 4,096 bins, decode | 0.0171 | 0.0175 | 0.0181 |
| 4,096 bins, decode and SID | 1.3534 | 1.8737 | 1.4551 |
| 20,736 bins, decode | 0.0699 | 0.1007 | 0.0788 |
| 20,736 bins, decode and SID | 7.1143 | 10.0717 | 7.3683 |

**Memory and lifecycle.** Linux process high-water RSS reached 24,356
KiB for the full wheel run. Qt RSS sampled after each of 37 opens in
two fresh software-rendered sessions peaked at 237,716 KiB. This includes
the app, Qt, file chooser and accessibility support. These are whole
process observations, without an isolated attribution to SID. The worker
shares the capture. Preparation retains an integer center, a double level,
one eligibility value and an optional double mean per bin. Assuming 4, 8,
1 and 16 bytes respectively, these four payloads total about 601,344
bytes at 20,736 bins. A reference adds 165,888 bytes of levels. Additional
masks, temporary fits, vector capacity, the retained result, serialized
JSON and QML objects increase this estimate. There is one active worker
and at most one pending setting. Cancellation discards superseded results.
The observed RSS cannot establish freedom from leaks. Allocation tracing,
drained-state comparisons, long-run stress, maximum-load behavior, native
macOS and Windows runs and release-size measurements remain open.

**Classification limits.** Revision 1 uses robust regression, level steps,
residual support and periodic fitting. K-means and DBSCAN partition values
or neighborhoods but need independent evidence tying partitions to plant
conditions. KDE modes can reflect the channel plan. Isolation scores alone
cannot identify a fault. No trained or unsupervised model was selected.
Independent labeled comparisons and automated corroboration with complex
channel estimates remain open. There is no field or release acceptance.

## Separate statistical comparison protocol

Freeze production code at `297d84d`. Test 24 separately seeded noise
patterns, each with one negative control and one rectangular attenuation.
Use 768 original bins at the sanitized source spacing, seeds 1–24,
alternating ±0.20 and ±1.20 dB discrete uniform noise, attenuation of 5,
9 or 15 dB, and varying location and width. No training or parameter
adjustment. These are in-memory numerical checks, separate from the 21
openable application demos. Use a deterministic one-dimensional two-means
comparator on the same observed dBmV samples. Initialize to the two extremes,
limit to 32 updates and abstain for a constant vector, empty cluster or
separation below 3 dB. No seed or feature scaling is needed for clustering.

Score bin membership in the lower cluster versus the union of SID
filter-like ranges. Count true and false positives, misses and true
negatives against the independent interval. A larger level deficit is
stronger evidence of a low bin. It does not identify a cause. Require
exact edges for low-noise plateaus because each adjacent change is
bounded by 0.40 dB and true edges are at least 4.60 dB. Report
high-noise errors without retrofitting a tolerance. Retain both controls
and positives in the denominator. This test cannot compare behavior
across the other eleven labels.

The [comparison test](../../../../crates/core/tests/test_sid_comparison.rs)
and [source-bound result](independent-intervals.json) cover 36,864 bin
decisions per method. Both recovered the 1,056 positive and 17,376
negative bins at lower noise, and the 900 positive and 17,532 negative
bins at higher noise. Neither method made a bin error in this narrowly
defined trial. Adjacent bins are correlated. These counts are not
independent field trials. Two-means did not improve localization here,
so the comparator stays in tests. SID retains its explicit edge,
continuity, mask and reference rules. The comparison does not validate
the other classes or justify fitting a general clustering model.

## Checkpoint commits

For each independently accepted checkpoint, review the complete diff, ARC,
fixture provenance and validation results. Check the save helper’s staging
scope for unrelated edits and private inputs. Prepare a separate
`tools/git/git-save.sh --commit-msg` command naming the checkpoint, changes
and checks run. Run the helper locally for each verified checkpoint under the current user authorization.
After each save, verify the full SHA, exact message and changed paths with
`git log -1 --format=fuller --name-status` and record the result in the next
handoff. Keep pushes, tags and releases separate.

### Verified local history

- `bb1e1a748c6c0c9f4b2c14edcb8820c620039970` — Feature: Establish experimental FBC SID foundation
- `fc1f408dd06609e8dc84f355186dff52e291eb2e` — Feature: Detect experimental FBC spectrum candidates

- `51bcae46945b32cbede0425f48f474faef35c28d` — Documentation: Explain experimental FBC analysis

- `3d3c20fd3df303fefb0034954240c41201a3777f` — Feature: Expose experimental FBC analysis in Python

- `a06d3b0e784fdcee4795980a048beace4bf97766` — Feature: Show experimental SID in Spectrum Analyzer

- `297d84d241b1bc95e70c0a4c234a2344fa028586` — Feature: Bundle experimental FBC spectrum demos

## Expansion protocol

[Assessment and evidence matrix](expansion.md) · [Frozen baseline](baseline-v1.json)
The sequence is assessment, generation, reflections, noise, products,
transitions, APIs, desktop and scoring. Keep the existing engine and public
v1 reports intact. No additional runtime dependencies or worker pools.

- `77692bc841c98789ae5e236de19339673be57d0c` — Documentation: Map experimental FBC evidence

- `5905d0b055ef45b96d9486d252db92934dbfadc4` — Feature: Generate split experimental FBC cases

- `37b6926898f904d0f89a873b11ba5911d498d268` — Feature: Measure experimental nonuniform ripple

- `3f06c0ae0cde692387fe9633a6fe08d93c3fa625` — Feature: Localize experimental FBC excess energy

- `3229e3478d76311d767377f6c232b1c973799acb` — Feature: Match experimental spectral products

- `b7dd23f7a2a69b2eee6dae8e903d6925a48cd2c3` — Feature: Resolve sampled filter and level boundaries

- `2d5ef648612394037c7aa203884e7a153aafee7f` — Feature: Expose experimental SID evidence in Python

- `68a5f89b0672e3852411141c334c1da6ba2d2de9` — Feature: Present experimental evidence in Spectrum Analyzer

## Current handoff

Checkpoint: SID-08
Scope: I. Evaluate frozen detectors on independent splits, verify original bytes and record resource costs.
Baseline: 68a5f89b0672e3852411141c334c1da6ba2d2de9
Revision: Compare the working tree with the baseline and inspect the latest commit affecting this design.
State: Partially implemented
Verified: Revision 2 passed Linux validation, 54 contextual parity comparisons and 108 native imports. See the [split results](expansion.md#frozen-results). Revision 1 follows. Eight independent input and window checks passed. Generated 21 paired captures and truth manifests twice with identical bytes. Loaded all 21 through the native Spectrum Analyzer and captured each in both themes. The overlay review pages are `local/fbc-review/RAVEN-SID-Controlled.html` and `local/fbc-review/RAVEN-SID-Measured.html`. Review checkboxes remain user-owned.
Partial: Revision 2 human review is available at `local/exp/RAVEN-FBC-review.html`. Background wave and excess targets were missed. User review pending for each synthetic input. Desktop and scientific acceptance remain open. Installed Python parity passed for all 37 examples.
Preserved: Original ARC records, PNM codec and JSON, measured bins, historical examples and scientific evidence.
Validation: [New interval pairs](independent-intervals.json), [Linux demos](demo-validation.json), [catalog](catalog-validation.json), [desktop](sid-demo-sid-05.json) and [wheel](wheel-validation.json).
Blockers: Human review remains open. Research inputs are preserved under ignored local/research/sid/.
Decisions: Use measured backgrounds for desktop review and controlled synthetic cases for numerical checks.
Next: Review native cases and obtain independently labelled measurements before assessing field accuracy. Do not tune on the frozen evaluation set.
Recovery: Recheck Git changes, the source digest, prior receipts and task dependencies before resuming.
Commands: Run `git status --short`, `scripts/validation-python.sh tools/development/arc.py --check-changes` and `git diff --check`.
Builds: Allowed
Tests: Allowed
Local commit: Allowed
Push: Withheld
Release: Withheld
