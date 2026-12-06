#!/usr/bin/env python3
#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Focused Python checks invoked by the central runner and designated CI jobs."""
import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.validation.execution import install_termination_handler, run_stage

# One explicit scope for both tools; no generated files, copied fixtures or SDKs.
SOURCES = (
    'bindings/python/python', 'bindings/python/tests', 'tools/validation',
    'tools/ci/test_python_qa.py', 'scripts/tests/test_install.py',
)
REQUIREMENTS = 'tools/validation/python-requirements.txt'


def interpreter(root: Path) -> Path:
    """Locate this checkout's isolated QA interpreter; never fall back globally."""
    directory = 'Scripts' if os.name == 'nt' else 'bin'
    binary = 'python.exe' if os.name == 'nt' else 'python'
    return root / 'local/python-qa' / directory / binary


def check_tools(
    root: Path, environment: dict[str, str], *, label: str = 'Python QA toolchain',
) -> None:
    """Fail with retained diagnostics when the venv or a pinned tool is missing.

    Validate all versions before lint/build work. Read pins from the same file
    used by setup; no network, installation or tool-success cache occurs here.
    """
    pins = dict(line.split('==') for line in (root / REQUIREMENTS).read_text().splitlines()
                if line and not line.startswith('#'))
    program = (
        'import importlib.metadata,json,sys; '
        'pins=json.loads(sys.argv[1]); '
        'actual={name:importlib.metadata.version(name) for name in pins}; '
        'print(json.dumps(actual,sort_keys=True)); '
        'sys.exit(0 if actual==pins else "Pinned Python QA tool versions differ; run --setup")'
    )
    run_stage(label, [str(interpreter(root)), '-c', program, json.dumps(pins)], root, environment)


def run_static(root: Path, environment: dict[str, str]) -> None:
    """Run mandatory correctness/doc/export lint and strict Python typing.

    Use one scope/configuration for local and CI. Exceptions propagate through
    the existing timed executor with original per-tool exit codes and logs.
    This does not import or validate a compiled extension.
    """
    check_tools(root, environment)
    python = str(interpreter(root))
    run_stage('Python Ruff', [python, '-m', 'ruff', 'check', '--config', 'pyproject.toml', *SOURCES], root, environment)
    run_stage('Python mypy', [python, '-m', 'mypy', '--config-file', 'pyproject.toml', *SOURCES], root, environment)


def run_native(root: Path, environment: dict[str, str]) -> None:
    """Build/install a fresh wheel and test actual imports, errors and CLI parity.

    The caller owns the sole Cargo lane and must first build the release CLI.
    Supported on Linux/Ubuntu with native CPython headers/linker and local Rust.
    Build only the locked PyO3 workspace, without changing source or global pip.
    Every run uses a new wheel directory; an old wheel cannot satisfy the gate.
    Native/maturin processes use the existing cancellation/process-group owner.
    """
    if not sys.platform.startswith('linux'):
        raise RuntimeError('Python native integration requires the designated Ubuntu environment')
    check_tools(root, environment, label='Python native toolchain')
    native_environment = environment.copy()

    # Match the central/Cargo helper defaults while preserving explicit overrides.
    for setting in ('CARGO_PROFILE_DEV_DEBUG', 'CARGO_PROFILE_TEST_DEBUG', 'CARGO_INCREMENTAL'):
        native_environment.setdefault(setting, '0')
    if (root / 'local/cargo/bin/cargo').is_file():
        native_environment['CARGO_HOME'] = str(root / 'local/cargo')
        native_environment['RUSTUP_HOME'] = str(root / 'local/rustup')
        native_environment['PATH'] = str(root / 'local/cargo/bin') + os.pathsep + environment.get('PATH', '')
    python = str(interpreter(root))
    cargo = 'cargo'
    if (root / 'local/cargo/bin/cargo').is_file():
        cargo = str(root / 'scripts/cargo-local.sh')
    run_stage('Python native formatting', [cargo, 'fmt', '--manifest-path',
              'bindings/python/Cargo.toml', '--', '--check'], root, native_environment)
    run_stage('Python native Clippy', [cargo, 'clippy', '--manifest-path',
              'bindings/python/Cargo.toml', '--all-targets', '--locked', '--', '-D', 'warnings'], root, native_environment)
    with tempfile.TemporaryDirectory(prefix='python-wheels-', dir=root / 'local') as directory:
        run_stage('Python native wheel', [python, '-m', 'maturin', 'build',
                  '--manifest-path', 'bindings/python/Cargo.toml', '--locked', '--interpreter', python,
                  '--out', directory], root, native_environment)
        wheels = list(Path(directory).glob('*.whl'))
        if len(wheels) != 1:
            raise RuntimeError('Expected exactly one freshly built native wheel')
        run_stage('Python install wheel', [python, '-m', 'pip', 'install', '--no-deps',
                  '--force-reinstall', str(wheels[0])], root, native_environment)
    native_environment.pop('PYTHONPATH', None)
    native_environment['PYTHONNOUSERSITE'] = '1'
    target = Path(environment.get('CARGO_TARGET_DIR', str(root / 'target')))
    if not target.is_absolute():
        target = root / target
    native_environment['RAVEN_TEST_CLI'] = str(target / 'release/pnm-decode')

    # Always test the registered tracked fixtures; never inherit a private set.
    native_environment['RAVEN_FIXTURE_DIR'] = str(root / 'tests/fixtures/synthetic/cmts-upstream-rxmer')
    run_stage('Python installed imports', [python, '-I', '-c',
              'import pathlib,raven_pnm,sys; '
              'path=pathlib.Path(raven_pnm.__file__).resolve(); '
              'print(path); '
              'assert path.is_relative_to(pathlib.Path(sys.prefix).resolve()); '
              'assert {"CmtsUsOfdmaRxMer","RxMerSample","ParseFailure","PnmFile","DsOfdmRxMer"}<=set(raven_pnm.__all__); '
              'assert all(hasattr(raven_pnm,name) for name in raven_pnm.__all__)'], root, native_environment)
    run_stage('Python native parity tests', [python, '-I', '-m', 'unittest', 'discover',
              '-s', 'bindings/python/tests', '-v'], root, native_environment)


def main() -> int:
    """Set up local development tools explicitly, or run the focused CI checks.

    Setup alone may download pinned packages into local/python-qa. Normal
    validation never installs missing tools. No command bypasses the main gate.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument('--setup', action='store_true', help='Create/update only the checkout QA venv')
    modes.add_argument('--check-tools', action='store_true', help='Check mandatory pinned tools without installing')
    modes.add_argument('--static', action='store_true', help='Run Ruff and strict mypy')
    modes.add_argument('--native', action='store_true', help='Build/install/test the native wheel after the CLI build')
    arguments = parser.parse_args()
    environment = os.environ.copy()
    if arguments.setup:
        run_stage('Create Python QA venv', [sys.executable, '-m', 'venv', str(ROOT / 'local/python-qa')], ROOT, environment)
        run_stage('Install Python QA tools', [str(interpreter(ROOT)), '-m', 'pip', 'install', '-r', REQUIREMENTS], ROOT, environment)
        check_tools(ROOT, environment)
    elif arguments.check_tools:
        environment.pop('RAVEN_VALIDATION_LOG_DIR', None)
        check_tools(ROOT, environment)
    elif arguments.static:
        run_static(ROOT, environment)
    else:
        run_native(ROOT, environment)
    return 0


if __name__ == '__main__':
    install_termination_handler()
    sys.exit(main())
