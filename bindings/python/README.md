# Optional Rust-backed Python API

`raven_pnm` provides typed access to every measurement currently decoded by
RAVEN's Rust core. CPython 3.12, 3.13 or 3.14 is required. The existing PyO3/maturin
package depends on `crates/core`, never Qt or the viewer. Desktop installers do
not contain Python. The release-specific artifact table below identifies the wheels available to independent applications.

## Install a matching wheel

Check the [source version](../../VERSION) and the wheel producer's revision.
Use standard CPython 3.12–3.14 in a virtual environment. Obtain a verified
wheel for your platform or [build it locally](#build-a-wheel-from-source).
Desktop downloads do not imply wheel availability. With one unpacked wheel
in the current directory and the environment activated, run

```bash
python -m pip install --no-index --no-deps --find-links . raven-pnm
python -I -c 'from importlib.metadata import version; import raven_pnm; print(version("raven-pnm"))'
```

Check the printed version against the intended build before decoding files.
Record the wheel SHA-256 alongside results.

## Install a v0.8.7 wheel

**Historical installation record.** The artifact names and commands in this
section apply only to that release.


Use standard CPython 3.12, 3.13 or 3.14 with a matching CPU and platform. The distribution is `raven-pnm`; import `raven_pnm`. A compatible prebuilt wheel contains the native extension, typed Python code and notices. At runtime it needs neither a RAVEN checkout nor a compiler, maturin, Qt, desktop installation, PNM equipment or a provider account.

On December 8, 2026 the [v0.8.7 release](https://github.com/PyPNMApps/raven/releases/tag/v0.8.7) contained desktop/CLI installers and their checksum list. The wheels were downloadable separately as artifacts of the successful [Standalone Python wheels run](https://github.com/PyPNMApps/raven/actions/runs/48091417066). No distribution was listed at the [PyPI package endpoint](https://pypi.org/pypi/raven-pnm/json). The [workflow](../../.github/workflows/python-package.yml) retains artifacts for three days; use an archived matching wheel or build the tag if the artifacts expire.

| System | Actions artifact to download and unzip | Platform tag inside the v0.8.7 wheel |
| --- | --- | --- |
| Ubuntu x64 | `raven-pnm-ubuntu-24.04` | `manylinux_2_35_x86_64` |
| Windows x64 | `raven-pnm-windows-2022` | `win_amd64` |
| macOS Apple Silicon | `raven-pnm-macos-15` | `macosx_11_0_arm64` |
| macOS Intel | `raven-pnm-macos-15-intel` | `macosx_11_0_x86_64` |

The filename is `raven_pnm-0.8.7-cp312-abi3-<platform>.whl`. Pip checks the interpreter/ABI and platform tag. The four builders tested fresh installs on CPython 3.12; separate Ubuntu 26.04 jobs installed the same Linux wheel on 3.13 and 3.14. Windows/macOS 3.13 and 3.14 were not separately exercised in that run. The tag describes binary compatibility; supported OS releases are listed in the [platform policy](../../platform-support.json). Other CPUs, musl, PyPy and free-threaded Python have no validated wheel here.

On Linux or macOS, put the single unpacked wheel for your platform in a directory, open a terminal there and run:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install --no-index --no-deps ./raven_pnm-0.8.7-cp312-abi3-*.whl
.venv/bin/python -I -c 'from importlib.metadata import version; from raven_pnm import supported_formats; print(version("raven-pnm"), len(supported_formats()))'
```

On Windows, from the directory containing the downloaded wheel:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-index --no-deps .\raven_pnm-0.8.7-cp312-abi3-win_amd64.whl
.\.venv\Scripts\python.exe -I -c "from importlib.metadata import version; import raven_pnm; print(version('raven-pnm'))"
```

For reproducible deployment retain the exact wheel with its tag, build/run identity and SHA-256. Generate a pip hash with `python -m pip hash your-wheel.whl`. An installer checksum list covers its listed release assets only. Pick a new wheel and rerun your capture tests when upgrading.

## Build a wheel from source

Use the [development installation](../../docs/install/development.md) when building locally. Building the RAVEN wheel from source requires Rust 1.100.1, the selected compiler. The current binding uses PyO3 0.30.1 with `abi3-py312` and maturin 1.16.0. Use the tag's checkout and its locks, the supported CPython/venv and native build prerequisites. The Linux wheel producer requires Ubuntu 24.04 x64. From that checkout with its development environment loaded:

```bash
python3.12 tools/validation/python_qa.py --setup
local/python-qa/bin/python -m tools.validation.python_package --output local/public-api-wheels
```

Use a fresh output directory and then install its wheel with the same independent-venv procedure. The commands use Linux checkout paths; the platform-specific build commands are in the wheel workflow above.

## Independent application example

Download the [example script](examples/inspect_capture.py) and [small synthetic CMTS capture](../../tests/fixtures/synthetic/cmts-upstream-rxmer/golden.bin) to the wheel directory. Existing DS examples include a [measured RxMER capture](../../tests/fixtures/pypnm/tests/files/rxmer.bin). Only the script, input and installed wheel are needed. From that directory run:

```bash
.venv/bin/python -I inspect_capture.py golden.bin
```

The golden capture has five carriers, four valid readings, one unavailable reading and a native arithmetic mean of 21.875 dB. The script keeps a valid zero distinct from missing and handles both file errors and structured parse errors. Supply a different family to inspect its header. Use `measurement.to_json()` to export the canonical measurement or `capture.to_codec()` for [byte-exact reconstruction](../../docs/reference/pnm-codec.md). File/type detection, numerical results and error offsets come from Rust.

## Installed reference and notebook access

Open the [searchable Python API reference](../../docs/generated/python-api/index.html) in a browser from a local checkout. It covers constructors, file and byte factories, parameters, defaults, return annotations and inherited methods. Search works offline. On GitHub, the link opens the tracked file. Use `python -m pydoc raven_pnm.PnmFile` to inspect the version installed in your own interpreter.

Use the public `from_file(path, *, limits=...)` and `from_bytes(capture_bytes, *, limits=...)` factories to load measurements. The [root exports](python/raven_pnm/__init__.py) and the family table below identify measurement records, diagnostic enums and the `DecodedMeasurement` union. The [native extension stub](python/raven_pnm/_native.pyi) ships with the wheel.

In a notebook with optional NumPy already installed, keep each carrier aligned with its frequency. This example uses the same CMTS golden capture:

```python
import numpy as np
from raven_pnm import CmtsUsOfdmaRxMer

samples = CmtsUsOfdmaRxMer.from_file("golden.bin").samples
hz = np.array([sample.frequency_hz for sample in samples], dtype=np.int64)
mer_db = np.array([np.nan if sample.rxmer_db is None else sample.rxmer_db
                   for sample in samples], dtype=np.float64)
```

The arrays are independent copies; NaN represents a missing plotted value. Use the package's native `statistics` property for its descriptive convention. Jupyter and NumPy are optional consumer tools. The [capability matrix](../../docs/reference/api-capabilities.md) distinguishes single-file projections from aggregate and simulation operations.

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
`UnsupportedLayout`. These identities have no fallback decoder or lossless encoder.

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
real-CMTS interoperability. Version-specific native wheel results appear in the installation table above.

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

See [wheel installation](#install-a-matching-wheel) for tested platform artifacts and [source builds](#build-a-wheel-from-source) for the pinned builder. The wheel installs `raven-pnm-codec`; `python -m raven_pnm.codec_cli` is equivalent.
