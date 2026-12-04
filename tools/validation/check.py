#!/usr/bin/env python3
#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Required validation entry point; route documentation conservatively."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.validation.changes import classify, snapshot
from tools.validation.documentation import check as check_documentation
from tools.validation.execution import install_termination_handler, parallel, run_stage

SHELL_SCRIPTS = (
    'install.sh', 'scripts/fetch-development-dependencies.sh', 'scripts/install-development.sh',
    'scripts/cargo-local.sh', 'tools/bump-version.sh', 'scripts/install-cli.sh',
    'scripts/check-before-push.sh', 'scripts/sw-qa-hygiene.sh', 'scripts/qt-desktop.sh',
    'scripts/setup-qt.sh', 'tools/git/git-save.sh', 'tools/git/git-push.sh',
)


def full(root, environment):
    """Run every existing local check once, with one Rust/Qt writer lane.

    root/environment select the checkout and copied build settings. Independent
    temporary-fixture Python/shell checks overlap Rust work. QML renders only
    after both lanes join; failures stop and join children before returning.
    """
    cargo = ['cargo']
    if (root / 'local/cargo/bin/cargo').is_file():
        cargo = [str(root / 'scripts/cargo-local.sh')]
    def stage(label, command):
        return run_stage(label, command, root, environment)
    stage('Rust disk guard', [sys.executable, 'tools/maintenance/rust_clean.py', '--if-disk-full'])
    stage('CI tooling tests', [sys.executable, '-m', 'unittest', 'discover', '-s', 'tools/ci', '-p', 'test_*.py'])
    def tooling():
        for label, folder in (('Release helper tests', 'tools/release'), ('Git helper tests', 'tools/git/tests')):
            stage(label, [sys.executable, '-m', 'unittest', 'discover', '-s', folder, '-p', 'test_*.py'])
        if sys.platform.startswith('linux'):
            stage('Installer and SDK tests', [sys.executable, '-m', 'unittest', 'discover', '-s', 'scripts/tests', '-p', 'test_*.py'])
        for name in SHELL_SCRIPTS:
            stage('Syntax ' + name, ['bash', '-n', name])
        stage('ShellCheck entry points', ['shellcheck', *SHELL_SCRIPTS])
        stage('Version metadata', [sys.executable, 'tools/release/versions.py'])
    def rust():
        stage('Workspace formatting', [*cargo, 'fmt', '--all', '--', '--check'])
        stage('Workspace Clippy', [*cargo, 'clippy', '--workspace', '--all-targets', '--features', 'viewer/merlin-fec', '--locked', '--', '-D', 'warnings'])
        stage('Workspace Rust tests', [*cargo, 'test', '--workspace', '--features', 'viewer/merlin-fec', '--locked'])
        stage('Release CLI build', [*cargo, 'build', '--release', '--locked', '-p', 'pnm-decode'])
        with tempfile.TemporaryDirectory(prefix='raven-cli-smoke-') as temporary:
            for label, arguments in (('CLI version', ['--version']), ('CLI help', ['--help']),
                                     ('CLI JSON smoke', ['tests/fixtures/pypnm/tests/files/rxmer.bin', '--output', str(Path(temporary) / 'rxmer.json')])):
                stage(label, [*cargo, 'run', '--release', '--locked', '--quiet', '-p', 'pnm-decode', '--', *arguments])
            json.loads((Path(temporary) / 'rxmer.json').read_text())
    parallel(tooling, rust)
    stage('Qt presentation and native', ['bash', 'scripts/qt-desktop.sh', 'check'])


def main():
    """Classify or validate local inputs, retaining timed ignored audit reports.

    --release forces full coverage; --classify is a read-only CI classification
    query with an optional immutable event base. No skip/force-success option.
    Return nonzero on any check, changed input or invalid invocation.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--release', action='store_true', help='Require full validation for a release')
    parser.add_argument('--classify', action='store_true', help='Print the read-only route for CI')
    parser.add_argument('--base-ref', help='Immutable CI baseline; classification queries only')
    parser.add_argument('--github-output', action='store_true', help='Write the classified CI route to GITHUB_OUTPUT')
    arguments = parser.parse_args()
    if arguments.github_output and not arguments.classify:
        parser.error('--github-output requires --classify')
    if arguments.base_ref is not None and not arguments.classify:
        parser.error('--base-ref is available only with --classify')
    release = arguments.release or os.environ.get('GITHUB_REF_TYPE') == 'tag'
    started = time.monotonic()
    before = None
    if not arguments.classify:
        # Snapshot before classification so a source edit in that window cannot
        # be accepted as part of a reduced docs route's initial state.
        before = snapshot(ROOT)
    base_ref = arguments.base_ref or os.environ.get('RAVEN_VALIDATION_BASE_REF')
    selection = classify(ROOT, release, base_ref)
    if arguments.classify:
        print(json.dumps(selection))
        if arguments.github_output:
            with Path(os.environ['GITHUB_OUTPUT']).open('a', encoding='utf-8') as stream:
                stream.write('route=' + selection['route'] + '\n')
        return 0
    destination = ROOT / 'local/validation'
    destination.mkdir(parents=True, exist_ok=True)
    directory = Path(tempfile.mkdtemp(prefix='run-', dir=destination))
    environment = os.environ.copy()
    environment['RAVEN_VALIDATION_LOG_DIR'] = str(directory)
    for key, value in (('CARGO_PROFILE_DEV_DEBUG', '0'), ('CARGO_PROFILE_TEST_DEBUG', '0'), ('CARGO_INCREMENTAL', '0')):
        environment.setdefault(key, value)
    selection.update(status='failed', input_sha256=before, cpu_slots=os.cpu_count(),
                     build_environment={key: environment.get(key) for key in
                       ('CARGO_PROFILE_DEV_DEBUG', 'CARGO_PROFILE_TEST_DEBUG', 'CARGO_INCREMENTAL',
                        'RUSTFLAGS', 'CARGO_TARGET_DIR', 'QT_SDK_DIR', 'MACOSX_DEPLOYMENT_TARGET')})
    print(f'Validation route: {selection["route"]}: {selection["reason"]}', flush=True)
    print(f'Validation reports: {directory}', flush=True)
    try:
        run_stage('Original ARC', [sys.executable, 'tools/development/arc.py', '--check-changes'], ROOT, environment)
        run_stage('Fixture hygiene', ['bash', 'scripts/sw-qa-hygiene.sh'], ROOT, environment)
        selection['documentation'] = check_documentation(ROOT, selection['changed'])
        if selection['route'] == 'full':
            full(ROOT, environment)
        if snapshot(ROOT) != before:
            raise RuntimeError('Validation inputs changed; refusing stale validation')
        selection['status'] = 'passed'
        print(f'All local {selection["route"]} pre-push checks passed.', flush=True)
        return 0
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        selection['error'] = str(error)
        print(f'Validation failed: {error}', file=sys.stderr)
        return 1
    finally:
        selection['seconds'] = round(time.monotonic() - started, 3)
        (directory / 'summary.json').write_text(json.dumps(selection, indent=2) + '\n')
        print(f'Validation {selection["status"]}: {selection["seconds"]:.2f}s', flush=True)


if __name__ == '__main__':
    install_termination_handler()
    sys.exit(main())
