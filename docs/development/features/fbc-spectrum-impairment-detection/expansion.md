# Experimental FBC classification evidence

[Engineering owner and original ARC](design.md) · [Frozen records](baseline-v1.json) · [Original results](../../../reference/fbc-validation.md)

## Assessment before expansion

| Owner | Verified baseline | Gap and proposed change | Risk |
|---|---|---|---|
| Rust impairments | Twelve shapes, masked runs and two periodic components | Add a typed evidence view over the existing analysis | Discontinuities mimic waves |
| Generator revision 1 | 21 controlled files and 16 background examples | Add independent splits and waveform synthesis through the codec | Synthetic labels cannot identify devices |
| Rust analyze and analyze_cancelable, Python analyze | Config, optional mask and reference, strict schema 1.0 | Opt-in expanded API and native binding | Keep existing serializers unchanged |
| Qt and engineering report | One worker, cancel, zoom and exclusive export | Show evidence and alternatives from the same result | Bound added fitting and presentation cost |
| Validation | 15 hits, 3 extras, 2 misses automatically and 17 hits with context | Score withheld variants once after freezing production code | No independent field labels |

On 02d6ced, the installed wheel reproduced the baseline counts and all
automatic candidate values matched direct Rust. All 21 binary and manifest
hashes, ordered candidates and original automatic serialization digests are
retained. No new library is planned. Compare native executable bytes, warm
timing, peak RSS and package cost under the same local toolchain.

## Evidence matrix

[SID report](https://account.cablelabs.com/server/alfresco/803efe86-248c-4750-a50f-136001ca8f17)
§4 pp. 13–15 supplies the taxonomy. P means the [PNM primer](https://account.cablelabs.com/server/alfresco/4f3782eb-a1d7-4398-bc21-6d12bb70f915).
S means [SCTE 280](https://volpefirm.com/wp-content/uploads/2024/12/SCTE_280_2022.pdf).
Section and PDF page numbers follow each method. All rows share Rust,
native Python and the existing Spectrum Analyzer. Numbers identify revision
1 examples. Names identify the expansion series. Observations are measured
features. Candidate and ambiguous rows require the listed corroboration.
Physical attribution without it is unsupported. Missing required inputs
mean insufficient evidence.

| Class | Observable and Rust method | Example / confounder | Possible interpretation and corroboration | Disposition |
|---|---|---|---|---|
| Adjacency | adjacency, level step and plan deviation P 5.2.6.3 p35 | 15 / 18 | misalignment, check assigned levels | provisional without plan |
| Tilt | tilt, robust trend S 9.8 p54 | 02–03 / 19 | cable loss, check design slope | observable |
| Filter | filter_like, attenuation and transitions S 9.2 pp27–30 | 14, low, high, pass, stop / planned | trap, verify service and diplex map | candidate |
| Roll-off | roll_off or roll_on, edge residual S 9.6 p47 | 04–05 / diplexer | component bandwidth, check sweep | observable |
| Flat loss | flat_loss, paired difference S 9.9 p56 | 06 / gain offset | attenuation, verify calibrated levels | candidate with reference |
| Suckout | suckout, local depression S 9.3 p31 | 07–08 / intentional notch | mismatch, compare channel estimate | candidate |
| Resonant peaking | peaking, local maximum S 9.5 p43 | 09 / carrier | grounding resonance, inspect bonding | ambiguous |
| Ingress noise | narrowband_ingress or excess band P 5.2.6.6 p43, S 9.4 pp34–38 | 10, excess / occupancy | external energy, compare timing and local allocation | ambiguous |
| Nonlinear noise | product coincidence S 9.4.7 p39, P 5.8.4.4 p94 | polynomial / linear | distortion or unrelated carrier, vary drive and verify input tones | ambiguous |
| Amplified noise | floor_elevation or excess band P 5.6.4.1 p75 | 11, floor / receiver gain | amplifier or pickup, measure input and output | ambiguous |
| Amplitude ripple | ripple, harmonic projection S 9.7 p50 | 12 / level steps | echo, compare complex response | observable |
| Water wave cable | irregular modulation S 9.7.3 pp53–54 | chirp / compound | wet cable or mismatch, inspect cable and neighbors | unsupported cause |
| Water wave node | irregular modulation S 9.7.3 pp53–54 | envelope / compound | shared node or multiple echoes, compare devices and inspect node | unsupported cause |
| Compound wave | compound_ripple, two fits S 9.7.1 p51 | 13 / chirp | multiple paths, check channel estimation | candidate |
| Non-uniform wave | varying fitted periods or amplitude S 9.7.2 p52 | chirp, envelope / 12 | changing reflection strength, compare phase | observable modulation |

SID §5.3.4.4 p91 motivates residual variation. Its example does not uniquely
identify water. No amplitude-only delay inversion, geographic assumption or
automatic capture pairing is justified. The prior seeded two-means trial
showed no localization benefit. DBSCAN needs density calibration, KDE
modes confound planned occupancy and isolation scores have no calibrated
cause mapping. No ML method has demonstrated a held-out advantage here.

## Frozen evaluation protocol

Run development and measured injections separately. Reserve independent
seeds and dimensions for held-out cases. Match each observable label per
capture with overlapping inclusive support. Score detection separately from
support IoU, midpoint, inclusive width and signed change errors. Count
negative captures with any finding, including legacy findings. Do not tune
on withheld results. Require unchanged v1 bytes, original-bin membership,
repeatability and zero codec drift. No universal field limits are asserted.

## Reading the new evidence

For a contiguous eligible run with at least 384 bins, remove a least-squares
line in each quarter. Fit the original harmonic basis at 0.4 times the
configured dB threshold. Require four supported fits with monotone periods
and max/min period ≥1.25 or amplitude ratio ≥1.8 (either ratio still requires
monotone periods). Report the four periods and largest fitted amplitude.
A stationary sum may beat. The original full-run candidates remain visible
and are correlated observations, never independent votes for a fault.

Let g be RBW divided by spacing, rounded up to at least one bin. An upward
jump followed by a downward jump of at least the configured change within
4g to one fifth of a run gives a possible excess band. Average the two
inside-minus-outside median differences over 2g shoulders. Reject changes
of 24 dB or more as potential occupancy. A named allocation only records
center overlap. For an explicitly paired grid subtract reference from
measurement in dB, then subtract the mean of the two outer 4g medians.
Require an interior run of at least 8g above threshold. This rejects a
constant gain shift but requires stable edges. Neither method proves noise.
These are exploratory thresholds, not DOCSIS limits.

For coherent samples x (sum of two cosines), the waveform generator uses
y = x + 0.4x² + 0.2x³ in mV with coefficients in reciprocal powers of mV.
Project onto the rectangular DFT grid and express RMS magnitude relative
to 1 mV. The linear control omits both powers. For input tones a,b (also
allow a=b), predict |a±b| and |2a±b| in Hz. Require two distinct nearest
interior bins within max(RBW, half spacing) of predictions, away from
fundamentals, each at least max(6 dB, configured change) above both
neighbors. With no tone list infer two isolated peaks only when both
exceed the third by that threshold. Inference is circular evidence.
Products report prominence, not input power or distortion ratio. Leakage,
broadening, coincident carriers and unknown drive prevent causal inference.

For one or two abrupt jumps above threshold require stable plateaus
(all samples within half threshold of the median, at least eight bins
and four RBWs). Compare adjacent medians or the center to the mean of
matching outer levels. Report attenuated bins at 9 to under 24 dB
(and at least the configured threshold). The complement within the
run is the pass region. The midpoint between neighboring centers,
one sample interval and signed finite difference in dB/MHz describe
the sampled edge. True skirt width below RBW remains unresolved.
Smooth skirts remain provisional roll observations. A planned notch
is spectrally identical to the injected stop response.

Supply expected_step_db only for an isolated pair of occupied plateaus,
right minus left. A single boundary then uses measured minus expected
change and the configured threshold. The expanded view replaces generic
adjacency in that mode. Without a plan a step remains provisional.
For paired rises the slope uses last minus first quarter medians divided
by the distance between those quarters in MHz. Broadband growth without
known occupancy and input level cannot identify clipping, CPD, CSO or CTB.

## Frozen results

[Native gallery and demo instructions](../../../reference/fbc-evidence.md) · [Per-capture evidence](split-validation.json) · [Executable scorer](../../../../bindings/python/examples/score_sid.py)

Freeze the Rust analysis at b7dd23f, prior to examining held-out output.
Run the generator as in the gallery. From the root with the installed wheel use

```bash
local/python-qa/bin/python -I bindings/python/examples/score_sid.py local/sid-study
```

Use automatic mode for the desktop comparison. The contextual run supplies
the two waveform frequencies, the 4 dB planned step for the two adjacency
cases and a paired clean reference only for the floor test. No truth
interval enters detection. The two 24-file sets share model families,
including controls with the same allocation, but vary seed, dimensions,
window metadata, amplitudes and support. These are withheld parameter
variants, not independent field data. All six background cases reuse
one sanitized measurement. No thresholds were adjusted on held-out scores.

Count each capture once per label. Union all inclusive ranges of the same
label. Require nonempty intersection for a hit. A disjoint prediction
counts both an extra and a miss. FPR divides false alarms on label-negative
cases by all such cases. Precision is TP/(TP+FP) and recall TP/(TP+FN).
An em dash means no denominator or comparable scalar. On matches, average
intersection over union, absolute centroid and summed width errors in Hz,
and absolute dB error per capture. Use planned residual for level mismatch.
Do not compare changing amplitudes or peak prominence with a fixed
insertion gain. Count controls with any finding separately. The class
scores below concern the nine additional signatures only.

| Split and mode | TP | FP | FN | Precision | Recall | Controls with new findings | Controls with any finding |
|---|---:|---:|---:|---:|---:|---:|---:|
| dev-context | 13 | 1 | 0 | 0.9286 | 1 | 1/12 | 4/12 |
| dev-automatic | 11 | 2 | 2 | 0.8462 | 0.8462 | 1/12 | 5/12 |
| held-context | 13 | 1 | 0 | 0.9286 | 1 | 1/12 | 4/12 |
| held-automatic | 11 | 2 | 2 | 0.8462 | 0.8462 | 1/12 | 5/12 |
| measured-context | 1 | 6 | 5 | 0.1429 | 0.1667 | 1/1 | 1/1 |
| measured-automatic | 0 | 6 | 6 | 0 | 0 | 1/1 | 1/1 |

Both automatic scans miss floor rise without a pair and level mismatch
without the expected level. The adjacent step also resembles a high-pass
edge. Intentional filtering is the band-stop extra in both modes.
Automatic controls with indications include the aligned pair, both
occupancy blocks, the planned filter and the slope control. The aligned
pair clears with context. A measured background is not known fault-free.
On it the automatic path missed all six injected label targets. With
context only the 500–2099 floor change was recovered. Existing spectral
structure produces disjoint excess detections even on the unmodified
capture. The full-run quarter fit misses modulation confined to part
of this record. Field accuracy and unattended fault diagnosis remain
unsupported. A reference-free magnitude scan should be reviewed manually.

### Contextual per-class scores

| Split | Shape | TP | FP | FN | Precision | Recall | FPR | IoU | Center Hz | Width Hz | dB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| dev | irregular_wave | 3 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | — |
| dev | excess_band | 3 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0.3242 |
| dev | floor_rise | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |
| dev | product | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | — |
| dev | low_pass | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |
| dev | high_pass | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |
| dev | band_pass | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |
| dev | band_stop | 1 | 1 | 0 | 0.5 | 1 | 0.0435 | 1 | 0 | 0 | 0 |
| dev | level_mismatch | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |
| held | irregular_wave | 3 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | — |
| held | excess_band | 3 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0.69 |
| held | floor_rise | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |
| held | product | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | — |
| held | low_pass | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |
| held | high_pass | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |
| held | band_pass | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |
| held | band_stop | 1 | 1 | 0 | 0.5 | 1 | 0.0435 | 1 | 0 | 0 | 0 |
| held | level_mismatch | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |
| measured | irregular_wave | 0 | 0 | 3 | — | 0 | 0 | — | — | — | — |
| measured | excess_band | 0 | 6 | 2 | 0 | 0 | 1 | — | — | — | — |
| measured | floor_rise | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |
| measured | product | 0 | 0 | 0 | — | — | 0 | — | — | — | — |
| measured | low_pass | 0 | 0 | 0 | — | — | 0 | — | — | — | — |
| measured | high_pass | 0 | 0 | 0 | — | — | 0 | — | — | — | — |
| measured | band_pass | 0 | 0 | 0 | — | — | 0 | — | — | — | — |
| measured | band_stop | 0 | 0 | 0 | — | — | 0 | — | — | — | — |
| measured | level_mismatch | 0 | 0 | 0 | — | — | 0 | — | — | — | — |

Automatic per-class scores and all case-level counts are in the linked
JSON. Both modes repeated identically. Digital edges and coherent lines
on the injected grid explain exact support on matched cases. This does
not establish sub-bin resolution. The mixed case biases edge prominence
because the shoulder samples include ripple.

### Original shapes and compatibility

Across the 21 original captures, automatic v1 scores remain 15 hits,
3 extras and 2 misses. Channel plan, expected tilt and reference context
give 17 hits, zero extras and zero misses. Both automatic and contextual
records match the frozen set. The automatic Rust v1 serializer is byte
identical. The new view adds one overlapping excess observation to case
10 and changes no v1 candidate. The two labels share bins.
The following contextual scores use the original reference support and
center, width and magnitude definitions. Original automatic payloads,
parameters and errors are linked above.

| Shape | TP | FP | FN | Precision | Recall | FPR | Mean IoU | Center MAE Hz | Width MAE Hz | MAE dB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| adjacency | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0.02 |
| compound_ripple | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0.003 |
| filter_like | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0.02 |
| flat_loss | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |
| floor_elevation | 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0 |
| narrowband_ingress | 1 | 0 | 0 | 1 | 1 | 0 | 0.8537 | 0 | 150000 | 0.84 |
| peaking | 1 | 0 | 0 | 1 | 1 | 0 | 0.7855 | 0 | 2150000 | 0.08 |
| ripple | 2 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0.0113 |
| roll_off | 1 | 0 | 0 | 1 | 1 | 0 | 0.9343 | 900000 | 1800000 | 0.1868 |
| roll_on | 1 | 0 | 0 | 1 | 1 | 0 | 0.9321 | 850000 | 1700000 | 0.1399 |
| suckout | 3 | 0 | 0 | 1 | 1 | 0 | 0.7997 | 12500 | 2825000 | 0.2465 |
| tilt | 3 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 0.0099 |

### Execution and resource record

On Linux x86-64 with the locked Rust 1.100.1 dev toolchain and Qt 6.8.3,
production Rust, QML and Python paths changed by +950/−31 lines from
02d6ced through 68a5f89. The debug desktop executable increased from
52,534,512 to 52,919,144 bytes (+384,632, 0.73%). The 30 additional
installed demo pairs add 330,555 bytes. Twelve documentation images
add 1,467,619 bytes outside the installed demos. No dependency, lock,
codec, MERLIN or workflow changes. Final installer size is unmeasured.

Run the original sid_report executable and the new sid_evidence against
the same files with stdout discarded. Include startup, parsing and JSON.
Use two warmups, then median of 20 wall-clock and wait4 user+system
measurements. CPU percentage is per process relative to one core.
Report the largest RSS from ten separate GNU time runs in KiB.

| File | Version | Wall ms | CPU ms | CPU % | Peak KiB |
|---|---|---:|---:|---:|---:|
| dev/mixed | v1 | 3.356 | 3.273 | 97.5 | 3200 |
| dev/mixed | v2 | 5.531 | 5.457 | 98.5 | 3584 |
| measured/clean | v1 | 16.604 | 16.514 | 99.5 | 5632 |
| measured/clean | v2 | 23.614 | 23.460 | 99.4 | 6016 |

The observed extra 2.2–7.0 ms runs on the existing single SID worker.
The expanded scan adds linear scratch space for the grid, levels, optional
reference, projections and union mask. Results are capped at 256 findings.
After opening 54 files per theme without restarting, whole-process RSS
went from 221,532 to 236,828 KiB in light and 222,184 to 239,956 KiB in
dark. These snapshots include caches. Isolated UI retention, allocation
counts, long soak stability and non-Linux costs remain unknown.

The full Linux gate passed with 152 CI tooling, 66 release helper, 35 Git
helper, 102 installer/SDK, 36 installed Python, 249 QML and 11 native
Qt tests. Rustfmt, Clippy, workspace tests, 11 codec goldens, binary
round trips, parity, Sphinx, ARC, footprint, CLI and desktop builds passed.
Rustdoc and the generator, comparison and SID integration tests ran separately.
Direct Rust JSON equaled installed Python across all 54 contextual cases.
All 108 native imports agreed with Rust counts or status. Selecting
excess in dev/mixed, isolating, zooming and exporting from Qt produced
43,875 bytes identical to Rust without the example newline. Nonfatal QML
warnings in other controls remain in the test log. No cross-platform
packages, live field validation or human sign-off were performed.
