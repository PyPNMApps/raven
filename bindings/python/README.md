# Optional Rust-backed Python API

`raven_pnm` provides typed access to every measurement currently decoded by
RAVEN's Rust core. CPython 3.12, 3.13 or 3.14 is required. The existing PyO3/maturin
package depends on `crates/core`, never Qt or the viewer. Desktop installers do
not contain Python. This work builds local wheels; it does not publish a package.

## Build and installation

Use the existing development Rust prerequisites and a checkout-local Python
virtual environment. Ubuntu also needs `python3-venv` and native Python build
headers. No administrator access or global pip installation is part of these
commands:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
python3 -B tools/validation/python_qa.py --setup &&
python3 -B tools/validation/python_qa.py --static &&
scripts/cargo-local.sh build --release --locked -p pnm-decode &&
python3 -B tools/validation/python_qa.py --native
```

The final command formats/checks the native target, builds a fresh locked wheel,
installs it in `local/python-qa/`, and runs isolated imports and CLI parity tests.
Run examples with `local/python-qa/bin/python`. PyO3 0.30.1 and maturin 1.16.0 are
pinned; version metadata follows root `VERSION`. The wheel targets the current
native platform. The [validation record](../../docs/development/features/platform-support/design.md) covers the same Ubuntu-built wheel on CPython 3.12, 3.13 and 3.14. Windows and macOS use separate native wheels.

## Identify and decode

```python
from raven_pnm import DsOfdmRxMer, PnmFile

capture = PnmFile.from_file('tests/fixtures/pypnm/tests/files/rxmer.bin')
print(capture.file_type, capture.header)
measurement = capture.decode()
assert isinstance(measurement, DsOfdmRxMer)
print(measurement.metadata)
for sample in measurement.samples.page(0, 8):
    print(sample.subcarrier_index, sample.frequency_hz, sample.rxmer_db)
assert capture.decode() is measurement
assert measurement.original_bytes() == capture.original_bytes()
print(measurement.to_json())
```

`PnmFile.from_bytes(data)` accepts a complete binary capture. File names and
extensions never select a decoder. Rust's registry and common-header parser
identify the type; `decode()` returns its concrete Python measurement. Successful
decoding is cached by the file facade. The concrete classes also provide
`from_bytes` and `from_file`, and reject mismatched families with `ParseFailure`.

`PnmFile.file_type` is a `PnmFileType` enum or `None` for unknown/short signatures.
`diagnostic` retains the original header failure without destroying input access.
`header` can raise that failure. PNN1 supports header inspection only; its
`decode()` raises `UnsupportedDecoder`. Recognized legacy PNM105 remains
`UnsupportedLayout`. There is no fallback decoder or binary encoder.

## Typed measurements

The measurement classes in the first column are root imports from `raven_pnm`.
Additional record/metadata types live in the family modules linked by the
[parity matrix](../../docs/development/features/python-pnm-api/parity.md). Common operations are
`header`, `metadata`, `to_json()` and `original_bytes()`. Headers preserve
`capture_time=None` for FEC and latency formats. File-format version is distinct
from DOCSIS generation.

| Class / identity | Typed access | Units and important states |
| --- | --- | --- |
| `DsOfdmRxMer` / PNN4 | `samples`, `raw_values` | `RxMerSample`: carrier index, Hz, encoded quarter-dB byte, nullable dB, valid/status |
| `DsChannelEstimation` / PNN2 | `samples`, `raw_iq` | `ComplexSample`: original four octets, I/Q, validity, Hz, magnitude dB and delay seconds from existing Rust response analysis |
| `DsConstellationDisplay` / PNN3 | `samples`, `metadata['analysis']`, `raw_iq` | Time-ordered S2.13 symbols, modulation, native MER/EVM and reference summary; no invented carrier index per symbol |
| `DsHistogram` / PNN5 | `bins` | Separate dwell/hit series and counts; no guessed physical bin coordinates or dwell duration |
| `UsOfdmaPreEq` / PNN6 | `samples`, `raw_iq` | Current S2.13 coefficients, CM/CMTS identity, native magnitude/delay |
| `UsOfdmaPreEqLastUpdate` / PNN7 | `samples`, `raw_iq` | Last-update S1.14 correction; same source bits can mean a different amplitude |
| `DsFecSummary` / PNN8 | `intervals`, profiles in `metadata` | `FecInterval`: profile, source interval index, epoch seconds and full unsigned codeword counters |
| `SpectrumAnalysis` / PNN9 | `bins`, `raw_values` | `SpectrumBin`: Hz, signed hundredth-dBmV amplitude, original two octets, segment/bin indexes; native RBW/configuration metadata |
| `DsModulationProfile` / PNN10 | `schemes`, profiles in `metadata` | `RangeScheme` or `SkipScheme`, typed carrier assignments/preamble and native theoretical capacity summaries |
| `CmtsUsOfdmaRxMer` / PNN105 | `samples`, `raw_values`, `frequency_axis`, `statistics` | Existing tuple samples, nullable dB statistics and metadata remain compatible |
| `LatencyReport` / LLD01 | `intervals`, flows in `metadata` | `LatencyInterval`: source flow/snapshot IDs, epoch seconds, integer microsecond fields, original u64 counters; flow labels are 16 bytes and edges hundredths of ms |

See the [verified parity matrix](../../docs/development/features/python-pnm-api/parity.md)
for exact Rust owners, versions, fixtures and acceptance boundaries.
`supported_formats()` returns all 13 descriptors from the native registry,
including explicitly unsupported identities; it is not a second Python registry.

Metadata dictionaries use named `TypedDict` contracts. Records are frozen
dataclasses. Controlled application choices have string enums; original numeric
DOCSIS codes remain numeric, including reserved/unknown values. Shape adapters
check native presentation values without implementing binary decoding or DSP.
`py.typed` and the native `.pyi` declaration ship with the wheel.

Missing RxMER is `None`, with its original 255 byte retained. Only channel
estimation treats its excluded I/Q pair as missing; identical bits remain valid
in constellation/pre-EQ formats. A failed frequency/response analysis preserves
coefficients and exposes `frequency_status`, `frequency_error` and nullable
response fields. It never fabricates zero frequency, delay or amplitude.

Constellation `analysis.reference` intentionally summarizes order, bit loading
and scale factor. It avoids copying the ideal grid and decision boundaries into
normal metadata access. `to_json()` retains the complete existing canonical
reference arrays. Measured I/Q is never normalized again by Python.

## Original CMTS interface

```python
from raven_pnm import CmtsUsOfdmaRxMer

capture = CmtsUsOfdmaRxMer.from_file(
    'tests/fixtures/synthetic/cmts-upstream-rxmer/golden.bin'
)
print(capture.metadata['ccap_id'], capture.metadata['if_index'])
print(capture.statistics)
assert capture.raw_values[-1] == 255
assert capture.samples[-1].rxmer_db is None
same = CmtsUsOfdmaRxMer.from_bytes(capture.original_bytes())
assert same.to_json() == capture.to_json()
```

The root imports `CmtsUsOfdmaRxMer`, `RxMerSample` and `ParseFailure`, constructor
signatures, `samples` tuple, status strings, raw field and JSON contract remain
compatible. `RxMerSample.raw` is the original encoded PNM byte, not decoded dB.
The CMTS metadata field `measurement_type='cmts_upstream_ofdma_rxmer'` is distinct
from the private binding family discriminator `cmts_us_ofdma_rxmer`.

## Errors and budgets

```python
from raven_pnm import DecodeLimits, ParseFailure, PnmFile

try:
    file = PnmFile.from_bytes(b'unknown input', limits=DecodeLimits())
    print(file.diagnostic)
    file.decode()
except ParseFailure as error:
    print(error.code, error.field, error.offset)
except OSError as error:
    print(f'Cannot read the capture: {error}')
```

`ParseFailure` preserves Rust code, source field and byte offset. Codes include
`InvalidField`, `Truncated`, `UnsupportedType`, `UnsupportedVersion`,
`UnsupportedLayout`, `UnsupportedDecoder`, `LimitExceeded`, `LengthMismatch` and
`ArithmeticOverflow`. Selected-file I/O raises `OSError`; invalid policy or
serialization/output limits raise `ValueError`. An index past the record count
raises `IndexError`. No malformed input silently becomes empty or zero data.

| Budget | Default / ceiling | Behavior |
| --- | --- | --- |
| Generic retained input | 64 MiB / 64 MiB | Bounded regular-file read; oversized input fails before retaining the owned capture |
| `max_samples` | 65,536 / 1,048,576 | Existing Rust policy also counts nested format containers, records, bins and edges |
| Explicit canonical JSON | 32 MiB / 32 MiB | Bounded Rust serializer; export can fail even when binary decoding succeeds |
| Native metadata | 1 MiB | Same admission budget for direct Python conversion and metadata JSON |
| Native record page | 1024 records and 1 MiB | Explicit requests preserve the requested count; output-byte overflow fails |
| Existing concrete CMTS constructor | 65,833 input bytes by default | Retains the previous 297-byte header + 65,536-sample limit; an explicit `DecodeLimits` can select the generic policy |

These are application safety budgets, not protocol maxima. Policy rejects bools,
negative values and values above the binding ceilings. Lower budgets are useful
for untrusted inputs. Existing [Rust error/limit details](../../docs/reference/cmts-upstream-rxmer/api.md#errors-and-limits)
remain authoritative for CMTS parsing.

## Memory and ownership

Native input is immutable and shared by file and decoded measurement through an
`Arc`; borrowed core parsers never outlive it. The projection owns typed Rust
records, not a second full JSON snapshot. Decoding/projection is O(n) in input,
records and native analysis work; scientific algorithms retain their existing
complexity. The generic decode releases the Python GIL while doing native work.

New record collections are read-only `RecordSequence` views with bounded indexed
access, iteration and `.page(start, count)`. Each view retains at most one cached
page (normally 256 records); unusually large nested records shrink that internal
cache page down to one. An explicit page can still exceed its byte cap and fail.
Slicing, tuple conversion and the compatible CMTS `samples` tuple explicitly
materialize the selected Python records. A view remains valid after the file or
measurement facade is released.

Metadata converts typed native fields directly to a fresh Python dictionary; it
does not parse whole-capture JSON. Admission reuses the bounded native metadata
serializer, avoiding a separate size-policy implementation. Record pages use
bounded Serde JSON as an output transport. Small common-header/catalog JSON and
one core enum's serialized scalar spelling are deliberate boundary uses.

`original_bytes()`, `raw_values` and `raw_iq` explicitly allocate Python bytes.
`to_json()` revalidates/serializes retained original input using the unchanged Rust
canonical owner in O(n) work without caching full JSON. Metadata is a detached
copy; changing it cannot change the native snapshot. No NumPy/runtime validation
framework, Python sidecar, network access or unsafe core parser code is added.

## Permanent quality checks

Full validation requires [Ruff, strict mypy and installed-wheel tests](../../docs/development/python-qa.md).
The installed suite covers all eleven families, canonical CLI parity, independent
literal anchors, pre-refactor adapter fingerprints, unavailable/excluded values,
wrong types/versions, malformed/trailing data, input/output limits and lifetime.
Synthetic CMTS/latency cases are labeled; these do not establish instrument or
real-CMTS interoperability. Other native Python targets remain unverified.

To exercise all generated CMTS malformed cases in a new local directory:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
scripts/cargo-local.sh run -p pnm --example cmts_rxmer_fixtures --locked -- \
  local/python-api-fixtures &&
RAVEN_FIXTURE_DIR="$PWD/local/python-api-fixtures" \
  local/python-qa/bin/python -m unittest discover -s bindings/python/tests -v
```

The fixture helper remains unchanged. `original_bytes()` is retention, not an
encoder. See [CMTS wire contract](../../docs/reference/cmts-upstream-rxmer/format.md),
[desktop guide](../../docs/ui/measurements/cmts-upstream-rxmer/README.md), and
[technical ownership](../../docs/development/features/python-pnm-api/design.md).
Canonical ARC owns acceptance.

## Lossless binary codec and standalone wheels

`CodecDocument` adds exact binary reconstruction to the existing typed decoding
API. `measurement.to_json()` remains analysis JSON. `CodecDocument.to_json()`
is the separate versioned lossless contract, retaining original raw codes,
fixed-point octets, counts, reserved fields and identifier padding.

```python
from raven_pnm import CodecDocument, PnmFile

capture = PnmFile.from_file('cmts-rxmer.bin')
codec = capture.to_codec()
restored = CodecDocument.from_json(codec.to_json())
assert restored.to_bytes() == capture.original_bytes()
print(restored.decode().metadata)
```

All eleven current decoder identities have verified lossless encoders, including
CMTS PNN105 major 2. No Python encoder or scientific calculation is added.
PNN1 and legacy PNM105 semantic payloads remain unsupported. Full contracts,
limits, error behavior and [CLI/wheel installation](../../docs/reference/pnm-codec.md)
are maintained in the codec guide; [technical ownership](../../docs/development/features/pnm-codec/design.md)
remains subordinate to original ARC.

The standalone `raven-pnm` native wheel uses the CPython 3.12 stable ABI on supported CPython releases. It includes API/stubs and dependency notices, without Qt, the
RAVEN desktop or captures. No full UI checkout, Rust compiler or maturin is
needed to install a prebuilt wheel. Windows and both macOS architectures have
prepared manual build/test jobs; their runtime results and publication remain
separate. No wheels are published by this task.

The wheel installs `raven-pnm-codec`; `python -m raven_pnm.codec_cli` is equivalent.
Source developers build with the existing pinned setup and
`python3 -m tools.validation.python_package --output dist/python` from the checkout.
