# Unified Python PNM API

[Feature index](../README.md) · [Public Python guide](../../../../bindings/python/README.md)

Index: [Feature index](../README.md)
Architecture: [ARCH-PYTHON-API](../../../../development/architecture.md#arc-arch-python-api)
Requirements: [REQ-PYTHON-API-01](../../../../development/requirements.md#arc-req-python-api-01), [REQ-PYTHON-API-02](../../../../development/requirements.md#arc-req-python-api-02), [REQ-PYTHON-API-03](../../../../development/requirements.md#arc-req-python-api-03), [REQ-PYTHON-API-04](../../../../development/requirements.md#arc-req-python-api-04)
Task: [PYTHON-API-01](../../../../development/checklist.md#arc-python-api-01)
User documentation: [Python API guide](../../../../bindings/python/README.md)

This is the subordinate technical owner. The original ARC owns requirements and
acceptance; this document records decisions and links implementation/evidence.

## Baseline and implementation inventory

RAVEN baseline: `0a3959ec0c574ad466f8a3855d243433301a3b89`. Five related pending
member-documentation/ARC files are retained, including `EncodedRxMerByte` and the
precise original-byte description. There is no unrelated working-tree content.

| Owner | Existing responsibility/interface | Dependencies and gap | Change and compatibility | Test owner |
| --- | --- | --- | --- | --- |
| `crates/core/src/pnm/parser/pnm_file_type.rs` | FILE_TYPES identities/layout versions/routes | Pure Rust; authoritative catalog | Reuse unchanged; no Python binary registry | Existing core registry/header tests, installed catalog parity |
| `pnm_file.rs`, `pnm_header.rs` | Two-tier identification/dispatch; DecodedPnm and canonical JSON | Rust core only; borrowed lifetimes | Reuse behind safe owned native container | Core dispatch tests and installed generic API tests |
| Concrete parsers and `pnm/analysis` | Measurements, fixed point, grids, FEC/latency/profile data and analyses | Existing Rust owners; no binding-wide facade | Reuse, project typed results without scientific duplication | Dedicated parser tests and independent fixture anchors |
| `bindings/python/src/lib.rs` | PyO3 CMTS snapshot, bounded I/O, errors | pnm/PyO3; one family, eager JSON | Preserve existing NativeCapture; add focused generic native modules and bounded pages | Installed-wheel tests, native formatting/Clippy/build |
| `raven_pnm` package | CMTS wrapper/sample/nullable statistics | Python 3.10+, stdlib; no full dispatch | Add concise facade, shared contracts and cohesive family modules; retain root CMTS imports | Strict Python QA, public compatibility/parity tests |
| `tools/validation/python_qa.py` | Pinned tools, locked wheel build/install, isolated imports/parity | Existing single validation runner | Extend import acceptance and native Rust checks; retain full/docs routing | CI tooling regressions and full gate |
| Original ARC and existing link validator | Reciprocal owners, preserved history and source-bound evidence | No second tracking database | Register one subordinate feature and guide links | Existing/extended ARC/documentation tests |

## Local standards review

The registered local PDE checkout was reviewed read-only at commit
`dd6df3b8d23d34940bff6dff453b036aebf4d60e`; it was clean. No remote access,
source copying, installation or modification of PDE is part of this work.

| Generic principle | Disposition in RAVEN |
| --- | --- |
| Strict typing, optional-state preservation and scientific ownership | Already implemented; retain Ruff/mypy and existing Rust authority |
| Meaningful public and private documentation | Adopt for authored binding/models/tests; preserve existing banner/license conventions |
| Semantic scalar and composite return contracts | Adapt into focused family models and named record sequences; preserve established primitive field representations |
| Finite choices and stable strings | Reuse native statuses; typed Python enums validate projection identifiers while original numeric protocol codes remain representable |
| Distinct hierarchy responsibilities and concise imports | Adopt; facade exports measurement classes, internal modules separate ownership without repeated parser packages |
| Feature design with reverse ARC/guide/index links | Adopt through RAVEN's original Markdown ARC and existing validator; no PDE engine or metadata database copied |
| PDE runner and Git transaction implementation | Not applicable; retain RAVEN's central runner and prescribed Git helpers |
| NewType-only migration of existing aliases/public fields | Conflicts with compatibility if applied mechanically; retain existing CMTS values and introduce meaningful named results incrementally |
| Pydantic, Java, Qt or new language/platform tooling | Not applicable to this stdlib/PyO3 extension |

## Ownership and data flow

```mermaid
flowchart LR
    Caller[Python consumer] --> Facade[raven_pnm PnmFile]
    Facade --> Native[PyO3 owned input and bounded projections]
    Native --> Core[Rust PnmFile / DecodedPnm]
    Core --> Parsers[Existing parsers and analysis]
    Parsers --> Records[Typed immutable Python records]
    Core --> JSON[Canonical Rust JSON on request]
```

The input container owns one immutable shared original-byte allocation. A decoded
projection shares it and owns bounded native record storage; it does not keep
self-referential borrowed parser objects. Python arrays are materialized only by
explicit iteration/indexing. Native pages are bounded; canonical JSON is exported
only on request through DecodedPnm's existing serializer. No general encoder or
Python calculation is introduced. Compatibility and exact budgets are recorded
in the public guide and [parity matrix](parity.md).

## Implementation and acceptance references

- [Native implementation](../../../../bindings/python/src)
- [Python package](../../../../bindings/python/python/raven_pnm)
- [Installed tests](../../../../bindings/python/tests)
- [QA owner](../../../../tools/validation/python_qa.py)
- [Existing coding standard](../../../../skills/coding-style/SKILL.md)

Detailed public usage, supported fields, resource/complexity contracts and errors
belong to the public guide. Evidence and current completion belong to PYTHON-API-01.

## History

2026-12-06: Inventory existing Rust and CMTS owners; register complete catalog
coverage and the local standards review before native/Python implementation.


## Structured-adapter review and integrated steering

The follow-up review covers all eleven families. Current local PDE working-tree
updates add structured construction/serialization principles after the reviewed
commit; those uncommitted source hashes are recorded separately in evidence. No
PDE files are copied or modified. Initial clean-state and later external changes
remain distinct observations.

| Source / responsibility | Finding and classification | Reused owner / justified change | Compatibility risk and regression |
| --- | --- | --- | --- |
| Original draft `projection.rs`, now `projection/{scalar,complex,nested}.rs` | Actual violation: fixed schemas held as generic JSON objects | Named boundary Serde DTOs; reuse core scalar/analysis types and serialize only at output | Preserve all fields/types/nulls using before/after projection snapshots for eleven families |
| Constellation dispatch branch | Actual violation: nested conversion/schema construction mixed with dispatch | Dedicated constellation adapter and typed compact reference summary | Existing canonical reference retains full I/Q/boundary arrays; projection remains its documented summary |
| `complex_records` CE/constellation/current/last update | Actual ambiguity: four positional optional settings | One named complex projection context with explicit source grid/response roles | Test frequency/no-frequency, excluded pairs, missing response and both Q-formats |
| Family strings/Q-format labels | Actual finite-domain issue | Adapter family enum and existing QFormat with explicit stable wire mapping | Preserve family strings, format labels and field values |
| Width/count/default literals | Review-required values | Named encoded widths with core source references; existing unit/limit owners | Keep independent literal anchors, budgets and malformed-data errors |
| Native metadata JSON read in Python | Actual avoidable transport overhead | Direct PyO3 conversion from typed metadata; retain JSON only for explicit export/compatibility | Compare direct Python fields against pre-refactor JSON and all family typed accessors |
| Record pages and canonical JSON | Justified boundary use | Existing Serde/core serializer with fixed record DTOs and output budgets | Exact canonical bytes, page semantic equality, count/byte caps and lifetime tests |
| Core parsers/serializers | Existing authoritative ownership, no confirmed algorithm defect | Reuse unchanged; no cosmetic rewrite | Existing parser suites and installed Rust/CLI parity remain required |
| MAC presentation | Boundary formatting exception | One adapter formatter; preserve core canonical representation | Literal identity assertions and JSON/metadata parity |

These are engineering findings, not an automatic ban on JSON or a new format.
Typed metadata DTOs are justified by the native/Python adapter boundary; core
analysis models remain the calculation and canonical serialization owners.

## Final module responsibilities

- `generic.rs` owns bounded input, shared native lifetime, header/diagnostics,
  typed catalog discovery and explicit canonical export.
- `projection/mod.rs` dispatches decoded variants to focused adapters and holds
  a typed metadata union. `scalar.rs` owns RxMER/histogram/spectrum mapping;
  `complex.rs` owns complex sample context and coefficient/constellation mapping;
  `nested.rs` owns profile/flow mapping. These are boundary models, not new parsers.
- `projection/wire.rs` owns stable adapter labels and foreign conversion helpers.
  It reuses core `QFormat`, MAC, units, sample status and semantic scalar types.
  MER/capacity/scheme/latency models remain the existing core models. A narrow
  foreign conversion maps their fields; it does not introduce another scientific
  result model. `records.rs` holds family-specific typed page records.
- Python `common.py` owns shared policy/header/identity types, `file.py` selects
  presentation from native decoded family, and `measurement.py` owns bounded
  sequences. Cohesive `rxmer`, `complex`, `histogram`, `fec`, `spectrum`,
  `modulation` and `latency` modules expose typed records and metadata. The facade
  preserves the three original root exports and adds intentional public imports.

The fixed-schema catalog and header diagnostic also use named Serde models.
No inline JSON tree or generic JSON domain model remains in the native binding.
A core enum's scalar Serde spelling and bounded output-page JSON remain justified
foreign/output boundaries. Typed metadata admission reuses the existing 1 MiB
serializer budget before direct PyO3 conversion; this bounded cost is explicit.

The before/after check found the canonical CMTS `measurement_type` differs from
its private binding discriminator. The adapter retains both original values;
the existing metadata equality regression and all-family fingerprints guard it.
Complete canonical constellation export still contains reference IQ/boundaries;
the ordinary metadata projection intentionally retains only the compact summary.

## Standards review observations and limits

PDE was clean at the initial `dd6df3b8d23d34940bff6dff453b036aebf4d60e`
review. During implementation, independently changed working guidance was
observed and reviewed read-only. It was subsequently committed by another actor
as `6309e550d5e97fdd54d79ef7d59367d26ac1a078`; the five reviewed coding/binding
reference hashes match that clean revision. Authorship of those external changes
is not attributed to this RAVEN task. The acceptance receipt records both
observations and hashes; no private reference contents are copied into RAVEN.

The installed suite passes all eleven families plus original CMTS cases;
[the parity matrix](parity.md) records fixture and scientific limits. Canonical
byte and adapter fingerprints were recorded before the refactor, never updated
to hide a mismatch. Latency and CMTS remain synthetic-only acceptance. No other
native Python platform, instrument interoperability or hosted CI run is claimed.
The optional native package remains independent of the desktop runtime.

2026-12-06: Complete typed native/Python implementation and integrate the
all-family structured-serialization review within the same original ARC task.

The ARC regressions additionally reject competing feature owners and canonical
ARC components used as subordinate feature documents. Installed-wheel export
checks verify both `py.typed` and native declarations are physically present.

## Later lossless codec extension

The original acceptance above covered decoding and excluded a general encoder.
The separately authorized [codec feature](../pnm-codec/design.md) adds typed raw
reconstruction and standalone packaging under REQ-CODEC-01 through 04. It
preserves this design and its historical evidence; existing analysis JSON stays
unchanged. Current acceptance is recorded separately in the original ARC.

## External consumers

The [documentation review](public-api-review.md) verifies the boundaries of this façade against the Rust core, CLI and optional MERLIN application adapters. Public installation and examples live in the [Python guide](../../../../bindings/python/README.md); the [availability matrix](../../../reference/api-capabilities.md) is the entry point for selecting a surface. Regenerate API references from Rustdoc and the installed wheel after changing exports.

## Generated Python reference

Consumers can open the [public API site](../../../generated/python-api/index.html) from a checkout and search by symbol offline. GitHub shows the tracked HTML as a file. Keep the checkout layout for links to the Markdown installation guide, scientific conventions, availability matrix, examples and Rustdoc instructions. The historical DOCS-02 review records the earlier pydoc-only baseline. Rustdoc continues to own the Rust API.

**Producer.** The [development installer](../../../../scripts/install-development.sh) provisions the existing QA environment. From an already provisioned development checkout, use the following commands.

```bash
./scripts/validation-python.sh tools/validation/python_qa.py --setup
./scripts/generate-api-docs.sh --generate
./scripts/generate-api-docs.sh --check
```

The default invocation generates the site. Edit the [Sphinx sources](../../../python-api) and regenerate when public exports, signatures, docstrings, the guide or documentation dependencies change. The tool builds in a fresh ignored directory under `local/docs/sphinx/`, treats warnings as errors, verifies navigation and all installed exports, then replaces the distributable directory. Check mode compares every file, including CSS, JavaScript, search and the symbol inventory. A missing, different or extra file fails the check. Review changes to the generated files alongside their sources.

**Provenance.** The generator verifies package version, the current Rust/binding build-input fingerprint, installed Python implementation and stub bytes, the native extension hash, and import location inside the QA environment. It reuses the current native QA build receipt or builds and installs a wheel with the existing packaging helper. A release-number change is verified even when its public interfaces render identically. The landing page links to the checkout's VERSION so a version-only bump does not invalidate identical API pages.

**Toolchain decision, 2026-12-08.** Sphinx 9.1.1 is the latest stable release compatible with RAVEN's entire regular CPython 3.12–3.14 range. Sphinx 9.2.0 requires Python 3.13 or newer. The version-specific PyPI record listed no known vulnerabilities for 9.1.1 at review time. Recheck support, advisories and compatibility when any interpreter or documentation pin changes. [Sphinx 9.1.1 metadata](https://pypi.org/pypi/Sphinx/9.1.1/json) · [Sphinx 9.2.0 metadata](https://pypi.org/pypi/Sphinx/9.2.0/json) · [Sphinx security policy](https://github.com/sphinx-doc/sphinx/security/policy)

The [documentation-only lock](../../../../tools/validation/sphinx-requirements.txt) pins the full dependency closure. Alabaster 1.0.0 is Sphinx's maintained default theme. Bundled autodoc renders installed signatures, classes and docstrings, and Napoleon interprets their parameter and attribute sections. Intersphinx would require an external inventory for links already owned by this repository. The stable documentation label for the measurement union replaces CPython's version-specific built-in prose while autodoc renders the actual member types. Sphinx and the theme are absent from the wheel's runtime requirements. [Bundled extensions](https://www.sphinx-doc.org/en/master/usage/extensions/index.html) · [Sphinx themes](https://www.sphinx-doc.org/en/master/usage/theming.html)

**QA and Git.** Full SW-QA invokes the standalone check after the native tests and before Qt. The Ubuntu CI path invokes the same check after its wheel test, once per selected workflow route. Git-save retains its bounded codec validation. A full master or release push uses the central gate. The gate never updates the tracked site. Sphinx does not configure hosting or upload anything. Local acceptance and limitations are recorded under [DOCS-SPHINX-01](../../../../development/checklist.md#arc-docs-sphinx-01).

**Governance.** The implementation follows the local PDE repository's API contracts, build validation, documentation freshness, development provisioning and CI guidance. The initial review used `01f9cf72a162f9e9b4083aaec75da1c417676962`. The public-reference guidance was reviewed at `feaa151cbd4207bf7b1a535b66eefad23949a1b5`. RAVEN's existing QA and canonical ARC own the implementation.
