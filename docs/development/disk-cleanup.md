# Reusable disk cleanup

`tools/maintenance/disk_cleanup.py` is a standalone **Linux, CPython 3.12–3.14, Git**
tool. It has no project imports, third-party Python dependencies, network access
or sibling-checkout requirement. You can copy this one file to another
machine or repository. Run it as your ordinary development user, without sudo.

## Preview and apply

From the checkout root, preview its debug compiler caches:

```bash
python3 tools/maintenance/disk_cleanup.py --repo .
```

Nothing is removed by default. To apply the same discovery policy:

```bash
python3 tools/maintenance/disk_cleanup.py --repo . --apply
```

Apply performs a fresh check rather than trusting an earlier preview. The output
lists eligible paths, safety skips and actual removals. Skips are expected for
active, protected, unmarked or non-ignored locations. A failure stops further
removal and exits nonzero; previously removed caches are not rolled back.

For a wider preview within this checkout and explicitly selected user caches:

```bash
python3 tools/maintenance/disk_cleanup.py \
  --repo . \
  --include-release --editor-caches --user-caches
```

Additional repositories require an explicit `--repo PATH` for each root; none
are selected implicitly. Add `--apply` after reviewing the selection.
`--include-release` discards optimized compiler caches too, so future builds may
take longer. Leave it out to retain them.

## Historical Python environments and custom targets

Environment removal is opt-in. Search only an explicitly named ignored root and
retain current environments with `--keep`:

```bash
python3 tools/maintenance/disk_cleanup.py --repo . \
  --venv-root local \
  --keep local/current-python-environment
```

Only directories with `pyvenv.cfg` are considered. Installed `site-packages`
metadata/resources are disposable within those explicitly selected environments.
Adjacent wheels, logs, plots, fixtures and validation reports remain protected.
Search roots must already exist and be ignored. Rebuilding an environment may
require reinstalling its retained wheel and tools.

Use repeatable `--target-dir` for an additional ignored Cargo target beneath a
named repository, such as a temporary validation target. Targets need an existing
Cargo profile lock and either the Cargo cache marker or an adjacent manifest.
No lock/marker is created by the cleaner. It does not guess custom target paths
from shell environment variables or execute Cargo metadata/build commands.

## Audit reports

To write a new audit file explicitly, use an existing ignored directory:

```bash
python3 tools/maintenance/disk_cleanup.py --repo . --apply \
  --report local/disk-cleanup-audit.json
```

Choose a new report filename on each run: existing files and symlinks are refused.
No directory or report is created implicitly. Preview is read-only unless you
explicitly request a report. A report inside a Git checkout must be ignored.

Reports contain planned allocations, attempted and completed removals, skipped
paths/reasons, repository fingerprints, preserved-file verification and filesystem
free-space changes. An interrupted/failed directory removal is an attempt, never
a successful removal. Free-space changes also reflect concurrent system writes
and hard links; planned bytes are estimates, not guaranteed reclaimed bytes.

## Selection and preservation

- Cargo discovery uses tracked manifests, standard `target/debug` directories
  and optional release profiles. Only `deps`, `build`, `incremental`,
  `.fingerprint` and compiled `examples` subdirectories are candidates.
- Files at each profile root, including executable/shared-library outputs, remain
  in place and are fingerprinted for apply verification. A binary that loads
  runtime files from a cache directory may still need rebuilding: protect that
  directory with `--keep` if it must remain runnable without a rebuild.
- `--editor-caches` considers old VS Code remote servers and downloaded VSIX files.
  Active versions and the newest version in each server layout remain. A custom
  server root is available through `--editor-root`.
- `--user-caches` considers only pip downloads, npm `_cacache` and VS Code C++
  indexing cache. It never wipes the whole user cache directory. Editor/user
  caches inside Git checkouts are refused rather than bypassing source checks.
- Source trees, Git history/index, dirty and untracked working files, nested Git
  metadata, archive/installer/wheel files, recognized captures/specifications and
  report/image/log evidence are protected. Cargo fingerprint JSON and installed
  virtualenv package payloads are the explicit generated-data exceptions. A
  conservative skip can retain harmless build metadata.
- Keep paths protect both their spelling and resolved destination. Internal
  symlinks are unlinked without following their targets; redirected candidate
  directories or parents are refused.

Recognized cache layouts must contain disposable generated output. The tool
cannot infer the significance of every custom filename: use `--keep` for any
additional retained data placed there. It does not clean Rust/Qt SDKs, toolchains,
Cargo source caches, release bundles, Docker, system packages, Downloads or
arbitrary temporary directories.

## Active use and limits

Close builds first. The tool checks visible same-owner process executables,
working directories, open files, mappings and absolute arguments, and acquires
the existing Cargo profile lock only during apply. Unreadable ordinary owner
processes stop cleanup. Two verified system-session cases are recorded separately:
systemd's protected PAM helper and an SSH transport child of a root-owned SSH
monitor. Name alone does not qualify. Other users' privileged activity cannot be
fully inspected without elevation; this tool deliberately does not elevate.

Traversal is bounded to 200,000 entries per candidate/search/fingerprint scope.
Nested filesystems, nested Git metadata and incomplete traversal are refused.
Candidate identities, path redirects, working state and retained-file hashes
are checked again during apply. This reduces accidental interference; it is not
a filesystem transaction or protection against arbitrary concurrent writers.
Any later build/cache download can grow the disk again.

## Ownership and source provenance

This manual tool complements the [automatic Cargo disk guard](maintenance.md).
It does not alter the existing 95% threshold or build-helper cleanup behavior.
The [agent skill](../../skills/disk-cleanup/SKILL.md) uses this local copy; no
other checkout is needed to preview, apply or run its safety tests.

Imported Apache-2.0 development tooling and 33 tests from MERLIN commit
`93b0b953d36f2629266de8b61bff2d48c89ac93c`. Original MERLIN copyright
headers are preserved. The initial import adapted banner spacing and the test
import path; subsequent test isolation changes are recorded below.
This is maintenance tooling, separate from the optional scientific FEC adapter.
The applicable license is already retained in `LICENSES/Apache-2.0.txt`.
No parser, Qt, setup, Cargo manifest or automatic build-cleaner source changed.

Local source provenance and acceptance are recorded below. Detailed working
plans remain in ignored `development/features/disk-cleanup/` and are absent from
fresh clones; this tracked guide and tests remain self-contained.


## Executed validation

On 2026-12-01 as the ordinary Linux development user:

```bash
python3 -B -m unittest discover -s scripts/tests -p 'test_disk*.py' -v
python3 -B tools/maintenance/disk_cleanup.py --repo .
```

All **39 tests passed**: 33 isolated cleanup cases and six existing automatic
Cargo guard tests. Destructive cases use temporary fixtures only. The actual
checkout preview completed with zero candidates, removals or skips. Skill
metadata, all relative discovery links, Python syntax and focused documentation
links pass. The source tool and test ASTs match after the import-path adaptation.
[Exact provenance, source hashes, checks and limitations](disk-cleanup-validation.json).

No Rust/Qt, parser/API, wheel, packaging or hosted suites were run: this change
adds manual development tooling and guidance without changing those consumers.
Existing local/native `scripts/tests` discovery picks up the new suite; its
Linux ordinary-user apply tests skip elsewhere. Windows/macOS apply behavior
is not supported or claimed. No real project cache deletion was performed.

### Hosted-runner process visibility regression

The v0.7.0 Ubuntu 24.04 and 26.04 jobs encountered protected same-owner runner
processes. Refusing cleanup when an ordinary owner process cannot be inspected
is intentional, including during preview. Do not run with sudo or relax this
safety check to accommodate a hosted runner.

The open-file test now enumerates only its own real child under `/proc`, while
still inspecting that child's executable, working directory, descriptors,
mappings and arguments. It keeps the unlinked-executable case. A separate
permission-denial test proves that incomplete inspection stops apply and retains
the candidate bytes. The standalone-copy test uses `--help` to prove that imports
and CLI setup need no repository modules, independently of host permissions;
the existing preview test continues to verify read-only discovery.

On 2026-12-04, all **40 focused tests passed** on the ordinary-user Linux host:
34 manual cleanup cases and six automatic disk-guard cases. Production cleanup
code and the automatic guard remain unchanged. Hosted platform acceptance still
requires the patch release's native jobs.
