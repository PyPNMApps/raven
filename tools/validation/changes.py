#!/usr/bin/env python3
#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Classify complete Git input ranges and fingerprint validation inputs."""
import hashlib
import os
import stat
import subprocess
from pathlib import Path
from typing import TypedDict

DOC_FILES = frozenset({
    'README.md', 'docs/README.md', 'development/architecture.md',
    'development/requirements.md', 'development/checklist.md',
    'docs/development/arc-validation.json',
    'docs/development/common-command-validation.json',
    'docs/development/project-environment-validation.json',
    'docs/development/disk-cleanup-validation.json',
    'docs/development/validation-performance-validation.json',
})
DOC_DIRECTORIES = ('docs/development/', 'docs/ui/', 'docs/install/', 'docs/history/')


class ChangeSelection(TypedDict):
    """Verified Git inputs and conservative full/docs route; not test results."""

    head: str
    baseline: str | None
    changed: list[str]
    route: str
    reason: str


def git(root: Path, *arguments: str) -> bytes:
    """Read Git in root without optional index writes or external diff helpers.

    Return raw stdout; propagate Git errors rather than infer a safe baseline.
    """
    return subprocess.check_output(
        ['git', '-C', str(root), '-c', 'core.fsmonitor=false', *arguments],
        env=dict(os.environ, GIT_OPTIONAL_LOCKS='0'), stderr=subprocess.PIPE)


def paths(output: bytes) -> set[str]:
    """Decode NUL-delimited Git paths without losing spaces or newlines."""
    return {os.fsdecode(value) for value in output.split(b'\0') if value}


def documentation_path(name: str) -> bool:
    """Allow only reviewed human documentation and non-runtime receipts.

    Unknown paths, schemas, policy, fixtures, assets and packaged CLI usage
    default to full validation. A Markdown suffix alone never authorizes docs.
    """
    path = Path(name)
    if path.is_absolute() or '..' in path.parts:
        return False
    return name in DOC_FILES or (name.endswith('.md') and name.startswith(DOC_DIRECTORIES))


def classify(root: Path, release: bool = False, base_ref: str | None = None) -> ChangeSelection:
    """Select docs/full using all incoming commits and local working inputs.

    root is a Git checkout; release always selects full. An explicit base_ref
    supports trusted CI event baselines. Missing/nonancestor baselines select
    full. Include staged, unstaged, untracked, renamed and deleted paths.
    Return the resolved head/base, changed paths, route and explanatory reason.
    """
    head = git(root, 'rev-parse', '--verify', 'HEAD').decode().strip()
    branch = git(root, 'branch', '--show-current').decode().strip()
    changed = paths(git(root, 'diff', '--name-only', '--no-renames', '-z'))
    changed.update(paths(git(root, 'diff', '--cached', '--name-only', '--no-renames', '-z')))
    changed.update(paths(git(root, 'ls-files', '--others', '--exclude-standard', '-z')))
    baseline = None
    try:
        reference = base_ref or f'origin/{branch}'
        baseline = git(root, 'rev-parse', '--verify', '--end-of-options', reference + '^{commit}').decode().strip()
        git(root, 'merge-base', '--is-ancestor', baseline, head)
        changed.update(paths(git(root, 'log', '--format=', '--name-only', '--no-renames', '-z', baseline + '..' + head)))
        changed.update(paths(git(root, 'diff', '--name-only', '--no-renames', '-z', baseline)))
    except subprocess.CalledProcessError:
        baseline = None
    route, reason = 'full', 'source, policy, runtime content or unknown input'
    if release:
        reason = 'release validation always requires the full gate'
    elif baseline is None:
        reason = 'missing or nonancestor baseline; full validation required'
    elif not changed:
        reason = 'no changed inputs; standalone checks retain full validation'
    elif all(documentation_path(name) and not (root / name).is_symlink() for name in changed):
        route, reason = 'docs', 'all incoming and working changes are allowlisted documentation'
    return {'head': head, 'baseline': baseline, 'changed': sorted(changed), 'route': route, 'reason': reason}


def snapshot(root: Path) -> str:
    """Hash HEAD/branch/index and actual tracked/untracked working-file bytes.

    Exclude ignored generated output. Hash symlink spellings, not external
    destinations. Reject special inputs and propagate read errors. Return a
    digest used to reject mutation during either validation route.
    """
    digest = hashlib.sha256()
    for arguments in (('rev-parse', 'HEAD'), ('branch', '--show-current'),
                      ('ls-files', '--stage', '-z')):
        digest.update(git(root, *arguments))
        digest.update(b'\0')
    names = paths(git(root, 'ls-files', '-z'))
    names.update(paths(git(root, 'ls-files', '--others', '--exclude-standard', '-z')))
    for name in sorted(names):
        path = root / name
        digest.update(os.fsencode(name) + b'\0')
        try:
            metadata = path.lstat()
        except FileNotFoundError:
            digest.update(b'deleted\0')
            continue
        digest.update(str(metadata.st_mode).encode() + b'\0')
        if stat.S_ISLNK(metadata.st_mode):
            digest.update(os.fsencode(os.readlink(path)))
        elif stat.S_ISREG(metadata.st_mode):
            with path.open('rb') as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                    digest.update(chunk)
        else:
            raise ValueError(f'Unsupported validation input: {name}')
        digest.update(b'\0')
    return digest.hexdigest()
