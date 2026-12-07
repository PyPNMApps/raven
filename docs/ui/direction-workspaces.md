# Downstream and Upstream workspaces

Open the Downstream or Upstream folder in the left sidebar. Folders start
collapsed; changing folders keeps your loaded captures and simulation settings.
Single Capture opens a native file picker. RAVEN reads the capture identity and
selects its RF direction; filenames do not determine the decoder. Spectrum and
other direction-neutral measurements remain under Shared.

Downstream contains single-capture analysis, RxMER collections/playback, channel
estimation collections and OFDM Profile Performance. Use **Downstream FEC
Performance** in this folder to select inputs or inspect/run the existing FEC
simulation. Profile selection, CE/MCE, results, reports and AI Analysis remain in
the same OFDM workspace.

Upstream contains CMTS RxMER, current and last-update CM Pre-EQ, and Pre-EQ
Comparison, plus [CMTS Min-Avg-Max and Playback](measurements/cmts-upstream-rxmer/collections.md)
and [IUC Performance](measurements/upstream-iuc-performance/README.md).
Single-capture choices open a native picker; the file's actual type
controls routing. Invalid files display an error and retain the previous capture.
Collections and comparison keep independent state.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/home/direction-home-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="images/home/direction-home-light.png">
  <img src="images/home/direction-home-dark.png" alt="RAVEN direction folders in the native Qt workspace" width="1000">
</picture>

Engineering reference: [Direction workspace design](../development/features/direction-workspaces/design.md).
