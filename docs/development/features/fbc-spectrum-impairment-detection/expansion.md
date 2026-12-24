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
