# RAVEN - See the signal. Reveal the impairment.

## RF Analysis, Visualization & Engineering Navigator

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/raven-logo-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="docs/images/raven-logo-light.png">
    <img alt="PyPNMApps RAVEN" src="docs/images/raven-logo-light.png" width="461">
  </picture>
</p>

[![Under development](https://img.shields.io/badge/status-under%20development-orange)](docs/release/maturity.md)
[![CI](https://github.com/PyPNMApps/raven/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/PyPNMApps/raven/actions/workflows/ci.yml)
[![Native releases](https://github.com/PyPNMApps/raven/actions/workflows/release.yml/badge.svg)](https://github.com/PyPNMApps/raven/actions/workflows/release.yml)
[![Ubuntu matrix](https://img.shields.io/badge/Ubuntu-24.04%20%7C%2026.04-E95420?logo=ubuntu)](docs/development/ci.md)
[![Windows matrix](https://img.shields.io/badge/Windows-x64%20MSI-0078D4)](docs/development/ci.md)
[![macOS matrix](https://img.shields.io/badge/macOS-Apple%20Silicon%20%7C%20Intel%20DMG-555555?logo=apple)](docs/development/ci.md)
[![Component licenses](https://img.shields.io/badge/license-Apache--2.0%20%2F%20GPL--3.0--only-blue)](LICENSE)
[![AI Assistance](https://img.shields.io/badge/AI_Assistance-Optional-14b8a6)](docs/ui/ai-assistance.md)

Tag releases require the full native matrix: Ubuntu DEBs, Windows MSI, and
macOS Apple Silicon/Intel DMGs. [Installation by OS](docs/install/README.md).

An offline desktop viewer for DOCSIS PNM capture files. Open a capture, explore
its graph, and export decoded JSON. The native Qt interface uses a Rust backend.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/ui/images/home/direction-home-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="docs/ui/images/home/direction-home-light.png">
  <img alt="RAVEN starting screen with Downstream, Upstream and Shared measurement folders" src="docs/ui/images/home/direction-home-dark.png" width="1000">
</picture>

## Start here

[Downloads](https://github.com/PyPNMApps/raven/releases) ·
[Installation](docs/install/README.md) ·
[Launch the viewer](docs/ui/README.md#launch) ·
[User guide](docs/ui/README.md) ·
[Workspaces](docs/ui/README.md#workspaces) ·
[Downstream / Upstream](docs/ui/direction-workspaces.md) ·
[Screenshots and measurements](docs/ui/measurements.md)

## Workspaces

Use **Single Capture** to open individual files. The left navigation also offers
RxMER, Spectrum Analyzer and DS Channel Estimation collections, US Pre-EQ comparison, and
[**OFDM Profile Performance**](docs/ui/measurements/ofdm-profile-performance/README.md).

For OFDM performance, select modulation-profile and RxMER captures, optionally
add channel estimation, and check the profiles to test. The graph overlays RxMER
and profile references; **FEC Performance** runs each checked profile and shows
separate FEC, BER and LDPC results. All simulation runs locally in Rust using
MERLIN. See the [demo walkthrough](docs/ui/examples.md#ofdm-profile-performance).

Native **Reports** provide Markdown, charts, tables and source evidence across
PNM measurements and analyses, including a credential-free offline example gallery.
See [Engineering reports](docs/ui/engineering-reports.md).

**AI Assistance — optional and still in development.** Connect with ChatGPT or
an OpenAI API key to get plain-language analysis of OFDM Profile Performance
results. You review and approve the data before sending; Rust and MERLIN own all
calculations. See the [AI Assistance guide](docs/ui/ai-assistance.md).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/ui/measurements/ofdm-profile-performance/images/direction-ofdm-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="docs/ui/measurements/ofdm-profile-performance/images/direction-ofdm-light.png">
  <img alt="OFDM workspace with profile checkboxes, RxMER overlay and shaded PLC carriers" src="docs/ui/measurements/ofdm-profile-performance/images/direction-ofdm-dark.png" width="1000">
</picture>

## Supported views

| Capture | Views |
| --- | --- |
| [OFDM Profile Performance](docs/ui/measurements/ofdm-profile-performance/README.md) | Profile/RxMER overlay, optional channel estimation and MCE, simulated FEC/LDPC counters |
| [RxMER](docs/ui/measurements/rxmer/README.md) | MER by frequency; [Playback](docs/ui/measurements/rxmer/playback.md); [Min-Avg-Max](docs/ui/measurements/rxmer/README.md#min-avg-max); [Modulation & Capacity](docs/ui/measurements/rxmer/README.md#modulation--capacity) |
| [CMTS upstream OFDMA RxMER](docs/ui/measurements/cmts-upstream-rxmer/README.md) | Single capture; [Min-Avg-Max and Playback](docs/ui/measurements/cmts-upstream-rxmer/collections.md); interface/grid grouping, zoom and full JSON |
| [Upstream IUC Performance](docs/ui/measurements/upstream-iuc-performance/README.md) | Explicit setup and original CMTS RxMER, optional current Pre-EQ, independent MERLIN IUC/LDPC/BER outcomes |
| [Spectrum Analyzer](docs/ui/measurements/spectrum-analyzer/README.md) | Amplitude/RBW, [Min-Avg-Max and Playback](docs/ui/measurements/spectrum-analyzer/collections.md) |
| [DS Channel Estimation](docs/ui/measurements/channel-estimation/README.md) | Magnitude, group delay and I/Q dots and density; [Multi Capture](docs/ui/measurements/channel-estimation/collections.md) with complex averaging, mean-derived delay and chronological playback |
| [US Pre-EQ (current)](docs/ui/measurements/upstream-pre-eq/README.md) | Coefficient magnitude, group delay, I/Q, and [Correction & Delta](docs/ui/measurements/upstream-pre-eq/README.md#correction--delta-from-the-left-gutter) |
| [US Pre-EQ (last update)](docs/ui/measurements/upstream-pre-eq-last/README.md) | RNG-RSP update magnitude, group delay and I/Q dots and density |
| [Histogram](docs/ui/measurements/histogram/README.md) | Hit counts by bin index |
| [FEC Summary](docs/ui/measurements/fec-summary/README.md) | Per-profile interval codewords over UTC time |
| [Constellation Display](docs/ui/measurements/constellation/README.md) | Soft/hard decisions and symbol boundaries |
| [Modulation Profile](docs/ui/measurements/modulation-profile/README.md) | Ideal Shannon minimum MER and bit loading by frequency |

Choose System, Dark or Light appearance. Drag across a graph to zoom and
double-click to reset; the I/Q dots and density view shows the full capture.

Tag builds automatically publish [native packages](docs/release/packaging.md)
after all required checks and uploaded-byte verification pass. Automatic tag
delivery covers Ubuntu 24.04 and 26.04 x64, Windows x64 and both macOS architectures.
See [platform support and local validation](docs/development/features/platform-support/design.md) for the development baseline and test evidence.

## CLI and development

- [Build the standalone `pnm-decode` CLI](docs/install/source.md) · [CLI user guide](docs/cli/usage.md)
- [JSON examples for each PNM file type](docs/cli/usage.md#json-examples-by-file-type)
- [Supported formats and limits](docs/reference/formats.md)
- [Development setup](docs/install/development.md) · [Qt build and checks](docs/development/qt.md)
- [Common commands: VM UI launch, cleanup, tests and Git](docs/development/common-command.md)
- [Public capability matrix](docs/reference/api-capabilities.md) · [Python wheel installation and external example](bindings/python/README.md#install-a-v087-wheel)
- [Searchable Python API reference](docs/generated/python-api/index.html) · Open the HTML from a local checkout to use offline search.
- [Rust APIs and examples](docs/development/rust.md)
- [Developer guide](docs/development/README.md) · [Version bumps and releases](docs/development/releasing.md)
- [Technical reference](docs/reference/README.md) · [Release documentation](docs/release/README.md) · [History and evidence](docs/history/README.md)
- [All documentation](docs/README.md) · [Repository conventions](AGENTS.md)

## License

Core libraries and development tooling use Apache-2.0; desktop components use
GPL-3.0-only. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
Built with guidance and example captures from **PyPNM**; third-party material
retains its original notices.
