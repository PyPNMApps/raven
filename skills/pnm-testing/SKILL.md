---
name: pnm-testing
description: Add or reorganize PNM Viewer Rust parser and numeric tests, keeping one integration-test file per concrete parser and independent math and Q-format coverage. Use for parser or numeric changes and testing reviews, not unrelated documentation edits.
---

# PNM testing

## Ownership and layout

- Give every concrete `cm_*.rs` parser its own
  `crates/core/tests/test_<parser_module>.rs`, including header-only stubs.
  Current and last-update upstream pre-EQ share a parser and therefore a test
  file, with separate cases for both identities and scales.
- Keep common-header/identity/dispatch tests in `test_pnm_file.rs`. Keep reader
  unit tests with the reader. Public-API tests under `tests/` are Rust integration
  tests even when they test one component.
- Keep shared test plumbing under `tests/common/`; assertions for a measurement
  belong in its dedicated test file. Do not rebuild an aggregate parser suite.
- Keep independent fixed-point tests in `test_fixed_point_decoder.rs`. Give new
  math or DSP components focused tests as they are implemented; no placeholder
  tests for unimplemented algorithms.
- When splitting tests, account for every existing assertion and fixture before
  removing the old suite. Check that every concrete parser has a nonempty test
  target and that Cargo actually runs it. Do not rely on test counts alone.

## Behavior to verify

Exercise each parser's public API and its JSON representation. Preserve known
fixture metadata and sample expectations, borrowing behavior where applicable,
truncation, declared lengths, trailing bytes, unsupported types/versions, decode
limits and bounded JSON behavior. Reuse common checks without hiding ownership.
Use named captures from the development-only `pnm-fixtures` crate (for example
`pnm_fixtures::RXMER`). Declare fixture paths only in `tests/fixtures/lib.rs`;
do not repeat relative paths or add fixture dependencies to production code.
Preserve PyPNM provenance and licenses; never run its capture services.
Label synthetic inputs clearly. Symbol tests must assert header preservation and
unsupported semantic decoding, not imply a complete symbol parser.

For math, use independent expected values rather than calculating expectations
with production helpers/constants. Cover zero, positive and negative fractions,
one least-significant step, signed minima/maxima, I/Q ordering, and each supported
Q-format. Binary fractions can be compared exactly; use a documented tolerance
for inexact calculations. An exhaustive 16-bit resolution/round-trip check is
cheap, but supplements rather than replaces known-value cases.

Test byte order, scaling selection and missing/excluded markers through the
owning parser as well. A numeric helper must not interpret a channel-estimate
sentinel as missing; identical bits may be valid in constellation/upstream data.
Keep RxMER quarter-dB, spectrum hundredth-dB and frequency overflow checks in
those parsers' files. Do not invent protocol values to fill coverage gaps.

## Validation

Run from the repository root using the local toolchain:

```bash
scripts/cargo-local.sh fmt --all -- --check
scripts/cargo-local.sh test --workspace --locked
scripts/cargo-local.sh clippy --workspace --all-targets --locked -- -D warnings
```

For a focused iteration, use `test --manifest-path crates/core/Cargo.toml --test test_<parser_module> --locked`.
Select the core manifest explicitly: optional MERLIN native-input integration
also resolves a pinned Git package named `pnm`. An unqualified `-p pnm` becomes
ambiguous; do not select or rewrite the foreign decoder to resolve that collision.
Report actual checks and evidence limits. A passing decoder test does not prove
DOCSIS compliance, DSP accuracy outside tested cases, or desktop functionality.
Follow the coding-style skill for banners and descriptive identifiers.

## Lossless binary codecs

Reuse the existing Rust parsers as the validation/scientific owner. Use a typed
wire reconstruction document, separate from analysis JSON; do not encode by
returning a saved original buffer or reverse-converting rounded measurements.
Preserve raw sentinels, reserved fields, padded identifiers and protocol codes.
An encoder needs pinned layout evidence and independently checked immutable
goldens. Never regenerate expectations from the encoder under test.

After one fixture load, compare B0 → D1 → T1 → D1R → B1 → D2 → T2 → B2 in memory:
exact binary equality, typed equivalence and stable lossless text plus unchanged
canonical analysis. Cover all implemented identities, including CMTS PNN105
major 2, without a UI dependency. Keep legacy PNM105 and symbol payloads explicitly
unsupported. Add constructed edits, resource, width/count, version and failure
cases; self-consistency alone is not specification/interoperability evidence.

Save and push reuse the same suites through the existing validator. Save is
correctness-only; relevant pushes add bounded optimized sequential Rust/Python
performance smoke. Retain detailed history only in ignored local storage.
Compare compatible distributions, confirm gross regressions and label missing
baselines unestablished. RSS growth alone is not a leak. Standalone wheel audit
and fresh installation must prove no desktop dependency; prepared OS workflows
do not establish native runtime acceptance. See the
[codec design](../../docs/development/features/pnm-codec/design.md).

## Native Python acceptance

Follow [coding-style](../coding-style/SKILL.md) and the
[Python QA guide](../../docs/development/python-qa.md) for the optional PyO3 package.
Ruff/mypy are mandatory for the enrolled scope in full validation, but do not
prove imports or native parity. Build a fresh locked wheel, install it in the
project-local QA venv, import with isolated Python and test against the actual
Rust CLI. Preserve nulls, units, raw bytes, structured errors, finite-choice JSON
and supported root exports. Add parity cases for affected public interfaces;
never implement a second scientific algorithm to generate expected values.

Ubuntu is the designated wheel CI environment. Report unsupported native targets
and unexecuted tests explicitly; static-only success is not native acceptance.
The central runner serializes Cargo/wheel/Qt writers and retains each tool's
failure diagnostics. Do not suppress or skip a required tool to obtain a pass.

For unified APIs, cover every Rust-supported descriptor with typed metadata and
records, not JSON export alone. Preserve recognized header-only and legacy
unsupported states. Compare generic/concrete dispatch, canonical CLI output,
independent literal anchors, fixed-point exclusion rules, source order, counters,
original bytes and all structured error categories exercised by the format.
Test bounded pages, unusually large nested records and ownership after facades
are released. Before refactoring adapters, retain compatibility fingerprints;
never regenerate expected values merely to hide a schema or numerical change.

## Installed desktop resources

When changing packaging resources, test executable-relative discovery for
Windows/Linux and macOS bundle layouts. Installed smoke tests must verify and
open packaged example bytes, preserve the render marker and CLI/JSON comparison,
and check the initial Open location. Test missing/corrupt sample failure and
retain upstream notices/provenance. Source fixtures alone do not prove inclusion.

Windows native lifecycle checks cover shortcut opt-out, default creation and removal;
macOS checks its Info.plist icon reference and packaged ICNS. XML/asset checks
on Linux supplement native MSI/DMG tests; they do not prove interactive wizard,
Finder or Windows Explorer appearance.

Installer demo tests must prove hygiene passes on expanded sources before ZIP
creation, that failure leaves no payload, and that repeated ZIP generation gives
identical bytes. Check unsafe/extra files and manifest drift. Verify all packaged
single captures, RxMER ZIP members and the pre-EQ pair in Windows/Linux and macOS
resource layouts. Sources and measurements remain unchanged by packaging.
