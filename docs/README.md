# RAVEN documentation

Start with a [captured file](ui/examples.md#single-captures), inspect its
[measurement plots](ui/measurements.md) and compare the [CLI output](cli/examples/README.md).
Use [scientific validation](reference/scientific-validation.md) to check the
calculation before reporting a measured value or simulation.

RAVEN remains under development below
1.0.0; the [maturity policy](release/maturity.md) is separate from publication.
See the [Releases page](https://github.com/PyPNMApps/raven/releases) for actual
downloads and [CI scope](development/ci.md) for configured validation.

## Use the toolkit

| Task | Start here |
| --- | --- |
| Install, update or uninstall | [Installation](install/README.md): [Ubuntu](install/ubuntu.md), [Windows](install/windows.md), [macOS](install/macos.md) |
| Open captures and navigate workspaces | [Desktop user guide](ui/README.md), [workspace navigation](ui/README.md#workspaces) |
| Find a measurement or screenshot | [Measurement guides](ui/measurements.md) |
| Try bundled files | [Examples and demo folders](ui/examples.md) |
| Run OFDM Profile Performance | [Workspace walkthrough](ui/measurements/ofdm-profile-performance/README.md) |
| Run OFDMA IUC Performance | [Workspace walkthrough](ui/measurements/upstream-iuc-performance/README.md) |
| Read local reports or use optional AI | [Engineering reports](ui/engineering-reports.md), [AI Assistance](ui/ai-assistance.md) |
| Decode files without the UI | [CLI guide](cli/usage.md), [CLI source build](install/source.md), [manual](../crates/cli/man/pnm-decode.1) |

## Understand formats, APIs and calculations

The [technical reference index](reference/README.md) separates binary/JSON
contracts, Rust/Python decoding APIs, mathematical interpretation and examples.

- [Public API availability by surface](reference/api-capabilities.md) · [Use the Rust crate](development/rust.md#use-pnm-from-another-crate) · [Install and use the Python wheel](../bindings/python/README.md#install-a-matching-wheel)
- [Searchable Python API reference](generated/python-api/index.html) · Open the HTML from a local checkout to use offline search.
- [Supported formats, limits and evidence](reference/formats.md)
- [Complete CLI JSON and synthetic HEX examples](cli/examples/README.md)
- [CMTS upstream RxMER wire format](reference/cmts-upstream-rxmer/format.md)
- [Spectrum integration in dBmV](reference/spectrum-power.md)

## Develop the toolkit

Start at the [developer guide](development/README.md) for setup, current
implementation designs, workflows and validation owners.

- [Common commands: VM UI launch, cleanup, tests and Git](development/common-command.md)
- [Development installation](install/development.md), [Qt setup](development/qt.md)
- [Documentation ownership and placement](development/documentation.md)

The canonical ARC is tracked at its original locations:
[architecture](../development/architecture.md),
[requirements](../development/requirements.md) and
[checklist](../development/checklist.md). The [ARC guide](development/arc.md)
defines IDs, history, evidence and bidirectional traceability. Other root
`development/` plans and private specification records remain ignored and may
be absent from a fresh clone; they do not replace the three originals.

## Deliver and review history

- [Release documentation](release/README.md): packaging, versioning, templates
  and troubleshooting. Publication still requires the existing native gates.
- [Historical records and validation catalog](history/README.md): original
  investigations, rebranding, MERLIN review and pinned migration evidence.

Historical findings describe their recorded revisions and test environments.
Use current implementation guides for current behavior. Validation JSON,
scientific outcomes, schemas, vectors and screenshots retain their provenance;
navigation improvements do not establish new scientific or platform acceptance.
