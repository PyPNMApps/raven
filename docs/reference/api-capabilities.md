# Which RAVEN interface provides this operation?

Use this inventory for the [checkout version](../../VERSION). For an independent application start with the [Rust consumer guide](../development/rust.md#use-pnm-from-another-crate) or [Python wheel and integration guide](../../bindings/python/README.md#install-a-matching-wheel). The [typed catalog](../development/features/python-pnm-api/parity.md) maps each binary identity to its concrete parser and Python result.

**A** = available and documented for this surface. **G** = available but inadequately documented. **L** = available through another application layer only (named in the row or notes). **I** = internal implementation only. **—** = unavailable on this surface. **?** = unverified. The CLI column covers shipped commands, including the separate wheel command where indicated. Cargo examples are developer programs.

| Operation | Rust core implementation | External Rust API | Python package | CLI | Qt desktop |
| --- | --- | --- | --- | --- | --- |
| Identify bytes, inspect header, decode known family, export measurement JSON | A | A | A | A | A |
| Decode lossless JSON v1 and reconstruct original binary (11 identities) | A | A | A | A | — |
| DS RxMER samples, original carrier indices and center frequencies | A | A | A | A | A |
| DS RxMER modulation/capacity estimate across a selected range | A | A | — | A | A |
| DS RxMER temporal min/mean/max, equal grids | A | A | — | — | A |
| DS channel estimate I/Q, including exclusions | A | A | A | A | A |
| DS response magnitude and group delay per carrier | A | A | A | — | A |
| Unwrapped phase used by the delay estimator as an output series | I | — | — | — | — |
| DS complex mean across channel estimates, magnitude envelope and delay | A | A | — | — | A |
| DS modulation assignments and per-profile theoretical capacity | A | A | A | A | A |
| DS constellation soft symbols and decision-based MER/EVM | A | A | A | A | A |
| DS FEC summary, per-profile interval counters | A | A | A | A | A |
| DS OFDM profile performance, simulated BER and LDPC | L | L (viewer) | — | — | A |
| US current and last-update Pre-EQ I/Q and per-file response | A | A | A | A | A |
| US Pre-EQ pair precheck, set/adjust prediction and delta | A | A | — | A | A |
| CMTS upstream OFDMA RxMER major 2, samples and metadata | A | A | A | A | A |
| CMTS RxMER native statistics (counts, extrema, dB mean) | A | A | A | — | ? (playback shows the mean) |
| CMTS RxMER temporal aggregation, exact upstream key | A | A | — | — | A |
| US IUC setup, traffic, receiver controls and simulated FEC | L | L (viewer) | — | — | A |
| Standard spectrum bin amplitudes and acquisition settings | A | A | A | A | A |
| Spectrum window average, integrated level, compatible temporal series | A | A | — | — | A |
| Histogram bins and latency interval records | A | A | A | A | A (histogram); ? (latency view) |

### What the numbers mean

- **RxMER** is per-carrier MER in dB. The physical carrier index starts at the encoded first active index; its center in Hz uses subcarrier-zero frequency and the encoded spacing. A raw quarter-dB code of 255 means unavailable; zero means a valid 0 dB. Keep the carrier position for missing data. Temporal series sort by capture time with source-name tie breaking. Callers of the core aggregates supply deduplicated series with equal grouping keys; desktop import handles file selection and deduplication. The arithmetic dB mean excludes unavailable readings; zero contributors leave the statistic absent. DS and CMTS upstream use different identity keys. [DS grouping and equations](rxmer-min-avg-max.md) · [Upstream statistics, provenance and grouping](cmts-upstream-rxmer/api.md)
- **Channel estimation** stores S2.13 linear complex I and Q. Magnitude in dB is relative to unit amplitude. Phase is the angle of I+jQ in radians; Python exposes the components and the native delay. Within each contiguous valid run the estimator unwraps phase and differentiates with respect to frequency in Hz. Negative phase slope divided by two pi gives delay in seconds. Zero, excluded or nonfinite pairs split runs; an isolated sample has no delay. Temporal analysis averages linear complex coefficients before calculating delay, with first-order endpoints. A cancellation can suppress magnitude even if every snapshot had strong amplitude. [Single-response implementation](../../crates/core/src/common/signal_processing/channel_response.rs) · [Temporal convention and limitations](../development/channel-estimation-collections.md#complex-mean-before-group-delay)
- **Constellation** MER and RMS EVM compare received soft symbols with ideal decisions for the supported modulation geometry. Preserve the returned status when the reference or ratio is undefined. Reported MER is in dB and RMS EVM is expressed as a percentage; retain the source I/Q ordering. [Geometry, units and reference assumptions](formats.md#constellation-display-reference-analysis)
- **Pre-EQ** current PNN6 uses S2.13 coefficients; last update PNN7 uses S1.14. The same octets can describe different amplitudes. Paired analysis requires matching CM, CMTS, channel, format and grid and a newer correction timestamp. Supply the operating mode explicitly: adjust multiplies coefficients, set replaces them. These predictions describe coefficient changes and flatness. The files do not establish TX power, adjacency or successful modem application. [Pairing and CLI modes](../cli/usage.md#pre-eq-precheck-and-correction-comparison)
- **FEC and IUC** measured FEC summaries preserve captured counters by profile and interval. The two performance workspaces instead use measured inputs in a configured MERLIN simulation. Downstream requires compatible modulation profile and RxMER, with optional channel estimation. Upstream requires an explicit setup, selected advertised IUCs and compatible CMTS RxMER; current Pre-EQ is optional. Interpret BER using compared payload bits and the reported observation scope. Decode iterations and codeword counters belong to that run. Missing coverage, an omitted result or a zero denominator cannot establish zero BER. The reference/capacity overlays cannot certify link performance. [Downstream workflow](../ui/measurements/ofdm-profile-performance/README.md) · [Upstream workflow and coverage](../ui/measurements/upstream-iuc-performance/README.md)
- **Spectrum** stores per-bin level in dBmV. Window and integration tools use the native linear-power and bandwidth conventions; window shape, grid and RBW matter to interpretation. [Integrated level and ENBW](spectrum-power.md) · [Temporal spectrum](spectrum-collections.md)

### Source and application boundaries

The [Rust dispatch](../../crates/core/src/pnm/parser/pnm_file.rs) returns borrowed family types. Scientific operations live in the [directional analysis modules](../../crates/core/src/pnm/analysis/mod.rs) and [shared signal processing](../../crates/core/src/common/signal_processing/mod.rs). The [Python façade](../../bindings/python/python/raven_pnm/__init__.py) exposes selected typed projections and native results. A derived field available in a Python record can be absent from the [measurement JSON](../cli/examples/README.md). Decode errors preserve the source field and byte offset; sample-level unavailability retains its position and original code. Timestamp presence and identity fields are family-specific.

The GPL viewer crate supplies the [downstream MERLIN example](../../apps/viewer/examples/fec_notch.rs) and [upstream MERLIN example](../../apps/viewer/examples/iuc_performance.rs) under its optional `merlin-fec` and `merlin-iuc` features. A library client depending only on `pnm` or installing the wheel does not acquire those adapters. Compare the [CLI modes](../cli/usage.md), [lossless codec commands](pnm-codec.md), [desktop measurements](../ui/measurements.md) and [API review](../development/features/python-pnm-api/public-api-review.md).
