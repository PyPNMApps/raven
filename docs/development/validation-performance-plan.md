# Validation performance design and rollout

Status: **Implemented and locally validated on 2026-12-04; hosted acceptance pending.**

Canonical ownership: [ARCH-DELIVERY](../../development/architecture.md#arc-arch-delivery),
[REQ-VALIDATION-PERF-01](../../development/requirements.md#arc-req-validation-perf-01),
[VALIDATION-PERF-01](../../development/checklist.md#arc-validation-perf-01).

The user approved this plan on 2026-12-04. The required entry point now delegates
to focused change-selection, documentation and timed execution modules under
`tools/validation/`. Documentation-only eligibility is the approved policy;
source/unknown changes and every release retain the full required checks.

Implemented changes include exact-ref push no-ops, a conservative complete-range
classifier, source-byte/index/branch snapshots, joined independent validation
lanes, real Cargo artifact/timing reports, matched numerical profiles, shared
macOS deployment settings and one optimized normal UI build in package jobs.
Developer checks still produce the normal debug UI. Workspaces remain separate.
No compiler, release LTO/codegen setting or cache budget/retention was changed.

The same fixed eight-case FEC test executable passed before/after profile tuning:
88.30 s versus 26.10 s of test execution. Corresponding profile-triggered compile
times were about 67 s and 60 s. These are observed local measurements, not a
complete cold-workspace benchmark or a hosted speedup guarantee.

## Implemented behavior and local results

Use the existing push command; it selects the required route automatically.
No additional skip flag or persistent test-success cache was introduced.

| Case | Observed local result |
| --- | --- |
| Documentation-only push to a disposable local bare remote | 2.66 s total, including the 2.38 s docs gate; zero compiler invocations; exact validated commit reached the fixture remote. |
| Second push with clean HEAD already published to that fixture | 0.16 s; no validation run, compilation or push. |
| Full warm source/release gate, three successive runs | 57.51 s, 55.77 s and 64.29 s; all required local suites passed. |
| Initial gate while standardized build profiles warmed | 437.49 s; passed. This is cache warming after prior cleanup, not a controlled cold-workspace comparison. |
| Fixed eight-case FEC suite | 88.30 s before numerical-profile matching; 26.10 s afterward, then 26.70 s warm; all eight tests passed each time. |
| Feature-off core/CLI workspace | 248 Rust tests passed without adding Qt or credential-store dependencies. |

The final full gate passed **275 Rust tests (including six Qt adapter tests)**,
**204 QML tests**, 56 CI-tooling tests, 62 release-helper tests, 30 Git-helper
tests, 92 installer/SDK tests and ten hygiene tests. The CI-tooling suite includes
23 ARC regressions, classification/file-mutation failures, direct/nested worker
cancellation, and twelve executions of the actual required-job shell policy.
Both changed workflow files parse; all 35 Bash step bodies pass syntax checking.
The common-command guide separately passes 124 local links, 21 Bash/ShellCheck
examples and seven read-only helper-help probes.

In the final warm run, Qt tests, Clippy and the normal application build each
reported **zero rebuilt Cargo units**, followed by the unchanged-build freshness
probe. Core Rust tests likewise reused their compiled artifacts. Test execution
still takes time; a cached executable does not mean its tests are skipped.
Python/shell validation overlaps one Cargo lane; all workers join before QML
rendering. Failures stop owned workers, and byte/index/branch changes invalidate
either route. The push helper supplies the immutable fetched baseline.

Source-bound results and ignored-log digests are recorded in
[validation evidence](validation-performance-validation.json). Ignored logs and
temporary fixture repositories are not distributed acceptance artifacts.
The staged proposal below is retained as the approved design.
Its approval conditions were satisfied by the user's implementation request.
No workspace merge, cache deletion or release LTO/codegen change was needed.

All supported native targets, debug tests, QML checks, installer lifecycle tests,
75,000,000-byte budgets and publication guards remain required. Package-producing
jobs now validate the optimized normal UI that packaging consumes, rather than
also building a development UI. Non-producing Ubuntu runners retain their development UI
checks. The macOS deployment baseline is established before the first CLI build
and is included in native-cache identity. The first changed cache key will miss.

The revised workflows have **not been pushed or executed on hosted runners**.
Native timing, installed/budget acceptance and a controlled isolated cold-build
comparison remain pending under the original acceptance record. No GitHub push,
package installation, provider call or publication occurred during this work.

### Push-environment regression

The first real push exposed a fixture-isolation defect not covered by the earlier
standalone runs: `git-push.sh` exports `RAVEN_VALIDATION_BASE_REF`, and a disposable
Git repository inherited that real-checkout commit. The commit is absent from
the fixture, so production correctly selected full validation and the docs-only
assertion failed. Fixture setup now clears only that inherited baseline for its
own lifetime and restores the caller's environment afterward. A nested regression
runs the docs/release and file-mutation cases with a real outer-checkout baseline;
mutation tests also assert that the docs route never enters the full gate.
Production selection, immutable-baseline handling and release checks are unchanged.
The original timings above remain standalone observations; the linked validation
receipt preserves the failed reproduction and subsequent push-environment results. The fixed
22-case focused suite and full 57-case CI suite pass with the outer baseline
exported. The full gate passed in 69.97 s, including 275 Rust, 204 QML, 62 release,
30 Git-helper, 92 installer/SDK and ten hygiene cases.

## Confirmed baseline before implementation

Reviewed on 2026-12-04 at product version 0.7.1 with Rust pinned to 1.85.1.

| Owner | Current behavior and consequence |
| --- | --- |
| [Branch push helper](../../tools/git/git-push.sh) | Runs the complete local gate before pushing, including documentation-only changes; does not return early merely because the remote already equals HEAD. |
| [Local gate](../../scripts/check-before-push.sh) | Runs workspace checks, Python suites, release CLI smoke and Qt checks in sequence. |
| [Qt check](../../scripts/qt-sdk.py) | Runs QML first, then formatting, Rust tests, Clippy, normal application build and an offline unchanged-build probe. Test executables and the normal application are different outputs. |
| [Core workspace](../../Cargo.toml) and [Qt workspace](../../apps/qt/Cargo.toml) | Separate lockfiles and target directories; Qt adds credential-store features and optimized numerical dependencies in its development profile. A shared directory alone cannot make different compilation inputs identical. |
| [Native workflow](../../.github/workflows/native-checks.yml) | Uses consistent zero-debug-info settings for dev/test and disables incremental compilation. Local callers can use different settings. |
| [Release builder](../../scripts/release/build.py) | Requests release CLI compilation again after native checks already built it. Cargo may reuse it; on macOS the packaging owner additionally sets the deployment baseline, so environment parity needs inspection. |
| [Native cache](../../scripts/ci/native_cache.py) | Already supports bounded, platform/compiler/Qt-identified ancestor dependency artifacts. It deliberately excludes workspace/test outputs and considers successful workflows. A failed partial release does not automatically supply the next run through this selection policy. |

### Existing timing evidence

Two retained local logs illustrate priorities; they are not a controlled
before/after performance benchmark for this proposal:

| Qt command | Version-candidate run | Following warm tag validation |
| --- | ---: | ---: |
| Rust test compilation | 90 s | 0.17 s |
| Clippy compilation/checking | 95 s | 0.23 s |
| Normal UI build | 9.56 s | 0.20 s |
| Final unchanged-build probe | 0.65 s | 0.28 s |

The warm run also spent **82.48 s executing the eight-case FEC simulation
integration suite**, separately from compilation. Repeated Cargo invocations
alone therefore do not explain the warm gate's elapsed time.

These observations come from ignored local files
`local/release-v0.7.1/candidate-checks.log` and
`local/release-v0.7.1/tag-push.log`; they are absent from fresh clones. Existing
[accepted integration evidence](merlin-v0.6.0/validation.json) retains the
candidate-log digest. No new benchmark or build was run during the initial planning review. Subsequent implementation measurements are distinguished above.

## Stage 1 — Measure and avoid work when nothing can be pushed

Add readable elapsed time and result reporting around existing gate stages.
Separate compilation, test execution, linking, cache restore and packaging.
Use the pinned Cargo's supported timing/fingerprint diagnostics when needed;
verify flags against Rust 1.85.1 rather than adopting newer Cargo defaults.

After the current clean-tree/branch/remote checks, return immediately when the
remote branch already equals the exact local HEAD. This performs no push and
needs no application validation. Missing, behind or diverged baselines retain
their current guards. Recheck ref/working-state stability before any real push.

Baseline warm unchanged runs first. Schedule any cold-cache measurement after
approval in an isolated generated target; do not delete useful caches to measure
the plan. Record CPU/memory, SDK/compiler, features, profiles and build flags so
results are comparable.

## Stage 2 — Automatic documentation-only route

The user approved the update to the former always-full gate policy. Keep one
required entry point and explain its selected route in the output; do not
introduce a blanket skip flag.

| Incoming changes | Required route |
| --- | --- |
| Explicitly allowlisted human-facing documentation and associated canonical ARC updates | ARC/history/evidence validation, fixture hygiene, local Markdown links/anchors and syntax/lint checks for executable examples; no application compilation or scientific execution. |
| Rust, QML, schemas, embedded prompts/resources, fixtures, manifests/locks, tools, workflows, policy/skills, packaged content or any unknown path | Full validation. |
| Any release/tag preparation, even from a documentation-only commit | Full release validation, native platform matrix and installed/publication gates. |

Review actual embed/package consumers before defining the allowlist. A `.md`
extension alone is insufficient: a Markdown prompt or fixture can be runtime
input. Only specifically understood validation-receipt JSON may join a docs
route; arbitrary JSON defaults to full validation.

Inspect the entire incoming remote-to-candidate range, including renames and
deletions, not just the final commit. Standalone local checks also account for
staged, unstaged and untracked inputs. A missing/unverifiable baseline must not
select the documentation route. Preserve exact-commit push and input-stability
checks; a prior passing UI test is not a substitute for a changed UI input.

## Stage 3 — Improve source-change checks and cache reuse

Keep the existing Rust/Qt separation initially. Investigate the core workspace's
unoptimized FEC test execution versus Qt's existing numerical dependency
optimization. Benchmark matching numerical profiles in both workspaces while
preserving debug assertions, scientific results and cancel/timeout contracts.
Any profile/environment change invalidates the affected cache by design.

Make build inputs consistent where equivalent: features, compiler/SDK,
deployment baseline, debug settings and target selection. Test actual reuse
between workspace commands. A common target directory or later workspace merge
is a candidate only if it produces measurable compatible reuse without pulling
Qt or credential-store requirements into standalone core/CLI use. Preserve
both feature-off and feature-on contracts and dependency/license boundaries.

Run selected independent Python, documentation and shell checks concurrently
with the Rust/Qt lane after confirming their filesystem/environment independence.
Bound the number of workers and retain each exit status and diagnostic log.
Keep render/timing-sensitive GUI checks away from unsafe CPU contention.

Keep Cargo commands that write the same target tree sequential. Cargo already
parallelizes dependency compilation; launching test, Clippy and build as three
background processes is not the proposed optimization. Retain normal application
build coverage and the inexpensive offline fresh-artifact probe.

### Local flow

```mermaid
flowchart TD
    A[Snapshot inputs and classify complete change range] --> C[ARC, hygiene, links and command syntax]
    C --> B{Selected route}
    B -->|Allowlisted docs| V[Verify inputs and exact HEAD are unchanged]
    B -->|Source or unknown| R[Single Cargo validation lane]
    B -->|Source or unknown| P[Independent Python and shell checks]
    R --> J[Join both workers]
    P --> J
    J --> Q[Qt QML, Rust checks and normal UI build]
    Q --> V
    V --> U[Push the exact validated commit]
```

All failures remain fatal. Independent work must finish or be stopped and joined
before the gate returns. Never leave a compiler running after a failed push.

## Stage 4 — Apply measured improvements to native CI and packaging

Keep all supported native targets, all Ubuntu lifecycle checks, CodeQL, artifact
budgets, verified downloads and complete/partial publication policy.

Audit the uncached quality-job compilation and existing native dependency-cache
hits/misses before adding anything. Reuse the current cache owner, with bounded
size/retention and complete platform/architecture/toolchain/Qt identity. Compare
transfer/extraction time against compile time saved; do not expand Actions
storage without a measured benefit or accept caches from untrusted sources.

Use identical release CLI build environments across its native smoke and
packaging calls. Repeated Cargo requests that are already fresh are cheap;
remove actual recompilation rather than relying on an executable's existence.

Evaluate whether package-producing jobs can build and validate one optimized
normal UI executable rather than also linking a separate development UI first.
Retain debug Rust tests, all-target Clippy and QML coverage. Developer checks
must still leave a runnable development binary. Ubuntu 24.04/26.04 retain their
normal-build checks even though they consume the Ubuntu 22.04 DEBs.

Changing release LTO, codegen units, the compiler or the Qt/workspace layout is
outside the first implementation. Those affect linking, size or numerical/runtime
behavior and need a separate measured case, including the 75,000,000-byte budget.

## Acceptance and rollout

1. Instrument existing owners and add exact-ref no-op handling first.
2. Implement the documentation classifier only after approving its policy.
3. Benchmark profile consistency and bounded independent concurrency separately.
4. Apply proven changes to CI/package reuse; consider workspace consolidation last.

Required implementation tests include:

- Documentation-only positive cases and negative cases for hidden source commits,
  mixed changes, renames, deletions, unknown paths and runtime Markdown/JSON.
- Invalid baselines, changing HEAD/index/worktree, newly appearing untracked files
  and a deliberate test/lint/compiler failure must block an affected push.
- Every required suite runs exactly once per applicable full validation route;
  collect all concurrent failures and leave no background workers behind.
- Warm-cache freshness and deliberate invalidation for source, features, SDK,
  compiler and profile changes; do not claim reuse from elapsed time alone.
- Equivalent fixed-input completed scientific outcomes, proper null/cancel/timeout
  behavior, QML coverage and core/CLI builds without unintended Qt requirements.
- The full native/installed matrix and public installer budgets before accepting
  release-mode scheduling changes.

Report before/after wall time, actual compiled units, cache hit/miss reasons,
memory and retained check coverage. No speedup percentage is accepted from this
planning review alone. Cache cleanup remains explicit and the automatic 95%
disk guard retains its existing owner and behavior.

Cargo references: [timing reports](https://doc.rust-lang.org/cargo/reference/timings.html),
[test target distinctions](https://doc.rust-lang.org/cargo/commands/cargo-test.html),
[feature resolution](https://doc.rust-lang.org/cargo/reference/resolver.html#feature-unification).
These describe general mechanisms; verify implementation options against the
repository's pinned toolchain.
