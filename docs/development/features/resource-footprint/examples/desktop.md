# Worked example — a resident chart

All observations, budgets and decisions on this page are fictional teaching values. They describe a proposed chart in a hypothetical build. See the [measurement guide](../design.md).

| Area and owner | Classification and verification | Example observation, procedure and limitation |
|---|---|---|
| Ownership — desktop | Estimated, Planned | The view owns a persistent chart and transfers chunks from one worker through a bounded queue. Qt owns the render thread. |
| Capacity — Rust worker | Calculated, Reviewed | 4 chunks × 8,192 samples × 2 f32 coordinates × 4 bytes = 262,144 bytes (256 KiB). At two chunks the payload is 128 KiB. This excludes allocator metadata and chart copies. Pause the producer at four chunks. |
| Other storage — desktop | Estimated, Planned | Allow 40 KiB for labels by assuming 160 entries at 256 bytes each. Validate against an allocation trace. |
| Lifecycle — worker | Measured, Verified in fictional run | Start one worker after file open. Close/cancel joins it, disconnects callbacks and removes a temporary index. After 30 open/close cycles file descriptors and worker count return to the warm baseline. Error injection at index creation is still Open. |
| Soak — QA | Measured, Reviewed in fictional run | Linux VM, one process, 60 s warm-up, 600 s measured at 5 s including both endpoints, 121 timestamped samples. At warm start PSS was 40 MiB, sampled peak 48 MiB, at close 42 MiB and after a 10 s drain 41 MiB. Net drained growth was 1 MiB. Shorter peaks may be missed. |
| Budget — feature lead | Calculated, Pending | Against a hypothetical approved limit of +2 MiB drained PSS, the observed +1 MiB is within limit on this host. A Windows working-set run uses a different metric and requires its own qualification. |
| Maintenance — release | Open, Planned | Compare the build carrying the chart against its parent using matching flags. Inspect the Qt plugin inventory cold and after chart open. Candidate acceptance awaits error-path coverage and required target measurements. |

Do not add the 256 KiB buffer to the 48 MiB process peak. The process measurement already includes its resident buffer pages. A 1 MiB drained difference alone cannot identify its cause.
