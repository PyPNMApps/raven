# Python coding and Software Quality Assurance

[Developer index](README.md) · [Coding-style owner](../../skills/coding-style/SKILL.md) ·
[Canonical ARC](arc.md) · [Python API](../../bindings/python/README.md)

The coding-style skill is the single permanent Python/Rust coding standard.
This guide records enforcement, coverage and the inspected baseline; it does
not establish another architecture or coding-standard baseline.

## Inspected baseline and decisions

At `6b5093b` on 2026-12-06, the central runner already required ARC, fixture
hygiene, CI/helper tests, shell syntax/ShellCheck, Rust formatting/Clippy/tests,
CLI smoke tests and Qt/QML/native checks. CI also required CodeQL, native
platform checks and release lifecycle gates. All remain required.

The optional PyO3 package had four manually invoked installed-wheel tests and
stub/`py.typed` distribution, but no automated wheel job or Python static gate.
No Ruff, mypy or Pylint configuration/execution existed. Before repairs, a native-package/validation probe produced 59 Ruff findings
(correctness/import/doc/annotation rules). Strict mypy on the package and existing
validation owner reported 78 findings in five of six checked files; tests were
subsequently enrolled as well. Logs are retained locally under
`local/coding-qa/`; the [source-bound receipt](coding-qa-validation.json) records
accepted commands and limitations. These counts describe the inspected scope,
not a repository-wide lint survey.

| Tool | Mandatory responsibility | Decision |
| --- | --- | --- |
| Ruff 0.11.13 | E4/E7/E9 and F correctness, I imports, D1 public documentation, ANN annotations | Focused rules; no broad application formatting migration |
| mypy 1.15.0 | Strict Python checking, explicit-Any rejection, missing-value narrowing | Check the native package/stubs/tests and the validation owner |
| maturin 1.8.3 | Existing locked native-wheel builder | Build fresh wheels with the intended local interpreter |
| Pylint | None configured at baseline | Do not add overlapping diagnostics without a distinct need |
| Pydantic v2 | Not required | Rust already validates these native inputs; avoid a second parser/runtime dependency |

Pins live in [python-requirements.txt](../../tools/validation/python-requirements.txt),
including mypy's typing dependencies. Tool rules live in the root
[pyproject.toml](../../pyproject.toml). The focused
[Python QA owner](../../tools/validation/python_qa.py) supplies one explicit source
set to both static tools: `bindings/python/python/`, `bindings/python/tests/`,
`tools/validation/`, `tools/ci/test_python_qa.py`, and the affected `scripts/tests/test_install.py`. This includes `.pyi` stubs.
Adding files in these directories automatically adds them to coverage. Do not
pass a smaller path list or ignore findings for an applicable task.

The directional ownership/resource regression owner
`tools/ci/test_directional_ownership.py` is explicitly enrolled in both static
tools as well as the existing CI unit-test discovery.

## Setup and commands

Development installation prepares tools in `local/python-qa/`; `--check` verifies
pins without installing, and `--dry-run` only prints the plan. No global pip,
Python replacement or desktop dependency is introduced. To prepare only this
environment from the loaded checkout:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
python3 -B tools/validation/python_qa.py --setup
```

Run the existing central gate for acceptance:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
bash scripts/check-before-push.sh
```

For focused iteration, static checks do not build or import the native extension:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
python3 -B tools/validation/python_qa.py --static
```

To test the installed native wheel explicitly, first build the real CLI. This
focused command is for the supported Ubuntu/Linux development environment:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
scripts/cargo-local.sh build --release --locked -p pnm-decode &&
python3 -B tools/validation/python_qa.py --native
```

No focused command replaces required full validation. The normal gate never
installs missing tools automatically; missing or wrong pinned tools fail.

## Execution and evidence

The full local profile runs static Python checks in the existing tooling lane.
The sole Rust writer lane builds/smokes the CLI, then formats and runs Clippy on
the native binding before building the locked PyO3
workspace wheel, installs that fresh wheel into the local QA venv and runs
isolated imports and integration/parity tests. Qt runs after both lanes join.
There are no competing Cargo/Qt writers. Existing cancellation owns and stops
maturin, pip and test descendants through the same executor.

The binding has its own Cargo workspace/lockfile. Compiling a native extension is
distinct from compiling the application, so the gate cannot substitute Rust unit
tests for wheel imports. The native test interpreter uses `-I`, ignores an
inherited `PYTHONPATH`, tests registered fixtures and verifies package ownership
inside the venv. An old wheel or source-tree import cannot satisfy the gate.
The CLI path respects `CARGO_TARGET_DIR`.

The existing timed executor retains per-stage logs, original exit codes and
JSON under `local/validation/run-*/`. A failed/missing tool leaves the summary
failed and prevents later acceptance. Explicit focused CI steps retain equivalent
stage files in `local/python-validation/` for three days. No second QA database,
result-success cache, skip flag or threshold adjustment is added.

Python-only changes select full validation. Conservative documentation-only
changes keep ARC/hygiene/link/example checks without requiring the Python venv
or compiling applications. Changes to policy, configuration, skills, unknown
paths, Rust or Qt retain the existing full route; releases always require full.

## CI coverage and platform boundaries

The existing Ubuntu quality job runs the same setup and static commands for
full changes. Branch/PR runs build/test the native wheel there. When the full
native matrix is selected, wheel integration runs once on its Ubuntu 22.04
host, after the CLI build; the quality job avoids duplicating that wheel build.
CodeQL, formatting, Clippy, QML/Qt, shell, docs, ARC and all six native desktop
platform gates remain intact. Docs-only runs retain the original optimization.

Native wheel integration is currently designated for Ubuntu/Linux, with local
Ubuntu 22.04 evidence. Windows/macOS Python-wheel integration remains unsupported
by this QA profile and is reported explicitly; their existing desktop CI checks
remain mandatory. Configuration changes here do not constitute a hosted CI run
or cross-platform wheel acceptance.

## Python/Rust compatibility and ownership

The root imports, constructors, method/property names and JSON export contract
remain compatible. `RxMerSample` stays re-exported from `raven_pnm`; its cohesive
presentation owner is `raven_pnm.rxmer`. That module owns lightweight unit aliases,
nullable statistics and native JSON shape adaptation. Known metadata uses family-specific typed dictionaries, fed directly by typed
native adapters. Bounded record-page JSON uses a recursive transport type only at
the presentation boundary; it does not erase public measurement contracts or
repeat Rust wire validation. The [unified design and parity matrix](features/python-pnm-api/design.md)
record all eleven measurement identities and deliberate compatibility exceptions.

Rust `pnm` owns parsing, scaling, validity, frequencies, statistics and errors;
MERLIN owns its existing simulations. Python checks presentation types and known
status strings, preserving public `str` values. Missing data remains `None`.
Parity tests compare actual installed extension output with the actual CLI,
independent literal anchors, original bytes, units, nulls and structured errors.
No Rust algorithms, desktop rendering, AI behavior or scientific evidence changes.

The generic binding shares an immutable native original input and retains typed
native record projections. New Python record views use bounded pages; explicit
slicing/tuple conversion materializes selected records. The existing CMTS sample
tuple stays compatible. Canonical JSON is O(n) explicit export through Rust, with
no additional full JSON cache. Byte-returning methods copy. See the
[public guide](../../bindings/python/README.md#memory-and-ownership) for limits/lifetime.

## Narrow exceptions and remaining debt

- The executable validation entry points load the checkout before imports.
  Their exact-file `E402` exceptions preserve that established behavior. Other
  lint rules remain active; no directory-wide lint exclusion exists.
- The existing `tools.development.arc` implementation remains an untyped imported
  owner. One named mypy override and `untyped_calls_exclude` preserve that boundary;
  its 31 ARC regressions remain mandatory, including feature-document ownership
  and reciprocal guide/index/ARC links. New validation modules are strict.
- Legacy Python under other `scripts/`, `tools/` and preserved reference probes
  is not certified strict by this enrollment. Existing tests, ShellCheck and
  CodeQL still cover their established responsibilities. Enroll each materially
  modified cohesive owner incrementally after measuring findings; no broad
  suppressions or unrelated mass edits. The affected installer test is enrolled; this does not establish a
  repository-wide typing claim.
- Ruff checks public docstring presence and annotations, not scientific accuracy
  or every documentation detail. Review names, units, exception contracts,
  complexity, provenance and resource lifetimes using the canonical skill.
- Hosted CI execution, other native Python platforms, full historical ARC
  backfill and the prior mixed-history documentation debt remain separate work.


## Governed acceptance and test mapping

[ARCH-CODING-QA](../../development/architecture.md#arc-arch-coding-qa) owns these
requirements through [CODING-QA-01](../../development/checklist.md#arc-coding-qa-01).
The [validation receipt](coding-qa-validation.json) binds actual source and tests;
the original ARC remains authoritative.

| Requirement | Implementation owner | Validation |
| --- | --- | --- |
| [REQ-CODING-QA-01](../../development/requirements.md#arc-req-coding-qa-01) | [Coding-style skill](../../skills/coding-style/SKILL.md), [RxMER presentation](../../bindings/python/python/raven_pnm/rxmer.py) | Ruff/mypy, skill discovery, [public compatibility tests](../../bindings/python/tests/test_rxmer.py) |
| [REQ-CODING-QA-02](../../development/requirements.md#arc-req-coding-qa-02) | [Central gate](../../tools/validation/check.py), [focused QA](../../tools/validation/python_qa.py), [configuration](../../pyproject.toml) | [Failure/missing-tool regressions](../../tools/ci/test_python_qa.py), [route/process regressions](../../tools/ci/test_validation.py) |
| [REQ-CODING-QA-03](../../development/requirements.md#arc-req-coding-qa-03) | [Wheel owner](../../tools/validation/python_qa.py), [native CI](../../.github/workflows/native-checks.yml) | Fresh installed imports and [Rust/CLI parity tests](../../bindings/python/tests/test_rxmer.py); hosted execution remains unclaimed |

## Unified API validation

The installed suite now covers all eleven Rust-supported measurement identities,
retaining the five original CMTS cases. It tests exact canonical serialization
fingerprints before/after typed adapter refactoring, CLI numerical parity,
format-specific missing values, compressed schemes, nested counters, malformed
inputs, resource limits and retained native ownership. The existing native Rust
workspace runs Rustfmt and Clippy with warnings denied before each fresh wheel.
The [feature design](features/python-pnm-api/design.md) and original
[PYTHON-API-01](../../development/checklist.md#arc-python-api-01) own its acceptance.

## Lossless codec and standalone wheels

The [codec design](features/pnm-codec/design.md) extends the original decoder
acceptance without changing its analysis JSON contract. The installed codec
suite covers all eleven immutable goldens, including CMTS PNN105 major 2, exact
binary/text cycles, Rust parity, raw edits, padding, limits and CLI behavior.
It is reused by the fast save gate and full push gate.

Native QA builds the shared optimized Rust parity driver and a fresh optimized
locked wheel through `tools/validation/python_package.py`. It audits the stable
ABI, archive paths, budget, API files and preserved notices, installs the wheel
and checks isolated imports/parity. Source and artifact hashes bind subsequent
benchmarks to that tested build. The static scope also includes the focused
codec, package and policy regression tests. Missing tooling is a failure.

The manual [standalone wheel workflow](../../.github/workflows/python-package.yml)
prepares Ubuntu, Windows and macOS artifacts without Qt or publishing. Ubuntu
installation is validated locally; configured other targets require their own
native execution. See [installation and codec usage](../reference/pnm-codec.md).
