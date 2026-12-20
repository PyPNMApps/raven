# Continuous integration

[Documentation index](../README.md) · [Native packaging](../release/packaging.md)

## Automatic multi-OS releases

A `v*` tag starts [Native releases](../../.github/workflows/release.yml):

1. Validate VERSION and master ancestry, then start CodeQL and code checks.
2. After code checks pass, run the five-platform native matrix alongside CodeQL. Build packages on Ubuntu 24.04, Windows
   x64, macOS arm64 and macOS Intel **in the same jobs after their tests**. This
   reuses dependency outputs instead of starting a second cold packaging matrix.
3. Exercise Windows MSI baseline/major-upgrade/downgrade/uninstall and both Mac
   DMG copied-app lifecycles on those native hosts.
4. As soon as the Ubuntu 24.04 native job finishes, install its identical DEBs
   on 24.04 and 26.04 while the other native platforms continue.
5. Verify the complete asset set, hashes and 75 MB budgets, then upload to a draft,
   verify remote metadata and downloaded bytes, and publish automatically.

Every stage is required for a complete stable release. Failed platforms remain
failed, while successful ones can publish a partial prerelease as described below. Windows
Server 2022 is the x64 test host, not proof of Windows 11 security-dialog behavior.
Mac builds use native Cocoa QML event delivery; Linux/Windows QML tests use
software/offscreen rendering. No failing interaction or pixel assertion is skipped.
Earlier Windows axis-width and Mac offscreen interaction failures prompted dynamic
font-based axis margins, test synchronization and the Cocoa selection; native
hosted success remains to be established for this revised configuration.

For source and unknown changes, branch and PR CI starts CodeQL and code checks
together. Passing code checks start lightweight desktop preflight:
packaging, tooling and the full QML suite on Windows and both Macs. Windows
uses its packaged Qt platform metrics with offscreen rendering. macOS uses
Cocoa. These jobs perform no Rust compilation or installer build. Manual CI can
request the full native test matrix without packages; tags always require it
with packages and skip the redundant preflight jobs.
[The former Ubuntu-only workflow](../../.github/workflows/ubuntu-deb-temp.yml)
is now manual troubleshooting only; it has no tag trigger, avoiding duplicate
release builds. Never run it against an already published tag to change assets.

Ubuntu and both macOS architectures carry dependency artifacts between successful
ancestor release runs with matching compiler/image/Qt identity. Native checkout
uses full history so ancestry can be verified; a shallow checkout fails explicitly
instead of silently missing every older commit. Mac artifacts use a separate
prefix, with architecture included in the fingerprint. Only Ubuntu 24.04 and
the two Mac packaging hosts export/restore these archives; Windows retains its
existing Rust/Qt caches. Qt test setup changes
correctly change the current fingerprint, so the first revised release may be
cold; subsequent matching tags can reuse its cache. Other platforms use their
native Cargo/Qt caches. No test results or public packages are reused.

The first tag with the Mac artifact steps seeds those caches. Earlier tags,
including v0.2.5, cannot acquire the new steps while running. A later compatible
tag must demonstrate restoration and shorter compilation before claiming a
speedup. Cargo still validates dependencies; workspace binaries, test results
and incremental state are excluded. All native and installer tests run again.

## Documentation-only changes and build reuse

The quality job uses the same conservative Git-range classifier as the local
push gate. Allowlisted human-documentation changes keep CodeQL, ARC, fixture
hygiene, tooling, versions, shell checks and changed-document link/example lint.
They omit Rust compilation and desktop preflight. The required aggregator checks
the selected route and expects that deliberate preflight omission. Unknown
paths and invalid baselines select full validation; tags always select full.
Markdown prompts, packaged CLI documentation, schemas, fixtures and policy are
not classified by suffix alone.

Package-producing native jobs keep debug Rust tests, all-target Clippy and QML,
then build/probe the optimized normal UI used by packaging. They do not also
link a redundant normal debug UI. Ubuntu 24.04/26.04 keep that normal debug
build. All native hosts still run their existing applicable checks and installed
lifecycle tests. macOS's 13.0 deployment setting is established before the first
CLI build and reused by Qt/packaging; it participates in native cache identity.
Native caches remain bounded with the existing retention and trusted ancestry.
No additional quality-job cache/storage is introduced without hosted measurement.

## Full CI mode

[CI](../../.github/workflows/ci.yml) runs on pushes to `master`/`main`, pull
requests, manual dispatch, and reusable calls. Master/PR runs use the preflight scope above; tags and explicit manual full mode
use the native matrix below.

```text
Code checks ──pass──┬── Master/PR: desktop preflight
                   └── Full native/tag: five native jobs
                         Rust/tooling tests, CLI build/smoke
                         Qt Rust/QML tests, Clippy, native build
                         Packages and installed lifecycle tests
CodeQL ──────────────────────────────────────┐
Code checks + selected desktop/native jobs ──┴── Required checks
```

CodeQL scans Rust, Python and GitHub Actions in three independent jobs. Each
language uploads its own SARIF report and keeps its native column units. The
`CodeQL` check requires all three jobs to succeed. On branch pushes, tags and
manual runs, each job also looks up its upload ID in GitHub code scanning. It
requires the matching ref, commit and language category, a positive rule
count, and an empty analysis error and warning. A valid scan may find zero
alerts. Pull requests keep the three scans and their normal upload checks.

Required checks waits for
CodeQL and the selected desktop or native jobs. On the full Ubuntu code-check
route, rustup installs the channel and components from `rust-toolchain.toml`
in a fresh directory under the runner temp folder. Subsequent steps use that
toolchain after Clippy and rustfmt are verified. The documentation-only route
skips this installation. Code checks run
Rustfmt for both Cargo workspaces, core Clippy with warnings denied,
version consistency, Bash syntax and ShellCheck. Completing
CodeQL analysis uploads findings to code scanning; it does not by itself mean
there are no alerts. Configure repository code-scanning rules to block findings
at the desired severity.

### Reviewing CodeQL warnings before a release

The [v0.8.7 CodeQL job](https://github.com/PyPNMApps/raven/actions/runs/48091417832/job/147565985746)
completed its upload. GitHub recorded `Unknown Error` and zero rules for that
tag. Its master scan at the same commit recorded 87 rules and seven results.
The verifier checks processing and coverage separately from the alert count.

Read the individual language logs for extractor diagnostics. With CodeQL
2.27.6 the combined run reported 85 failures to expand CXX's nested
`type_id!` in eight Qt bridges. The historical MERLIN comparison probe had
no persistent Cargo manifest. The Python extractor also reported two unresolved
`._native` imports. Its relative-import resolver recognizes `.py` and `.pyw`;
RAVEN supplies a PyO3 extension and a `.pyi` interface. A passing native build
tests the extension and Qt bridges. It does not establish CodeQL coverage of
those expansions. Keep these source paths in the scans and recheck the raw
diagnostics on the next CodeQL update. Verify the tag has a processed
`/language:rust`, `/language:python` and `/language:actions` report.

To diagnose a slow run, inspect the individual job and step times. Use the
attempt number to distinguish a failed runner from its retry.

```bash
gh api "repos/PyPNMApps/raven/actions/runs/${RAVEN_RUN_ID:?Set the run ID}/attempts/${RAVEN_ATTEMPT:-1}/jobs?per_page=100" \
  --jq '.jobs[] | [.name, .started_at, .completed_at, .conclusion] | @tsv'
```

On the [v0.8.1 branch preflight](https://github.com/PyPNMApps/raven/actions/runs/47755755888),
the original Ubuntu runner reported a partially installed Rust toolchain and a
conflicting `bin/cargo-clippy`. CodeQL exceeded its 25-minute limit on that
attempt. On the retry, the same commit passed both checks. Compare the Rust
setup step with the CodeQL job's own timing when investigating similar delays.

When full native mode is explicitly enabled, its matrix requires:

| Runner | Architecture |
| --- | --- |
| Ubuntu 24.04 | x64 |
| Ubuntu 26.04 | x64 |
| Windows Server 2022 | x64 |
| macOS 15 | Apple Silicon |
| macOS 15 Intel | x64 |

Each OS runs all workspace parser/math/header/CLI tests, version/packaging-tool
unit tests, a release CLI build and RxMER JSON smoke test. Both Ubuntu
versions also run mocked installer and push-tool tests. Desktop checks run Qt Rust tests,
Clippy/build and QML presentation tests. Every matrix uses `fail-fast: false`
so one failure does not hide results from other platforms.

`native-checks.yml` is a reusable child with no independent push trigger.
Its five jobs start after code checks pass and overlap CodeQL analysis.
Required checks and publication still require CodeQL success, including partial
release eligibility. A failed CodeQL run can leave unused native outputs, but
none can be published. Tests, release CLI
build/smoke and desktop checks share one runner per platform. This replaces the
three separate six-platform matrices, reducing hosted runner allocations from
18 to five while retaining every check on every platform. In full mode, a failed,
canceled or skipped stage makes **Required checks** fail. Lean master/PR
mode for source changes requires desktop preflight, CodeQL and quality to pass; only its full
native jobs may be deliberately skipped. Full-native mode instead requires the
preflight job to be deliberately skipped.

For tag packaging, CI calls the same native workflow twice: a one-runner
`native-baseline` call for Ubuntu 24.04, and a four-runner `native` call for the
remaining platforms. The baseline call owns the two `DEB lifecycle` jobs,
which depend only on its completed native job. They do not wait for the Mac or
Windows builds. No native host is duplicated. Manual full checks without
packaging still use one five-runner call. Required checks covers both release
calls, including all lifecycle outcomes, before stable publication.

In GitHub repository settings, protect `master` with the **Required checks**
status and require the branch to be current before merging. Workflow files
provide the check; repository branch protection must be configured separately.
Direct pushes can trigger CI after upload; the local
[push gate](git.md) checks the current host before upload.

## Windows linker selection

After initializing x64 MSVC, both native validation and packaging run
`python scripts/qt-sdk.py export-msvc-linker` before Rust cache/toolchain or
build steps. This validates the existing compiler tools and writes Cargo's
absolute MSVC linker setting to `GITHUB_ENV`; it needs no Qt installation.
Subsequent Git Bash steps retain that setting even when Bash prepends Git's
own `usr/bin/link.exe` to PATH. Explicit Cargo linker overrides are preserved.

In [the v0.1.3 run](https://github.com/PyPNMApps/PNM-Viewer-Toolkit/actions/runs/41923732617/job/126905079546),
Windows workspace tests selected Git's linker and failed with
`/usr/bin/link: extra operand`. The Qt child-process protection did not cover
these earlier workspace commands after matrix consolidation. The job-wide export
extends the same selection logic to them; it does not remove any tests. Local
synthetic-tool tests cover the export, but hosted Windows validation is still
required. Re-running the old tag uses its original workflow, without this fix.

Native CI runs Python in UTF-8 mode so compiler and linker diagnostics are
readable in redirected output. Validation stage logs also use UTF-8. If a Windows console
cannot display a compiler character, RAVEN prints its Unicode escape and retains
the original diagnostic in the stage log. The compiler or test process determines
the stage exit code.

## QML failure diagnostics

### Recurring failure audit

The completed v0.3.0 run passed Windows, Intel macOS, all three Ubuntu native jobs
and all three Ubuntu DEB lifecycle jobs. Apple Silicon failed one RxMER tree
render wait (120 QML tests passed); Required checks then failed as designed.
Successful same-run installers were published as a partial prerelease; Apple
Silicon is absent and the prerelease is not the stable updater target.

Recent release evidence shows repeated presentation-test failures rather than
repeated parser/compiler defects:

| Tag | Failed native checks | Evidence |
| --- | --- | --- |
| v0.2.6 | Intel Mac profile click routed the wrong index | [Job](https://github.com/PyPNMApps/PNM-Viewer-Toolkit/actions/runs/42159742162/job/127704011785) |
| v0.2.8 | Apple Silicon spectrum context-menu render wait | [Job](https://github.com/PyPNMApps/PNM-Viewer-Toolkit/actions/runs/42183443166/job/127779386542) |
| v0.2.9 | Intel spectrum and Apple Silicon profile presentation waits | [Run](https://github.com/PyPNMApps/PNM-Viewer-Toolkit/actions/runs/42274739507) |
| v0.2.11 | Apple Silicon constellation overlay render wait | [Job](https://github.com/PyPNMApps/PNM-Viewer-Toolkit/actions/runs/42292766066/job/128152702197) |
| v0.2.13 | Mac temporary-root symlink guard and Windows fixture bytes | [Run](https://github.com/PyPNMApps/PNM-Viewer-Toolkit/actions/runs/42346987106) |
| v0.3.0 | Apple Silicon RxMER epoch-leaf render wait | [Run](https://github.com/PyPNMApps/PNM-Viewer-Toolkit/actions/runs/42348046251) |
| v0.3.3 | Intel Mac playback polled a transient frame index | [Job](https://github.com/PyPNMApps/PNM-Viewer-Toolkit/actions/runs/42506694454/job/128811910957) |

The v0.3.3 Intel Mac playback test observed frame 2 while waiting for frame 1;
134 other QML checks passed. Both Mac preflight suites passed for the same
commit. Polling a transient frame does not reliably observe each timer event
on a busy host. The regression now records every `frameRequested` signal and
checks the exact `[1, 2]` playback and `[0, 1, 2]` restart sequences after
playback stops. Pause is exercised separately with room before the final frame;
Previous, Next and the end boundary remain checked in both themes. Production
timer behavior is unchanged. No test is skipped or retried. Hosted Intel Mac
confirmation still requires the next branch CI run.

A local Linux/offscreen pass does not establish Cocoa event/render readiness.
The previous static-only branch pipeline left native presentation and packaging
failures undiscovered until tags. The new reusable
[desktop preflight](../../.github/workflows/desktop-preflight.yml) runs the same
QML suite and packaging tests on the relevant native hosts for master/PR. Reports
remain downloadable; failures block Required checks. No assertions are skipped
or automatically retried, and release native/lifecycle gates are unchanged.

Push the implementation branch first and wait for its Required checks before
creating a release tag. The combined tag-push helper still validates locally and
pushes master/tag atomically; it does not wait for a separate branch CI run. A
release bump from an already-published clean HEAD uses explicit `--force` under
the existing release rules; this never force-pushes Git history.

Rendering tests share `apps/qt/tests/helpers/RenderTestCase.qml`. It waits for
window layout, requests Canvas painting where supported, and invokes
[QQuickWindow::update()](https://doc.qt.io/qt-6/qquickwindow.html#update) before
waiting for the new frame. Static windows therefore have a defined render request
even when the theme or dimensions did not change. Pixel assertions still use
actual rendered images. Input-only tests wait for hit geometry and assert real
mouse-click signals; render completion is not a substitute for a signal check.

The shared regression verifies consecutive renders of an unchanged scene. Native
macOS confirmation of these changes remains pending the next branch CI run.


In [the v0.3.0 Apple Silicon job](https://github.com/PyPNMApps/PNM-Viewer-Toolkit/actions/runs/42348046251/job/128331202787),
120 QML checks passed and the RxMER playback epoch-leaf test failed while waiting
for rendering, before its click/signal assertion. The test now ensures the
virtualized target row is instantiated, visible and laid out, then clicks it and
asserts the exact MAC/group/frame signal. Both themes exercise that path. This
avoids depending on an additional frame from an already static Cocoa window;
it does not skip the interaction or retry failed tests. Hosted macOS confirmation
requires a subsequent tag.

v0.2.6's Intel Mac QML run reported profile index 1 after the modulation test
clicked index 0. That test used a fixed 50 ms delay after replacing the model.
Profile interaction tests now wait for both GridLayout and Flow polish and a
rendered button before sending clicks, assert non-overlapping geometry, and
verify the requested index after every toggle. This addresses a possible layout
race without retrying tests or weakening selection assertions; native Mac
confirmation is still required on the next tag.
A focused regression replaces one-, three- and two-profile models and clicks
every profile on and off, checking the exact routed index after each event.

Native Qt checks run QML before native compilation and preserve explicit text,
JUnit XML and process logs under `local/qt-test-results/`. CI uploads those files
as `qml-tests-<runner>` artifacts even when the check fails. They are retained
for 3 days. See [isolated checks](qt.md#qml-reports-and-isolated-checks).

In [the v0.1.4 Windows job](https://github.com/PyPNMApps/PNM-Viewer-Toolkit/actions/runs/41926580364/job/126914502859),
workspace tests, the CLI build/smoke, Qt Rust tests, Clippy and native build all
passed. `qmltestrunner` then exited with status 1 without visible assertions.
That log establishes the failing stage, not the underlying test/startup cause.
Explicit reports address the missing diagnostic evidence; a new Windows run is
required to identify and resolve the original failure. Re-running the old tag
will not include the new reporting behavior.

## Caching and runtime

The [native cache recovery report](release-validation/intel-cache/README.md)
supersedes the historical Homebrew setup below and the original provisioning
description in the toolchain review. On Linux and both Macs, CI probes an
existing ccache with C and C++ or checks a bounded, digest-pinned prebuilt
[ccache release](https://github.com/ccache/ccache/releases/tag/v4.14.4).
Only a successful probe permits cache restore. Only successful initialization
after restore enables compiler wrappers, cache export and statistics.
Setup failure leaves ordinary compilers selected. Windows keeps MSVC.
Mandatory compilation, validation and package failures still stop the job.

For non-publication qualification, manually run CI with both
`run_native_checks` and `package_release` enabled. Wait for that run to finish
before dispatching the same revision with `disable_ccache` enabled too.
Inspect the selected paths in the logs. Runs on the same ref cancel earlier
CI runs. These inputs neither create a tag nor invoke the publication workflow.

Linux native jobs install LLVM's `lld` linker, which the pinned Qt build helper
selects automatically when available. This addresses its missing-linker warning
on Ubuntu 26.04 without overriding the system linker or relaxing build checks.

The cache-export unit test captures and asserts its deliberately generated
warning instead of sending a synthetic annotation to GitHub. Real export
failures still warn and keep optional cache artifacts out of uploads.

Warnings observed in v0.2.2 that need separate follow-up:

- The combined CodeQL upload emitted a column-kind mismatch through v0.8.7.
  Separate language uploads remove that merge step. Before accepting the next
  release, check the three processed reports against their exact tag.
- `ilammy/msvc-dev-cmd@v1` still declares Node 20. Its latest published release,
  v1.13.0, has no Node 24 replacement as of this investigation. The forced Node
  24 execution passed; upgrading first-party cache/artifact actions does not
  change this third-party action's metadata.
- Qt macOS deployment includes database plugins with private-API warnings and
  missing external database-client libraries. The viewer lifecycle passes, but
  these plugin messages require a focused deployment review. Do not suppress
  warnings or remove required platform/dialog plugins to make logs look clean.

Native validation and package builds cache the pinned Qt SDK under `local/qt`.
Keys include the runner label, architecture and an SDK-content fingerprint
exported by `python scripts/qt-sdk.py cache-key`. The fingerprint covers pinned
Qt/aqt versions, host layout and requested archives. Setup and cache identity
share the archive list, so unrelated presentation/test-helper changes do not
force another SDK download. Setup still checks the SDK version and presentation-test executable on
cache hits; a hit never skips the build or tests. The Python installer virtual
environment is not cached.

Both native and manual troubleshooting workflows invoke Qt setup with
`--download-attempts 3`. Only recognized transient archive network failures are
retried, after 10 and then 20 seconds. Each retry repeats the complete pinned
archive request even after partial extraction. Installer diagnostics remain in
the job log; exhausting retries preserves failure. Invalid SDKs, checksum or
configuration errors, tests, builds and installer lifecycle checks are not
retried. Local setup defaults to one attempt. This cannot guarantee recovery
from a persistently unavailable Qt mirror.

Cache and artifact actions use Node 24 releases (`actions/cache@v5` and
`actions/upload-artifact@v6`), following
[GitHub's Node 20 migration guidance](https://github.blog/changelog/2025-09-19-deprecation-of-node-20-on-github-actions-runners/).

Installed GUI smoke subprocesses set `QT_FORCE_STDERR_LOGGING=1`, so Windows
GUI-subsystem applications send Qt diagnostics and the required render marker
to the captured stderr pipe. This is test-only; normal desktop launches keep
their usual logging. A zero exit status without `UI_SMOKE_OK` still fails.

Desktop packages include the nine approved sanitized example captures. Installed
smoke checks hash them against the source fixtures and use those installed bytes
for all GUI/CLI exports; they also check the initial native Open folder.
Windows lifecycle tests opt out of the desktop shortcut on baseline install,
opt in during upgrade, verify the executable's icon resource and remove the
shortcut at uninstall. Mac tests require the ICNS referenced by Info.plist.
Interactive wizard checkbox/navigation and Explorer/Finder appearance still
require a native desktop review after a successful hosted package run.

[Swatinem/rust-cache](https://github.com/Swatinem/rust-cache) caches Cargo downloads
and compiled dependencies for both workspaces. The additional key isolates
runner image labels and Qt setup revisions; the action also keys by Rust host,
compiler and Cargo manifests/lockfiles. Workspace application crates remain
subject to normal Cargo rebuilds, and installed tools under Cargo's bin directory
are excluded. Validation and packaging use separate Rust cache scopes so packaging can save
its own release-profile dependencies instead of competing with an immutable
validation cache. The Qt SDK cache is shared. Release binaries and all tests
still run for the current commit.

Cold runs and cache evictions still require full downloads/builds. CodeQL remains
before the matrix. No fixed runtime is promised: GitHub runner queue time and
macOS availability are outside this repository's control. Full-mode Required checks continue to reject native failures, skips and
cancellations; lean branch mode follows the explicit scope above.

The [v0.1.1 run](https://github.com/PyPNMApps/PNM-Viewer-Toolkit/actions/runs/41914986990)
failed because its macOS ARM desktop job never acquired a hosted runner. GitHub
reported capacity constraints. The completed matrix jobs passed. The Intel macOS
Qt job spent 4m10s in SDK setup and 16m29s in checks; CodeQL took 4m34s before the
matrix. Those are observed uncached timings, not estimates for future runs.
Re-running failed jobs on that old tag can recover from transient runner
capacity, but it does not pick up workflow changes committed later. Do not move
an existing release tag to apply these optimizations.

## Tags

### Partial releases after a platform failure

Successful native jobs finish and retain their packages even when another OS
fails. Ubuntu's three installer lifecycle jobs run directly after its baseline
native job succeeds, independently of other platforms. The package-discovery job
runs after validation regardless of its result. Publication reads each same-run
Ubuntu native and lifecycle job result; it never treats the presence of a DEB
artifact as proof of successful installation.

Publication selects only same-run packages whose native jobs passed. Linux also
requires native checks and installed lifecycle checks on both Ubuntu
versions. Global identity, CodeQL and code checks remain mandatory. Failed,
canceled, missing or ambiguous platform evidence excludes that platform.
No passing targets means no release. Package hashes, sizes, uploaded metadata
and re-downloaded bytes are verified for every included target.

If anything failed, successful installers appear in a clearly labeled **Partial
release — CI failed** prerelease. Its page lists unavailable platforms. CI stays
red, the partial release is not marked latest, and stable in-app update checks
do not offer it. Downloads remain available manually on Releases. Published
assets are immutable, so a subsequent fix uses a new tag. All-pass runs still
publish a complete stable development release. Existing tags retain their old
workflow; these changes do not retroactively publish v0.2.6 packages.

[Native releases](../../.github/workflows/release.yml) runs on `v*` pushes and
can be manually dispatched against a selected tag. It requires exact `vMAJOR.MINOR.PATCH` agreement with VERSION and every
manifest/lockfile, plus tag-commit ancestry in `origin/master`. It calls the same
CI workflow on that exact tagged commit, then builds packages on native runners.

The Ubuntu 24.04-built DEBs are downloaded unchanged and installed/tested on
**24.04 and 26.04**. Windows and each macOS architecture test their own
native installers/images. Every test checks package hashes, GUI open/render/JSON
export for all current measurements, CLI operation, manual installation and
removal. Linux also verifies that removing the viewer preserves the CLI package.

After every lifecycle job succeeds, one job assembles the complete
artifact set and attach it to a **draft** GitHub release. It refuses to modify an
already public release. After verifying uploaded metadata and re-downloaded
bytes, it publishes automatically. External signing and notarization are
separate. Failed packages are never published; missing targets block stable
publication. Packages above 75,000,000 bytes block their platform. See
[packaging](../release/packaging.md) and the partial-release policy above.

Publication helper failures print captured GitHub CLI stderr and preserve the
original failure. If only publication fails after every required gate passed,
retry that failed job with its original tested artifacts. Do not rebuild assets
under the same public tag or change an already published release.

## Evidence and badges

README CI and native-release badges show their actual workflow state. Platform badges describe
the required matrix, not passing results. A configured runner is not evidence of
a successful hosted run; inspect the first run after pushing these changes.
The linked run completed native build/test checks on all three Ubuntu versions,
Windows x64 and macOS Intel. Its macOS ARM job never acquired a runner, and
package/lifecycle jobs did not run. This revised matrix and its cache timings
still require validation in a new hosted run.

The local pre-push gate checks versions, tooling, Rust and Linux Qt without
installing dependencies. Native package installation is restricted to disposable
GitHub runners. Local package builds do not install or publish anything.

## Tag build timing investigation

The v0.1.7 Ubuntu run 41949867202 took 19m 34s after starting (queue time is
separate): CodeQL about 5m, the full local gate 8m 23s, packaging 4m 26s,
and installed lifecycle checks 24s. Its Rust restore explicitly reported
`No cache found`; Qt SDK restoration succeeded. Qt test compilation took 3m 24s,
Qt Clippy 3m 01s, GUI build 46s and the release GUI build 3m 47s.

Package workflows now use the same `native` Rust cache namespace as native
checks so compatible default-branch caches are candidates. Preserve runner,
Qt/toolchain/lockfile cache invalidation and all checks. GitHub caches created
under one tag are not available to a different tag; without a compatible master
cache a cold build is expected. No measured speedup is claimed until the next
hosted run. The user-paused native matrix is not re-enabled to warm caches.

Ubuntu lifecycle CI additionally exercises the real elevated Rust installer
using synthetic older control versions, upgrades only the complete desktop DEB,
preserves an independently installed CLI version and refuses same-version reinstallation. This is not historical-binary
upgrade evidence or automated proof of the interactive Polkit prompt.

Cache scope reference: [GitHub cache access restrictions](https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching#restrictions-for-accessing-a-cache).

### Follow-up on v0.1.8

Run 41955696360 job 127011859530 still spent 7m52s in the full gate before
packaging. Sharing the Rust cache namespace alone did not remove the repeated
Qt native compilation cost. The earlier temporary Ubuntu job wrapped C/C++ compilers
with ccache, retaining content/flag/compiler validation and all existing tests.
It caches within the job and restores compatible snapshots when GitHub scope
permits. A final statistics step reports hits/misses even after test failure.
No relaxed ccache correctness settings or disabled tests are used. The running
tag uses its original workflow; this change applies to a subsequent tag.
Measure the next run before claiming a speedup.

### Cross-tag reuse of native build outputs

The v0.1.9 run 41958820691 again enters a multi-minute native check phase.
The previous ccache change helps within a job, but actions/cache cannot restore
the successful v0.1.8 tag's outputs into v0.1.9. Merely changing keys does not
remove that ref isolation. We preserve tag-only execution and the existing
CodeQL/test/package/lifecycle/publication gates.

The earlier temporary Ubuntu job also retained a separate 14-day **native build cache
artifact**, not a public release asset. It selects only successful push runs of
the exact Ubuntu workflow whose stable tag commit is an ancestor of the current
validated commit. Artifact names include a fingerprint of runner image/ABI,
Rust compiler, C++ compiler and pinned Qt setup. PR/branch runs, expired artifacts,
incompatible fingerprints and non-ancestor commits cannot supply the cache.

`scripts/ci/native_cache.py` safely restores Cargo output trees and ccache data,
preserving executable modes and relative CXX-Qt header links. Archives have
entry/size/path/link restrictions and are staged before replacing build output.
Workspace application/test binaries and incremental state are excluded.
No credentials, user captures, package assets or test results are reused. Cargo
and ccache still validate source/configuration; every check and installed-package
test runs again, and public packages are rebuilt for the current version.

The first tag containing this mechanism seeds the artifact. Subsequent compatible
tags can reuse it; old workflows and the currently running tag cannot acquire
new cache steps retroactively. Do not promise a measured reduction before the
next compatible warm run. Compiler cache statistics are reset after restoration
so the reported hits/misses describe that run rather than prior releases.

Actual v0.1.9 timings: full gate **8m38s**, packaging **4m42s**, total workflow
**20m46s**. Ccache reported **56 hits / 793 calls (7.06%)**; Rust restoration
reported `No cache found`. These results confirm the previous changes did not
provide the requested reduction. The new artifact mechanism targets reuse of
complete native dependency outputs, not just repeated C++ calls inside one job.
Oversized/failed optional cache exports are not uploaded and do not block an
already tested package; no build, test or publication validation is bypassed.

### First native-cache artifact: v0.1.11

[Run 41963123796](https://github.com/PyPNMApps/PNM-Viewer-Toolkit/actions/runs/41963123796)
succeeded and published v0.1.11. Total elapsed time was **17m02s**, compared with
**20m46s** for v0.1.9 (3m44s shorter, about 18%).

| Stage | Elapsed time |
| --- | --- |
| CodeQL job | 4m12s |
| Full workspace/CLI/tooling/Qt checks | 6m29s |
| Packaging | 3m35s |
| Installed-package lifecycle tests | 38s |
| Native cache export and upload | 33s |
| Publication job | 12s |

Rust cache restoration missed, and no earlier native-output artifact existed.
The Qt SDK cache restored successfully. Ccache again reported 56/793 hits
(7.06%). The shorter run therefore does **not** demonstrate a warm native-cache
speedup. Qt test compilation took 2m40s, Qt Clippy 2m27s and the optimized Qt
build 3m00s; compilation remains the main opportunity for savings.

The run successfully retained a native dependency artifact containing 9,052
entries: 2,132,184,328 expanded bytes and 748,731,628 artifact download bytes.
The next compatible tag should select run 41963123796 and restore those outputs.
Verify the selected source, successful restoration, dependency build durations,
all repeated checks, installed-package tests and total time before claiming a
cache benefit. Runner-image/compiler/Qt changes may correctly require a cold
build. Keep all existing validation gates and CodeQL-before-native ordering.

### Mac compiler caching and overlapping installer tests

Before the [Intel setup correction](#caching-and-runtime), both Mac runners used `ccache` for the C/C++ compilation invoked by CXX-Qt,
as Linux did. CI used an available ccache executable or installed it
through Homebrew with automatic formula updates disabled for that invocation.
`CC` and `CXX` wrap the native compilers; content-based compiler validation and
normal flag/source checking remain enabled. No sloppiness settings are used.
The repository-local cache is capped at 512 MB and travels in the existing
bounded, architecture/compiler/image/Qt-matched native dependency artifact.
Restore happens before statistics are reset; the final report measures only
the current run. A first compatible cache must be seeded before cross-tag reuse.
The former hosted prerequisite was removed after the v0.9.0 timeout.

The separate Ubuntu baseline dependency path removes the wait for the slowest
Mac/Windows build before starting DEB lifecycle checks. All checks still execute;
release hashes, budgets, complete/partial rules and publication verification are
unchanged. These revisions apply to future tags. Record native-cache restoration,
ccache hits/misses, Qt checks, release packaging and total elapsed time on the
next compatible run before claiming a speedup. Debug and optimized compilations
remain distinct and cannot be assumed to share every cached object.

The v0.2.7 logs also showed Ubuntu jobs contending for the same Rust cache key.
The rust-cache action uses `shared-key` instead of `key` when both are supplied;
the former fixed value `native` discarded our runner-specific `key`. The shared
key now contains the matrix runner and Qt helper fingerprint, so Ubuntu versions
do not compete for one cache or restore another distribution's compiled targets.
This intentionally starts new action-cache namespaces; compatible cross-tag
native artifacts remain available through their separate provenance checks.

### First release in a new repository

A manual-only historical workflow may return HTTP 404 from GitHub's workflow-run
API until it is registered by a run. Native dependency-cache selection treats
that missing workflow as an empty source and continues with a cold build. It
still searches other configured workflows and retains ancestor, fingerprint and
artifact validation. Permission and server errors still fail the lookup; no
build, test or installed-package checks are skipped. RAVEN v0.3.7 exposed this
case after moving to the new repository.

### Windows shortcut maintenance

The v0.3.7 Windows lifecycle run exposed a desktop shortcut left after removal.
The desktop component was transitive: repair/removal re-evaluated the temporary
`CREATE_DESKTOP_SHORTCUT` option when it was absent. Keep this optional component
non-transitive so Windows Installer preserves the initial selected state through
repair and removes its registered resources on uninstall. Native tests repair
without re-supplying the checkbox property, then check both shortcuts and product
registration after removal. Failures list the remaining paths/products.
See [Microsoft's transitive component guidance](https://learn.microsoft.com/en-us/windows/win32/msi/using-transitive-components).

## Release timing investigation — 2026-11-17

[Run 44101213334](https://github.com/PyPNMApps/raven/actions/runs/44101213334)
showed the following completed step durations during investigation:

| Step | Measured time |
| --- | --- |
| CodeQL job | 4 min 55 s |
| Code checks job | 48 s |
| Ubuntu 22.04 Qt check | 7 min 7 s |
| Windows Qt check | 11 min 35 s |
| Apple Silicon Qt check | 9 min 38 s |
| Apple Silicon release packaging | 8 min 11 s |
| Ubuntu cache export, discarded after exceeding archive budget | 1 min 2 s |

Native jobs previously waited for both global checks. Starting them after code
checks overlaps about four minutes of that run's CodeQL wait; this is a scheduling
opportunity, not a measured new-run speedup. The Intel Mac was still in its Qt
check when these measurements were collected. Queue time and platform speed vary.

Native CI now sets `CARGO_PROFILE_DEV_DEBUG=0`, `CARGO_PROFILE_TEST_DEBUG=0` and
`CARGO_INCREMENTAL=0`. This removes compiler debug symbols and incremental state
from CI outputs; test cases, optimization levels, debug assertions and overflow
checks remain unchanged. Release optimization and installer stripping are unchanged.
Local development retains its normal debugging settings. Dependency artifact
fingerprints include these profile settings so incompatible outputs are not reused.
The 1.5 GB compressed and 6 GB expanded cache limits remain enforced.

The first revised run may be cold because compiler-profile and cache keys change.
A later compatible tag must demonstrate successful export/restoration and timings
before claiming a cache speedup or a fixed total release duration. All native
Rust/QML tests, warnings-as-errors, package budgets, byte verification, and installed
lifecycle checks remain required. No public release or security gate is bypassed.


## Actions artifact storage retention

Keep transient Actions uploads short-lived. Native release and temporary Ubuntu
package artifacts expire after **1 day**; QML reports, installer diagnostics,
preflight reports and DEB lifecycle logs after **3 days**. Reusable native
dependency artifacts expire after **7 days** to preserve reuse between tags.
These settings affect new uploads after the workflow changes are pushed.

Published GitHub Release installers are separate from Actions artifacts and
remain available when transient artifacts expire. Download or publish packages
promptly; rerunning only a downstream job after its input artifact expires
requires a fresh full workflow run. These retention settings do not change
GitHub Actions dependency-cache policies.

Deleting existing artifacts reduces current stored bytes and future accrual;
it does not erase storage usage already accrued during the billing cycle.
GitHub may take 6–12 hours to refresh its storage meter. See
[GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions).

## Repeated Qt builds and transient DMG failures — 2026-11-19

The [v0.4.2 run](https://github.com/PyPNMApps/raven/actions/runs/44647046169)
took **21m56s**. Its Windows Qt check took **6m08s**, optimized packaging
**6m32s**, and installed lifecycle checks **1m42s**. Intel Mac Qt checks took
**5m08s** and packaging **5m42s**; Ubuntu baseline Qt checks took **6m09s**
and packaging **5m57s**. CodeQL took **5m22s** and overlapped native jobs.
Apple Silicon failed during DMG creation with `hdiutil: create failed - Resource busy`.

A local Cargo fingerprint investigation found an empty `rerun-if-changed`
directive emitted through the pinned Qt resource helper. Cargo interpreted it
as the Qt crate directory and repeatedly invalidated the build when generated
outputs changed. `build.rs` now compiles the same branding resource with the
same pinned helper, filters empty resource-list entries, tracks the actual
resource inputs and links its initializer directly before QML startup.
No source monitoring, QML compilation, test, Clippy or release gate is removed.

An unchanged local build previously took **74s**; the corresponding fixed warm
build completed in **0.19s**. This measures one avoidable local rebuild, not
an end-to-end hosted release speedup. `qt-sdk.py check` now requires a second,
offline Cargo build to report a fresh desktop artifact, using structured Cargo
output instead of a timing threshold. Native CI runs this check on every OS.
The existing dependency-artifact fingerprints include this helper and therefore
change for the first revised run; that run may need cold dependency compilation.

DMG creation retries only the observed transient busy diagnostic, at most three
times with 2s/4s waits and a fresh temporary image per attempt. Existing output
and staged/signed application bytes are preserved. Permanent failures, exhausted
retries and missing/empty output images still fail packaging. The active v0.5.0
workflow predates these local fixes; hosted savings and macOS retry behavior
require evidence from a subsequent release.

The subsequent unchanged full local Qt check completed in **14.94s**, retaining
204 QML tests, six adapter tests, Clippy, the desktop build and the fresh-artifact
probe. Test/Clippy/build Cargo stages each completed in about 0.2s. This is warm
local evidence; it does not measure the current hosted tag, which predates the fix.

### Avoid tag-isolated cache uploads

The v0.5.0 Intel Mac completed its installer lifecycle checks before spending
**3m44s** saving tag-isolated Qt SDK and Rust Actions caches (about **1.98 GB**). Actions caches
created under one tag cannot be restored by another tag; the existing ancestor
artifact mechanism is the supported cross-tag native-output reuse path.

Native tag jobs now restore Actions Rust/Qt caches without saving tag-isolated
copies. Non-tag native runs still save reusable caches, and the default-branch
Mac preflight continues to seed SDK caches. SDK cache restoration and setup, all
validation gates, and the validated native dependency artifact exports remain.
This removes redundant post-job uploads from the release critical path without
changing tests or public assets. The v0.5.0 run completed successfully in **33m41s**, including publication. It
predates these changes; measure the next compatible hosted run before claiming
an end-to-end improvement. All six native jobs and installed lifecycle checks
passed. Apple Silicon packaging took 14m19s, including a 9m17s optimized GUI
compile; SDK deployment and DMG creation account for most of the remainder.


## Python quality and installed-wheel checks

The [Python QA guide](python-qa.md) records the baseline, exact source scope,
pins, required Ruff/mypy commands and Ubuntu wheel integration. These checks use
the same focused owner as full local validation. Documentation-only routing,
CodeQL and existing Rust/Qt/native/release checks remain required as before.
Static analysis is distinct from installed imports and Rust/CLI parity; failed or
missing tools cannot report success. Full native runs build the wheel once on
the designated Ubuntu 24.04 job rather than repeating the quality-job build.
