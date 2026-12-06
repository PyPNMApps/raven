# Python/Rust PNM parity matrix

[Feature index](../README.md) · [Technical owner](design.md) · [Public API guide](../../../../bindings/python/README.md)

Rust [FILE_TYPES](../../../../crates/core/src/pnm/parser/pnm_file_type.rs) owns
identification, versions and routes. Original [PYTHON-API-01](../../../../development/checklist.md#arc-python-api-01)
owns acceptance. Every supported identity has usable typed records and metadata;
JSON export alone is not the acceptance criterion.

## Measurement coverage

Parser names below are modules under `crates/core/src/pnm/parser/`. All classes
are root imports from `raven_pnm`. Common header access uses `PnmHeader`; native
`PnmFile::decode(ParseLimits)` selects every concrete parser. Canonical JSON is
unchanged and does not add a union/enum wrapper.

| Identity / header version | Rust parser type / measurement access | Python class / records | Metadata and analysis ownership | Fixture / validation |
| --- | --- | --- | --- | --- |
| PNN4 / 1.0 | `cm_ds_ofdm_rx_mer::CmDsOfdmRxMer`; raw/values/frequencies iterators | `DsOfdmRxMer`; `RxMerSample` | Channel/grid, raw byte, nullable dB and availability from core | `rxmer.bin`; full raw/value array parity, literal 42.75 dB / 640 MHz and missing byte |
| PNN2 / 1.0 | `cm_ds_ofdm_chan_estimate_coef::CmDsOfdmChanEstimateCoef`; raw I/Q and decoded iterator | `DsChannelEstimation`; `ComplexSample` | S2.13 coefficients; existing `Series` / `ChannelEstimateAggregate` supply magnitude/delay/grid | `channel_estimation.bin`; full I/Q/raw parity, literal signed pair, exclusion and invalid-grid cases |
| PNN3 / 1.0 | `cm_ds_const_disp_meas::CmDsConstDispMeas`; I/Q and `constellation_analysis` | `DsConstellationDisplay`; `ComplexSample`, `ConstellationReference`, typed analysis/MER | Acquisition/modulation, decision rule, normalization and `MerResult` reused; reference metadata is deliberately compact | `const_display.bin`; full I/Q/raw parity, MER comparison, unavailable response and complete canonical reference arrays |
| PNN5 / 1.0 | `cm_ds_hist::CmDsHist`; dwell/hit iterators | `DsHistogram`; `HistogramBin` | Symmetry code and independent count-series lengths; physical bin/dwell duration not invented | `histogram.bin`; both full arrays, independent identities/counts |
| PNN6 / 1.0 | `cm_us_ofdma_pre_eq::CmUsOfdmaPreEq`; current I/Q | `UsOfdmaPreEq`; `ComplexSample` | CM/CMTS identity; S2.13 and `PreEqualizationAnalysis` magnitude/delay/grid | `us_pre_equalizer_coef.bin`; full I/Q/raw/response parity and signed-minimum availability |
| PNN7 / 1.0 | Same parser, distinct last-update source identity | `UsOfdmaPreEqLastUpdate`; `ComplexSample` | S1.14 source semantics and existing pre-EQ analysis; no mode or TX-power inference | `us_pre_equalizer_coef_last.bin`; literal pair, full response parity and -2 signed minimum |
| PNN8 / 1.0, no header time | `cm_ds_ofdm_fec_summary::CmDsOfdmFecSummary`; profile entry iterators | `DsFecSummary`; `FecInterval`, `FecProfile` | Original summary code/profile IDs, epoch interval times, unsigned counters | `fec_summary.bin`; all flattened interval counters/order and literal epoch/count |
| PNN9 / 1.0 | `cm_spectrum_analysis::CmSpectrumAnalysis`; amplitude iterator | `SpectrumAnalysis`; `SpectrumBin` | Original acquisition codes/segments; `spectrum::GroupKey` frequencies/RBW | `spectrum_analyzer.bin`; complete dBmV/raw parity, literal -22.8 dBmV, segment positions |
| PNN10 / 1.0 | `cm_ds_ofdm_modulation_profile::CmDsOfdmModulationProfile`; compact profile schemes | `DsModulationProfile`; `RangeScheme`, `SkipScheme`, `ModulationAssignment`, `PreambleParameters` | Core `ModulationScheme` serializer and `ModulationProfileAnalysis` retain assignment/capacity meaning | `modulation_profile.bin`; source schemes/profile order, exact native capacity; existing synthetic Skip case with unknown/reserved distinctions |
| PNN105 / major 2, core accepts any minor | `cmts_us_ofdma_rxmer::CmtsUsOfdmaRxMer`; metadata/samples, `cmts_upstream_rxmer::statistics` | `CmtsUsOfdmaRxMer`; existing `RxMerSample` tuple and nullable statistics | Original padded CCAP/RPD identifiers, pre-EQ code, dB units and metadata identity | Synthetic `golden.bin` and all registered CMTS scenarios; legacy exports/error/default-limit compatibility |
| LLD01 / 1.0, no header time | `cm_latency_rpt::CmLatencyRpt`; flows, snapshots | `LatencyReport`; `LatencyInterval`, `LatencyFlow` | Original 16-byte label, hundredth-ms edges, epoch fields, microsecond latency and u64 counts | Existing Rust-layout synthetic case; u64 maximum, time/edge/label anchors, large nested page/output limits |

The first nine sources are sanitized [PyPNM fixtures](../../../../tests/fixtures/pypnm/tests/files).
CMTS cases are in [synthetic/cmts-upstream-rxmer](../../../../tests/fixtures/synthetic/cmts-upstream-rxmer).
Latency is built in [the installed tests](../../../../bindings/python/tests/test_catalog.py)
from the existing Rust test layout. These synthetic cases are not external
instrument interoperability vectors. No fixture bytes or scientific results
were changed by the API/adaptor work.

## Shared contracts and acceptance

- **Canonical JSON:** every family compares parsed native output with the actual
  Rust CLI; concrete and generic constructors have exact-text equality.
  [Pre-refactor fingerprints](../../../../bindings/python/tests/adapter-compatibility.json)
  additionally freeze canonical text bytes, metadata field types/values and
  selected first/last record pages for all eleven families. These fingerprints
  are compatibility evidence, not independent scientific vectors.
- **Metadata and records:** named native Serde DTOs convert metadata directly to
  Python. Shared core `MerResult`, `ModulationScheme`, capacity and latency
  snapshot types remain owners; no duplicate calculation model is introduced.
  Direct metadata matches Serde metadata; bounded pages preserve source order.
- **Errors:** common headers, malformed/trailing payloads and policy errors use
  existing structured Rust diagnostics; file I/O remains `OSError`, output/policy
  failures `ValueError`. No decoder fallback or fabricated data is accepted.
- **Limits/lifetime:** native original input is shared and immutable; generic
  input defaults to 64 MiB, samples to 65,536, export to 32 MiB. The page limits
  are 1024 records / 1 MiB. All families have input/sample/export limit tests.
  Large latency pages, original-byte copies, retained views, repeated decoding
  and input mutation are exercised. Exact policies are in the public guide.
- **Acceptance:** local installed tests cover all eleven identities plus legacy
  scenarios. Successful evidence is linked by PYTHON-API-01 after the full gate;
  Ubuntu native-wheel results do not establish Windows/macOS runtime acceptance.

## Recognized unsupported identities

| Identity | Established behavior | Python acceptance |
| --- | --- | --- |
| PNN1 / 1.0 | Common header only; semantic decoder unavailable | Header and original bytes accessible; `decode()` raises `UnsupportedDecoder` |
| PNM105 / unverified legacy layout | Signature recognition only; no inferred version equivalence | `file_type` recognized, diagnostic/decoding report `UnsupportedLayout` |
| Unknown, truncated or unsupported-version header | Existing first-tier error preserved | Inspect original bytes/diagnostic; header/decode raise the original structured failure |

No general binary encoder, extra decoder version or Python DSP is added.

## Subsequent codec coverage

This decoder parity record remains historical evidence for the original scope.
The [codec design](../pnm-codec/design.md) and its immutable eleven-format golden
manifest own later binary reconstruction, independent wire audits and installed
Rust/Python codec parity. Analysis JSON compatibility remains covered here.
