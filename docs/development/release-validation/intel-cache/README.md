# Intel macOS compiler cache recovery

2026-12-19 · [CI owner](../../ci.md#caching-and-runtime) ·
[ARCH-DELIVERY](../../../../development/architecture.md#arc-arch-delivery) ·
[REQ-RELEASE-01](../../../../development/requirements.md#arc-req-release-01) ·
[RELEASE-01](../../../../development/checklist.md#arc-release-01)

Local cache paths **PASS**. Corrected release qualification **BLOCKED**.
The commit containing this report is a separate candidate. The original
v0.9.0 tag still identifies 23caa1887649c00858323c9f0c841d4780530385.

## Original failure

[Run 50550847127](https://github.com/PyPNMApps/raven/actions/runs/50550847127)
was cancelled. The [Intel job](https://github.com/PyPNMApps/raven/actions/runs/50550847127/job/155979793873)
started at 22:59:41 UTC. On 19 December the Homebrew ccache fallback started
at 22:59:57. The log records a 17-minute Z3 build and LLVM compilation in
progress when cancellation arrived at 23:59:54. The [annotation](https://api.github.com/repos/PyPNMApps/raven/check-runs/155979793873/annotations)
confirms the one-hour timeout. Homebrew reported no Intel bottles. A Python
link warning did not stop installation. Exit 127 came later from cache
statistics. No Intel RAVEN compile, test or package was reached. Infrastructure
setup **FAIL**, Intel application acceptance **BLOCKED**.

[Required checks](https://github.com/PyPNMApps/raven/actions/runs/50550847127/job/155997950202)
received a cancelled native result and exited 1. Package discovery and
publication were skipped by the cancellation guard. Master preflight success
cannot establish native acceptance.

## Implementation and decision

- [Shared jobs](../../../../.github/workflows/native-checks.yml) and
  [Ubuntu troubleshooting](../../../../.github/workflows/ubuntu-deb-temp.yml)
  remove ccache from mandatory installation. The local development setup
  also omits it. Windows retains its native MSVC path.
- [Selection](../../../../scripts/ci/compiler_cache.py) starts with plain cc
  and c++. Probe the runner tool with both languages. Otherwise allow only
  the pinned SHA-256 matching Linux x64 glibc or universal Darwin archive
  from [ccache 4.14.4](https://github.com/ccache/ccache/releases/tag/v4.14.4).
  Limit curl to 30 seconds and 16 MiB. Enable the private binary only after
  native probes. Both downloaded digests were checked locally and the Mach-O
  contained x86_64 and arm64. Mac execution is still unverified.
- Only a usable tool permits the combined dependency archive path. Preserve
  ancestor, identity, size and member checks. Reset counters after restore.
  Export wrappers only after successful initialization. Guard statistics and
  cache save. Cache actions are optional. Mandatory SDK preparation, compiler,
  tests, build, package verification, lifecycle and package uploads still fail
  normally. Never retry a failed application compile as an uncached success.
- [CI](../../../../.github/workflows/ci.yml) adds manual package qualification
  and forced uncached selection. A package request without native checks fails
  aggregation. The release caller keeps its original behavior. The
  [tests](../../../../tools/ci/test_compiler_cache.py) and helper join strict
  [Python QA](../../../../tools/validation/python_qa.py) with explicit package
  bases so imports and direct paths identify one module.

## Measured local trials

Ubuntu 22.04.5 x86_64 development VM, GCC 11.4, Rust/Cargo 1.100.1,
Qt 6.8.3, CPython 3.12.15 for QA and ccache 4.14.4. One run each, seconds
by monotonic clock. Each used a fresh Cargo target at the same path, ten
jobs, preinstalled SDK and offline dependencies. These are debug desktop
builds. Preparation measures cache setup and applicable restore only.
Checks include tests, lint, build and unchanged-build verification. Totals
include smoke, cache diagnostics and applicable archive handling.

| Trial | Prep | Build | Checks | RxMER smoke | Total | Cache hits | Result |
|---|---:|---:|---:|---:|---:|---|---|
| Verified prebuilt, empty cache | 1.08 | 68.38 | 45.43 | 1.32 | 116.93 | 0/453 | PASS |
| Existing tool, restored archive | 0.41 | 36.91 | 25.56 | 1.12 | 64.00 | 449/453 | PASS |
| Forced off, no ccache on PATH | 0.03 | 74.73 | 50.15 | 1.12 | 126.04 | NOT APPLICABLE | PASS |

The first trial packed the ccache tree with scripts/ci/native_cache.py.
The second restored 1,468 entries, 24,622,232 expanded bytes, with Cargo
targets excluded to isolate reuse. Remote cache transport remains unverified.
Each ran scripts/qt-desktop.sh build --offline and check, passed 248 QML
and 10 native tests, then emitted UI_SMOKE_OK offscreen on the PyPNM RxMER
fixture. All three JSON exports were identical and matched the CLI fields.
The local package producer rejected Ubuntu 22.04 as intended. Packaging
duration, new sizes and checksums are **BLOCKED** on supported native hosts.

## Software acceptance

The full local release gate, `bash scripts/check-before-push.sh --release`,
passed in 43.47 seconds on the already-built checkout before recording this
summary. The original documentation test identified an unreachable report.
The corrected developer index passed all six documentation tests.

| Local check | Result | Evidence scope |
|---|---|---|
| Original ARC, footprint, fixture hygiene | PASS | 132 records, four feature records, source fingerprints and original history |
| Workflow and script checks | PASS | actionlint 1.7.12, Bash syntax, ShellCheck, installer dry run, version consistency |
| CI, release, Git, installer and SDK tests | PASS | 152, 66, 35 and 99 cases respectively. Includes cache failure injection and aggregate rejection. |
| Python | PASS | Ruff, strict mypy on 48 files, wheel install, 32 native parity tests and Sphinx freshness |
| Rust and CLI | PASS | Formatting, Clippy, locked workspace tests, release decoder version, help and JSON smoke |
| PNM and MERLIN | PASS | Eleven existing goldens, 16 codec cases, performance smoke and both simulation feature suites including profile batch, workspace and IUC tests |
| Desktop | PASS | Qt checks and the three independent build trials above. Local GNU gold emitted its existing deprecation warning. |

The [shared revalidation receipt](platform-01.json) identifies the focused
109-test run, also recorded against affected original tasks. Count it once,
without adding overlapping runs. Twelve new receipts retain prior evidence
paths and hashes. RELEASE-01 stays in progress. No public APIs, native
runtime dependencies, numerical code, scientific inputs, golden results,
version or MERLIN pin changed.

## Native and package acceptance

Historical job timings are from the Actions jobs API for run 50550847127.
Prep runs from job start to workspace tests. Qt combines validation and
compilation. Packaging is the package build step. Ubuntu lifecycle times
are separate downstream jobs. All times are seconds, including job cleanup
in the total. Dashes mean no such step executed.

| Host | Prep | Workspace | Qt | Package | Lifecycle | Job total | Original | Corrected |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Ubuntu 24.04 x64 DEBs | 34 | 93 | 572 | 35 | 118 | 866 | PREVIOUSLY ACCEPTED | BLOCKED |
| Ubuntu 26.04 x64 same DEBs | 21 | 77 | 240 | — | 99 | 387 | PREVIOUSLY ACCEPTED | BLOCKED |
| Windows x64 MSI | 37 | 195 | 866 | 80 | 139 | 1365 | PREVIOUSLY ACCEPTED | BLOCKED |
| macOS arm64 DMG | 34 | 128 | 602 | 161 | 18 | 1050 | PREVIOUSLY ACCEPTED | BLOCKED |
| macOS Intel DMG | 3597 in cache setup | — | — | — | — | 3637 | BLOCKED | BLOCKED |

Keep 60 minutes per native job and 20 minutes per DEB lifecycle job.
The longest successful native run took 22m45s. There is no completed cold
Intel measurement here to support a timeout increase. Measure that path
before revisiting headroom. **BLOCKED — hosted Intel macOS validation required**.

### Original package byte verification

Rechecked the three original Actions artifacts 17335119831, 17335383492
and 17336245054 with scripts/release/verify.py. Version, manifest sizes,
SHA-256 and the 75,000,000-byte per-distributable limit **PASS** for the
available files. Installed bytes below are staged file inventory sums,
separate from download size and actual disk allocation. CLI inventory
applies to the standalone payload. The Linux package is shared between
Ubuntu versions. No new package was generated.

| File | Download bytes | Installed bytes | SHA-256 |
|---|---:|---:|---|
| pnm-decode-0.9.0-linux-x64.tar.gz | 1,213,679 | 5,767,986 | `639fc3d39339b5f6539b5f3caa9c447b4aa70833b544df6e5265866b02b626ab` |
| pnm-decode_0.9.0_amd64.deb | 848,568 | 5,767,986 | `92f914552765b297f5390e872ced8cc7dffeae224888861adfeba37c928fb72d` |
| raven_0.9.0_amd64.deb | 35,668,868 | 136,087,133 | `287cdda59a0918297d19597b2a462aa0acda98342ca086c3101f2cf9f5b550c6` |
| pnm-decode-0.9.0-windows-x64.zip | 2,364,209 | 5,217,966 | `31079dbdddaf97e355b85a15dd3a36456a6c1b69f76d1dbe3b8b9e71b6fb5bf5` |
| RAVEN-0.9.0-windows-x64.msi | 36,925,448 | 103,412,927 | `70d1661d45e76337a823239e7df41fdd54d004c43284197f10b0d98194c6493a` |
| RAVEN-0.9.0-macos-arm64.dmg | 50,286,243 | 154,836,282 | `22124200377584bc1cd7f382bb3bd1a69be57c571c320ab9a4273a12fefbfbcf` |
| pnm-decode-0.9.0-darwin-arm64.tar.gz | 1,182,074 | 5,652,082 | `c23abb4e23cb1262a4bcdd2344648ad9bc73976446f86830a6c3b7d9103ea7c4` |

Stable collection of these three targets correctly failed as incomplete.
The unchanged [release workflow](../../../../.github/workflows/release.yml)
requires identity, successful global checks and same-run artifacts. Final
selection requires successful native jobs and both Linux lifecycle jobs.
Missing or duplicate targets cannot form a stable set. Only an eligible
uncancelled failure may yield a labelled partial prerelease, never latest.
Existing checksum, uploaded-byte and immutability checks remain in force.
No publication was attempted.

## Qualification still required

After separate push and dispatch approval, use the corrected master SHA.
Run these commands **one at a time**, waiting for the previous master CI
or dispatch to finish. Check each run's head SHA before accepting evidence.

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
gh workflow run ci.yml --repo PyPNMApps/raven --ref master -f run_native_checks=true -f package_release=true -f disable_ccache=false
```

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
gh workflow run ci.yml --repo PyPNMApps/raven --ref master -f run_native_checks=true -f package_release=true -f disable_ccache=true
```

Confirm actual cache activation or fallback from logs. A fallback cannot
count as a cached trial. Retain job timings, cache results, host and
toolchain identity and native artifacts before expiry. Verify package
identity, architecture, dependencies, notices, demos, CLI independence,
installation, launch, measurement rendering, export and removal. Require
matching Ubuntu baseline packages, full asset verification and all five
platforms before stable approval. Interactive Windows 11 and macOS checks
remain separate from hosted automation. The final MERLIN decision and v1.0
candidate gates remain independent. No tag or publication is authorized.
