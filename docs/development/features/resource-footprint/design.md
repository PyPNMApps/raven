# Software and resource footprint

Index: [Feature engineering records](../README.md)
User documentation: Not applicable: this is a developer and release qualification procedure.
Architecture: [ARCH-ARC](../../../../development/architecture.md#arc-arch-arc)
Requirement: [REQ-FOOTPRINT-01](../../../../development/requirements.md#arc-req-footprint-01)
Task: [RESOURCE-FOOTPRINT-01](../../../../development/checklist.md#arc-resource-footprint-01)

Start with the [feature template](../../templates/arc-software-resource-footprint.md). The [compact adoption record](footprint.md) shows the low-risk path. The [desktop chart](examples/desktop.md) and [codec call](examples/codec.md) show how to choose a measurement boundary. Both examples are fictional.

## Discovery and authority

RAVEN started this change at `08e9f8e1d55610c2912cf3f484cb1a6e0f982b8b`. Package verification already checks exact bytes, versions and SHA-256. The codec benchmark already measures individual workloads, and the guarded maintenance utility already owns cleanup of build products. What was missing was a feature-level comparison baseline, a way to account for shared resources, and a gate connecting required observations to a specific candidate. Apply the new procedure to new features and material changes to existing ones. Preserve historical results at their original scope.

PDE's local checkout was based on `3d30337151bf7bde20a92f1e7ee9d6927407ba31`. The guidance below was present in its working tree. The exact files reviewed had these SHA-256 digests.

| PDE source | SHA-256 |
|---|---|
| docs/software-resource-footprint.md | cc04fd54a062486c6439cfcb6404c09b0cf2bc4258de32eb7f6e8948a3fc9128 |
| templates/project/arc-software-resource-footprint.md | f7fa836685ebe6a17e4b4ddb9fbc5f8aa4cae1665edfe2c4996140bb61f4b680 |
| templates/project/examples/footprint-service.md | 7ffec11ccb38ae6aea93e42a92055ab902b777f8bbf44007364d5e64cbbdb768 |
| templates/project/examples/footprint-library.md | 9894272fe9f8bb07c13ac388f4f41cb6b3ca5a990004c4f6532b4ae5cfa31c95 |

Architecture assigns responsibility. Requirements own approved limits. The linked checklist task owns verification, exceptions and acceptance. A planning record can contain estimates or unknowns. At implementation, attach source comparisons, calculations and cleanup tests. At release, reconcile the exact candidate and applicable native packages. A passing structural check establishes the record's form. A reviewer judges the measurement and grants acceptance against the canonical contract.

The development-workflow, coding-style and release-versioning skill inputs had SHA-256 values `cd4864fe7c851ec7203f4ac768c8a0cb8a9844fe59b63af6758b4bc0083c9443`, `af51b3861649ee4dcef57118ca852335456848015c6fd07cde8343ae5fc70890` and `50a431f658926f39abc68039dac955918f8fc024dbbdb7ac1a46d0b07644ed52`, respectively.

## Follow the allocation across interfaces

| Boundary | Identify the owner and what to count |
|---|---|
| Rust core and CLI | Parser input, decoded arrays, transient encode buffers and CLI output. Count per invocation. Identify whether input is borrowed, copied or retained. |
| Desktop | RAVEN owns its bridge, models and work dispatch. Qt owns framework objects, GUI/render work and plugin loading. Distinguish process startup from opening a workspace and closing the last view. |
| Python | Attribute native objects and buffers to Rust/PyO3, Python containers to the interpreter, and wheels to packaging. Record aliasing, copies across the boundary and lifetime after references drop. |
| Simulations | RAVEN owns admitted input and presented results. MERLIN owns simulation execution and its internal allocations. Measure downstream FEC and upstream IUC separately by worker count, payload, profile and retention. |
| OS | Identify shared libraries, mapped files, page cache, handles and private pages. Record each owner once at the selected boundary. |

For every touched boundary describe creation, transfer/borrowing, reuse, shutdown order and release on success, error, cancellation and stale results. Exercise repeated open/run/cancel/close cycles and deletion of temporary files. Include partial initialization, parse failure, timeout, workspace replacement and application shutdown. Inspect outstanding Rust Arc/Rc handles, Python references and borrowed buffers, Qt parent/child ownership, signals and scene-graph nodes, and MERLIN session/result handles. Compare descriptors, handles, timers, joined workers, references, queued callbacks and drained memory against the warm idle state. Use the [disk maintenance guide](../../disk-cleanup.md) for development caches.

## Compare source, builds and dependencies

Record the baseline and candidate Git revisions, dirty/staged changes, tools and filters. Use `git diff --name-status BASE CANDIDATE` and `git diff --numstat BASE CANDIDATE`. Separate new/modified/deleted implementation, tests, docs, manifests/config and generated files. Report binary change counts separately. Identify changed interfaces and dependency edges. For an uncommitted candidate use its reviewed staged tree (`git write-tree` after staging) and verify the committed tree matches.

For each target build both versions with the same features, flags, profile, symbols and SDK. Compare CLI, core library and native viewer separately. Report compressed installer/download, uncompressed installed content, debug symbols and build intermediates in bytes, with filesystem allocated size distinguished from logical size. For Python record extension, wheel, extracted package and interpreter prerequisite separately. For Qt inventory the executable, libraries, QML, plugins, resources and platform deployment files. Identify externally supplied operating-system libraries. Preserve the [package-size owner](../../../../scripts/release/common.py) and [package verifier](../../../../scripts/release/verify.py).

Trace each added or removed dependency through **declared → resolved → packaged → loaded at startup → loaded after feature use**. Use manifests, lockfiles, Cargo metadata, Python distribution metadata/RECORD, release inventories/SBOM and observed loaded modules. Record requester, version/revision, direct/transitive/platform relationship, purpose, usage, load trigger, package delta, attributable runtime cost and consequence of removal. List unresolved edges as Open. A vendored or linked component can have no distinct load event. For MERLIN record its pinned revision, features and simulation path. For Qt distinguish bundled from system plugins. For Python distinguish interpreter, extension and optional tooling.

## Measure memory, capacity and scheduling

Capture baseline idle, cold start, warm idle, active steady state, observed peak, completion, drained idle and shutdown. Log timestamps and units. On Linux sample /proc/PID/smaps_rollup for RSS/PSS and private/shared page accounting, /proc/PID/status for virtual and high-water counters and /proc/PID/task for threads. RSS includes shared resident pages. Sum PSS across a **named** process set for proportional attribution. On Windows record working set, private working set where available and private committed bytes separately. On macOS distinguish resident size from physical footprint and use vmmap for regions. Mark unavailable native counters Open. Compare only like definitions on matching platforms. Heap live bytes, committed heap, stack reservation and resident stack pages answer different questions. They overlap OS totals. Never add heap or stack to RSS, add workers' shared mappings twice, or equate reserved address space with physical use. Compute simultaneous group peaks from aligned samples. Report any gap or sampling aliasing. A high-water counter and a sampled peak can differ.

State fixed overhead plus counts times element sizes, allocated capacity versus length, queue bounds, copies and overlapping lifetimes. Include input bytes, carriers, capture count/depth, constellation samples, active charts/models, workers, payload bits, IUCs, retained results and Python objects as applicable. State expected versus maximum **accepted** inputs, saturation/rejection/backpressure and cleanup after allocation failure. A calculated buffer size omits allocator overhead, temporary copies, stack and Qt scene-graph storage until measured.

For each GUI/render/worker/native caller identify trigger, concurrency, blocking, cancellation and scheduling. Sample idle, mean and peak CPU over a stated interval. One-core CPU percent is 100 × change in process CPU seconds / elapsed wall seconds. Divide by the allocated logical CPU count only when reporting percent of the whole allocation. Record wall latency, CPU time, completed operations/s, threads, context switches and wakeups where supported. Separate PyO3 call/return, native execution and Python object materialization. Record guest vCPUs and host contention for VM results.

## Repeat operations and inspect the drained state

| Workload | Vary | Check after drain |
|---|---|---|
| Decode/encode or Python repeated calls | Input size, malformed input, repetitions, release references, interpreter reuse | Native RSS/PSS, Python traced memory, time, output identity, errors |
| Qt open/switch/close | DS/US RxMER collections, channel estimation, constellation and spectrum views, capture depth and redraw count | Handles, model/worker counts, stale callbacks, CPU and memory trend |
| Downstream FEC | Payload, profiles, concurrent runs, cancel and restart | Completed/cancelled counts, worker joins, memory and retained results |
| Upstream IUC | IUC selection, traffic size, worker count, repeated setup replacement | Latency, early cancellation, drained workers and stable result retention |

Predeclare workload, warm-up, repetitions, drain criterion, sampling cadence and required duration from operational risk and expected growth rate. For inclusive endpoints on an exact grid, expected samples = floor(duration / interval) + 1. Check actual unique timestamps, monotonic order, maximum gap, completed cycles and both endpoints. Equal counts alone cannot establish coverage. Record initial, peak, final, drained metric, errors, cancellations and per-cycle trends. Repeat at equal workload and compare the late slope/range. Allocator retention and warm caching can explain a plateau. Investigate a sustained increase with object/handle evidence before calling it a leak. Run long soaks at the agreed acceptance boundary.

## Reproduce, optimize and qualify

Record feature/ARC, revisions and dirty state, input and executable/package SHA-256, OS/architecture, physical/virtual/emulated environment, CPU/RAM/CPU allocation, Rust/Python/Qt/MERLIN versions, flags, command, tool/version, workload, elapsed duration, sampling interval, counts, missing samples, units, uncertainty and interpretation. Keep reviewed non-sensitive summaries and hashes in feature documentation. Keep raw captures, profilers, dumps and logs in ignored `local/benchmarks/` or controlled candidate artifacts. Record the retention/access procedure for required evidence. A private path alone cannot reproduce a result for another maintainer.

Use existing codec benchmarks, OS facilities and release inventories first. Python tracemalloc covers Python-tracked allocations. An extra development tool requires demonstrated need, license/platform review and the existing development-install lifecycle. Compare optimizations using matched workloads and builds. Record old/new values, signed difference, percentage when the baseline is nonzero, repeat variability, tradeoffs and decision. Preserve prior results and hashes. Recheck only affected dimensions after changes to source, dependencies, features, platform SDK, build options, packaging, workload or concurrency. An incomparable baseline remains Open.

For each budget show resource/unit, linked approved requirement and limit, separate engineering target, observed value and classification, decision (Pass, Fail, Pending or Blocked), authority and evidence. A new or relaxed limit needs explicit approval recorded in canonical Requirements and history. Preserve the existing [size requirement](../../../../development/requirements.md#arc-req-size-01). Its 75,000,000-byte ceiling applies per package. It gives no installed-memory allowance. Reuse the [historical codec benchmark](../pnm-codec/performance-validation.json) only for its eleven fixtures, two APIs and recorded environment. Its 64-cycle memory windows and unestablished comparison baseline establish neither native allocation counts nor a current budget. [Validation timing](../../validation-performance-validation.json) concerns development checks, separate from user-facing runtime.

## Candidate evidence and review responsibilities

Run `python -m tools.validation.footprint` through normal SW-QA. For a material feature put `footprint.md` beside its design, use its real ARC task and declare candidate observation names and applicable native systems. Link the record in the feature index or its indexed design. Set Inapplicable only with an explicit rationale in the reconciliation row. The existing native package verifier consumes required evidence alongside each affected platform artifact. Collection calls that same verifier before publication. Missing evidence blocks that platform. Existing partial-release rules still apply.

For a required task supply `<lowercase-task-id>-footprint.json` in the same downloaded workflow artifact directory as the native packages. It identifies the matching checkout HEAD, system, architecture and exact package-name/SHA-256 map from SHA256SUMS. Each required observation names a nonempty reviewed summary, digest, class, reviewer and decision. Use a portable basename for the summary. Store sanitized reports alongside the receipt in the workflow artifact, outside the public installer list. A future feature adding mandatory measurements must arrange generation and transport in its own package job before release. Example fixture shape:

```json
{
  "task": "EXAMPLE-01",
  "revision": "<full candidate commit>",
  "system": "Linux",
  "architecture": "x64",
  "artifacts": {"example.deb": "<sha256>"},
  "observations": {
    "drained-memory": {
      "summary": "drained-memory.md", "sha256": "<summary sha256>",
      "classification": "Measured", "reviewer": "<accountable reviewer>", "decision": "Pass"
    }
  }
}
```

The reviewer checks dependencies, download and installed bytes, applicable memory/CPU, lifecycle, soak, limits, sampling, platform coverage and exceptions against the original checklist. A checksum proves identity. It cannot prove numerical accuracy, independence or approval. Candidate reconciliation is per native target. A Linux VM run cannot qualify native Windows or macOS. Unavailable mandatory evidence remains Blocked until supplied or formally dispositioned through existing governance.

| Validation case | Owner |
|---|---|
| Missing owner/baseline, classification, Open recorded as zero, missing measured evidence, missing canonical requirement/checklist | Structural tests and original ARC link checker |
| Invalid package/summary checksum, stale revision, missing observation, unsupported acceptance | Candidate verifier and existing package integrity gate |
| Unexplained dependency or removal | Reviewer compares every changed edge with inventory, purpose and observed load evidence |
| Shared memory counted twice, overlapping categories or virtual reservation treated as resident | Reviewer checks metric definitions, ownership and simultaneous timestamps against native counters |
| Short soak or missing samples | Reviewer compares timestamps, cadence, endpoints, iteration count and drain against declared plan |
| Unapproved budget change | Requirements owner checks authorization and historical delta before acceptance |
| Inapplicable resident metric | Reviewer verifies process boundary. A transient codec may still change the resident host |
