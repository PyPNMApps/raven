---
name: coding-style
description: Apply RAVEN Python/Rust conventions, strict typing, scientific and resource ownership, public documentation and mandatory scoped SW-QA when changing source, scripts or tests.
---

# RAVEN coding style

Adapted from OSCAR-UI's `skills/coding-style/SKILL.md` on 2026-11-03.
Source checkout HEAD: `4dfe461eab736a71a7dd35e71491fd83f74c4eb3` (working-tree skill reviewed).
Retain its documentation and readability conventions; Rust/Qt ownership and
PNM evidence rules below replace Java/Qt/Oscar-specific details.

## Member and module order

Place constants and type declarations before implementation blocks. Within an
inherent Rust impl, place constructors first, then public operations and private
helpers, keeping related operations together. Keep trait implementations cohesive
and each banner/attribute with its declaration. Do not alter visibility or behavior
just to satisfy ordering. Preserve initialization and execution order.

## Public function banners

Every explicitly declared public function, associated function, constructor-like
function and method must have a multiline documentation banner immediately above
its attributes or declaration. Include public trait methods and trait implementations,
accessors, overrides and entry points. Document public types and their fields where
needed; do not generate accessors solely to attach documentation.

For Rust, use `///` rustdoc containing:

- A clear summary and purpose.
- Caller-visible behavior: preconditions, side effects, state changes, threading,
  ownership and borrowing lifetimes where material.
- `# Arguments` describing every parameter/type parameter, units and constraints.
- `# Returns` describing results, empty values, None and borrowed data.
- `# Errors` describing intentional Result failures and triggers.
- `# Panics` only when caller-visible panics are possible; never invent guarantees.

Omit sections that do not apply. Use equivalent multiline JSDoc/TSDoc for exported
TypeScript functions, Python docstrings for public functions, and comment banners
for script entry points/reusable shell functions. A one-line comment, repeated
method name or bare inherited-doc reference is not a complete banner.

```rust
/// Decodes an RxMER capture while borrowing the supplied bytes.
///
/// # Arguments
/// * `bytes` - Complete capture bytes, retained by the caller for the result's lifetime.
/// * `limits` - Application sample-count policy, not a protocol limit.
///
/// # Returns
/// A typed capture exposing unchanged samples and shared header access.
///
/// # Errors
/// Returns a field/offset diagnostic for unsupported versions, truncated input,
/// inconsistent lengths or exceeded resource limits.
```

Keep banners consistent with actual signatures and behavior. In particular,
missing samples are not zeros and file-format versions are not DOCSIS versions.

## Explanatory comment spacing

Leave one blank line before a standalone explanatory comment or comment block
to separate it from preceding code. Apply this to new and modified code and
documentation examples. Keep consecutive lines of the same comment together;
do not split copyright banners or documentation comments. Inline end-of-line
comments are unchanged. If the formatter removes the separation, move the
comment above the containing statement rather than disabling formatting.

## Regular-expression documentation

When adding/changing a regex, comment directly above its declaration or inline
use. Explain extraction/validation intent, a synthetic input and expected output,
consumed capture groups, whole-input versus substring behavior, flags,
preprocessing, empty values and excluded delimiters where relevant. Distinguish
extraction from validation. Update the example when behavior changes; comment-only
changes do not require new tests.

## Conditional statements

Put if/else bodies on separate lines with normal language block syntax, including
guards, returns, errors and branches inside closures. Use braces in Rust and
TypeScript. Do not replace branches with ternaries or short-circuit expressions
just to evade this rule. Keep match arms readable; do not change control flow
merely for formatting.

## Primitive representation and readable domain types

Use native Rust primitives as the underlying representation. As features are
added or APIs are modified, define meaningful domain types for values whose
purpose would otherwise be unclear, especially public fields and parameters.
Examples include MacAddress, PnmFileType, ChannelId, FrequencyHz, SubcarrierIndex
and PnmFormatVersion. Type aliases, structs and enums use UpperCamelCase
(PascalCase), such as `MacAddress`, not `macAddress` or `MAC_ADDRESS`. Fields
and variables remain snake_case, such as `mac_address`. Reuse `MacAddress` for
six-octet MAC values and `PnmFileType` for four-byte PNM identifiers; do not replace
unrelated byte arrays merely because they have the same length.
Do not rename primitives solely by width (such as UInt8); name their meaning.

Before adding common PNM fields, inspect PyPNM `src/pypnm/lib/types.py` and reuse
its meaningful domain vocabulary where semantics match (CaptureTime, ChannelId,
FrequencyHz, SubcarrierIdx). Define the corresponding aliases centrally in our
`pnm/data_type` module and use them consistently in fields, constants and APIs.
Python int has no fixed wire width: preserve encoded widths explicitly.
FrequencyHz is u32 for stored and calculated Hz; use checked arithmetic and
report overflow rather than silently wrapping or introducing a wider public type.
Python NewType gives static identity separation; Rust aliases do not. Use a Rust
newtype if that separation is required, and document the distinction.

Choose the lightest appropriate representation:

- A type alias such as `pub type ChannelId = u8;` improves readability when
  interchangeability is intentional. It does not enforce identity or validation.
- A newtype such as `pub struct FrequencyHz(u64);` is appropriate when mixing
  units/identifiers must be prevented or construction must enforce invariants.
- A struct such as PnmFormatVersion groups named major/minor components.

Introduce shared domain types in `pnm/data_type/` when needed; keep types owned
by a specific component near that component (for example PnmFormatVersion in
pnm_header). Reuse existing definitions rather than creating parser-local aliases
for the same concept. Document units, ranges and whether validation is enforced.
Do not change encoded widths, accepted input or conversions merely to add a name.

Apply incrementally as we develop and review each parser; do not migrate every
primitive in advance. Raw bytes can remain u8 and ordinary lengths/indexing can
remain usize when their meaning is clear. Keep Rust ownership, Result/Option
and traits; C ABI layout is unrelated to these readability choices.

## Descriptive identifiers and lifetime names

Use meaningful names for variables, parameters, generic parameters and Rust
lifetimes. Avoid single-letter names unless they are obvious in a tiny local
operation, such as a simple loop counter `i`. The exception is not a default
for parser fields, buffers, closures, public APIs or lifetimes.

Name lifetimes for the borrow they describe: `'input` for capture bytes and
`'session` for session-owned borrows, rather than `'a` or `'b`. Keep anonymous
`'_` where no explicit relationship needs a name; it is lifetime inference,
not an opaque variable name. Prefer `BYTE_COUNT` to const generic `N`,
`formatter` to `f`, and `capture_bytes` to `b`. Keep docs and examples aligned
with renamed parameters. Do not rename identifiers in preserved upstream
fixtures/reference sources or generated files.

## Descriptive names and domain types

Name values for domain meaning, including units and bounds where relevant:
`data_length_bytes`, `subcarrier_spacing_khz`, `source_end_exclusive`, and
`captures_by_channel`. Distinguish byte offsets, subcarrier indices, capture IDs,
transaction IDs, protocol applicability and file-format versions.
Use domain types when they prevent mixing unrelated identities. Do not wrap every
counter or text string. Do not create closed enums for extensible domains without
an explicit unknown/unsupported path.

## PNM ownership and named constants

Before defining protocol constants, inspect pinned PyPNM implementation evidence
and the applicable OSSI source. Use the repository's evidence policy; do not
promote Python behavior to normative requirements or modify the reference checkout.
Centralize shared definitions only when their semantics actually match.

Keep reusable unit conversions in `pnm::data_type::units` and import them across
parsers and analysis modules. Search that module before adding a conversion factor.
Keep format-specific sentinels, offsets and signatures with their owning format;
equal numeric values alone do not justify sharing a constant.

Name protocol signatures, sentinels, header sizes and application limits rather
than scattering unexplained numbers. `0xFF` as an unavailable RxMER sample is a
different concept from the maximum unsigned byte. Ordinary loop origins need no
artificial constants. Distinguish application safety limits from protocol limits.

Preserve the PyPNM-inspired module hierarchy. Use snake_case Rust modules and
UpperCamelCase types. Parsing consumes bytes and returns models without file/network
I/O, derived statistics or Qt dependencies. Share PnmHeader behavior through
composition and HasPnmHeader. Keep unsafe code forbidden in pnm.

## JSON contracts and calculation ownership

Implement measurement JSON changes in the Rust parser serializer or a shared
Rust serialization/analysis helper. CLI and desktop exports must use that same
contract; do not add, rename or calculate measurement fields in Qt/QML
or CLI-specific post-processing. Reuse the existing analysis before adding a
second calculation. All measurement math, derived rates, unit conversions and
scientific aggregation belong in Rust; UI code presents the supplied values.
Transient selection and layout arithmetic remain UI concerns.

For JSON changes, verify both core serialization and actual CLI output, keep
unavailable values explicit, and regenerate the linked JSON examples. Expose
Rust-derived metadata to UI components rather than reading values back from
exported JSON or recomputing them for chips/tables.

## Python public APIs and domain ownership

Apply strict typing to new and materially modified Python functions, including
explicit parameter/return types and relevant class attributes. Validate optional
states before use; keep `T | None` when absence is meaningful. Unavailable
scientific measurements are distinct from zero. Avoid `Any`, `object`, broad
unions and unchecked casts as substitutes for a meaningful model. A recursive
JSON value is appropriate for genuinely open canonical metadata, not a shortcut
for a known sample/statistics structure.

Document public modules, classes, constructors, functions, methods and properties.
Describe relevant inputs, outputs, units, errors, side effects, ownership and
limits. Generated dataclass constructors do not need handwritten duplicates;
document their fields/contracts on the class. Do not repeat self-evident details.
Keep explicit `__all__` synchronized with supported imports; format larger lists
readably (about two names per line) without exporting internal implementation.

Inspect existing models before adding types. The native package's RxMER
presentation types belong in `bindings/python/python/raven_pnm/rxmer.py`; preserve
root re-exports. Keep other reusable models in cohesive domain modules and
private implementation types with their owner. Do not build one global type bag
or wrap every primitive. Reuse Rust and MERLIN vocabulary/semantics; aliases name
units but do not enforce validation. Preserve public names and imports.

Use typed `Enum`, string enums or equivalent models for finite controlled choices.
Application JSON uses stable documented strings; DOCSIS numeric wire encodings
stay unchanged. Reject unsupported values rather than silently defaulting. Test
serialization, deserialization, invalid choices and public compatibility. Where a
public field already promises `str`, preserve its runtime representation.

Python may present validated Rust results, but must not independently decode or
calculate RxMER scaling, channel estimates, delay, grids, FEC or aggregation.
Preserve units, missing/validity states, precision, provenance and error contracts;
use Rust/CLI parity tests for affected interfaces. Keep native desktop builds
independent of Python, its virtual environment and optional binding dependencies.

Evaluate Pydantic v2 only for external structured-data boundaries where runtime
validation adds value beyond existing owners. Do not add it for dataclasses,
Rust-generated snapshots or native bindings already validated in Rust. Current
binding presentation checks JSON shape only; it does not reimplement PNM parsing.

## Typed adapters and structured serialization

For a known fixed contract, construct validated domain values before encoding.
Reuse existing semantic types, enums and Serde models; introduce a named boundary
projection only when it has a distinct adapter responsibility. Keep dispatch
focused on selecting that adapter. Do not build large inline JSON trees or keep
generic JSON values as the domain model for a stable measurement schema.

Keep scientific calculation, projection and external encoding separate. Preserve
wire codes, stable application identifiers, numeric precision, nulls, units and
source order. A canonical serialized identity and an internal dispatch identity
can legitimately differ; verify their owners before consolidating names. Replace
ambiguous positional optional arguments with a small named options structure
when the roles are otherwise unclear; avoid unnecessary builders/frameworks.

At native Python boundaries, prefer typed metadata access instead of parsing
whole-capture JSON to read known fields. Bounded record JSON and dynamic extension
content remain valid transport uses. Use the authoritative core serializer for
canonical export, not an independently computed Python document. A foreign type's
small scalar serialized name can be reused at the FFI boundary when its public
API provides no equivalent accessor. Record such exceptions and output budgets.

Test every affected family, not just the motivating branch: compare canonical
bytes where promised, otherwise required fields/types/nulls and record order.
Preserve independently sourced expectations and inspect differences before any
golden update. Include both native memory lifetime and output/input limits.

The local PDE guidance was reviewed read-only at
`dd6df3b8d23d34940bff6dff453b036aebf4d60e` on 2026-12-06; later uncommitted
structured-adapter guidance was reviewed separately and later committed as
`6309e550d5e97fdd54d79ef7d59367d26ac1a078`. RAVEN owns these adapted
rules; no external checkout or remote access is needed to apply them. Decisions
and limitations: [Python API design](../../docs/development/features/python-pnm-api/design.md).

## Scientific naming and resource lifetime

Prefer names that communicate quantity, units, source, reference plane,
algorithmic responsibility, ownership and operation. `data`, `item`, `value` and
`result` are acceptable in small clear contexts; avoid ambiguous public names or
tautological parameter/method combinations. Preserve compatible public APIs.
Comments explain assumptions, derivations, DOCSIS interpretation, numerical
constraints and compatibility choices rather than narrating statements.

For substantial algorithms or transformations, assess time/memory complexity,
input-size scaling, buffers, copies/borrows, cached-result lifetimes, cancellation
and cleanup. State reference planes and assumptions. This matters for captures,
multi-capture collections, RxMER series, channel estimates, FFT/IFFT, delay,
simulation results and native Python transfers. Prefer bounded, streaming,
borrowed or lazy access when justified; avoid premature optimization. Preserve
scientific correctness and deterministic behavior. Native binding JSON/materialized
samples are O(n), cached per capture; byte-returning methods explicitly copy.

## Mandatory Software Quality Assurance

For lossless PNM reconstruction, reuse the existing Rust parser, semantic types
and serializers. Keep raw wire fields in a distinct typed contract; analysis
JSON is not an encoding input. Python delegates through PyO3 and performs no
second scientific implementation. Pydantic remains optional future boundary
work, not a requirement for already Rust-validated native models. Explain
copies, allocation bounds and revalidation costs. The shared codec gate is
mandatory on applicable saves/pushes; detailed benchmark history stays ignored.

Use the existing `scripts/check-before-push.sh` central gate; its focused Python
owner is `tools/validation/python_qa.py`. Follow [coverage, setup and exceptions](../../docs/development/python-qa.md).
Full validation requires pinned Ruff, strict mypy, existing unit tests and supported
installed-wheel/parity tests in addition to all existing Rust/Qt/ARC/hygiene checks.
The conservative docs route retains its optimization. Python-only inputs select
full validation; Rust success alone cannot establish Python API acceptance.

Missing mandatory tooling or any configured-tool failure is unsuccessful
validation. Do not disable tools, arbitrarily narrow scope, broadly suppress
findings, lower thresholds or claim an unexecuted tool passed. Preserve individual
logs/status and distinguish baseline debt from new defects. Use local venv setup,
never global Python installs. Document any narrow exception, its reason and tests.
Before accepting an unenrolled Python change, evaluate its affected scope for
strict enrollment; do not silently claim repository-wide typing from the initial
native-package/validation scope. Preserve cancellation and a single Cargo writer.

## UI component ownership

PNM analysis uses downstream, upstream and common measurement owners under
`crates/core/src/pnm/analysis/`. Qt implementations use shell, common controls/
charts/dialogs, directional measurement folders, neutral spectrum and AI owners.
Use the canonical owner in new imports; preserve supported legacy imports with
re-exports or small compatibility components, without copying implementations.
Register each actual QML type once and retain required legacy resource URLs.
Do not create empty modules or force shared measurements into an RF direction.
See the [ownership map](../../docs/development/features/direction-workspaces/migration-review.md).

Give each substantial pane/dialog a cohesive QML component or feature module.
Keep the app shell focused on layout, navigation and coordination. Shared small
controls stay with their owner unless actual reuse justifies extraction.

Keep scientific interpretation, parsing, storage, aggregation, decimation and
exports in Rust. QML owns presentation and transient interaction state. Expose
typed operations and bounded DTOs rather than mutable internal state or entire
captures. Preserve cancellation, session cleanup, stale-result rejection and
accessible controls when moving responsibilities. Offscreen QML tests do not
replace native Qt integration validation.

Keep the installed executable's Fusion control style aligned with development
and CI; a launcher-only style setting does not cover desktop shortcuts. Check
rendered button contrast in both themes. Preserve native Open/Save dialogs.
Use the shared ThemeButton for themed action buttons, including highlighted
actions. It paints foreground and background explicitly on the Basic control
implementation; platform palette inheritance alone left Windows buttons pale.
Keep disabled and System-theme states readable and test actual rendered contrast.
Use ThemeTextArea, ThemeTextField and ThemeComboBox for report/input/dropdown
controls. Bind ThemePalette to each popup/menu and the application window;
do not rely on OS palette inheritance across overlays. Keep text, background,
selection and disabled colors paired, and test unselected rendered text in both
explicit and System themes. Native OS file dialogs retain OS styling.
For QML tests that click dynamically positioned controls, wait for layout polish
and rendering before sending mouse events. Fixed sleeps do not establish stable
geometry. Retain exact action/index assertions and cover model replacement.

Keep automatic Rust cleanup in tools/maintenance/rust_clean.py. Build entry
points call its disk check instead of duplicating deletion logic. At 95% filesystem usage,
clean only marked project targets through cargo clean, then recheck free space.
Preserve dependency downloads/toolchains/SDKs, reject tracked or redirected
targets, and use dry runs or mocks when validating destructive maintenance.
Explicit manual cache cleanup uses the separate
[disk-cleanup skill](../disk-cleanup/SKILL.md) and standalone guarded tool;
do not alter the automatic policy as a side effect of manual maintenance.

## SPDX headers

Add the full copyright/SPDX file banner below to new project-owned source and
test files. A single-line SPDX comment alone does not satisfy the banner style. When modifying an existing source file without one, add the appropriate
header after checking its ownership and license context.

| Scope | Identifier |
| --- | --- |
| Reusable Rust libraries under crates/ and their tests | Apache-2.0 |
| Project-owned development tooling under scripts/ and tools/ | Apache-2.0 |
| Qt desktop under apps/qt/ and capture layer under apps/viewer/ | GPL-3.0-only |

Rust, JavaScript and TypeScript:

```rust
/*
 * Copyright 2026 RAVEN contributors
 * SPDX-License-Identifier: Apache-2.0
 */
```

Use RAVEN contributors for first-party project banners. Preserve existing years/notices; use the actual creation year for new files.
Use GPL-3.0-only for the desktop scope. Place the banner before module docs,
attributes or imports. Use the file language's valid comment syntax (for example,
CSS supports the same multiline block banner).

Shell/Python executable scripts retain the shebang on the first line:

```bash
#!/usr/bin/env bash
#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
```

Preserve existing copyright statements; do not invent authors, dates or ownership.
SPDX identifiers must agree with package licenses and applicable full license texts.
A header does not replace required LICENSE/NOTICE files.

Do not relabel third-party code, copied PyPNM fixtures/tests, extracted OSSI text,
or preserved bootstrap files. Inspect their original licensing first and retain
applicable upstream headers/notices. Do not insert comments into binary files,
JSON, generated files or lockfiles; use package metadata or provenance for those.

## Applying and checking the style

Apply these conventions to new and modified code. Installing this skill alone
does not authorize repository-wide formatting or API migrations. During reviews,
report violations in the requested scope. During migrations, preserve behavior
and run appropriate existing checks.

Review full changed methods, signatures and comments, not regex matches alone.
Check banners against errors, ownership and missing-value semantics; confirm
branch reformatting preserves execution order. Run rustfmt, Clippy with warnings
denied and relevant tests for behavior changes. For header/comment-only edits,
formatting and syntax checks suffice. Follow AGENTS.md for project commands.

Verify SPDX scope and position without relabeling upstream material. Validate
this skill and both discovery links after edits. Keep one canonical copy.

## Qt bridge identity

Give new CXX-Qt QObject backing types feature-specific Rust names, such as
`IucPerformanceState`. Reusing a bare `State` in independent bridge modules can
collide in generated CXX layout symbols even when Rust namespaces differ.
Run a native test/build; a metadata-only check does not establish link success.

## Installed asset paths and development tools

Resolve packaged resources from the running executable in Rust, using the
owning resources module. QML consumes the resulting local URL; do not hardcode
developer home directories or derive installation paths from the caller's cwd.
Keep read-only examples separate from user-selected export destinations.

Reuse the existing approved artwork when deriving native icon formats or
installer assets. Keep the conversion reproducible and development-only; do
not add an image-processing runtime dependency to the viewer. Add required host
tools to --development and its documentation when introducing build/conversion
steps, preserving check/dry-run behavior without downloads or system changes.

## Shared chart appearance

Line charts consume Theme.chartLineWidth and its effective trace colors rather
than embedding per-chart stroke widths. Theme owns session-scoped overrides;
ChartSettingsDialog edits them and chartStyleChanged repaints Canvas traces.
Keep Min/Avg/Max button outlines bound to those same effective colors. Preserve
specialized series legends and separate grid/marker geometry from line traces.
Chart style controls must not change parser, DSP or JSON values.

## Development command paths

Use `RAVEN_PROJECT_ROOT` in maintained user-facing cd commands, quoted and guarded
against an unset variable. Link the local development environment guide; initial
bootstrap runs from the cloned checkout. Script/root and installed resource
discovery remain independent of interactive shell variables.

Before selecting platform dependencies, Python tools, CI targets or release baselines, consult the [RAVEN lifecycle policy](../../platform-support.json) and its [adoption and acceptance procedure](../../docs/development/features/platform-support/design.md). Record any change to supported versions in the original ARC and test package declarations against the policy.

For material changes to allocations, dependencies, workers or cleanup, record lifetimes, capacity, exhaustion behavior and matched workloads in the [feature footprint](../../docs/development/features/resource-footprint/design.md). Proportion the evidence to the resource risk.
