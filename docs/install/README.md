# Installation

RAVEN is **under development**. Open the
[GitHub Releases page](https://github.com/PyPNMApps/raven/releases)
and choose a published release with installer assets. Each release page has
version-specific downloads, installation/removal commands and checksums.
Verify the downloaded file against its listed SHA-256 before installing.
A tag or workflow run alone does not establish a complete release. If no
published installer is available, use the [source build](source.md) for the CLI
or the [Qt development setup](../development/qt.md) for the desktop.

## Installation and uninstall by OS

- [Ubuntu: terminal download, install, update and uninstall](ubuntu.md)
- [Windows: MSI installation, update and uninstall](windows.md)
- [macOS: DMG installation, update and uninstall](macos.md)

Tag releases target the complete matrix below and publish only after every
native test and package lifecycle gate passes. Check each release's actual assets;
earlier releases contain Ubuntu 22.04 packages only.

## Choose a component

| Platform | Desktop viewer | CLI only |
| --- | --- | --- |
| Ubuntu 24.04 / 26.04 x64 | Complete viewer DEB with bundled CLI; standalone CLI DEB optional | CLI DEB |
| Windows x64 | Per-machine MSI installer with private Qt, Microsoft runtime DLLs and bundled CLI | Bundled CLI or source build |
| macOS Apple Silicon | arm64 DMG; drag the app into Applications | Bundled CLI or source build |
| macOS Intel | x64 DMG; drag the app into Applications | Bundled CLI or source build |

Complete releases publish five installers and `SHA256SUMS`. Standalone CLI
archives and build reports are available in the matching
[Actions run](https://github.com/PyPNMApps/raven/actions) artifacts
(GitHub sign-in required, with limited retention). For a lasting CLI-only setup,
use the Ubuntu CLI DEB or [build from source](source.md).

Desktop packages provide the same-version decoder and manual. The viewer uses
shared Rust code directly. Rust, Python and a separate Qt SDK are not needed to
run packaged binaries. Ubuntu uses declared system display libraries; APT may
need network access. Source builds have separate development prerequisites.
GitHub's automatically generated **Source code** archives are not installers.

Windows MSIs are unsigned and do not modify PATH. macOS applications use
ad-hoc signing and are not notarized; their deployment target is macOS 13 or
newer, while CI runs on macOS 15. Use the release page's download/checksum and
OS approval instructions. Keep captures outside installation directories.

## Update and remove

Quit the viewer before updating. On Ubuntu, install the new desktop DEB using
APT. On Windows, install the new MSI. On macOS,
replace the application using the matching architecture's new DMG.

Remove the Ubuntu viewer with `sudo apt remove raven`; any independently installed
CLI remains installed until you remove `pnm-decode`. On Windows, uninstall through
Installed apps (Windows Installer manages removal). On macOS, move
the application to Trash. Independently extracted CLI archives are separate from
the Windows/macOS desktop installations and can be removed independently.

See the [desktop guide](../ui/README.md), [CLI guide](../cli/usage.md),
[measurement gallery](../ui/measurements.md) and
[packaging/validation details](../release/packaging.md). Build contributors should
start with the [development environment](development.md).

For an upgrade from the predecessor desktop application, use the current OS installation guide
above. The [original RAVEN migration record](../history/raven-rebranding.md#first-migration-from-pnm-viewer-toolkit)
preserves the earlier cutover details and package relationships as historical context.
