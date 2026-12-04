#!/usr/bin/env python3
#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Run a disposable, offline old/new API probe without changing either pin.

MERLIN_PROJECT_ROOT selects the already available read-only candidate. Outputs,
the disposable manifest/lock and compilation stay under RAVEN local/ and target/.
No production manifest, source, lockfile or external checkout is written.
"""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import time


def main() -> None:
    """Validate source selection, run the bounded probe and record its outcome."""
    root = Path(__file__).resolve().parents[3]
    candidate = Path(os.environ['MERLIN_PROJECT_ROOT']).resolve()
    old_revision = '096d5a476194d4f2e016863d723b225257bb6037'
    cached = list((root / 'local/cargo/git/checkouts').glob('merlin-*/096d5a4'))
    if len(cached) != 1:
        raise ValueError('Expected the single existing pinned MERLIN cache checkout')
    old = cached[0]

    def git(path: Path, *args: str) -> str:
        return subprocess.check_output(['git', '-C', str(path), *args], text=True).strip()

    if git(old, 'rev-parse', 'HEAD') != old_revision:
        raise ValueError('Cached source differs from the production pin')
    work = root / 'local/merlin-downstream-review'
    work.mkdir(parents=True, exist_ok=True)
    inventory = {}
    for owner in ('crates/merlin', 'crates/ofdm', 'crates/phy-api', 'crates/dsp', 'crates/fec-codec'):
        for file in sorted((candidate / owner).rglob('*')):
            if file.is_file() and file.suffix in ('.rs', '.toml'):
                inventory[str(file.relative_to(candidate))] = hashlib.sha256(file.read_bytes()).hexdigest()
    state = {
        'revision': git(candidate, 'rev-parse', 'HEAD'),
        'branch': git(candidate, 'branch', '--show-current'),
        'origin_master': git(candidate, 'rev-parse', 'origin/master'),
        'dirty': git(candidate, 'status', '--short'),
        'diff_sha256': hashlib.sha256(subprocess.check_output(['git', '-C', str(candidate), 'diff', '--binary', 'HEAD'])).hexdigest(),
        'source_sha256': inventory,
    }
    (work / 'source-before.json').write_text(json.dumps(state, indent=2) + '\n')
    manifest = {
        'old': {'package':'docsis-ofdm-fec', 'path':str(old / 'crates/ofdm'), 'features':['high-level-api']},
        'next': {'package':'merlin', 'path':str(candidate / 'crates/merlin'), 'default-features':False, 'features':['downstream']},
        'pnm': {'path':str(root / 'crates/core')},
        'pnm-fixtures': {'path':str(root / 'tests/fixtures')},
    }
    dependency_lines = []
    for name, fields in manifest.items():
        values = [key + ' = ' + json.dumps(value) for key, value in fields.items()]
        dependency_lines.append(name + ' = { ' + ', '.join(values) + ' }')
    probe = Path(__file__).with_name('probe.rs').resolve()
    (work / 'Cargo.toml').write_text(
        '[package]\nname = "raven-merlin-review-probe"\nversion = "0.0.0"\nedition = "2021"\n'
        '[workspace]\n[[bin]]\nname = "review-probe"\npath = ' + json.dumps(str(probe)) + '\n'
        '[dependencies]\nserde_json = "=1.0.145"\n' + '\n'.join(dependency_lines) + '\n')
    env = dict(os.environ, CARGO_TARGET_DIR=str(root / 'target'),
               CARGO_PROFILE_DEV_DEBUG='0', CARGO_PROFILE_TEST_DEBUG='0', CARGO_INCREMENTAL='0')
    command = [str(root / 'scripts/cargo-local.sh'), 'run', '--offline',
               '--manifest-path', str(work / 'Cargo.toml'), '--bin', 'review-probe']
    start = time.monotonic()
    with (work / 'probe.jsonl').open('w') as output, (work / 'probe.log').open('w') as log:
        result = subprocess.run(command, env=env, stdout=output, stderr=log, timeout=1200, check=False)
    status = git(candidate, 'status', '--short')
    unchanged = status == state['dirty'] and all(
        hashlib.sha256((candidate / name).read_bytes()).hexdigest() == digest
        for name, digest in inventory.items())
    record = {'exit_code':result.returncode, 'elapsed_seconds':round(time.monotonic()-start, 3),
              'candidate_source_unchanged':unchanged, 'command':command}
    (work / 'run.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps(record, indent=2))
    if result.returncode or not unchanged:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
