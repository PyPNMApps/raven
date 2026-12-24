# Experimental FBC evidence guide

[Original validation](fbc-validation.md) · [Methods and 15-class matrix](../development/features/fbc-spectrum-impairment-detection/expansion.md) · [Python API](../python-api/spectrum-latency.rst)

In Spectrum Analyzer open **expansion/dev/mixed.bin** from the SID demo
folder. Select **excess band**, choose **Isolate**, then **Zoom**. Compare
the elevated 89–100.75 MHz region with the changing ripple. Select another
row for its alternatives, evidence limits and next measurement. The
summary counts findings. A finding can occupy several rows. **SID JSON**
saves all ranges even if the engineering report reaches its 128-row
display limit. The threshold field and rerun control apply to the complete
capture. Cancel stops the worker. Automatic results have no plan or
paired reference. Use the APIs for those inputs.

## Native Spectrum Analyzer

These Linux Qt views show the raw spectrum with native automatic bands.
The stop and pass examples show attenuated regions. The polynomial
example uses inferred tones. The linear control has no product group.

- Mixed [light](fbc-evidence/mixed-light.png) · [dark](fbc-evidence/mixed-dark.png)
- Chirp [light](fbc-evidence/chirp-light.png) · [dark](fbc-evidence/chirp-dark.png)
- Polynomial [light](fbc-evidence/polynomial-light.png) · [dark](fbc-evidence/polynomial-dark.png)
- Pass [light](fbc-evidence/pass-light.png) · [dark](fbc-evidence/pass-dark.png)
- Stop [light](fbc-evidence/stop-light.png) · [dark](fbc-evidence/stop-dark.png)
- Excess [light](fbc-evidence/excess-light.png) · [dark](fbc-evidence/excess-dark.png)

## Reproduce the experiments

Run from the repository root with a fresh output directory. The generator
uses the sanitized spectrum fixture as its acquisition template. Only the
measured split retains its actual amplitudes. For partial injections use
x relative to the first injected sample, normalized by injection length.
The occupancy controls approximate level blocks at two downstream
frequency plans. They do not simulate DOCSIS modulation.

```bash
scripts/cargo-local.sh run --locked -p pnm --example generate_sid -- local/sid-study --expansion
scripts/cargo-local.sh run --locked -p pnm --example sid_evidence -- local/sid-study/dev/mixed.bin
printf '%s\n' '{}' > local/sid-study/context.json
scripts/cargo-local.sh run --locked -p pnm --example sid_evidence -- local/sid-study/dev/floor.bin local/sid-study/context.json local/sid-study/dev/clean.bin
```

With the native wheel installed, run the same paired measurement.

```python
from pathlib import Path
from raven_pnm import SpectrumAnalysis
from raven_pnm.sid import analyze_evidence

folder = Path("local/sid-study/dev")
capture = SpectrumAnalysis.from_file(folder / "floor.bin")
reference = SpectrumAnalysis.from_file(folder / "clean.bin")
report = analyze_evidence(capture, reference=reference)
for finding in report.findings:
    print(finding.shape, finding.ranges, finding.alternatives, finding.limitation)
```

## Revision 2 catalog

Each truth file records the source SHA-256, generator settings, intended
observables and control intervals separately from detection. The last
column counts automatic results including the original shapes. Compare
the floor example to its paired run above. Control responses, especially
planned notches, illustrate potential nuisance indications.

| Capture | Truth and controls | Automatic shapes × count |
|---|---|---|
| [dev/adjacent](../../tests/fixtures/demos/spectrum-sid/expansion/dev/adjacent.bin) | [level_mismatch](../../tests/fixtures/demos/spectrum-sid/expansion/dev/adjacent.truth.json) | high_pass × 1, adjacency × 1 |
| [dev/aligned](../../tests/fixtures/demos/spectrum-sid/expansion/dev/aligned.bin) | [plan_control](../../tests/fixtures/demos/spectrum-sid/expansion/dev/aligned.truth.json) | adjacency × 1 |
| [dev/chirp](../../tests/fixtures/demos/spectrum-sid/expansion/dev/chirp.bin) | [irregular_wave](../../tests/fixtures/demos/spectrum-sid/expansion/dev/chirp.truth.json) | peaking × 35, tilt × 1, irregular_wave × 1, suckout × 34 |
| [dev/clean](../../tests/fixtures/demos/spectrum-sid/expansion/dev/clean.bin) | [background](../../tests/fixtures/demos/spectrum-sid/expansion/dev/clean.truth.json) | none |
| [dev/docsis31](../../tests/fixtures/demos/spectrum-sid/expansion/dev/docsis31.bin) | [sc_qam_control, ofdm_control](../../tests/fixtures/demos/spectrum-sid/expansion/dev/docsis31.truth.json) | adjacency × 1 |
| [dev/docsis40](../../tests/fixtures/demos/spectrum-sid/expansion/dev/docsis40.bin) | [sc_qam_control, ofdm_control](../../tests/fixtures/demos/spectrum-sid/expansion/dev/docsis40.truth.json) | adjacency × 1 |
| [dev/envelope](../../tests/fixtures/demos/spectrum-sid/expansion/dev/envelope.bin) | [irregular_wave](../../tests/fixtures/demos/spectrum-sid/expansion/dev/envelope.truth.json) | ripple × 1, irregular_wave × 1 |
| [dev/excess](../../tests/fixtures/demos/spectrum-sid/expansion/dev/excess.bin) | [excess_band](../../tests/fixtures/demos/spectrum-sid/expansion/dev/excess.truth.json) | adjacency × 1, excess_band × 1 |
| [dev/floor](../../tests/fixtures/demos/spectrum-sid/expansion/dev/floor.bin) | [floor_rise](../../tests/fixtures/demos/spectrum-sid/expansion/dev/floor.truth.json) | adjacency × 1 |
| [dev/gain](../../tests/fixtures/demos/spectrum-sid/expansion/dev/gain.bin) | [gain_control](../../tests/fixtures/demos/spectrum-sid/expansion/dev/gain.truth.json) | none |
| [dev/gap](../../tests/fixtures/demos/spectrum-sid/expansion/dev/gap.bin) | [gap_control](../../tests/fixtures/demos/spectrum-sid/expansion/dev/gap.truth.json) | none |
| [dev/high](../../tests/fixtures/demos/spectrum-sid/expansion/dev/high.bin) | [high_pass](../../tests/fixtures/demos/spectrum-sid/expansion/dev/high.truth.json) | high_pass × 1, adjacency × 1 |
| [dev/linear](../../tests/fixtures/demos/spectrum-sid/expansion/dev/linear.bin) | [background](../../tests/fixtures/demos/spectrum-sid/expansion/dev/linear.truth.json) | none |
| [dev/low](../../tests/fixtures/demos/spectrum-sid/expansion/dev/low.bin) | [low_pass](../../tests/fixtures/demos/spectrum-sid/expansion/dev/low.truth.json) | adjacency × 1, low_pass × 1 |
| [dev/mild](../../tests/fixtures/demos/spectrum-sid/expansion/dev/mild.bin) | [weak_control](../../tests/fixtures/demos/spectrum-sid/expansion/dev/mild.truth.json) | none |
| [dev/mixed](../../tests/fixtures/demos/spectrum-sid/expansion/dev/mixed.bin) | [excess_band, irregular_wave](../../tests/fixtures/demos/spectrum-sid/expansion/dev/mixed.truth.json) | ripple × 1, irregular_wave × 1, suckout × 25, adjacency × 1, excess_band × 1, tilt × 1, peaking × 26 |
| [dev/multiple](../../tests/fixtures/demos/spectrum-sid/expansion/dev/multiple.bin) | [excess_band, excess_band](../../tests/fixtures/demos/spectrum-sid/expansion/dev/multiple.truth.json) | adjacency × 2, excess_band × 2 |
| [dev/partial](../../tests/fixtures/demos/spectrum-sid/expansion/dev/partial.bin) | [background](../../tests/fixtures/demos/spectrum-sid/expansion/dev/partial.truth.json) | none |
| [dev/pass](../../tests/fixtures/demos/spectrum-sid/expansion/dev/pass.bin) | [band_pass, band_pass](../../tests/fixtures/demos/spectrum-sid/expansion/dev/pass.truth.json) | band_pass × 1, adjacency × 1 |
| [dev/planned](../../tests/fixtures/demos/spectrum-sid/expansion/dev/planned.bin) | [intentional_control](../../tests/fixtures/demos/spectrum-sid/expansion/dev/planned.truth.json) | filter_like × 1, band_stop × 1 |
| [dev/polynomial](../../tests/fixtures/demos/spectrum-sid/expansion/dev/polynomial.bin) | [product, product, product, product, product, product, product, product, product](../../tests/fixtures/demos/spectrum-sid/expansion/dev/polynomial.truth.json) | product × 9 |
| [dev/slope](../../tests/fixtures/demos/spectrum-sid/expansion/dev/slope.bin) | [slope_control](../../tests/fixtures/demos/spectrum-sid/expansion/dev/slope.truth.json) | tilt × 1 |
| [dev/stop](../../tests/fixtures/demos/spectrum-sid/expansion/dev/stop.bin) | [band_stop](../../tests/fixtures/demos/spectrum-sid/expansion/dev/stop.truth.json) | filter_like × 1, band_stop × 1 |
| [dev/thermal](../../tests/fixtures/demos/spectrum-sid/expansion/dev/thermal.bin) | [background](../../tests/fixtures/demos/spectrum-sid/expansion/dev/thermal.truth.json) | none |
| [measured/chirp](../../tests/fixtures/demos/spectrum-sid/expansion/measured/chirp.bin) | [irregular_wave](../../tests/fixtures/demos/spectrum-sid/expansion/measured/chirp.truth.json) | roll_off × 2, filter_like × 2, narrowband_ingress × 3, excess_band × 9, suckout × 7, tilt × 1, peaking × 3 |
| [measured/clean](../../tests/fixtures/demos/spectrum-sid/expansion/measured/clean.bin) | [background](../../tests/fixtures/demos/spectrum-sid/expansion/measured/clean.truth.json) | roll_off × 2, filter_like × 2, narrowband_ingress × 3, excess_band × 9, suckout × 6 |
| [measured/envelope](../../tests/fixtures/demos/spectrum-sid/expansion/measured/envelope.bin) | [irregular_wave](../../tests/fixtures/demos/spectrum-sid/expansion/measured/envelope.truth.json) | roll_off × 2, filter_like × 2, narrowband_ingress × 3, excess_band × 7, suckout × 8, peaking × 7 |
| [measured/excess](../../tests/fixtures/demos/spectrum-sid/expansion/measured/excess.bin) | [excess_band](../../tests/fixtures/demos/spectrum-sid/expansion/measured/excess.truth.json) | roll_off × 2, filter_like × 2, narrowband_ingress × 4, excess_band × 9, suckout × 6 |
| [measured/floor](../../tests/fixtures/demos/spectrum-sid/expansion/measured/floor.bin) | [floor_rise](../../tests/fixtures/demos/spectrum-sid/expansion/measured/floor.truth.json) | roll_off × 2, filter_like × 2, suckout × 10, narrowband_ingress × 3, excess_band × 9 |
| [measured/mixed](../../tests/fixtures/demos/spectrum-sid/expansion/measured/mixed.bin) | [excess_band, irregular_wave](../../tests/fixtures/demos/spectrum-sid/expansion/measured/mixed.truth.json) | roll_off × 2, filter_like × 2, narrowband_ingress × 4, excess_band × 9, suckout × 7, tilt × 1, peaking × 3 |
