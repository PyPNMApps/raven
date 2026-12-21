# Lossless PNM binary codec

[Technical design and baseline](../development/features/pnm-codec/design.md) ·
[Python API](../../bindings/python/README.md) · [Existing analysis JSON](formats.md)

The codec reconstructs supported PNM binaries from explicit typed fields. Rust
owns validation and binary encoding; Python calls the same implementation.
It does not need the desktop, Qt, a Python binary parser or a network service.
Desktop import/export controls are deferred; this feature provides core APIs
and CLI conversion.

## Two different JSON contracts

| Contract | Purpose | API |
| --- | --- | --- |
| Existing analysis JSON | Decoded values, units, unavailable observations and derived analysis | `measurement.to_json()` / ordinary `pnm-decode` |
| Lossless codec JSON v1 | Exact header, raw encoded arrays, original codes, padding and reserved counters | `CodecDocument.to_json()` / `pnm-decode --codec-json` |

Analysis JSON is unchanged. It is not accepted as lossless input: derived or
rounded I/Q cannot recover every original encoded bit. Codec JSON preserves
integer raw values and explicit fields; its text is deterministic after native
serialization. Re-encoding builds a new buffer field by field. Returning
`original_bytes()` is a separate retention operation, not an encoder.

## Supported formats

| Identity | Accepted header | Reconstruction fields / source |
| --- | --- | --- |
| PNN4 RxMER | 1.0 | Grid, MAC, raw quarter-dB codes and unavailable 255; I27 Table 68 / I13 Table 101 |
| PNN2 channel estimate | 1.0 | Grid and original S2.13 I/Q octets, including exclusions; Tables 63/96 |
| PNN3 constellation | 1.0 | Acquisition/modulation/symbol count and S2.13 octets; Tables 65/98 |
| PNN5 histogram | 1.0 | Symmetry and independent dwell/hit u32 counts; Tables 74/107 |
| PNN6 current pre-EQ | 1.0 | Grid, CM/CMTS identity and S2.13 octets; Tables 78/111 |
| PNN7 last-update pre-EQ | 1.0 | Distinct source identity and S1.14 octets; Tables 77/110 |
| PNN8 FEC | 1.0, no header time | Ordered profiles/intervals, epoch seconds and counters; Tables 71/104 |
| PNN9 spectrum | 1.0 | Acquisition codes and original signed-amplitude octets, including partial final segments; Tables 58/91 |
| PNN10 modulation | 1.0 | Compact Range/Skip assignments and original codes; Tables 80/113 and D.2.1.7 |
| PNN105 CMTS RxMER | Major 2; vendor minor retained | Full 256-octet CCAP ID, RPD/CM identities, interface, averaging, raw PreEq and RxMER; CCAP I18 Table 410 / I02 Table 411 |
| LLD01 latency | 1.0, no header time | Flow label padding, bin edges, u64 counts, interval times and reserved u32 counters; Tables 83/84 and 116/117 |

CM tables refer to CM-SP-CM-OSSIv3.1-I27-250219 and
CM-SP-CM-OSSIv4.0-I13-260429. Clear versioned extracts and the existing pinned
CMTS evidence are used; no new rendered-PDF verification is claimed. The
[golden manifest](../../tests/fixtures/codec/golden.json) pins fixture hashes and
provenance. Existing sanitized PyPNM files retain adjacent notices. CMTS and
latency acceptance is synthetic-only, not real-device interoperability.
PNN1 payloads and legacy PNM105 layouts remain unsupported.

The [CMTS binary example](../../tests/fixtures/synthetic/cmts-upstream-rxmer/golden.bin),
the [36 dB / 0.75 dB binary](../../tests/fixtures/synthetic/cmts-upstream-rxmer/mer-36db-sd-0p75db.bin),
and the [scenario inventory](../../tests/fixtures/synthetic/cmts-upstream-rxmer/README.md)
provide file/API examples; no CMTS desktop pane is required. The Python example
below uses the golden binary. Installed wheel users can supply any matching capture path.

## Rust API

```rust
use pnm::pnm::codec::{CodecDocument, CodecLimits, model::EncodedCapture};

fn reconstruct(original: &[u8]) -> Result<EncodedCapture, pnm::diagnostic::ParseError> {
    let limits = CodecLimits::default();
    let document = CodecDocument::from_bytes(original, limits)?;
    let text = document.to_json(limits)?;
    let restored = CodecDocument::from_json(&text, limits)?;
    restored.to_bytes(limits)
}
```

`codec::model` contains named owned field structures; `CodecHeader` reuses the
existing `PnmFormatVersion`. FEC and latency reuse core interval/flow types.
The compact modulation DTO intentionally differs from the core analysis
serializer because it needs encoded assignment codes without derived labels.

New captures require explicit protocol fields. Unambiguous byte lengths/counts
are derived from arrays with checked conversions; symbol-count settings and
other non-derivable fields remain explicit. Unknown application defaults are
never supplied. Raw data is never re-quantized. The encoder enforces encoded
widths, structure and existing decoder policy; it does not claim to certify all
physical capture-generation requirements or measured signal quality.

## Python API and CLI

```python
from raven_pnm import CodecDocument, PnmFile

capture = PnmFile.from_file(
    'tests/fixtures/synthetic/cmts-upstream-rxmer/golden.bin'
)
document = capture.to_codec()
text = document.to_json()
restored = CodecDocument.from_json(text)
assert restored.to_bytes() == capture.original_bytes()
measurement = restored.decode()
print(measurement.metadata)
```

The input can be any supported format; file names do not determine its identity.
`CodecDocument.from_bytes(data, limits=...)` and `from_json(text, limits=...)`
share `DecodeLimits` with the existing API. `to_codec(limits=...)` is an explicit
new operation with the specified policy or defaults; it does not silently
inherit a different limit from a previous object. A decoded measurement also
provides `to_codec()`.

The existing standalone Rust CLI adds explicit directions:

```bash
pnm-decode --codec-json capture.bin --output capture.codec.json
pnm-decode --encode-codec capture.codec.json --output restored.bin
```

Ordinary `pnm-decode capture.bin` still exports analysis JSON. Codec flags cannot
be combined with header/analysis modes. Existing outputs/inputs are preserved;
binary publication adds no text newline. `--stdout` supports either direction.
The CLI retains its existing 16 MiB selected-input budget.

The Python wheel also installs `raven-pnm-codec`:

```bash
raven-pnm-codec decode capture.bin --output capture.codec.json
raven-pnm-codec encode capture.codec.json --output restored.bin
```

Without `--output`, it writes to stdout. `python -m raven_pnm.codec_cli` provides
the same interface. New file outputs use exclusive creation; existing files are
never overwritten. On an I/O failure, a newly created partial Python CLI output
may remain; inputs and pre-existing outputs are preserved. Rust CLI publication
retains its atomic no-replace behavior.

## Standalone wheels

Install the independent `raven-pnm` wheel to use the codec from Python or via `raven-pnm-codec`. The [installation guide](../../bindings/python/README.md#install-a-matching-wheel) explains platform selection and version verification. The [v0.8.7 artifact list](../../bindings/python/README.md#install-a-v087-wheel) is historical. The [source build procedure](../../bindings/python/README.md#build-a-wheel-from-source) uses the locked builder. The wheel contains the compiled Rust binding, typing and license files. Download example captures separately. The [builder audit](../../tools/validation/python_package.py) checks ABI, contents, notices, paths and size; preserve the packaged license inventory when redistributing.

## Errors, limits and ownership

Core/Python codec errors retain `ParseError` / `ParseFailure` code, field and
offset. Binary decode errors retain original offsets; codec JSON and constructed
model failures use offset zero when there is no original binary location.
Malformed/unknown text fields are `InvalidField/codec_json`; unknown codec schema
is `UnsupportedVersion/codec_schema`. No unsupported input falls back to another
layout. File I/O remains distinct from protocol errors.

Default/ceiling binary bytes: 64 MiB. Text: 32 MiB. Default native sample policy:
65,536, with a 1,048,576 binding ceiling. Nested records use existing parser
budgets. Lower policies are supported; output limits fail rather than truncate.
These are application budgets, not DOCSIS protocol maxima.

The owned codec copies reconstruction fields once and does not retain an opaque
original-file buffer. Encoding allocates a checked Rust output buffer; Python
byte/string returns explicitly allocate Python ownership. Parsing, validation,
encoding and text output are O(n) in fields/bytes plus existing native analysis.
Mutable Rust documents are revalidated before export; Python native documents
are immutable. Text validation also checks that its fields encode/decode under
existing core policy. These costs are included in the API benchmarks.

## Correctness, Git and performance

Golden tests load each immutable fixture once, then perform B0 → D1 → T1 → D1R
→ B1 → D2 → T2 → B2 entirely in memory. They compare exact binary bytes, typed
models, canonical analysis and repeated text. The independent standard-library
wire audit checks hashes, field widths/order, lengths and counts without using
the encoder. Error, missing/raw-state, reserved/padding, lifetime and resource
cases supplement round trips; round trips alone are not specification evidence.

`git-save` stages the existing scope, then runs applicable fast golden/native
parity checks and verifies the same source/index fingerprint immediately before
commit. Failed checks/missing tools/stale receipts block it. No performance or
memory-stress workload runs on save. Proven unrelated docs/UI changes keep their
existing routing; unknown/shared changes select checks conservatively.

`git-push` retains the central full/docs gate. Full codec-related inputs run the
same Rust/installed golden suites and bounded release performance smoke, with
one Cargo writer lane. The outer immutable-input guard includes the benchmark.
No skip or stale-success cache is introduced. Details:
[Git workflow](../development/git.md), [benchmark methodology](../development/features/pnm-codec/design.md#performance-and-private-history).
