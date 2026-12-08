# External API documentation review for v0.8.7

The starting master revision was `fca748a5879fedc2b77ca59a09820aa944994066`. The v0.8.7 tag resolves to `9e7ef0c5fa6abcd53da36173e3bc1a2ce9ff23fc`. Dependency alignment was already committed in `3ae47a34ba7bd436015ba1125c915d12ce407a93`. The locked builder uses maturin 1.16.0 and PyO3 0.30.1 with CPython 3.12 stable ABI; the core uses serde 1.0.228 and serde_json 1.0.145. The v0.8.7 workspace both required and selected Rust 1.100.1. The separate viewer adapters pin MERLIN v0.6.0 at `d01235446557061d7587243eaab303aad099fa88`. See the [dependency review](../dependency-version-alignment/design.md). The local PDE review used `01f9cf72a162f9e9b4083aaec75da1c417676962` (coding style, API contracts, feature documentation, development workflow, knowledge freshness and build validation). Its checkout is unnecessary for consumers.

**Compiler correction, 2026-12-08.** The original review understated the v0.8.7 minimum. The tagged Cargo manifests and the review revision above both declare 1.100.1. The preceding v0.8.6 workspace declared 1.100. The [Rust developer guide](../../rust.md) gives the current source-build requirement.

## Gap assessment before implementation

These are review labels, independent of canonical task IDs. The brief fixes the name of API-06 and supplies topics for the other ten assessments. Status describes the starting revision.

| ID | Current implementation | Documentation status | Gap | ARC owner | Action | Acceptance |
| --- | --- | --- | --- | --- | --- | --- |
| API-01 Rust entry | [Core and examples](../../../../crates/core/examples/README.md) | Documentation improvement required | External crate selection and ownership | ARCH-DOCS | Extend Rust guide | Compile an independent consumer |
| API-02 Python entry | [Public façade](../../../../bindings/python/python/raven_pnm/__init__.py) | Already satisfied for typed decoding | Package reference spread over family modules | ARCH-PYTHON-API | Link existing guide and live reference | Resolve all root exports from installed wheel |
| API-03 installation | [Package workflow](../../../../.github/workflows/python-package.yml) | Documentation improvement required | Hosted artifacts vs release assets vs local builds | REQ-DOCS-01 | Record actual platform tags and installation | Inspect wheel metadata and install independently |
| API-04 scientific semantics | [Math references](../../../reference/README.md) | Existing documentation integration required | Single vs temporal analysis and nulls | ARCH-DOCS | Link authoritative math beside availability | Compare docs with parser, projections and aggregate owners |
| API-05 representations | [Binary codec](../../../reference/pnm-codec.md) | Existing documentation integration required | Typed data vs two JSON contracts | REQ-CODEC-01 | Correct older guide and reuse codec docs | Reconstruct public binary through installed API |
| API-06 Public API Capability Inventory and Availability Matrix | [Directional analysis](../../../../crates/core/src/pnm/analysis/mod.rs), [Python parity](parity.md) | Documentation improvement required | No five-surface comparison | REQ-DOCS-01 | Document each surface separately | Verify imports, CLI modes and workspace features |
| API-07 external examples | [Core samples](../../../../crates/core/examples), [Python cases](../../../../bindings/python/tests) | Documentation validation required | Standalone wheel consumer | ARCH-PYTHON-API | Run one script outside repository | Demonstrate available, missing and invalid data |
| API-08 generated reference | Rustdoc and CPython pydoc | Documentation validation required | Local generation and coverage | ARCH-DOCS | Build real public docs | Validate links and exports |
| API-09 optional numerical tools | Typed records, nullable floats | Documentation improvement required | Preserve grid positions in notebooks | ARCH-PYTHON-API | Show optional NumPy interop | No scientific reimplementation or added dependency |
| API-10 release compatibility | [Toolchain and dependency decision](../dependency-version-alignment/design.md) | Documentation validation required | Version-specific reproducibility | REQ-DOCS-01 | Verify tag, workflow and package metadata | Pin source revision and wheel version |
| API-11 documentation regression | [Installed parity](parity.md), [documentation checks](../../../../tools/ci/test_documentation.py) | Documentation validation required | Catch drift in the published examples | ARCH-DOCS | Execute examples and compare interfaces | Full local gate, public import/surface check and source-bound evidence |

Read the [public inventory](../../../reference/api-capabilities.md), [Rust guide](../../rust.md), [Python guide](../../../../bindings/python/README.md) and [feature design](design.md). Canonical ownership stays with [documentation](../../../../development/architecture.md#arc-arch-docs), its [requirement](../../../../development/requirements.md#arc-req-docs-01) and [external integration documentation task](../../../../development/checklist.md#arc-docs-02).

## Reproducing the checks

Run the generated-reference commands in the [Rust guide](../../rust.md#science-and-generated-rust-reference) and [installed Python guide](../../../../bindings/python/README.md#installed-reference-and-notebook-access). The independent Rust program uses the Cargo manifest and main function printed in the Rust guide. Run it with a public DS RxMER capture, then supply the same capture to the installed Python example. The first physical center is 640,000,000 Hz and its reading is 42.75 dB. The [installed-wheel documentation cases](../../../../bindings/python/tests/test_public_guide.py) exercise both success and failure from a fresh directory.

The v0.8.7 [hosted package run](https://github.com/PyPNMApps/raven/actions/runs/48091417066) and [release assets](https://github.com/PyPNMApps/raven/releases/tag/v0.8.7) have separate lifecycles. Preserve the wheel itself for long-lived deployments. The public artifact platform tag describes what pip will admit. A successful local smoke on supplemental Ubuntu 22.04 leaves the project's declared minimum Ubuntu 24.04 unchanged.

## Deferred decisions

Python aggregation, paired Pre-EQ analysis and MERLIN simulations would require separately designed public operations. This review documents the existing alternatives. For a hosted cross-linked Python reference, evaluate a pinned **documentation-only** Sphinx environment, its supported CPython matrix, native wheel import, build maintenance and publishing ownership separately. There is no existing Sphinx configuration or dependency. Standard-library pydoc supplies a reproducible local reference today. Recheck names, platform artifacts, package metadata and parity evidence whenever changing the public façade, parser dispatch, simulation features or release workflow.
