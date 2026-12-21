# Histogram

[All measurements](../../measurements.md) · [User guide](../../README.md) · [Project README](../../../../README.md)


Hit counts against zero-based bin index. Drag to inspect bins; the footer shows the selected range and exact hit total. Large ranges use explicitly labeled summed bins. JSON retains all raw hit counts, dwell counts and symmetry information.

Example: `histogram.bin`.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/histogram-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="images/histogram-light.png">
  <img alt="Histogram hit-count bar chart" src="images/histogram-dark.png" width="1000">
</picture>


## Check the full range

In the [decoded example](../../../cli/examples/histogram.json), 1,024 hit-count
bytes represent 256 four-byte bins. Selecting indices 0 through 255 includes
3,103,784,960 hits. Verify by summing `hit_count_values` once. The separate
dwell value of 16,777,216 and symmetry field of 2 are metadata for this
comparison. Neither is an extra bin. A taller summed bar can simply cover
more indices. Converting index to voltage requires a calibration.
