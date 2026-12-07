# CMTS RxMER Min-Avg-Max and playback

[Single capture](README.md) · [Direction workspaces](../../direction-workspaces.md) ·
[Implementation](../../../development/features/direction-workspaces/design.md)

Expand **Upstream → CMTS RxMER**, then choose **Min-Avg-Max** or **Playback**.
Use **Open file**, **Open folder** or **Open archive** to select existing captures.
RAVEN reads binary headers rather than trusting filenames. Choose a modem, then
an interface/grid group. The capture tree lists original epochs in ascending order;
playback also shows the active capture time in UTC and its full-capture average MER.

Groups preserve CM, CCAP, RPD/port, upstream ifIndex, format version, frequency
grid, probe averages and raw PreEq setting. An ifIndex is not a downstream channel
number. Incompatible captures form separate groups. Import details lists skipped
files and duplicates. Failed replacement keeps the previous usable collection;
Cancel stops work without publishing a superseded result.

Min, Avg and Max are three independent traces with matching outlined controls.
Avg is the arithmetic mean of available dB readings at each original carrier;
it is not a linear-power average. Missing readings remain gaps. Drag to zoom,
double-click or choose **Reset zoom** to restore the full grid. Zoom uses original
carrier positions. Playback orders original captures without inventing frames;
it pauses when hidden, blocked or opening Reports.

**Export JSON** writes all original positions, statistics, raw quarter-dB source
values and source SHA-256 hashes to a new file. In Playback it exports the current
frame. Export retains full resolution regardless of the display's bounded point
count or zoom. Existing files are not overwritten.

**Reports** opens the native offline report with a bounded average curve,
source identity, capture range and versioned prepared question. Its chart covers
the full native grid independently of zoom. No AI provider is contacted. Probe
RxMER alone does not establish IUC assignments, PLC locations, BER or FEC results;
the downstream Modulation & Capacity action is not offered here.

## Try the synthetic example

Open `tests/fixtures/synthetic/cmts-rxmer-collection/captures/` from a development
checkout. Choose `00:ca:00:00:00:01`, then the 3800-carrier
`synthetic-ccap.invalid` group. It contains four captures over 90 seconds, small
controlled changes and a persistent missing carrier. The two other groups
demonstrate isolation. See the [fixture provenance](../../../../tests/fixtures/synthetic/cmts-rxmer-collection/README.md)
for exact expected values and intentional bad inputs. This set is source-only;
its presence in an installed demo folder is not claimed.

## Native examples

The same synthetic collection in both themes:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/collection-min-avg-max-dark.png">
  <img src="images/collection-min-avg-max-light.png" alt="CMTS RxMER min, average and maximum with interface grouping and source-based zoom" width="1000">
</picture>

Playback selects the last original capture, with available-only mean and UTC time:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/collection-playback-dark.png">
  <img src="images/collection-playback-light.png" alt="Upstream playback showing capture four of four and its average MER" width="1000">
</picture>
