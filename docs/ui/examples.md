# Bundled example captures

Desktop installers include single captures, OFDM Profile Performance and OFDMA IUC Performance demos,
RxMER, Spectrum and channel-estimation collections, and an upstream pre-EQ comparison pair. No download, modem or server is required.

Capture, archive and folder selection starts in **files → demo**. Choose
**Open** for a single capture or use the left-gutter collection/compare actions.
A dialog remembers navigation for the current application session. Source builds without packaged resources
fall back to the home directory.

```text
files/demo/
├── README.md
├── manifest.json
├── single/
│   ├── rxmer.bin
│   ├── spectrum_analyzer.bin
│   ├── channel_estimation.bin
│   ├── histogram.bin
│   ├── fec_summary.bin
│   ├── modulation_profile.bin
│   ├── const_display.bin
│   ├── us_pre_equalizer_coef.bin
│   ├── us_pre_equalizer_coef_last.bin
│   └── README.md, LICENSE, NOTICE, provenance.json
├── ofdm-profile-performance/
│   ├── modulation_profile.bin
│   ├── rxmer.bin
│   ├── channel_estimation.bin
│   └── README.md, LICENSE, NOTICE, provenance.json
├── ofdma-iuc-performance/
│   ├── setup.json
│   ├── rxmer-baseline.bin
│   ├── pre-eq-a-current.bin
│   └── README.md, provenance/
├── rxmer/
│   ├── single-channel.zip
│   ├── multiple-channels.zip
│   └── multiple-modems.zip
├── channel-estimation/
│   └── multiple-captures.zip
├── spectrum/
│   └── synthetic-time-series.zip
└── us-pre-eq/
    └── comparison/
        ├── original.bin
        ├── last-update.bin
        └── README.md, LICENSE, NOTICE, provenance.json
```

| Platform | Installed folder |
| --- | --- |
| Windows | `C:\Program Files\RAVEN\files\demo` |
| macOS | `/Applications/RAVEN.app/Contents/Resources/files/demo` |
| Ubuntu | `/opt/raven/files/demo` |

Treat installed examples as read-only. Export JSON into Documents or another
user-selected writable folder. CLI-only archives remain capture-free.

## Single captures

Open a `.bin` from `single/` using the main **Open** action. These nine sanitized
PyPNM captures cover each supported measurement view. Single CM/CMTS MACs use
`00:ca:00:00:00:01`. LICENSE/NOTICE and provenance retain upstream attribution
and hashes. See the [source provenance](../../tests/fixtures/pypnm/README.md).

## OFDM Profile Performance

Choose **Downstream → OFDM Profile Performance** in the left pane. In its input popup, select
these files from **files → demo → ofdm-profile-performance**:

| Input | Example |
| --- | --- |
| Modulation profile | `modulation_profile.bin` |
| RxMER | `rxmer.bin` |
| Channel estimation (optional) | `channel_estimation.bin` |

Installed demo folder by platform:

- Windows: `C:\Program Files\RAVEN\files\demo\ofdm-profile-performance`
- Ubuntu: `/opt/raven/files/demo/ofdm-profile-performance`
- macOS: `/Applications/RAVEN.app/Contents/Resources/files/demo/ofdm-profile-performance`

The folder includes a walkthrough and unchanged copies of the matching single
captures, with their license, notices and provenance. It is included in the next
release installers; existing installations gain it after upgrading.

Keep the default capture-time tolerance for this example. Check the profiles to
prepare and press **Continue**, then select **Downstream → Downstream FEC Performance** to test them.
Enable **Use MCE** with the channel-estimation file to exercise pilot-based
receiver correction. Without that file, leave MCE off to use a unity channel.

Source-checkout copies are under `tests/fixtures/pypnm/tests/files/`. The
[OFDM guide](measurements/ofdm-profile-performance/README.md) explains the overlay,
profile checkboxes, cancellation and separate per-profile results.

## OFDMA IUC Performance

In **Upstream → IUC Performance → Select inputs…**, open the
`ofdma-iuc-performance` folder under the installed demo root above.
Drag in `setup.json`, `rxmer-baseline.bin` and optionally `pre-eq-a-current.bin`.
Choose IUC 12 (256-QAM), IUC 13 (16-QAM), or both, then **Continue → Start**.

The v0.8.0 installers omitted this folder. For that version, save the
[setup](https://raw.githubusercontent.com/PyPNMApps/raven/v0.8.0/tests/fixtures/synthetic/upstream-iuc/setup.json),
[CMTS RxMER](https://raw.githubusercontent.com/PyPNMApps/raven/v0.8.0/tests/fixtures/synthetic/upstream-foundation/rxmer-baseline.bin)
and [optional current Pre-EQ](https://raw.githubusercontent.com/PyPNMApps/raven/v0.8.0/tests/fixtures/synthetic/upstream-foundation/pre-eq-a-current.bin)
to a folder in Downloads and open them there. See the
[IUC walkthrough](measurements/upstream-iuc-performance/README.md).

## RxMER collections

Select **RxMER → Min-Avg-Max** or **Playback** in the left navigation pane, then
open a ZIP directly. The viewer reads the archive; manual extraction is optional.

| ZIP | Captures | What to try |
| --- | --- | --- |
| `single-channel.zip` | 56 | One modem/channel over time |
| `multiple-channels.zip` | 279 | One modem across five channels |
| `multiple-modems.zip` | 32 | Select between two modems, then choose a channel |

These are sanitized, user-provided lab captures. Distinct modems keep sequential
aliases beginning with `00:ca:00:00:00:01`. The viewer groups by binary headers
and orders capture times, independently of filenames. The same collections work
for [Min-Avg-Max](measurements/rxmer/README.md#min-avg-max) and
[Playback](measurements/rxmer/playback.md).

## US Pre-EQ comparison

Select **US Pre-EQ → Compare** in the left gutter. Use **Open original…** for
`us-pre-eq/comparison/original.bin`, then attach `last-update.bin`. The pair's update timestamp is explicitly synthetic
and eight seconds later; normal prechecks remain enabled. The included README
provides a walkthrough. See the [comparison guide](measurements/upstream-pre-eq/README.md)
and [source pair](../../tests/fixtures/demos/us-pre-eq-comparison/README.md).

Demo ZIPs are generated at installer build time after expanded-source hygiene
and checksum checks pass. No prebuilt demo ZIP is used as a packaging source.

## Standard spectrum time series

Open `spectrum/synthetic-time-series.zip` from **Spectrum Analyzer → Min-Avg-Max**
or **Playback**. Its twelve frames have synthetic timestamps/levels and a moving
peak; acquisition settings remain identical. This is a labeled demonstration,
not real time-series measurement data. See [the guide](measurements/spectrum-analyzer/collections.md).

## Multi-capture channel estimation

Open `channel-estimation/multiple-captures.zip` from **DS Channel Estimation →
Multi Capture**. The 75 real sanitized lab captures cover two channels. See the
[walkthrough and screenshots](measurements/channel-estimation/collections.md).

## Aligned upstream foundation

Source checkouts include a deterministic 95 MHz upstream set under
`tests/fixtures/synthetic/upstream-foundation/`: a 36 dB RxMER capture, two
current Pre-EQ captures and a separate last update. Open each with **Open**, or
use **Upstream → CM Pre-EQ → Compare** with `pre-eq-a-current.bin` as original
and `pre-eq-b-last-update.bin` as the attachment, selecting **Set**.
The current B file is a separate current capture, not a last update.

These are synthetic examples on the same 4K/25 kHz, 3800-carrier grid. The
[dataset guide and manifest](../../tests/fixtures/synthetic/upstream-foundation/README.md)
explain the encoded values, time/identity mapping and reproduction command.
The IUC demo bundles the baseline RxMER and current A captures from this set.
Engineering reference: [direction/upstream design](../development/features/direction-workspaces/design.md).
