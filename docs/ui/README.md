# RAVEN user guide

[Project README](../../README.md) · [Measurement gallery](measurements.md)

[Bundled example captures](examples.md) are included in desktop installers and
are the initial location for capture, archive and folder selection under
`files/demo`. Standalone CLI archives do not include them.

Use [OFDM Profile Performance](measurements/ofdm-profile-performance/README.md) in the
left pane for profile/RxMER simulation with optional channel estimation and MCE.
Use [OFDMA IUC Performance](measurements/upstream-iuc-performance/README.md)
for upstream setup and CMTS RxMER with optional current Pre-EQ.

Use [Settings → Charts…](settings.md) for global line thickness and trace colors.

The application is **under development**. This guide describes the native Qt
viewer in the current source tree. Screenshots use the repository's preserved
PyPNM example captures; appearance can vary with the operating system.

## Launch

For a packaged application, follow the release page or
[installation guide](../install/README.md), then launch RAVEN from
the application menu (Ubuntu), Start (Windows), or Applications (macOS).

To run from source on the supported Linux development host, follow
[development setup](../install/development.md) and
[Qt prerequisites](../development/qt.md#linux-development), then run from the
repository root:

```bash
./scripts/setup-qt.sh
./scripts/qt-desktop.sh
```

Qt setup is needed once; subsequent launches use `./scripts/qt-desktop.sh`.
Use `./scripts/qt-desktop.sh --skip-build` to open the last built viewer without
invoking Cargo; rebuild first when you need to see source changes.
For VS Code Remote or SSH, see [display connection setup](../development/qt.md#no-display-connection).
See the [platform validation record](../development/features/platform-support/design.md) for installed viewer checks and the tag’s workflow results for release acceptance.

## Starting screen

The left navigation pane opens by default. Use the pane button at the top right
to hide or show it. Choose a workflow from the [workspace navigation](#workspaces).
Expand **Downstream**, **Upstream** or **Shared**, then select a measurement.
See [direction navigation](direction-workspaces.md) for the full layout.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/home/direction-home-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="images/home/direction-home-light.png">
  <img alt="Starting screen with Downstream, Upstream and Shared folders and the Open, Settings, Reports and About toolbar" src="images/home/direction-home-dark.png" width="1000">
</picture>

1. Drop one local capture file anywhere on the window, or choose **Open capture**,
   **Open** in the toolbar, or Ctrl+O (Cmd+O on macOS).
2. Select a local PNM file in the operating system's file picker. Detection uses
   the contents, not the filename extension.
3. Inspect the matching graph. See the [measurement gallery](measurements.md)
   for each supported view and its example file.
4. Use **⇩ Export JSON** to save the full decoded capture to a new destination.
5. Use **× Close capture** to return to Home.

Drops are available on Home and while viewing a capture. Drop one file at a
time; web links and multiple-file drops are ignored. The window highlights an
accepted drag in either theme. Dropping opens the capture in place and leaves
the source file unchanged. Drops pause during loading and while a dialog is open.
Invalid captures keep the current view.

Export includes the whole capture, even while zoomed. Existing destinations and
input files are never overwritten. Canceling a picker or opening an invalid file
keeps the current capture. Unsupported measurements can still be decoded with
[the CLI](../cli/usage.md) where [format support](../reference/formats.md) allows.

The left sidebar starts open, with Downstream, Upstream and Shared
folders collapsed. Select a group heading to expand its tools.

## AI Assistance setup

Use the clickable **AI Assistance** chip on the top bar, or
**Settings → System… → AI…**, to connect a provider. Use **Key & model…** for separate session-only API-key
and model settings; ChatGPT uses browser sign-in and its returned model catalog.
Off is gray; Configured means settings are present. OpenAI supports an explicit
model-access test and **OFDM Profile Performance → AI Analysis…**, with an exact
request preview before approval. For credential-free UI testing, launch with
`./scripts/qt-desktop.sh --ai-demo`. See [AI Assistance](ai-assistance.md).

## Chart controls

Where axes are shown, Y-axis titles are vertical and include units. They use the
same font size as the X-axis title: dB or dBmV for levels, µs for group delay,
bits/symbol for bit loading, hits for histograms, and CW/interval for FEC counts.
I/Q coefficient axes are unitless.

- Drag across the plot to select and zoom into a frequency or bin range.
- Use the mouse wheel to zoom around the pointer; double-click to reset.
- Read the selected range at the bottom left. Histogram also shows its hit total.
- FEC Summary has a profile selector and Total/Corrected/Uncorrectable CW toggles.
  Its left axis shows total codewords and its right axis shows error codewords.
  Drag selects UTC time; window sums and the last interval update with the range.
- Modulation Profile has colored profile toggles and an **All** button for
  any combination of traces. Switch between ideal Shannon
  minimum MER and bit loading. These are derived from encoded assignments;
  the dB view is theoretical, not measured MER. Carrier-type buttons control
  data traces and labeled special-carrier lanes; hover markers for type details.
  Frequency zoom works as usual. The **Profile BW** chip opens a bandwidth
  grid. JSON includes per-profile `bandwidth_bps` and ideal capacity.
- Constellation Display overlays Soft decisions, Hard decisions and symbol
  decision boundaries, with independent toggles and drag/wheel zoom. See the
  [measurement guide](measurements/constellation/README.md).
- The I/Q dots and density views show the full capture and do not use range zoom.
- In RxMER, right-click → **Modulation & Capacity…** analyzes the visible range. See the
  [RxMER guide](measurements/rxmer/README.md#modulation--capacity).
- For channel estimation and current/last-update upstream pre-EQ, choose **Magnitude**,
  **Group delay**, or **I/Q scatter**. The upstream plot describes correction
  coefficients, not a measured plant response. See [current pre-EQ](measurements/upstream-pre-eq/README.md)
  and [last update](measurements/upstream-pre-eq-last/README.md).
  Switching tabs resets the range.

Large datasets use bounded overviews calculated in Rust. Frequency plots preserve
extrema and missing-data gaps; histogram buckets sum counts. Zoom reveals finer
detail. Export retains full-resolution data.

## Settings and navigation

Choose **Settings → System… → Appearance** for **System**, **Dark**, or **Light**.
System follows the desktop appearance. This preference lasts for the current
session. Screenshots follow your documentation viewer's theme.

The panel button at the top right shows or hides the left navigation pane.
**About** shows the installed RAVEN version, the bundled MERLIN release and
short Git revision, project/report links and one
software-update status line. A background check runs once per normal launch;
it does not delay opening captures. Offline or failed checks leave the viewer
usable. **Check for updates** retries manually and reports the outcome. On Windows,
**Uninstall…** at the bottom of About opens Windows Installed apps; close the
viewer and select its Uninstall action there. On Ubuntu and macOS, this button
opens the corresponding uninstall instructions. See the [Windows](../install/windows.md#uninstall),
[Ubuntu](../install/ubuntu.md#uninstall), and
[macOS](../install/macos.md#update-and-uninstall) guides.

**Report issue** opens a GitHub draft in your browser, prefilled with the viewer
version, OS family and architecture. Add reproduction steps and review the draft
before submitting. Captures, file paths, logs and user/host names are not included.

When a newer published stable release exists, a compact green **Update** button
appears near the top-right navigation toggle. Click it to open About, see the
update status and use **Download MSI** (Windows) or **Download DMG** (macOS).
The Mac download matches Intel or Apple Silicon automatically. **Release notes**
opens that published version's release page. Draft releases and tags
without a published release are not updates. Until a release is published,
**No published release is available yet** is a normal result.
Partial releases appear on GitHub as prereleases for manual download. They
contain only platforms that passed validation and are excluded from the stable
update check; their associated workflow can still show failure for another OS.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/about/about-merlin-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="images/about/about-merlin-light.png">
  <img alt="About with RAVEN and MERLIN versions and the Software section, shown on Linux" src="images/about/about-merlin-dark.png" width="1000">
</picture>

Installed Ubuntu x64 builds offer **Install update and restart** when the
release has matching viewer/CLI DEBs with SHA-256 digests. Downloading and
verification run in Rust with progress and **Cancel download**. The OS asks for
administrator approval before both packages are installed together. Canceling
before installation leaves the installed version unchanged. Export work before
starting: after successful installation, the viewer automatically launches the
updated executable and closes the old window. An active capture/export operation
finishes first. If launching fails, the old window stays open and **Restart viewer**
allows a retry. Older versions that wait for this button still need that one click.
A failed apt operation can leave a partially updated package state; check both
package versions before retrying. **Download packages** opens the Ubuntu release downloads for the required
same-version viewer/CLI pair. Other OSes and source builds use manual installers.
On Windows, use **Download MSI**, quit the viewer, run the installer and relaunch;
**Check for updates** only checks versions. An older MSI is upgraded in place.
Older 0.1.6/0.1.7 builds require one manual upgrade to gain this installer.
**Release notes** remains available when checks fail. The check
sends only a release lookup to this project's GitHub API, not capture contents
or device metadata. Native automated smoke tests skip the startup request.

Developer details belong in the [Qt guide](../development/qt.md).

Current US Pre-EQ captures also offer [Correction & Delta](measurements/upstream-pre-eq/README.md#correction--delta-from-the-left-gutter)
from the left gutter, with a mandatory pair precheck and explicit Adjust/Set mode.

## Workspaces

Choose a workspace in the left navigation pane. Use the top-right pane button
if navigation is hidden.

| Workspace | Start with | Purpose |
| --- | --- | --- |
| **Single Capture** | **Open** or one dropped PNM file | Inspect one capture and export decoded JSON |
| [**OFDMA IUC Performance**](measurements/upstream-iuc-performance/README.md) | **Select inputs** | Compare IUC results for a common setup and probe |
| [**OFDM Profile Performance**](measurements/ofdm-profile-performance/README.md) | **Select captures…** | Compare profile references with RxMER and simulate FEC/LDPC performance |
| [**RxMER → Min-Avg-Max / Playback**](measurements/rxmer/README.md) | A capture folder or archive | Aggregate or play captures over time |
| [**DS Channel Estimation → Multi Capture / Playback**](measurements/channel-estimation/collections.md) | A capture folder or archive | Complex-average estimates and derive mean group delay, or play individual captures in time order |
| [**Spectrum Analyzer → Min-Avg-Max / Playback**](measurements/spectrum-analyzer/collections.md) | A capture folder or archive | Compare compatible spectrum captures over time |
| [**US Pre-EQ → Compare**](measurements/upstream-pre-eq/README.md#correction--delta-from-the-left-gutter) | Original and last-update captures | Compare the original correction with the predicted updated response |

Each workflow keeps independent in-memory state when navigating. The top **Open**
action returns to Single Capture after a successful decode. File drops follow the
selected capture or collection workflow; OFDM inputs use the popup's separate
**Browse…** buttons so each file has an explicit role. Spectrum collections group
by MAC → capture settings → capture time.

### OFDMA IUC Performance

1. Open **Upstream → IUC Performance → Select inputs**. Load the setup JSON
   and CMTS RxMER file. The probe alone cannot specify IUC assignments.
2. Optionally load the current Pre-EQ bank. Last-update coefficients describe
   a different measurement and cannot initialize the receiver.
3. Choose advertised IUCs. Keep **Configured grants** to model the schedule
   or select **Fixed payload** for equal offered data.
4. Press **Continue**, then **Start**. Check compared bits alongside errors
   before ranking IUCs. Record the bank selection and traffic settings.

Follow the [bundled demo](examples.md#ofdma-iuc-performance) and
[results guide](measurements/upstream-iuc-performance/README.md).

### OFDM Profile Performance

1. Select **Downstream → OFDM Profile Performance** in the left pane.
2. Browse for modulation-profile and RxMER binary PNM files. Optionally add
   channel estimation and enable **Use MCE** for receiver pilot-based correction.
3. Check the captured profiles to prepare, then press **Continue**. The inputs
   must pass device, channel, frequency-grid and capture-time checks.
4. Use **Profiles to test** to choose any combination of prepared profiles.
   Each checkbox controls its graph trace and inclusion in the next simulation.
5. Select **Downstream → Downstream FEC Performance**. Results show a separate row for each tested profile.
   **Stop** requests cancellation; **Run again** starts a new batch.

Clearing every profile disables testing. Changing a selection clears previous
results. Closing the results popup leaves an active run running. These are
simulated counters, not FEC counters captured from a modem. See the
[complete guide and screenshots](measurements/ofdm-profile-performance/README.md)
and [bundled demo walkthrough](examples.md#ofdm-profile-performance).

To compare pre-EQ files, select **US Pre-EQ → Compare**, press **Open original…**,
then **Browse…** for Last Update or drop it on the attachment target. Choose the
update mode and Compare. This entry is available before any single file is open.

Native [Engineering reports](engineering-reports.md) are available from every
measurement and left-gutter analysis through **Reports**, including offline examples.
