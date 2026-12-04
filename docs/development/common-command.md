# Common RAVEN commands

[Developer guide](README.md) · [Environment setup](project-environment.md) ·
[Qt setup](qt.md) · [Git workflow](git.md)

Use these commands in a Bash terminal on the Ubuntu development VM. Each block
is a separate action; run the commands you need.

## Load the checkout environment

Open the RAVEN checkout in VS Code. If it is not registered yet, run
`./install.sh --register-env` from that checkout. This registers its location
without installing dependencies or building.

In a new terminal, load the registered location with
`. "${XDG_CONFIG_HOME:-$HOME/.config}/project-env/raven.sh"`. New Bash sessions
normally load it automatically. Then check the location:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
pwd
```

For first-time toolchain setup, see [development installation](../install/development.md).

## Launch the UI from VS Code in the VM

1. Log into the VM's graphical Ubuntu desktop as your development user.
2. Connect VS Code to that VM with Remote - SSH, open the RAVEN folder and use
   **Terminal → New Terminal** with Bash.
3. Load the checkout environment above, then launch the existing binary:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
env -u DISPLAY -u XAUTHORITY QT_QPA_PLATFORM=xcb \
  ./scripts/qt-desktop.sh --skip-build
```

The window appears on the VM's logged-in desktop. View it through the VM console
or remote desktop. It does not appear inside the VS Code editor.

This command selects the VM desktop by clearing inherited display values for
this one child process. The existing launcher then discovers this user's current
`DISPLAY` and `XAUTHORITY` from the systemd session and configures the Qt SDK
libraries. No fixed display number or changing XWayland authentication filename
is needed. The parent terminal's environment is unchanged.

`--skip-build` runs the last built binary. Source edits require a build first;
if the binary is missing, the launcher reports that a build is required.

### Build and launch the latest source

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
env -u DISPLAY -u XAUTHORITY QT_QPA_PLATFORM=xcb \
  ./scripts/qt-desktop.sh run
```

From a terminal already attached to a working graphical or SSH-forwarded display,
preserve that display by launching normally:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
./scripts/qt-desktop.sh --skip-build
```

### If no window appears

Check only the desktop display and authentication settings:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
systemctl --user show-environment | grep -E '^(DISPLAY|XAUTHORITY)='
```

The filter selects lines such as `DISPLAY=:1` and `XAUTHORITY=/session/path`;
those are examples, not values to copy. If no usable session is available, log
into the VM desktop and retry from its graphical terminal. Display access must
belong to the same user. See [display troubleshooting](qt.md#no-display-connection)
for SSH X11 forwarding and missing-library checks.

## Build and test

Build the Qt development binary without opening a window:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
./scripts/qt-desktop.sh build
```

Run Qt formatting, Rust adapter tests, Clippy, build and QML checks:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
./scripts/qt-desktop.sh check
```

Run workspace Rust checks, including the MERLIN adapter:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
./scripts/cargo-local.sh fmt --all -- --check &&
./scripts/cargo-local.sh clippy --workspace --all-targets \
  --features viewer/merlin-fec --locked -- -D warnings &&
./scripts/cargo-local.sh test --workspace --features viewer/merlin-fec --locked
```

Run the required pre-push checks without committing or pushing:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
bash scripts/check-before-push.sh
```

The gate automatically uses documentation checks for explicitly allowlisted
docs-only changes. Code, policy, runtime/packaged files and unknown inputs use
full validation. To require all checks explicitly without creating a release:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
bash scripts/check-before-push.sh --release
```

Logs show stage timings and rebuilt/cached Cargo units. Detailed reports stay
under ignored `local/validation/run-*/`. An already matching clean remote HEAD
needs no push or build. Release/tag commands always request full validation.

These commands can rebuild caches removed during cleanup. Local checks cover
this host; [native CI](ci.md) validates the other platforms.

## Decode an example capture

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
./scripts/cargo-local.sh run --release --locked -p pnm-decode -- \
  tests/fixtures/pypnm/tests/files/rxmer.bin --output local/rxmer.json
```

Choose a new output filename if that file already exists; exports do not
overwrite existing files. See [CLI usage](../cli/usage.md) for other captures.

## Check disk usage and clean inactive build caches

Inspect the filesystem and development directories after setup/build:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
df -h . &&
du -sh target apps/qt/target local
```

Preview eligible debug caches before removing anything:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
python3 -B tools/maintenance/disk_cleanup.py --repo .
```

Apply after reviewing the preview:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
python3 -B tools/maintenance/disk_cleanup.py --repo . --apply
```

To retain an audit, use an existing ignored `local/` directory and a new report
filename. The timestamp below is UTC; an existing destination is refused:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
python3 -B tools/maintenance/disk_cleanup.py --repo . --apply \
  --report "local/disk-cleanup-$(date -u +%Y%m%dT%H%M%SZ).json"
```

The cleaner rechecks active use, source state, retained binaries and locks.
It skips protected directories and leaves release caches, SDKs, toolchains and
other repositories outside this default scope. After cleanup, future builds
regenerate the removed caches. Read [cleanup scope and limits](disk-cleanup.md)
for explicit keep paths and additional options. Builds separately retain the
existing [automatic 95% disk guard](maintenance.md).

## Review, commit and push

Inspect tracked, staged and untracked work:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
git status --short --branch &&
git diff --stat &&
git diff &&
git diff --cached &&
git ls-files --others --exclude-standard
```

Open and review untracked files too. The save helper stages all non-ignored
changes. Replace this example with your actual changes and validation:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
tools/git/git-save.sh --commit-msg "Documentation: Update common commands
- Document verified development commands
- Link the guide and update ARC traceability
- Tests: Check links and Bash syntax"
```

Push the current clean `main` or `master` branch after all local checks pass:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
tools/git/git-push.sh
```

The push helper runs the applicable required gate unless HEAD is already published. See [Git workflow](git.md) for prerequisites.

## Prepare a release

Commit reviewed work and update the [original ARC](arc.md) first. Release modes
require clean `master`, synchronized version metadata and fresh validation
evidence. Preview the next patch without changing files, building or pushing:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
tools/git/git-push.sh --tag-patch --dry-run
```

When the candidate is ready, bump patch, validate, commit, annotate and push:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
tools/git/git-push.sh --tag-patch
```

Choose `--tag-minor` instead for a minor release. The helper validates the bumped
candidate before pushing; GitHub builds and publishes installers afterward.
An already published unchanged HEAD is a no-op by default.

If validation evidence fingerprints version-bearing files, a bump requires
revalidation of those receipts. A stale-evidence failure retains the candidate
for review: run the affected checks before accepting new fingerprints. Do not
rerun a bump to escape an incomplete candidate. Follow the
[prepared-version and recovery procedure](releasing.md#failure-and-recovery).

To retry a prepared release that already has its matching local annotated tag
at HEAD, use its current VERSION without bumping again:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
tools/git/git-push.sh --tag "v$(cat VERSION)"
```

This mode validates an existing tag; it does not create one or overwrite a
published tag. See [release preparation](releasing.md) for the complete process.
