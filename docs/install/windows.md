# Install on Windows

[Installation overview](README.md) · [Ubuntu](ubuntu.md) · [macOS](macos.md)

**Under development.** Use the **Windows x64 MSI** from a published release with
Windows assets. Windows 11 x64 is the desktop target; hosted lifecycle tests run
on Windows Server 2022, which does not prove interactive Windows 11 approval UI.

## Install and launch

1. Open [GitHub Releases](https://github.com/PyPNMApps/raven/releases).
   Download `PNM-Viewer-Toolkit-<version>-windows-x64.msi` and `SHA256SUMS`.
2. Run `Get-FileHash .\<msi-filename> -Algorithm SHA256` in PowerShell and compare
   the matching checksum entry. Use the project release assets, not source ZIPs.
3. Double-click the MSI and follow Windows Installer's prompts, including UAC.
   On **Desktop shortcut**, clear **Create a desktop shortcut** if unwanted.
   The checkbox starts checked; Start-menu integration is always installed.
4. Launch **RAVEN** from Start or the selected desktop shortcut
   as your normal user. The installer and shortcuts use the navy/teal app icon.

The default installation directory is `C:\Program Files\RAVEN`.
Qt, the MSVC runtime DLLs, CLI, manual and notices are bundled app-local.
The application does not require an administrator account to run or modify PATH.
Capture, archive and folder selection starts in the bundled [demo files](../ui/examples.md)
under `files\demo` in the application directory. Navigation is retained for
the current viewer session; export JSON to your own writable folder.
For Upstream IUC Performance, open `files\demo\ofdma-iuc-performance`.
If you installed v0.8.0, [download the IUC demo inputs](../ui/examples.md#ofdma-iuc-performance).

Unattended installs create the desktop shortcut by default. Use
`CREATE_DESKTOP_SHORTCUT=0` to opt out, or `CREATE_DESKTOP_SHORTCUT=1` to
request it explicitly. Choose again during an interactive upgrade.
The installer removes its selected shortcut on uninstall.

## Windows 11 security prompts or an MSI that does not open

These development MSIs are unsigned. A matching SHA-256 checks downloaded bytes;
it does not provide a verified Authenticode publisher. Confirm the project and
release before approving OS prompts. If double-click does nothing, try
right-click → Install, or start Windows Installer with logging from PowerShell:

```powershell
$msi = Get-ChildItem "$env:USERPROFILE\Downloads\PNM-Viewer-Toolkit-*-windows-x64.msi" |
    Sort-Object LastWriteTime -Descending | Select-Object -First 1
if (!$msi) { throw 'Download the Windows x64 MSI first.' }
$log = "$env:TEMP\raven-install.log"
Write-Host "Installing: $($msi.FullName)"
$result = Start-Process "$env:SystemRoot\System32\msiexec.exe" -ArgumentList "/i `"$($msi.FullName)`" /norestart /L*V `"$log`"" -Wait -PassThru
Write-Host "Installer exit code: $($result.ExitCode); log: $log"
```

Selection is by download modification time; check the printed filename and its
checksum. Exit code 0 means success; 3010 means success with an OS reboot needed.
The command keeps Windows security checks enabled and does not reboot the PC.
If SmartScreen, Smart App Control, Defender, or company policy blocks installation,
use the applicable OS approval process or contact your administrator. Do not
disable protections, change execution policy, or blanket-unblock downloads.
Read logs around `Return value 3` on failure; remove personal information before
sharing them. See [Microsoft's installer options](https://learn.microsoft.com/en-us/windows/win32/msi/standard-installer-command-line-options).

The viewer's Open and Export actions use native Windows Open/Save dialogs.
The package includes `qwindows.dll`; smoke tests reject forcing QML fallback.
Interactive Explorer/dialog and security-prompt behavior still needs Windows 11 testing.

## Update

Quit the viewer and install the new MSI. Its major-upgrade rules replace an older
MSI from this product family and refuse downgrades. Windows in-app installation
and MSP patches are deferred; About links to release downloads. A legacy EXE/NSIS
installation must be uninstalled through Installed apps before the first MSI.

The **Update** button opens About; **Check for updates** checks the available
version. Neither installs a Windows update. Choose **Download MSI** in
**About → Software** to open the exact installer
for the latest published stable release. **Release notes** opens its release
page. Close every running viewer window, then run the downloaded MSI
and relaunch. Uninstalling a previous MSI first is normally unnecessary. About
shows the version of the running process, which stays unchanged until relaunch.

## CLI only

Use the copy bundled with the viewer:

```powershell
& "$env:ProgramFiles\RAVEN\pnm-decode.exe" --help
```

Without the viewer, [build the CLI from source](source.md) or extract the
Windows CLI ZIP from the matching native Actions artifact (sign-in required,
limited retention). Standalone CLI ZIPs are not public release assets.

## Uninstall

In Windows builds, **About → Uninstall…** at the bottom of the dialog opens Windows **Installed apps**.
Close the viewer, select **RAVEN**, then choose **Uninstall**.
You can also open this page directly:

Settings → Apps → Installed apps → RAVEN → Uninstall.
Windows Installer owns removal; no separate `uninstall.exe` is installed.
A separately extracted CLI is independent. Keep captures outside installation
folders; removing the viewer does not remove captures in your own folders.
