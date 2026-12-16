# Feature software and resource footprint template

Use the [measurement guide](../features/resource-footprint/design.md) and copy the
[compact working record](../features/resource-footprint/footprint.md) beside the
feature design as `footprint.md`. Replace its requirement, release gate and full
baseline revision with the feature's own. Keep one seven-column row per section
in the order below. Expand material sections after the table as needed. A short
Inapplicable row identifies the owner and explains the reason. Reserve the pipe
character for column boundaries.

Classify observed execution as **Measured**, reproducible derivation as
**Calculated**, assumptions as **Estimated**, missing evidence as **Open** and
irrelevant work as **Inapplicable**. Record Open observations as **Unknown**.
Verification is Planned, Reviewed or Verified. Link measured/calculated rows to a
local evidence summary containing the procedure or calculation. Verification and
release acceptance are separate decisions.

## Contents

- [Scope and applicability](#scope-and-applicability)
- [Architecture and resource ownership](#architecture-and-resource-ownership)
- [Source-code footprint](#source-code-footprint)
- [Build and packaging footprint](#build-and-packaging-footprint)
- [Dependency inventory](#dependency-inventory)
- [Runtime memory](#runtime-memory)
- [Allocation and scalability](#allocation-and-scalability)
- [Processes, threads and tasks](#processes-threads-and-tasks)
- [CPU utilization and scheduling](#cpu-utilization-and-scheduling)
- [Resource lifecycle](#resource-lifecycle)
- [Operational stability and soak testing](#operational-stability-and-soak-testing)
- [Resource budgets](#resource-budgets)
- [Optimization history](#optimization-history)
- [Measurement reproduction](#measurement-reproduction)
- [Release candidate reconciliation](#release-candidate-reconciliation)
- [Outstanding verification gaps](#outstanding-verification-gaps)

## Scope and applicability

Name the feature, affected callers, baselines, targets and lifetime. State materiality and what a successful decision covers.

Owner: <role> · Classification: <class> · Verification: <state> · Evidence or plan: <reference or procedure> · Limitations: <known limits>

## Architecture and resource ownership

Link canonical architecture. Identify creator, borrower, transferring interface, release owner and ownership of shared resources.

Owner: <role> · Classification: <class> · Verification: <state> · Evidence or plan: <reference or procedure> · Limitations: <known limits>

## Source-code footprint

Compare revision or reviewed tree using Git name-status and numstat. Split implementation, configuration, build, test, docs, generated, binary and public interface changes.

Owner: <role> · Classification: <class> · Verification: <state> · Evidence or plan: <reference or procedure> · Limitations: <known limits>

## Build and packaging footprint

Compare matched debug/release outputs, intermediates, stripped or symbol-bearing files, compressed downloads and installed bytes on each target.

Owner: <role> · Classification: <class> · Verification: <state> · Evidence or plan: <reference or procedure> · Limitations: <known limits>

## Dependency inventory

Reconcile selected manifest and lockfile versions with package inventories and modules loaded cold and after use. Explain additions, removals, cost and unknowns.

Owner: <role> · Classification: <class> · Verification: <state> · Evidence or plan: <reference or procedure> · Limitations: <known limits>

## Runtime memory

Specify process set, workload, cold/warm/active/peak/drained states, native metric semantics, overlap and sampling limitations.

Owner: <role> · Classification: <class> · Verification: <state> · Evidence or plan: <reference or procedure> · Limitations: <known limits>

## Allocation and scalability

Model fixed bytes and count × capacity × item size, copies and simultaneous lifetimes. Record expected and max supported loads, behavior at the limit and evidence.

Owner: <role> · Classification: <class> · Verification: <state> · Evidence or plan: <reference or procedure> · Limitations: <known limits>

## Processes, threads and tasks

Identify host lifetime, thread/worker owners and process tree. Record timers, queues, thread starts/joins and idle state.

Owner: <role> · Classification: <class> · Verification: <state> · Evidence or plan: <reference or procedure> · Limitations: <known limits>

## CPU utilization and scheduling

Define one-core versus whole-host CPU, sample interval, wall/CPU time, latency, throughput, switches and wakeups.

Owner: <role> · Classification: <class> · Verification: <state> · Evidence or plan: <reference or procedure> · Limitations: <known limits>

## Resource lifecycle

Trace create, borrow, transfer, failure, cancel, reuse, close, drain and shutdown. Verify files, handles, workers and retained results.

Owner: <role> · Classification: <class> · Verification: <state> · Evidence or plan: <reference or procedure> · Limitations: <known limits>

## Operational stability and soak testing

Give risk-based duration and cadence, expected and actual samples, workload mix, warm/drained state and how trends or missing observations affect qualification.

Owner: <role> · Classification: <class> · Verification: <state> · Evidence or plan: <reference or procedure> · Limitations: <known limits>

## Resource budgets

Link the original requirement, approved limit and unit. Separate target and observed result. Record decision, evidence, owner and outstanding approvals.

Owner: <role> · Classification: <class> · Verification: <state> · Evidence or plan: <reference or procedure> · Limitations: <known limits>

## Optimization history

Keep matched before/after observations, deltas, uncertainty, tradeoffs and source identity. Preserve predecessor receipts.

Owner: <role> · Classification: <class> · Verification: <state> · Evidence or plan: <reference or procedure> · Limitations: <known limits>

## Measurement reproduction

Give revision, build, artifacts, checksums, host, tools, workload, commands, units, time window, samples and location/retention of raw data.

Owner: <role> · Classification: <class> · Verification: <state> · Evidence or plan: <reference or procedure> · Limitations: <known limits>

## Release candidate reconciliation

Link the canonical checklist gate. Name required observations and native targets. Reconcile actual artifact, source and dependencies, budget, exceptions and reviewer.

Owner: <role> · Classification: <class> · Verification: <state> · Evidence or plan: <reference or procedure> · Limitations: <known limits>

## Outstanding verification gaps

List each unknown, responsible owner, next procedure, deadline or gate, impact and criteria for closure.

Owner: <role> · Classification: <class> · Verification: <state> · Evidence or plan: <reference or procedure> · Limitations: <known limits>
