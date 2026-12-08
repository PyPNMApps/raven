# PNM lossless binary codec

Index: [Feature index](../README.md)
User documentation: [Codec guide](../../../reference/pnm-codec.md)
Architecture: [ARCH-CODEC](../../../../development/architecture.md#arc-arch-codec)
Requirements: [REQ-CODEC-04](../../../../development/requirements.md#arc-req-codec-04), [REQ-CODEC-01](../../../../development/requirements.md#arc-req-codec-01), [REQ-CODEC-02](../../../../development/requirements.md#arc-req-codec-02), [REQ-CODEC-03](../../../../development/requirements.md#arc-req-codec-03)
Tasks: [CODEC-PACKAGE-02](../../../../development/checklist.md#arc-codec-package-02), [CODEC-PACKAGE-01](../../../../development/checklist.md#arc-codec-package-01), [CODEC-01](../../../../development/checklist.md#arc-codec-01), [CODEC-GATES-01](../../../../development/checklist.md#arc-codec-gates-01), [CODEC-PERF-01](../../../../development/checklist.md#arc-codec-perf-01)

This subordinate design records ownership and evidence. Original ARC owns status.

## Baseline capability matrix

Starting revision: `18e35f115082531d23a975746da4ac0fe3a6effa`, clean checkout.
Local PDE reviewed read-only at `6309e550d5e97fdd54d79ef7d59367d26ac1a078`
with pre-existing working changes, including conversion-fidelity guidance.
A later independent update to `75875e2e110312d235b52fb519f7fc6cc3583f62`
was observed; its local numerical-testing/conversion-fidelity guidance was also
reviewed read-only. No PDE cleanliness or task authorship is claimed.
Adopt its typed contracts, finite domains, distinct namespaces, explicit memory
costs and subordinate feature lifecycle through existing RAVEN owners. Retain
RAVEN's runner and Git helpers; no PDE code or private documents are copied.

| Format / version | Rust / Python decode | Rust / Python encode at baseline | Golden source | Existing fidelity / JSON / tests | Limitation |
| --- | --- | --- | --- | --- | --- |
| PNN4 / 1.0 | Both typed | Neither | Sanitized PyPNM RxMER | CLI/JSON/raw parity; core and installed tests | No lossless reconstruction |
| PNN2 / 1.0 | Both typed | Neither | Sanitized channel estimate | I/Q/exclusion/grid parity | No encoder |
| PNN3 / 1.0 | Both typed | Neither | Sanitized constellation | I/Q/MER; full canonical reference | Analysis JSON is not lossless raw IQ |
| PNN5 / 1.0 | Both typed | Neither | Sanitized histogram | Independent dwell/hit arrays | No encoder |
| PNN6 / 1.0 | Both typed | Neither | Sanitized current pre-EQ | S2.13/raw/response parity | No encoder |
| PNN7 / 1.0 | Both typed | Neither | Sanitized last pre-EQ | S1.14/raw/response parity | No encoder |
| PNN8 / 1.0 | Both typed | Neither | Sanitized FEC | Full counters/profile intervals | Header has no time |
| PNN9 / 1.0 | Both typed | Neither | Sanitized spectrum | Raw/centers/dBmV parity | Partial final segments retained |
| PNN10 / 1.0 | Both typed | Neither | Sanitized modulation | Range/Skip/raw codes/capacity | Analysis serializer adds derived meanings |
| PNN105 / major 2 | Both typed | Synthetic fixture helper only, no public encoder | Existing synthetic CCAP goldens | Raw padding, minor, nulls and metadata parity | No real-device interoperability |
| LLD01 / 1.0 | Both typed | Neither | Existing spec-derived synthetic latency case | u64/reserved/label/counter tests | Synthetic only, header has no time |
| PNN1 / 1.0; PNM105 legacy | Header-only / unsupported | Neither | No semantic golden | Existing explicit diagnostics | Payload encoding remains unsupported |

## Ownership and decisions

Rust core owns all binary interpretation and encoding. A separate versioned
`CodecDocument` stores original encoded integer values and protocol fields, not
rounded analysis JSON or an opaque copy of the original file. Existing parsers
remain authoritative for validation/scientific meaning. Header identity and body
must agree; lengths/counts are derived with checked conversions from explicit
record arrays. Raw IQ bytes retain exclusion markers and original fixed-point
bits; raw padded identifiers and reserved counters are required, never invented.

The codec has focused model, decode-to-owned projection and binary writer owners.
Python delegates through the existing PyO3 package. Analysis JSON stays unchanged.
The existing core test and installed test suites own the same in-memory golden
cycles used by Git save and push. Save uses the staged/working source fingerprint;
push retains the full central gate and adds a bounded local performance smoke
for conservative source/policy changes. No successful stale receipt is accepted.

Benchmark code is tracked; machine identity, timings, history, plots and baselines
stay under ignored `local/benchmarks/pnm-codec/`. Compatible baselines require
matching machine/toolchain/build/workload identities. A new candidate is not an
accepted baseline. Timing variance alone is not a failure; repeat evidence and
reported uncertainty govern comparisons. Peak RSS is not called a leak.

## Validation owner

Each format needs independently checked source fields and immutable golden
hashes. Core and installed tests compare B0/B1/B2, typed models and T1/T2 entirely
in memory after one fixture load. Negative cases exercise versions, raw states,
widths/counts, limits, unknown text fields and structured diagnostics. Gate tests
use disposable repositories and never perform network pushes.

No decoder/encoder support is inferred for unverified Symbol or legacy layouts.

## Standalone packaging steering

The user clarified that feature means ARC-governed work, and selected core API
and CLI now with desktop controls later. The existing `raven-pnm` distribution
remains independent of Qt. Native stable-ABI wheels let users install the API
without the UI checkout; prepared OS workflows only build/test artifacts and do
not publish packages. Ubuntu native evidence and configured unexecuted platforms
remain separate. Pydantic is a possible later Python construction facade, not a
new dependency or substitute for the authoritative Rust codec.

## Implemented components and fidelity

```mermaid
flowchart LR
    Binary[Golden PNM binary] --> Decoder[Existing Rust PnmFile / DecodedPnm]
    Decoder --> Model[Owned CodecDocument v1]
    Model --> Text[Strict lossless JSON]
    Text --> Reconstruct[Typed reconstruction and validation]
    Reconstruct --> Writer[Checked Rust binary writer]
    Writer --> Binary2[New exact binary]
    Decoder --> Analysis[Unchanged analysis JSON]
    Python[raven_pnm / PyO3] --> Model
    CLI[pnm-decode / raven-pnm-codec] --> Model
```

| Owner | Responsibility / reuse | Acceptance |
| --- | --- | --- |
| `crates/core/src/pnm/codec/model.rs` | Owned raw wire fields; reuse core PnmFormatVersion, CodewordEntry and LatencySummary/Snapshot | Explicit primitive widths, nullable header time and required raw identity fields |
| `codec/projection.rs` | Map existing decoded variants into typed reconstruction fields | No binary parser or scientific calculation duplicated |
| `codec/writer.rs` | Checked network-order fields, count/length conversion, raw arrays and padding | One binary output; modulation lengths preflight without temporary profile buffers |
| `codec/mod.rs` | Versioned text, bounds and central decoder validation | Unknown fields/types/schema, unsupported layouts and malformed data fail explicitly |
| `bindings/python/src/codec.rs`, `raven_pnm/codec.py` | Owned frozen native document and thin public wrapper | Same Rust encoder; explicit output copies and typed decoded measurement access |
| `crates/cli/src/codec.rs`, `raven_pnm/codec_cli.py` | Explicit text/binary directions without desktop | Original analysis mode unchanged, no overwriting existing files, exact binary stdout |
| `tools/validation/codec_golden.py` | Independent structural table audit and immutable SHA256 checks | Every length/count consumed to EOF; no production encoder used for expectations |
| `test_pnm_codec.rs`, `test_codec.py` | Same authoritative golden/error/parity suites for save and push | B0/B1/B2 and D1/D1R/D2 equality, T1/T2 stability and unchanged analysis |
| `tools/validation/codec.py` | Conservative selection, source/compiled-artifact fingerprints and save receipt verification | Failures, stale sources/artifacts and missing tools cannot authorize Git |
| `python_package.py` | Optimized wheel build and bounded archive/content/license audit | No Qt/source/capture payload; compatible ABI/stubs/native module/notices required |

All eleven baseline measurement identities have lossless encoders. Exact
current versions are listed in the public guide and immutable golden manifest.
PNN1 semantic payloads and legacy PNM105 remain unsupported. No new measurement
quality, physical-generation-range or real-device interoperability claim is made.
Clear versioned CM extracts and existing pinned CCAP evidence establish field
order/widths; the full original fixture provenance and licenses remain in place.
The independent latency binary is explicitly synthetic and manually constructed
from I27 Tables 83/84 and the existing Rust literal test case before codec tests.

Typed documents preserve raw measurements, padded CCAP/flow identities, vendor
minor, unknown raw PreEq/assignment codes, excluded IQ and u64/reserved counters.
Constructive field edits must revalidate through core, not supply scientific
defaults. Raw arrays avoid reverse conversion of rounded analysis values.

## Git selection and source identity

Save stages through the established helper, then checks the original ARC and,
for shared/codec/unknown changes, independently audited goldens, the core codec
target, codec CLI target and installed codec suite. The same target/tests run in
the central push workflow. Save uses no performance suite or success cache.
Proven documentation and unrelated Qt/desktop/packaging-only changes preserve
existing routing; a missing Git baseline always requires checks. Relevant core,
bindings, test, Git, configuration and unknown changes cannot be silently skipped.

The exact HEAD/index/working source snapshot must match at test completion and
immediately before commit. Full pushes retain their existing immutable snapshot
across correctness and performance. Optimized wheel/driver hashes are bound to
relevant source and build flags; direct benchmarking rejects stale or replaced
artifacts. Failure diagnostics stay in ignored validation output. Controlled
helper tests use real disposable Git repositories, fake expensive checks and no
network pushes. They prove Rust/parity/tool failures block commits, successes
commit only validated source, private histories stay ignored and stale receipts
are rejected. Existing push failure/mutation tests remain required.

## Performance and private history

`tools/validation/codec_benchmark.py` uses the optimized shared Rust driver and
installed optimized native wheel. Each fixture is loaded before measurement.
Rust runs first, Python second, sequentially. Each operation has one warm-up;
smoke uses five samples / one operation per sample and eight memory/error cycles.
Explicit full runs use 21 samples / three operations per sample and 64 cycles.
Median, minimum, maximum, MAD, sample/iteration counts and effective binary-input
MiB/s are recorded. Nearest-rank p95 is reported only at 20 or more samples.
Typed first-record access reports no meaningless whole-file throughput.

Equivalent logical operations are binary-to-owned decode, first typed-record
access, canonical analysis JSON, lossless JSON, strict text reconstruction,
binary encoding and full round trip. Python's normal ownership, record cache,
revalidation and presentation costs remain part of its public API measurement;
the ratio is end-to-end API overhead, not an isolated FFI instruction cost.
Compilation, loading and setup stay outside timers. Memory/error cycling also
stays outside latency samples.

Linux RSS and process high-water RSS are recorded; Python additionally records
tracemalloc bytes. Tracemalloc excludes native Rust allocations. No native
allocation counter is configured, so it remains unavailable, never zero.
Rust uses one process per fixture; Python's HWM spans its sequential process.
Cross-API HWM values are not treated as identical allocation measurements.
Late-window RSS overlap is an observation; continued growth is inconclusive and
requires allocator/retention investigation. RSS alone is never called a leak.

Machine/toolchain/build/workload/fixture/methodology identities determine
compatibility, separately from commit/source identity. An explicit accepted local
baseline is required; a first report is an unestablished candidate. A gross
latency candidate requires median >2x baseline, separated six-MAD bands and
current minimum above baseline maximum. Gross repeated late-RSS >2x the matched
baseline maximum is a memory-performance candidate, not a leak diagnosis. A
second independent run must confirm before blocking a push. Noisy distributions
remain inconclusive. These are conservative relative gross-change guards, not
universal latency thresholds or an automatic microbenchmark speed guarantee.

History, accepted baselines, report metrics and machine identity are written only
to ignored `local/benchmarks/pnm-codec/`. Paths must be ignored and not redirected.
No detailed machine/timing data enters tracked ARC or public CI logs. Stdout
contains only completion/aggregate comparison state. A normal run never accepts
or replaces a baseline. Use the explicit command below only after reviewing the
local candidate:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
local/python-qa/bin/python -m tools.validation.codec_benchmark --full
```

To accept a reviewed local report, substitute its actual report filename:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
local/python-qa/bin/python -m tools.validation.codec_benchmark \
  --accept-baseline local/benchmarks/pnm-codec/reports/REVIEWED-REPORT.json
```

Run native QA first after relevant source changes; build admission will reject
stale artifacts. Accepted baseline changes are explicit local actions, never
implicit Git hooks or published project assertions.

## Standalone packaging and remaining platform boundary

The original release used `abi3-py310`. Current releases use `abi3-py312` with CPython 3.12–3.14 and concise root
imports. It builds native wheels without Qt. Native dependency license texts
were collected verbatim from the pinned local Cargo registry, including build
dependencies; adjacent provenance records every source hash. Existing PyPNM
NOTICE is retained. Archive audit checks its reviewed aggregate hash. Dependency
updates require a license review; the recorded lock hash is historical provenance,
not a reason to reject a version-only project bump. No private PDE data is copied.
Git preserves the reviewed license bundle byte-for-byte across native checkouts.
The wheel audit verifies its SHA-256 before the wheel can be installed or uploaded.

The 75,000,000-byte project wheel ceiling mirrors existing primary-artifact policy;
its narrow local constant avoids importing release/common, which loads Qt tooling.
The prepared manual OS workflow builds, audits and tests in a fresh Python-only
environment and uploads only wheels, never benchmark histories. Native Windows
and both macOS artifact/runtime acceptance remain a separate deferred task until
those jobs are authorized to run. No push, dispatch or public package/release
publication is part of this local work.

## Local acceptance and evidence

The full local gate passed 814 cases: 92 CI (including 31 ARC), 293 Rust,
204 QML, 62 release helpers, 32 Git helpers, 93 installer/SDK, 10 fixture-hygiene
and 28 installed Python tests. Ruff and strict mypy pass 31 enrolled files;
all 36 canonical/discovery skill paths validate. These are local Ubuntu results,
not hosted CI or other native-platform acceptance. Final evidence/navigation
updates receive their own ARC/documentation revalidation before the helper save.

All eleven immutable goldens pass exact binary/text/model/science parity. The
existing 36 dB / 0.75 dB CMTS binary also passes exact native/Python reconstruction.
All 143 protected assets and original ARC history remain unchanged. The
standalone release wheel installs in a fresh Python-only environment and passes
all 28 API tests; no desktop or Qt package is needed.

Both bounded smoke and full sequential optimized benchmark modes executed. Full
mode covers seven operations across eleven fixtures through both APIs, plus
64 memory/error cycles per fixture/API. All late windows show RSS overlap in
this bounded run; this is not proof of leak-free behavior. Native allocation
counts remain unavailable. No compatible baseline is accepted: comparisons are
**unestablished**, and detailed local history remains ignored.

Source-bound acceptance records: [codec](codec-validation.json),
[mandatory gates](gates-validation.json), [performance infrastructure](performance-validation.json)
and [standalone packaging](package-validation.json). These retain scoped
commands/results and tracked infrastructure, not private measurement histories.
The original checklist owns completion; verify the actual helper commit SHA in
the final Git handoff rather than introducing a self-referential commit hash.
