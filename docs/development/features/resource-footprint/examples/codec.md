# Worked example — a nonresident codec operation

All numbers and budget decisions are fictional. The hypothetical extension runs in the caller's process and returns a decoded buffer. See the [measurement guide](../design.md).

| Area and owner | Classification and verification | Example observation, procedure and limitation |
|---|---|---|
| Ownership — binding | Inapplicable, Reviewed | Dedicated resident process, idle threads and service startup have no subject. The Python host can retain output or allocator arenas between calls. |
| Capacity — codec | Calculated, Reviewed | An N-byte borrowed input needs 2N bytes of owned output and N/2 bytes of scratch for even N. At 256 KiB typical input these new buffers total 640 KiB. At the 1 MiB input ceiling they total 2.5 MiB. Reject larger input before allocating. |
| Runtime — codec | Measured, Verified in fictional run | Same warm VM and 1 MiB input, 20 warm-ups, 100 calls. Median wall time 3.2 ms, p95 4.1 ms, 0 errors. Warm-call latency excludes interpreter startup. |
| Cleanup — binding | Measured, Reviewed in fictional run | Scratch ends at return. Caller releases the output before the next call. Test decode failure and early exit, then run repeated calls in one interpreter and inspect drained host RSS. Fresh-process exit alone can hide retained allocations. |
| Soak — QA | Open, Planned | Unknown. Plan 300 s at 2 s, 151 unique samples including endpoints, constant input and bounded retained outputs. Missing timestamps block the planned result. |
| Release — maintainer | Estimated, Pending | A fictional 5 ms p95 target on the reference VM is separate from an approved requirement. Check the wheel hash, extension build flags, host interpreter and native allocator before transferring results. |

Per-operation CPU time and simultaneous live bytes remain applicable even when service idle metrics are Inapplicable.
