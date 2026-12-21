# Scientific validation

[Measurement gallery](../ui/measurements.md) · [File formats](formats.md) ·
[Worked examples](../ui/examples.md) · [API coverage](api-capabilities.md)

Start with the file and the question being asked. A low RxMER point identifies
a carrier to investigate. It cannot identify the impairment by itself.
RAVEN decodes the capture, calculates measurement statistics and displays the
results. MERLIN predicts PHY behavior under an explicit configuration.
Keep the measurement, the calculation and the prediction distinct in a report.

## Method and controls

1. Preserve the original bytes, SHA-256, acquisition time and exporter identity.
   Check the file type, schema, device, channel, spacing and valid positions.
   See the [codec contract](pnm-codec.md) and [golden inventory](../../tests/fixtures/codec/golden.json).
   Byte round trips check preservation. A shared encoder and decoder can share
   a scaling mistake, so check the numbers independently too.
2. Calculate a reference directly from the wire or a known input. Compare
   indices, units, masks and counts exactly. For floating-point transforms,
   use the tolerance in the linked test for that quantity. A screenshot or
   rounded label cannot establish numerical agreement.
3. Compare compatible captures before running either simulation. Record any
   synthetic inputs, selected profiles or IUCs, settings, seeds and stopping
   conditions. Compare complete results with a direct engine call.
4. Preserve raw exports with the [engineering report](../ui/engineering-reports.md).
   Identify the plotted range, gaps and denominator. Retain software versions
   and input hashes so another engineer can repeat the comparison.

## Reproduce two measurements

Frequency in Hz uses the absolute carrier index. Start at carrier zero's
frequency (f₀) with spacing Δf in Hz. Here i is the first active index
and k runs from zero through the original sample count minus one, including gaps.

```math
f_k = f_0 + (i + k)\,\Delta f
```

**Downstream OFDM.** Open the [RxMER capture](../../tests/fixtures/pypnm/tests/files/rxmer.bin)
in Single Capture. The [decoded file](../cli/examples/rxmer.json) starts at
631,100,000 + 356 × 25,000 = 640,000,000 Hz. Its first sample is 42.75 dB.
At the same index the [channel estimate](../cli/examples/channel-estimate.json)
has I and Q of −1774/8192 and −9561/8192. Use the complex magnitude for
amplitude. Check capture times and identity separately before pairing traces.

**Upstream OFDMA.** The [synthetic CMTS probe](../../tests/fixtures/synthetic/cmts-upstream-rxmer/golden.bin)
has five positions. Raw 0 is a valid 0 dB. Raw 255 at 20.500 MHz is unavailable.
The four valid readings average 21.875 dB in the logarithmic domain.
This descriptive mean gives each valid carrier equal weight. It does not
estimate a ratio of summed signal and error powers.

Run this standard-library check with Python 3 from the repository root.
It reads the known payload tails independently of the Rust decoder and checks
the [upstream export](../cli/examples/cmts-upstream-rxmer.json) position by position.
The offsets are specific to these fixtures.

```python
import json
import struct
from pathlib import Path

examples = Path("docs/cli/examples")
ds = json.loads((examples / "rxmer.json").read_text())
capture = Path("tests/fixtures/pypnm/tests/files/rxmer.bin").read_bytes()
assert capture[-7480] / 4 == ds["values"][0] == 42.75
assert ds["subcarrier_zero_frequency"] + (
    ds["first_active_subcarrier_index"] * ds["subcarrier_spacing"]
) == 640_000_000
iq = json.loads((examples / "channel-estimate.json").read_text())["iq"][0]
ce = Path("tests/fixtures/pypnm/tests/files/channel_estimation.bin").read_bytes()
counts = struct.unpack_from(">hh", ce, -29920)
assert counts == (-1774, -9561)
assert iq == [value / 8192 for value in counts]

raw = Path("tests/fixtures/synthetic/cmts-upstream-rxmer/golden.bin").read_bytes()[-5:]
assert list(raw) == [0, 1, 95, 254, 255]
rows = json.loads((examples / "cmts-upstream-rxmer.json").read_text())["samples"]
assert len(rows) == len(raw)
for index, (value, row) in enumerate(zip(raw, rows), start=16):
    assert row["subcarrier_index"] == index
    assert row["frequency_hz"] == 20_000_000 + index * 25_000
    assert row["rxmer_db"] == (None if value == 255 else value / 4)
valid = [value / 4 for value in raw if value != 255]
assert sum(valid) / len(valid) == 21.875
```

## Check the interpretation

| Question | Engineering check | Evidence |
| --- | --- | --- |
| Does the dip recur? | Compare RxMER on matching grids and keep the valid count at each position. | [Aggregation tests](../../crates/core/tests/test_rxmer_aggregate.rs), [CMTS validation](cmts-upstream-rxmer/validation.md) |
| Is phase slope meaningful? | Unwrap within contiguous valid regions. Group delay in seconds is negative phase slope in radians per Hz divided by 2π. Avoid differencing across exclusions. | [Response tests](../../crates/core/tests/test_channel_response.rs) |
| Is a constellation error measurable? | Distinguish zero decision error from an empty selection. Check reference power and decision boundaries before interpreting MER. | [Constellation tests](../../crates/core/tests/test_constellation_mer.rs) |
| Can a profile carry this payload? | Exclude reserved positions from data loading. Gross bit loading alone omits coding and scheduling overhead. | [Bit loading](../../crates/core/tests/test_bit_loading.rs), [profiles](../ui/measurements/modulation-profile/README.md) |
| Can two levels be summed? | Convert compatible powers to linear units before summing. Check bin bandwidth and partial segments. | [Spectrum tests](../../crates/core/tests/test_spectrum_power.rs) |
| Which coefficients are in use? | A signed count of 8192 means 1 in current S2.13 and 0.5 in last-update S1.14. Preserve the bank identity. | [Fixed point](../../crates/core/tests/test_fixed_point_decoder.rs), [comparison](../../crates/core/tests/test_pre_eq_comparison.rs) |
| What did the instrument count? | Keep histogram bins separate from dwell counts. Sum measured FEC entries only over the chosen profile and UTC window. | [Histogram](../ui/measurements/histogram/README.md), [FEC summary](../ui/measurements/fec-summary/README.md) |

## Simulation results and reproducibility

RAVEN 1.0.1 and MERLIN 1.0.1 reproduced the table on December 21 against the
[1.0.0 production baseline](../development/release-validation/qualification-2026-12-20/release-01.json).
The [original December 20 check](../development/features/direction-workspaces/design.md#merlin-v092)
used RAVEN 0.9.0 with MERLIN 0.9.2. These are controlled
regressions. The [downstream](../ui/examples.md#ofdm-profile-performance)
and [upstream](../ui/examples.md#ofdma-iuc-performance) demos teach the controls.
Use the [comparison protocol](../development/features/direction-workspaces/design.md#independent-comparison)
for the exact inputs, timing tolerance, seeds, optional bank and 50 kHz overrides.

| Simulation and scope | Compared bits | Bit errors | Clean / corrected / uncorrectable words |
| --- | ---: | ---: | ---: |
| Downstream profile 0, 1 ms observation | 1,167,024 | 0 | 82 / 0 / 0 |
| Downstream profile 0, entire transmission | 1,223,952 | 0 | 86 / 0 / 0 |
| Upstream 25 kHz, IUC 12, current bank | 156,504 | 0 | 11 / 0 / 0 |
| Upstream 25 kHz, IUC 13, current bank | 77,496 | 0 | 7 / 0 / 0 |
| Upstream 50 kHz, IUC 12, no bank | 75,392 | 2 | 4 / 0 / 2 |
| Upstream 50 kHz, IUC 13, no bank | 36,768 | 0 | 4 / 0 / 0 |

The downstream rows overlap. Never add them. For the 50 kHz IUC 12 case,
divide bit errors by compared source bits. Uncorrectable words have a
different denominator (two of six). Leave BER unavailable if no bits were compared.

```math
\mathrm{BER} = \frac{2}{75392} \approx 2.6528 \times 10^{-5}
```

After [development setup](../install/development.md), run the decoder and
both simulation regression suites from the checkout.

```bash
scripts/cargo-local.sh test --locked --manifest-path crates/core/Cargo.toml
scripts/cargo-local.sh test --locked -p viewer --features merlin-iuc --test fec_profile_batch --test fec_simulation --test fec_workspace --test iuc_simulation
```

The [comparison record](../development/features/direction-workspaces/design.md#merlin-v101)
covers two runs of the same downstream case and four upstream entries. All
six adapter results matched the direct calls and the earlier normalized
digests after excluding elapsed time. Both paths use MERLIN. This checks
integration fidelity and cannot independently validate the PHY model.

## Record a result

For a measured example, attach the probe and JSON, label the 20.400–20.500 MHz
range and report **four valid positions out of five**. Keep the unavailable
endpoint visible. For a prediction, attach the setup and result, label the
50 kHz IUC 12 case **simulated**, and report **2 errors in 75,392 compared bits**.
Keep the grant budget and absent bank explicit. Neither calculation requires
[optional AI assistance](../ui/ai-assistance.md).

## Limits on conclusions

The spacing cases differ in configuration and bank selection. They cannot
isolate a spacing effect. Zero observed errors over a finite payload cannot
establish zero future errors. The synthetic probe and grant scenarios
exercise known boundaries and do not establish field prevalence. See the
[validation review](../development/features/direction-workspaces/validation-review.md)
for remaining evidence gaps. Treat a simulated failure as a hypothesis to
compare with measured counters under documented operating conditions.
