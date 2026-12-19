# Dependency alignment before RAVEN 1.0

[Developer guide](../../README.md) · [Delivery architecture](../../../../development/architecture.md#arc-arch-delivery) · [Platform requirement](../../../../development/requirements.md#arc-req-platforms-01) · [Toolchain checklist](../../../../development/checklist.md#arc-toolchain-01)

## Current decision, 2026-12-19

The approved [MERLIN v0.9.0 integration](../direction-workspaces/design.md#merlin-v090) supersedes the serializer hold below. The core, CLI and binding now require serde_json 1.0.157. Positive exponents can include a plus sign. Compare parsed numbers for these values and review any byte-sensitive cache or signature before updating. The golden analysis and lossless JSON bytes remain unchanged.

## Historical compatibility review, 2026-12-08

The starting tree and index were clean at RAVEN 0.8.6, master `b73a2ba7d3a1b0b40084e65f56bb6646b3f9ff4d`. Local PDE was at `e833360da1ed5d0725002ee4b1fff2e1d09b1804`. Its working-tree toolchain policy had SHA-256 `a1ec45bc4c3a791e16798db8e65f14f13fdfe3501001a732e1d1e0499669f507` and its platform policy `071991840fdd3b24401184793bb321ac981809b48b2c4342cd0c4c740f19168c`. The [lifecycle review](../toolchain-lifecycle/design.md) describes the native owners and the separation of managed OS components from development tools.

| Component and decision | Verified upstream and dependency impact | Consumers, risk and acceptance |
| --- | --- | --- |
| **Align** maturin 1.8.3 → 1.16.0 | The [published distribution](https://pypi.org/project/maturin/1.16.0/) provides Linux x64, Windows x64 and macOS arm64/x64 binaries. Its wheel metadata requires Python ≥3.7; the [source manifest](https://github.com/PyO3/maturin/blob/v1.16.0/Cargo.toml) requires Rust 1.89 to compile the builder. Its conditional tomli requirement is inactive on the supported Pythons. No runtime package or Cargo dependency is added to RAVEN. | The binding's PEP 517 build requirement and the QA provisioning mirror select the builder. The native maturin locked setting also enforces the reviewed binding Cargo.lock for pip source builds. Check isolated source builds, installed native wheel contents, tags, legal files, import paths, CLI parity and all three supported CPythons. |
| **Blocked** serde_json 1.0.145 → 1.0.157 | The [published crate](https://crates.io/crates/serde_json/1.0.157) requires Rust 1.71 (previously 1.61). An isolated binding resolution replaced ryu 1.0.23 with zmij 1.0.23; foldhash is optional for preserve_order. The immutable MERLIN OFDM, OFDMA and PNM input manifests require exactly 1.0.145. Cargo rejected 1.0.157 in both the root and Qt graphs. | RAVEN core, CLI and binding pin the serializer; viewer, its build script and Qt accept the 1.x series. Preserve a single canonical writer for Rust, Python, CLI, UI, AI evidence and saved data. Compare golden decoded/codec JSON bytes, number spelling and the actual all-feature graph before advancing. |
| **Align** Cargo MSRV 1.100 (1.100.0) → 1.100.1 | The [Rust distribution manifest](https://static.rust-lang.org/dist/channel-rust-1.100.1.toml) identifies the stable patch. Cargo accepts a [bare version number](https://doc.rust-lang.org/cargo/reference/rust-version.html) including a patch. Dependency versions and features are unaffected. | Five packages inherit the workspace floor; Qt and the Python extension declare it independently. Development, CI and release already select 1.100.1 via rust-toolchain.toml. Check all three metadata graphs, the effective executables and rejection of the preceding patch. |

## Integration and ownership

The approved MERLIN v0.6.0 revision is `d01235446557061d7587243eaab303aad099fa88`. Its compiler minimum is 1.85 and its own Python builder is maturin 1.8.3. Neither sets RAVEN's build-tool minimum. Its serde_json constraint *does* participate in RAVEN's Cargo resolution. The locally observed MERLIN HEAD `93bf87820da41b8ad7821ddd4ea894fc3d95b636` already selects Rust 1.100.1, maturin 1.16.0, PyO3 0.30.1 and serde_json 1.0.157. Adopting a different scientific library revision requires a separate integration review.

| Area | Decision and reason |
| --- | --- |
| Serialization, logging and errors | Retain shared serde 1.0.228, tracing 0.1.41 and thiserror 2.0.21. The root locks at the approved revisions already agree. Retain RAVEN's tracing-subscriber 0.3.20 configuration. |
| Numerical, build and test dependencies | Retain shared num-complex 0.4.6, ldpc-toolbox 0.10.1, rayon 1.12.0, delaunator 1.0.2, sha2 0.10.9 and tempfile 3.23.0. No new DSP, benchmark or test library is needed. MERLIN still owns both simulations. |
| Native and QA tooling | Retain PyO3 0.30.1 with RAVEN's abi3-py312, Qt 6.8.3, CXX-Qt 0.7.3 and the existing Ruff/mypy pins. MERLIN's wheel builder, Qt presentation and release machinery are outside RAVEN's runtime graph. Defer framework upgrades to their own compatibility reviews. |
| Deployment | Keep Ubuntu 24.04 as x64 producer and 26.04 as an additional consumer, macOS ARM/Intel, Windows x64, and CPython 3.12–3.14. Existing installers, package jobs and wheel jobs read native owners. Compiler selection and native cache inputs continue to belong to the existing workflows. |

## Acceptance

Run the existing full gate, including both MERLIN features, codec and analysis tests, strict static checks, Qt/QML and packaging tests. Compare complete downstream notch and upstream IUC outputs against the original build, excluding only wall-clock elapsed_ms. Compare decoded and lossless JSON for the golden catalog and reconstruct each original binary. Exercise the installed Linux wheel and its public APIs with each supported Python, and distinguish hosted platform coverage from local results. Preserve historical acceptance receipts and refresh only current source-bound evidence.

The 1.0.157 trial binding reproduced the baseline golden catalog. A separate executable serializer test found a difference outside that sample. For 1e20 and f64::MAX, 1.0.145 emits `1e20` and `1.7976931348623157e308`; 1.0.157 emits `1e+20` and `1.7976931348623157e+308`. Both decode to the same numbers. A Python-only upgrade would therefore allow two spellings of the same number in RAVEN. Retain all three production locks and their license provenance. Revisit together after a separately approved MERLIN revision and an explicit decision on byte-level JSON consumers.

The [maturin release notes](https://github.com/PyO3/maturin/releases/tag/v1.16.0) include ABI flag validation and a MinGW stable-ABI naming fix. Windows MSVC still needs its own native run. The [serde_json release notes](https://github.com/serde-rs/json/releases/tag/v1.0.157) cover RawValue validation and nested RawValue stack handling. MERLIN uses raw_value. Review those upstream fixes in the next MERLIN pin review; this alignment does not deliver them.

Maturin 1.16 also generates a Rust CycloneDX inventory by default. Inspection of the candidate wheel found absolute build-directory file URLs in the binding and core component identifiers. The 1.8.3 wheel shipped the reviewed dependency inventory and license texts. The binding keeps that layout with maturin's native Rust SBOM switch. Desktop package inventories are separately owned. Revisit the wheel setting when upstream supports portable component identifiers.

See the [executed commands](commands.md) and [validation results](validation.json) for test counts, artifact hashes and platform boundaries.
