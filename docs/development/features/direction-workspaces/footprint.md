# MERLIN v0.9.0 integration costs

Requirement: [REQ-DIRECTION-04](../../../../development/requirements.md#arc-req-direction-04)
Release gate: [MERLIN-V090-01](../../../../development/checklist.md#arc-merlin-v090-01)
Baseline: 2e144403e3d52ef47550cef98c986b0f5dc035d8
Candidate observations: Inapplicable
Candidate platforms: Inapplicable

| Area | Owner | Classification | Verification | Observation | Evidence or plan | Limitations |
|---|---|---|---|---|---|---|
| Scope and applicability | QA | Measured | Verified | Ubuntu 22.04.5 x64, Rust 1.100.1 | [Procedure](#procedure) | Local development |
| Architecture and resource ownership | Viewer | Estimated | Reviewed | Same worker and control lifetime | Compare adapter and Qt changes | No new daemon |
| Source-code footprint | Viewer | Calculated | Verified | One production Rust constant changed | [Diff](#procedure) | Excludes manifests and test probe |
| Build and packaging footprint | Build | Measured | Verified | Debug Qt 51581880 to 51828728 bytes, release CLI 1988560 to 1993472 | [Artifacts](#procedure) | Local builds only |
| Dependency inventory | Cargo | Calculated | Verified | Viewer 18 direct and 142 indirect in each graph | [Trees](#procedure) | Counts unique normal and build identities |
| Runtime memory | QA | Measured | Verified | Peak RSS 40592 to 40596 KiB | [Probe](#procedure) | Combined short process |
| Allocation and scalability | MERLIN | Estimated | Reviewed | Existing capture and observation caps retained | Inspect IUC admission and simulation controls | No heap profile |
| Processes, threads and tasks | Qt | Inapplicable | Reviewed | No new process or worker | Existing workers own cancellation | Native scheduling remains engine-owned |
| CPU utilization and scheduling | QA | Measured | Verified | Probe wall time 1.38 to 1.36 s | [Probe](#procedure) | No CPU utilization or speedup claim |
| Resource lifecycle | Viewer | Measured | Verified | Cancellation and restart exercised | [Checks](#procedure) | Functional only |
| Operational stability and soak testing | QA | Open | Planned | Unknown | Repeat on stabilization hosts | No sustained run |
| Resource budgets | Release | Open | Planned | Unknown | Measure each native package against 75000000 bytes | Executables cannot certify installers |
| Optimization history | Core | Inapplicable | Reviewed | No tuning | Existing numerical profiles retained | Dependency migration |
| Measurement reproduction | QA | Measured | Verified | 36 baseline adapter tests and 16 codec cases | [Checks](#procedure) | Test times depend on cache |
| Release candidate reconciliation | Release | Inapplicable | Reviewed | No candidate produced | Existing native gates apply | No release authorization |
| Outstanding verification gaps | QA | Open | Planned | Unknown | Test Ubuntu 24.04 and 26.04, Windows and both macOS targets | Native package execution outstanding |

## Procedure

Compare the baseline with the [integration](design.md#merlin-v090) using `git diff --stat 2e144403 -- apps crates bindings`. Count distinct name, version and source tuples below viewer in `scripts/cargo-local.sh tree --locked -p viewer --features merlin-iuc -e normal,build`. Build and normal serde_json count once. The two pnm identities stay distinct. The local core has four direct and fourteen indirect dependencies, no MERLIN, Qt or Python. serde_json 1.0.157 replaces ryu with zmij 1.0.23. The migration retains the Qt, PyO3 and maturin versions.

Measure local executables with stat before and after the normal development Qt check and release CLI build. Existing release libpnm archives in target/release/build changed from 6829884 to 6830990 bytes. Cached baseline artifacts were available locally. No matched clean packaging run. Use /usr/bin/time on the adapter probe with each revision's dependencies and matching development profiles. Include downstream and both 25 kHz IUC executions plus serialization in one process. Single samples include about 839 to 831 ms downstream and 528 to 519 ms upstream. No leak or performance acceptance follows from these observations.

Run the viewer FEC batch, simulation, workspace and IUC suites with merlin-iuc, the core test_pnm_codec target and Qt desktop checks. The baseline four suites reported 0.08, 11.61, 0.17 and 0.89 seconds. See [the acceptance receipt](v090/acceptance.json) for candidate results and limits.
