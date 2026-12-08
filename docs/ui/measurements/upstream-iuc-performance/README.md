# Upstream IUC Performance

[Measurements](../../measurements.md) · [Direction design](../../../development/features/direction-workspaces/design.md) ·
[Reviewed MERLIN API](../../../development/features/direction-workspaces/upstream-api-review.md)

Open **Upstream → IUC Performance → Select inputs**. Drop the setup JSON and
CMTS RxMER binary anywhere in the dialog. You can include a current Pre-EQ
capture or add it later. Drop files together in any order or use the browse
buttons. RAVEN identifies each file by its contents. When the setup and probe
are present, it checks compatibility with MERLIN before updating the selection.
A partial drop shows which required input is missing. Duplicate roles, invalid
files or a failed compatibility check leave the previous selection and results
in place. A newly dropped Pre-EQ is checked with the complete set, even if
**Ignore** is selected for the run.
**Ignore** bypasses the selected Pre-EQ for a run while retaining the file. Choose the
advertised IUCs to test and press **Continue**. A failed precheck opens an error
popup and keeps the previously usable session.

RxMER does not contain a complete upstream configuration or IUC assignments.
The setup must explicitly supply MERLIN's channel/profile/schedule settings and
source association. RAVEN checks original input roles and delegates source,
grid, CM/CCAP/RPD/interface, CMTS/channel and time admission to MERLIN. It does
not equate a CMTS ifIndex with a CM channel number. Last-update Pre-EQ is not an
initial current bank. A setup's association evidence must describe the actual
exporter's interpretation; do not substitute the synthetic example's statement
for evidence about a real capture.

## Set the traffic per IUC

In **Select inputs → Traffic per IUC**, leave **Configured grants** selected
to run the allocation from the setup. To compare IUCs with the same amount
of data, choose **Fixed payload**, enter a positive whole number, and choose
**bits**, **bytes**, **KiB**, or **MiB**. Press **Continue**, then
**Start** at the upper right. In a narrow window, **IUC Performance Results**,
**Start**, and **Stop** sit together below the heading. The results label wraps
when space is tight so all three buttons stay within the window.

For example, **32 KiB** requests **262,144 payload bits for each IUC**.
The workspace shows the accepted target above the chart. After the run,
**Compared bits** shows how much MERLIN actually checked for that IUC.
A cancelled or timed-out run can compare fewer bits than requested.

## Read the results

After **Continue**, the default **RxMER + Shannon MER** chart overlays the probe
with one ideal reference per selected IUC. Choose **IUC bit loading** for bits
per data symbol at each physical carrier. Each IUC button shows or hides its
trace. Hover over an IUC in **Select inputs** or on either chart to see its
configured modulation. RAVEN reads the selected preset’s `data_profile` groups
from the setup JSON. One nonzero `modulation_index` value gives the QAM order
(for example, 8 gives **256QAM**). Two or more distinct nonzero values show
**MixModulation**. Zero-loaded groups carry no data. If every group is zero,
the label is **No data loading**. The label describes the full IUC even when
you zoom in. Switching charts retains the zoom. Unassigned carriers appear as gaps.
An explicitly zero-loaded minislot shows zero bits and has no finite MER reference.

For a loading of $b$ bits per data symbol, the ideal AWGN reference is
$10\log_{10}(2^b-1)$ dB. In the demo, IUC 12 uses 8 bits (256-QAM, **24.07 dB**)
and IUC 13 uses 4 bits (16-QAM, **11.76 dB**). The reference describes ideal
capacity. The probe trace shows the CMTS observation. The decoder counters in **IUC Performance Results**
describe what happened in the simulation.

Open **CMTS receiver settings…** to inspect the MERLIN receiver configuration
shared by the selected IUCs. It shows the received-pilot estimator, maximum
pilot bracket gap in physical carriers, reference complex variance, equalizer
response-power floor and LDPC iteration limit. A frame-flat estimator leaves
the configured pilot gap inactive. To change settings, edit the simulation setup
JSON and load it again.

**Start** becomes available after **Continue** accepts the configuration. During
a run, a spinner and **Running…** appear beside **Stop**. Press **Stop** to end
the run early. Both buttons stay disabled while **Stopping…** is visible.
Once MERLIN returns, you can inspect the partial results or press **Start**
again with the same configuration. Cases that never
started have unavailable counters. The probe graph shows the original measured
input in dB versus MHz; it is not a simulated receiver-MER curve. Drag to zoom
and double-click or choose **Reset zoom** to restore all source carriers.

After the run, choose **IUC Performance Results** to the left of **Start**
to compare all selected IUCs.
Each row starts with an **IUC chip** and its outcome. Hover over the chip for
the configured modulation, such as **256QAM** or **MixModulation**. Read down
a counter column to compare IUCs. A dash (—) means that counter is unavailable. BER uses only
independently compared meaningful source bits. Corrected/uncorrectable words and
iteration statistics use completed native decoder decisions. Completion alone
does not imply error-free recovery, and missing outcomes are not zero errors.
Changing direction preserves the accepted upstream and downstream sessions.

**Export JSON** writes every native IUC carrier, FEC statistics/iteration histogram,
configuration, original measurement provenance and source hashes to a new file.
The export keeps full resolution independent of probe zoom. Internal per-word
LLR and waveform histories stay native and are outside this export. The existing
16 MiB limit and no-overwrite policy apply; oversized selections fail explicitly.
**Reports** opens the shared offline report with a versioned upstream question.
This feature does not enable a live AI provider route.

## Demo inputs

Open **files → demo → ofdma-iuc-performance** in desktop packages built with
the demo. For v0.8.0, use the [three downloadable inputs](../../examples.md#ofdma-iuc-performance).

In a source checkout, use `tests/fixtures/synthetic/upstream-iuc/setup.json`, plus
`tests/fixtures/synthetic/upstream-foundation/rxmer-baseline.bin` and optionally
`pre-eq-a-current.bin` from the same folder. The
[fixture guide](../../../../tests/fixtures/synthetic/upstream-iuc/README.md)
explains its explicit assignments, eight unused carriers and regeneration.

## Setup contract

The bounded UTF-8 document is at most 256 KiB, with unknown wrapper fields and
unsupported versions rejected. Its shape is:

```json
{
  "format": "raven.upstream.iuc-setup",
  "schema_version": 1,
  "configuration": "MERLIN canonical configuration object",
  "association": "MERLIN CaptureAssociation object"
}
```

The two quoted descriptions above are placeholders for the actual objects;
use the complete synthetic `setup.json` as the executable example. The immutable
MERLIN revision owns their nested schemas. Required external association covers
CCAP octets, RPD/port, ifIndex, CMTS MAC, epoch interval and exporter/model
interpretation evidence. The canonical setup supplies CM assignment and channel
identity, IUC profiles, numerology, scheduling and receiver/work settings.
This UI loads explicit setup documents; it does not yet edit every physical
setting in a graphical form. Native processing remains Rust/MERLIN throughout.

An IUC number identifies the configured usage; it does not itself specify the
QAM order. The example explicitly configures IUC 12 as 256-QAM and IUC 13 as
16-QAM. Its zero mean iterations are MERLIN's early-valid decoder outcomes,
not a fabricated minimum of one iteration.

## Native workspace examples

Input selection and completed per-IUC results, captured from the synthetic
example on Ubuntu with the real Qt/Rust backend:

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/inputs-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="images/inputs-light.png">
  <img src="images/inputs-dark.png" alt="IUC input dialog with a 32 KiB fixed payload per IUC" width="1000">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/running-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="images/running-light.png">
  <img src="images/running-dark.png" alt="Running IUC simulation with the activity indicator and Stop button at the upper right" width="1000">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/results-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="images/results-light.png">
  <img src="images/results-dark.png" alt="Probe RxMER and ideal Shannon references with the IUC Performance Results button" width="1000">
</picture>


<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/fec-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="images/fec-light.png">
  <img src="images/fec-dark.png" alt="FEC popup comparing IUC 12 and IUC 13 in aligned rows" width="1000">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/loading-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="images/loading-light.png">
  <img src="images/loading-dark.png" alt="Configured IUC 12 and 13 bit loading over the selected frequency range" width="1000">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/receiver-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="images/receiver-light.png">
  <img src="images/receiver-dark.png" alt="CMTS receiver settings from the accepted MERLIN simulation" width="1000">
</picture>
