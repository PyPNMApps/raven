# Common development commands

[Developer guide](README.md) · [Environment setup](project-environment.md)

After registration, use the root variable rather than a workstation path.

## Open the Qt UI

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
scripts/qt-desktop.sh run
```

This invokes Cargo and can build before launch. See [Qt setup](qt.md).

## Preview and apply guarded disk cleanup

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
python3 -B tools/maintenance/disk_cleanup.py --repo .
```

After reviewing the preview:

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
python3 -B tools/maintenance/disk_cleanup.py --repo . --apply
```

Read [scope, keep paths and limits](disk-cleanup.md) before apply.

## Inspect local changes

```bash
cd "${RAVEN_PROJECT_ROOT:?Load the project environment first}" &&
git status --short --branch
```
