# Experimental FBC spectrum impairment detection

In RAVEN choose **Open** and select one .bin file in this directory.
Use the single-capture Spectrum Analyzer. The .truth.json files describe
the injections, never an input to automatic analysis. Wait for the SID
summary. Select a row, then try **Isolate**, **Zoom** and **Bands**.
Choose **SID JSON** and save to a new writable path. Compare its candidates
with the injection plan. Bins are zero-based and inclusive.

Revision 1 uses synthetic levels on a sanitized PyPNM spectrum header,
seed 240404, a −22 dBmV baseline and 25 kHz spacing (50 kHz for 21).
The plan records noise, period, slope, acquisition settings and controls.
The first table describes input support. The second shows default candidates.
Bounds in MHz are bin centers. Magnitudes are signed changes in dB.
The detector uses threshold crossings, so widths can differ from the plan.

| Capture | Injection | Bins | MHz | dB |
|---|---|---|---|---|
| 01-clean.bin | Control | — | — | — |
| 02-positive-tilt.bin | positive tilt | 0–4095 | 300.012500–402.387500 | 9 |
| 03-negative-tilt.bin | negative tilt | 0–4095 | 300.012500–402.387500 | -11 |
| 04-roll-off.bin | roll-off | 3000–4095 | 375.012500–402.387500 | -17 |
| 05-roll-on.bin | roll-on | 0–1000 | 300.012500–325.012500 | -16 |
| 06-flat-loss.bin | flat loss | 0–4095 | 300.012500–402.387500 | -8 |
| 07-narrow-suckout.bin | suckout | 1100–1180 | 327.512500–329.512500 | -12 |
| 08-wide-suckout.bin | suckout | 1600–2400 | 340.012500–360.012500 | -14 |
| 09-resonant-peaking.bin | peaking | 2600–3000 | 365.012500–375.012500 | 9 |
| 10-ingress.bin | narrowband ingress | 1890–1930 | 347.262500–348.262500 | 37 |
| 11-floor-elevation.bin | floor elevation | 1400–2400 | 335.012500–360.012500 | 18 |
| 12-ripple.bin | ripple | 0–4095 | 300.012500–402.387500 | 2.5 |
| 13-compound-ripple.bin | ripple | 0–4095 | 300.012500–402.387500 | 2.5 |
| 13-compound-ripple.bin | ripple | 0–4095 | 300.012500–402.387500 | 1.4 |
| 14-filter.bin | filter-like attenuation | 1500–2700 | 337.512500–367.512500 | -25 |
| 15-adjacency.bin | adjacency | 2048–4095 | 351.212500–402.387500 | 6 |
| 16-mixed.bin | positive tilt | 0–4095 | 300.012500–402.387500 | 9 |
| 16-mixed.bin | suckout | 1600–2400 | 340.012500–360.012500 | -14 |
| 16-mixed.bin | ripple | 0–4095 | 300.012500–402.387500 | 2.5 |
| 17-gap.bin | Control | — | — | — |
| 18-channel-plan.bin | Control | — | — | — |
| 19-expected-tilt.bin | Control | — | — | — |
| 20-noise.bin | Control | — | — | — |
| 21-coarse-grid.bin | Control | — | — | — |


| Capture | Automatic candidate | Bins | MHz | dB |
|---|---|---|---|---|
| 01-clean.bin | None | — | — | — |
| 02-positive-tilt.bin | tilt | 0–4095 | 300.012500–402.387500 | 8.993 |
| 03-negative-tilt.bin | tilt | 0–4095 | 300.012500–402.387500 | -11.020 |
| 04-roll-off.bin | roll_off | 3072–4095 | 376.812500–402.387500 | -16.813 |
| 05-roll-on.bin | roll_on | 0–932 | 300.012500–323.312500 | -15.860 |
| 06-flat-loss.bin | None | — | — | — |
| 07-narrow-suckout.bin | suckout | 1108–1172 | 327.712500–329.312500 | -11.890 |
| 08-wide-suckout.bin | suckout | 1670–2328 | 341.762500–358.212500 | -14.050 |
| 09-resonant-peaking.bin | peaking | 2643–2957 | 366.087500–373.937500 | 9.080 |
| 10-ingress.bin | narrowband_ingress | 1893–1927 | 347.337500–348.187500 | 36.160 |
| 11-floor-elevation.bin | filter_like | 1400–2400 | 335.012500–360.012500 | -29.970 |
| 12-ripple.bin | ripple | 0–4095 | 300.012500–402.387500 | 2.491 |
| 13-compound-ripple.bin | compound_ripple | 0–4095 | 300.012500–402.387500 | 2.503 |
| 14-filter.bin | filter_like | 1500–2700 | 337.512500–367.512500 | -25.020 |
| 15-adjacency.bin | adjacency | 2048–4095 | 351.212500–402.387500 | 5.980 |
| 16-mixed.bin | tilt | 0–4095 | 300.012500–402.387500 | 9.004 |
| 16-mixed.bin | ripple | 0–4095 | 300.012500–402.387500 | 2.486 |
| 16-mixed.bin | suckout | 1690–2309 | 342.262500–357.737500 | -13.421 |
| 17-gap.bin | None | — | — | — |
| 18-channel-plan.bin | adjacency | 960–1899 | 324.012500–347.487500 | 5.070 |
| 19-expected-tilt.bin | tilt | 0–4095 | 300.012500–402.387500 | 8.993 |
| 20-noise.bin | None | — | — | — |
| 21-coarse-grid.bin | None | — | — | — |

**Limitations.** Case 06 needs 01 as a reference to establish uniform loss.
Case 11 needs 17 to distinguish floor elevation from a depressed band.
The automatic run has no channel plan or expected slope. Cases 18 and 19
show how normal structure can trigger candidates. Case 13 combines two
periods into one candidate. Case 16 illustrates three overlapping shapes.
Synthetic results cannot establish field accuracy or diagnose a cause.

The revision 1 generator is crates/core/examples/generate_sid in RAVEN.
The source header comes from tests/fixtures/pypnm/tests/files/spectrum_analyzer.bin.
