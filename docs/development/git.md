# Git workflow

The save helper and branch push gate follow the standard project workflow.
Release modes follow OSCAR-UI, adapted to this repository's VERSION and full
validation gate. Helpers resolve this checkout from their own location,
independently of the caller's working directory.

## Inspect changes

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
git status --short &&
git diff --stat &&
git diff &&
git diff --cached
```

The save and push gates automatically use `local/python-qa` when it exists.
You can run them from your regular terminal without activating the environment.
On a fresh checkout they use the supported CPython on `PATH`. If a local QA
environment is incomplete or uses a retired Python, recreate it using the
[Python QA setup instructions](python-qa.md).

Also inspect all untracked files before saving. `git-save.sh` stages all
non-ignored changes, including untracked files.

## Review project-local output

When adding or changing a tool, identify what it writes and from which working
directories it can run. Check cache, build, coverage, test, temporary, benchmark,
diagnostic and development-environment output. Record the producing command,
actual paths and purpose in the implementation review. Prefer the existing
`local/` workspace for RAVEN-owned scratch files.

Check whether a tracked `.gitignore` already covers the output. Add the
narrowest directory rule that covers the observed locations.

| Tracked rule | Reason for its scope |
| --- | --- |
| `/build/` | The root build output is generated. The nested `crates/core/build/` holds Rust source. |
| `.ruff_cache/`, `.mypy_cache/` | Standalone lint or type checks can create these cache directories at the root or in a package. |
| `**/local/mypy-cache/` | The configured type-checker cache is relative to its working directory. This also covers runs from `bindings/python/` while keeping other nested `local/` contents visible. |

Run these checks from the checkout root to inspect the rule source, the index
and representative inputs.

```bash
git check-ignore -v --no-index -- build/example.o .ruff_cache/CACHEDIR.TAG \
    bindings/python/.ruff_cache/CACHEDIR.TAG bindings/python/local/mypy-cache/CACHEDIR.TAG
git ls-files -- build/ ':(glob)**/.ruff_cache/**' ':(glob)**/.mypy_cache/**' \
    ':(glob)**/local/mypy-cache/**'
git check-ignore -v --no-index -- crates/core/build/qam_boundaries.rs \
    tests/fixtures/codec/latency.bin bindings/python/pyproject.toml
```

For generated paths, verify that the reported positive rule comes from a
version-controlled `.gitignore`. An exclusion supplied only by the tool, a
global Git setting or `.git/info/exclude` leaves fresh checkouts unprotected.
The index query above should be empty. For the three legitimate inputs the
last command should print nothing and exit 1. A verbose match beginning with
`!` identifies an explicit inclusion, as used for RAVEN's canonical ARC.
When adopting this procedure elsewhere, select actual generated and legitimate
paths from that checkout.

If an output is already tracked, review its owner, consumers and purpose.
Golden fixtures, source used during a build, and published evidence can be
intentional inputs. Obtain authorization before removing a reviewed file from
the index, and preserve the working copy when appropriate. An ignore rule
affects future additions and leaves the current index intact.

## Save a local commit

Replace the example message with one describing the full change scope.

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
tools/git/git-save.sh --commit-msg "Feature: Add project tooling
- Add standard Git save and push helpers
- Tests: Run Bash syntax and helper checks"
```

The helper requires a message, rejects nested Git metadata under skills, stages
all changes, and creates a local commit. It does not push. No staged changes
is reported as an error. Existing Git author configuration is used unchanged.

## Push a branch

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
tools/git/git-push.sh
```

The push helper requires a clean working tree, main or master, and an existing
origin remote. It checks the remote branch and fetches it if present, rejects a
local branch behind or diverged from origin, and pushes with upstream tracking.
An exact clean remote/HEAD match returns immediately without a push or builds.
Otherwise it runs `scripts/check-before-push.sh`. Its automatic documentation
route checks ARC/history/evidence, fixture hygiene, changed Markdown links and
Bash examples without compiling the application. Classification covers the full
incoming range and working inputs; source, policy, packaged/runtime content,
unknown paths or unverifiable baselines select full validation.

The full route retains Rust formatting, Clippy,
locked workspace tests, release-helper and push-gate tests, mocked installer
tests on Linux, Bash/ShellCheck, a release CLI build/JSON smoke test, and Qt
adapter/build/QML checks.
Required missing tools or any failed check stop the push; there is no skip flag.

Both routes retain `scripts/sw-qa-hygiene.sh`. It checks the approved MAC
namespace in example captures, demo/archive members and linked JSON/hex outputs.
Run it independently before sharing data; see the [hygiene guide](../../tools/security/README.md)
for standalone sanitizing commands and multi-modem alias assignment.
It uses the local Rust toolchain when installed, otherwise standard Cargo.

The helper verifies branch, HEAD and the clean working tree again after checks,
then pushes the exact tested commit. It can create a missing remote branch and
never force-pushes or creates commits. A remote lookup failure stops immediately.

Run the automatically selected checks without pushing:

```bash
bash scripts/check-before-push.sh
```

Use `bash scripts/check-before-push.sh --release` to require the full route
without creating a version, commit, tag or push. The release transaction passes
this flag automatically, even for a documentation-only release.

Stage timings and actual fresh/rebuilt Cargo artifact counts appear in the log.
Ignored `local/validation/run-*/` directories retain per-stage logs/JSON and the
selected route/input digest. Independent Python/shell checks can overlap the
single Cargo lane; GUI rendering follows after workers join. Every failure is
fatal and changed inputs invalidate either route.

These checks validate the current host. The GitHub workflows cover native
Windows/Linux/macOS tests and builds. Direct `git push` can bypass this helper;
to enforce checks for everyone, configure GitHub rules for main/master requiring
pull requests and the CI checks before merging. Those server-side rules have not
been configured by this change.

## Bump, tag and push a release

Commit development work first, then use a combined release mode from clean master:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
./tools/git/git-push.sh --tag-patch
```

Also available: `--tag-minor`, `--tag-major`, and release previews with `--dry-run`.
The helper bumps VERSION and Cargo metadata, validates the bumped candidate,
commits only version files, creates an annotated tag, then atomically pushes
master and that tag. It never overwrites tags or force-pushes.
Add `--force` to a bump mode to intentionally create a new version when HEAD is
already published and there are no new development changes. This still requires
a clean checkout and runs all checks; it is not a Git force-push option.

Use `--tag vMAJOR.MINOR.PATCH` to validate/push an existing matching tag at HEAD,
including retries after upload failure without another version bump. No release
mode publishes a public GitHub release directly. See [release preparation](releasing.md)
for first-tag instructions, candidate failures, no-op behavior and recovery.

## Help

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
tools/git/git-save.sh --help &&
tools/git/git-push.sh --help
```

For MAJOR.MINOR.PATCH bumps and release tags, see [release workflow](../release/versioning.md).

## Mandatory codec correctness

Save stages all non-ignored changes as before, then validates original ARC and
applicable independent goldens, Rust codec/CLI tests and a freshly built installed
Python codec suite. The exact HEAD/index/working-source fingerprint is checked
after tests and immediately before commit. Failure, missing tools or changed
inputs block the commit; no old success receipt can authorize it. Save runs no
performance or sustained-memory workload.

Proven documentation and unrelated desktop/packaging changes preserve existing
routing. Shared/core/binding/golden/Git/configuration or unknown inputs select
codec checks conservatively. Full codec-related pushes retain every central
check and add bounded optimized sequential Rust/Python performance smoke.
See the [codec design](features/pnm-codec/design.md#git-selection-and-source-identity)
for selection, failure tests and freshness. Detailed measurements, host identity,
accepted baselines and histories remain in ignored `local/benchmarks/pnm-codec/`;
a missing compatible accepted baseline is explicitly **unestablished**.
