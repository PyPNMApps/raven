# Experimental FBC detection results

[Theory and equations](fbc-impairments.md) · [Spectrum Analyzer controls](../ui/measurements/spectrum-analyzer/README.md) · [Capture catalog and parameters](../../tests/fixtures/demos/spectrum-sid/README.md)

[Expanded experimental classification, native gallery and paired examples](fbc-evidence.md)

**Start with 16-mixed.bin.** Open the file from the installed
`files/demo/spectrum/sid` directory or the source catalog. The automatic
run finds a tilt, a periodic ripple and a local depression. Select the
suckout and choose **Isolate**. Its threshold crossings span bins 1690–2309,
inside the injected support of 1600–2400. Use **Zoom** to inspect the dip,
then **SID JSON** to save the exact evidence separately from the capture.

## Native spectrum examples

Each link opens an unannotated Linux Qt view of the revision 1 synthetic
capture. Shading and table values come from the automatic Rust run. The
catalog above lists both the injected regions and the displayed bounds.

| Input | Light | Dark |
|---|---|---|
| 01-clean.bin | [Light view](fbc-examples/01-clean-light.png) | [Dark view](fbc-examples/01-clean-dark.png) |
| 02-positive-tilt.bin | [Light view](fbc-examples/02-positive-tilt-light.png) | [Dark view](fbc-examples/02-positive-tilt-dark.png) |
| 07-narrow-suckout.bin | [Light view](fbc-examples/07-narrow-suckout-light.png) | [Dark view](fbc-examples/07-narrow-suckout-dark.png) |
| 10-ingress.bin | [Light view](fbc-examples/10-ingress-light.png) | [Dark view](fbc-examples/10-ingress-dark.png) |
| 12-ripple.bin | [Light view](fbc-examples/12-ripple-light.png) | [Dark view](fbc-examples/12-ripple-dark.png) |
| 16-mixed.bin | [Light view](fbc-examples/16-mixed-light.png) | [Dark view](fbc-examples/16-mixed-dark.png) |

## What does context change?

These 21 development captures were used during implementation. Their scores
measure recovery of known injections on this catalog. There is no independent
field accuracy estimate. Each capture contributes twelve possible shape
labels, giving 252 decisions with 17 positives. Compound ripple counts once.
The mixed example contributes three positives. Context without an injection
counts as negative. A hit requires the expected label and overlapping
inclusive support. Each tested label occurs at most once per capture.

| Run | Hits | False positives | Misses | True negatives | Precision | Recall | False positive rate | Miss rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Automatic | 15 | 3 | 2 | 232 | 83.33% | 88.24% | 1.28% | 11.76% |
| With supplied context | 17 | 0 | 0 | 235 | 100% | 100% | 0% | 0% |

Precision divides hits by predictions. Recall and miss rate divide hits
and misses respectively by 17. The false positive rate divides extra
labels by 235. At the capture level, two of six negative controls triggered
an automatic finding. The class-level denominator makes false alarms look
less frequent than they are to a user opening a control file.

- **06** has uniform loss. Its shape alone gives no indication of the missing
  level. Pair it with 01 to recover −8 dB.
- **11** looks like a filter in isolation. Pairing it with the lower vacant
  band in 17 reveals an 18 dB rise. This confusion contributes both an
  extra label and a miss.
- **18** produces an adjacency candidate at a planned transition. **19**
  produces tilt at the expected slope. Supplying the plan removes both.

## Localization and magnitude

Each row below uses supplied context. Intersection over union (IoU) divides
the number of shared bins by the number in either interval. The center is
the midpoint of the endpoint frequencies. Width is the inclusive bin count
times spacing. Errors are detected minus injected. The magnitude column
compares signed change, including the primary fitted amplitude for periodic
cases. It does not measure severity or confidence.

| Case | Shape | Detected bins | IoU | Center error, kHz | Width error, kHz | Change error, dB |
|---|---|---|---:|---:|---:|---:|
| 02 | tilt | 0–4095 | 1.000 | 0 | 0 | -0.007 |
| 03 | tilt | 0–4095 | 1.000 | 0 | 0 | -0.020 |
| 04 | roll_off | 3072–4095 | 0.934 | 900 | -1800 | 0.187 |
| 05 | roll_on | 0–932 | 0.932 | -850 | -1700 | 0.140 |
| 06 | flat_loss | 0–4095 | 1.000 | 0 | 0 | 0.000 |
| 07 | suckout | 1108–1172 | 0.802 | 0 | -400 | 0.110 |
| 08 | suckout | 1670–2328 | 0.823 | -25 | -3550 | -0.050 |
| 09 | peaking | 2643–2957 | 0.786 | 0 | -2150 | 0.080 |
| 10 | narrowband_ingress | 1893–1927 | 0.854 | 0 | -150 | -0.840 |
| 11 | floor_elevation | 1400–2400 | 1.000 | 0 | 0 | 0.000 |
| 12 | ripple | 0–4095 | 1.000 | 0 | 0 | -0.009 |
| 13 | compound_ripple | 0–4095 | 1.000 | 0 | 0 | 0.003 |
| 14 | filter_like | 1500–2700 | 1.000 | 0 | 0 | -0.020 |
| 15 | adjacency | 2048–4095 | 1.000 | 0 | 0 | -0.020 |
| 16 | tilt | 0–4095 | 1.000 | 0 | 0 | 0.004 |
| 16 | suckout | 1690–2309 | 0.774 | -12.5 | -4525 | 0.579 |
| 16 | ripple | 0–4095 | 1.000 | 0 | 0 | -0.014 |

The mixed dip is 4.525 MHz narrower than the injected support. Its center
moves by only 12.5 kHz. The two measurements answer different questions.
The injection includes weak tails below the detector threshold. In case
13 the fitted periods are 6.400 and about 1.998 MHz for inputs of 6.400
and 2.000 MHz. These observations do not define acceptance tolerances.

## Reproduce the comparison

Use the [Rust generator and tests](../../crates/core/examples/generate_sid)
and a fresh destination. The generator uses the existing codec. The
[controlled test](../../crates/core/examples/generate_sid/tests.rs) defines
expected classes independently of the analysis output.

```bash
scripts/cargo-local.sh test --locked -p pnm --example generate_sid
scripts/cargo-local.sh run --locked -p pnm --example generate_sid -- local/sid-revision-1
scripts/cargo-local.sh run --locked -p pnm --example sid_report -- local/sid-revision-1/16-mixed.bin
scripts/cargo-local.sh run --locked -p pnm --example sid_report -- local/sid-revision-1/06-flat-loss.bin local/sid-revision-1/01-clean.bin
```

For the automatic column run each file alone. For the context column use
the [Rust-backed Python API](../generated/python-api/spectrum-latency.html)
or the Rust test. Set every bin to downstream. In 18 exclude bins 960,
1900–1980 and 3072. In 19 set expected slope to 9 / 102.375 dB/MHz. Pair
06 and 11 as above. Keep the remaining defaults. Recompute each row using
the matching truth JSON. Case 21 tests a coarser grid and double the RBW.
Separate [Rust vectors](../../crates/core/tests/test_sid_detection.rs)
exercise unavailable bins and disjoint analysis regions.

The 16 measured-background examples from the generator's `--measured`
mode are excluded from these rates. The original sanitized file already
produces 13 unconfirmed candidates. Only injected changes are known.
An independent labeled corpus, wider acquisition settings and reviewed
per-class tolerances are still needed. Do not infer physical distance
from amplitude ripple. Check a compatible complex channel estimate
separately before drawing conclusions.
