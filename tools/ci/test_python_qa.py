#!/usr/bin/env python3
#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Python QA routing, real failed child diagnostics and installed-wheel boundaries."""
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Callable, Sequence
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tools.validation import check as gate
from tools.validation import python_package, python_qa
from tools.validation.changes import classify
from tools.validation.execution import CargoStageResult, run_stage

ROOT = Path(__file__).resolve().parents[2]


class PythonQaTests(unittest.TestCase):
    """Inject failures into real subprocesses without requiring tools for docs tests."""

    def setUp(self) -> None:
        """Own a disposable Git baseline, independent of caller push state."""
        area = tempfile.TemporaryDirectory()
        self.addCleanup(area.cleanup)
        self.root = Path(area.name)
        self.git('init', '--initial-branch=master')
        self.git('config', 'user.name', 'QA fixture')
        self.git('config', 'user.email', 'qa@example.invalid')
        (self.root / '.gitignore').write_text('local/\n')
        (self.root / 'README.md').write_text('# QA fixture\n')
        requirements = self.root / python_qa.REQUIREMENTS
        requirements.parent.mkdir(parents=True)
        requirements.write_bytes((ROOT / python_qa.REQUIREMENTS).read_bytes())
        self.git('add', '.')
        self.git('commit', '-m', 'Fixture')
        self.git('update-ref', 'refs/remotes/origin/master', self.git('rev-parse', 'HEAD').strip())
        (self.root / 'example.py').write_text('"""Changed Python source."""\n')
        environment = patch.dict(os.environ, RAVEN_VALIDATION_BASE_REF='', GITHUB_REF_TYPE='branch')
        environment.start()
        self.addCleanup(environment.stop)

    def git(self, *arguments: str) -> str:
        """Run fixture Git with isolated configuration; never contact a remote."""
        return subprocess.check_output(
            ['git', '-C', str(self.root), *arguments], text=True, stderr=subprocess.PIPE,
            env=dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1'),
        )

    def invoke_gate(self, action: Callable[[Path, dict[str, str]], None]) -> int:
        """Exercise actual summary failure handling while isolating unrelated gates."""
        with patch.object(gate, 'ROOT', self.root), patch.object(sys, 'argv', ['check.py']), \
                patch.object(gate, 'run_stage'), patch.object(gate, 'check_documentation', return_value={}), \
                patch.object(gate, 'full', side_effect=action), \
                redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return gate.main()

    def test_failing_linter_and_type_checker_fail_with_diagnostic_evidence(self) -> None:
        """A real nonzero child must retain logs and prevent a successful summary."""
        for failed_tool in ('Python Ruff', 'Python mypy'):
            with self.subTest(tool=failed_tool):
                def injected_stage(
                    label: str, command: Sequence[str], root: Path, environment: dict[str, str],
                ) -> CargoStageResult:
                    # Inject an actual failed child at the configured tool boundary.
                    # This tests propagation, not the external linter implementation.
                    program = 'print("fixture diagnostic");raise SystemExit(23)'
                    if label != failed_tool:
                        program = 'print("fixture preceding tool completed")'
                    return run_stage(label, [sys.executable, '-c', program], root, environment)
                with patch.object(python_qa, 'check_tools'), \
                        patch.object(python_qa, 'run_stage', side_effect=injected_stage):
                    self.assertEqual(self.invoke_gate(python_qa.run_static), 1)
                report = max((self.root / 'local/validation').glob('run-*'), key=lambda path: path.stat().st_mtime_ns)
                self.assertEqual(json.loads((report / 'summary.json').read_text())['status'], 'failed')
                stem = failed_tool.lower().replace(' ', '-')
                self.assertIn('fixture diagnostic', (report / (stem + '.log')).read_text())
                self.assertEqual(json.loads((report / (stem + '.json')).read_text())['exit_code'], 23)

    def test_missing_mandatory_interpreter_fails_not_falls_back(self) -> None:
        """A fresh checkout without QA setup cannot claim a passing full gate."""
        self.assertEqual(self.invoke_gate(python_qa.run_static), 1)
        report = next((self.root / 'local/validation').glob('run-*'))
        self.assertEqual(json.loads((report / 'summary.json').read_text())['status'], 'failed')
        self.assertNotEqual(json.loads((report / 'python-qa-toolchain.json').read_text())['exit_code'], 0)

    def test_missing_package_and_wrong_version_fail(self) -> None:
        """Installed Python alone is insufficient; enforce the exact configured pins."""
        for requirement in ('raven-missing-qa-fixture==0', 'pip==0.0.0'):
            with self.subTest(requirement=requirement):
                (self.root / python_qa.REQUIREMENTS).write_text(requirement + '\n')
                with patch.object(python_qa, 'interpreter', return_value=Path(sys.executable)), \
                        redirect_stdout(io.StringIO()):
                    with self.assertRaises(subprocess.CalledProcessError):
                        python_qa.check_tools(self.root, dict(os.environ))

    def test_python_only_changes_full_and_documentation_only_docs(self) -> None:
        """Native/API sources cannot pass a reduced docs or Rust-only validation."""
        self.assertEqual(classify(self.root)['route'], 'full')
        (self.root / 'example.py').unlink()
        (self.root / 'README.md').write_text('# Only docs\n')
        self.assertEqual(classify(self.root)['route'], 'docs')
        self.assertEqual(classify(self.root, release=True)['route'], 'full')

    def test_scope_contains_native_stubs_tests_and_validation_owners(self) -> None:
        """Both configured tools receive every enrolled source set, without per-run narrowing."""
        (self.root / 'local').mkdir()
        with patch.object(python_qa, 'check_tools'), patch.object(python_qa, 'run_stage') as stage:
            python_qa.run_static(self.root, {})
        self.assertEqual([call.args[0] for call in stage.call_args_list], ['Python Ruff', 'Python mypy'])
        for call in stage.call_args_list:
            self.assertEqual(tuple(call.args[1][-len(python_qa.SOURCES):]), python_qa.SOURCES)
        self.assertIn('bindings/python/python', python_qa.SOURCES)
        self.assertIn('bindings/python/tests', python_qa.SOURCES)
        self.assertIn('tools/validation', python_qa.SOURCES)

    def test_full_profile_keeps_rust_qt_and_serial_native_checks(self) -> None:
        """Python checks add coverage; Cargo writers finish before Qt work starts."""
        trace: list[str] = []
        def record_stage(
            label: str, command: Sequence[str], root: Path, environment: dict[str, str],
        ) -> CargoStageResult:
            trace.append(label)
            if label == 'CLI JSON smoke':
                Path(command[-1]).write_text('{}')
            return {'stage': label, 'seconds': 0.0, 'rebuilt_units': 0, 'fresh_units': 0, 'exit_code': 0}
        def serial(first: Callable[[], None], second: Callable[[], None]) -> None:
            first()
            second()
        with patch.object(gate, 'run_stage', side_effect=record_stage), \
                patch.object(gate, 'parallel', side_effect=serial), \
                patch.object(sys, 'platform', 'linux'), \
                patch.object(gate, 'run_static', side_effect=lambda *args: trace.append('Python static')), \
                patch.object(gate, 'run_native', side_effect=lambda *args: trace.append('Python native')):
            gate.full(self.root, {})
        for label in ('Workspace formatting', 'Workspace Clippy', 'Workspace Rust tests',
                      'Release CLI build', 'Qt presentation and native', 'Python static', 'Python native'):
            self.assertIn(label, trace)
        self.assertLess(trace.index('Release CLI build'), trace.index('Python native'))
        self.assertEqual(trace.count('Sphinx public API freshness'), 1)
        self.assertLess(trace.index('Python native'), trace.index('Sphinx public API freshness'))
        self.assertLess(trace.index('Sphinx public API freshness'), trace.index('Qt presentation and native'))

    def test_full_gate_propagates_stale_public_reference(self) -> None:
        """Abort the full validation route when the shared Sphinx check exits nonzero."""
        def verify(label: str, command: Sequence[str], root: Path, env: dict[str, str]) -> CargoStageResult:
            if label == 'CLI JSON smoke':
                Path(command[-1]).write_text('{}')
            if label == 'Sphinx public API freshness':
                self.assertEqual(list(command), ['bash', 'scripts/generate-api-docs.sh', '--check'])
                raise subprocess.CalledProcessError(1, command)
            return {'stage': label, 'seconds': 0.0, 'rebuilt_units': 0, 'fresh_units': 0, 'exit_code': 0}

        with patch.object(gate, 'run_stage', side_effect=verify), patch.object(gate, 'run_native'), \
                patch.object(gate, 'parallel', side_effect=lambda tooling, rust: rust()), \
                self.assertRaises(subprocess.CalledProcessError):
            gate.full(self.root, {})

    def test_native_wheel_is_fresh_installed_and_tested_in_isolation(self) -> None:
        """Never use an old wheel or an import from the source tree as acceptance."""
        (self.root / 'local').mkdir()
        commands: list[tuple[str, list[str], dict[str, str]]] = []
        def record(
            label: str, command: Sequence[str], root: Path, environment: dict[str, str],
        ) -> CargoStageResult:
            commands.append((label, list(command), environment.copy()))
            if label == 'Python native wheel':
                Path(command[-1], 'fresh.whl').write_bytes(b'fixture wheel')
            return {'stage': label, 'seconds': 0.0, 'rebuilt_units': 0, 'fresh_units': 0, 'exit_code': 0}
        with patch.object(python_qa, 'check_tools'), patch.object(sys, 'platform', 'linux'), \
                patch.object(python_qa, 'run_stage', side_effect=record), \
                patch.object(python_package, 'run_stage', side_effect=record), \
                patch.object(python_package, 'verify_rust', side_effect=lambda root, env: env), \
                patch.object(python_package, 'audit_wheel'), \
                patch('tools.validation.codec.record_build'), \
                patch('tools.validation.codec.source_identity', return_value='fixed'):
            python_qa.run_native(self.root, {
                'PYTHONPATH': 'untrusted-import-root', 'CARGO_PROFILE_DEV_DEBUG': '1',
                'CARGO_TARGET_DIR': 'custom-output', 'RAVEN_FIXTURE_DIR': 'private-fixtures',
            })
        self.assertEqual([item[0] for item in commands], ['Python native formatting', 'Python native Clippy',
                         'Rust codec parity driver', 'Python native wheel', 'Python install wheel', 'Python installed imports', 'Python native parity tests'])
        by_label = {label: (command, environment) for label, command, environment in commands}
        wheel_command, build_environment = by_label['Python native wheel']
        self.assertEqual(build_environment['CARGO_PROFILE_DEV_DEBUG'], '1')
        self.assertEqual(build_environment['CARGO_PROFILE_TEST_DEBUG'], '0')
        self.assertEqual(build_environment['CARGO_INCREMENTAL'], '0')
        test_environment = by_label['Python native parity tests'][1]
        self.assertEqual(test_environment['RAVEN_TEST_CLI'], str(self.root / 'custom-output/release/pnm-decode'))
        self.assertEqual(test_environment['RAVEN_FIXTURE_DIR'], str(self.root / 'tests/fixtures/synthetic/cmts-upstream-rxmer'))
        self.assertIn('--locked', wheel_command)
        self.assertIn('--no-deps', by_label['Python install wheel'][0])
        for label in ('Python installed imports', 'Python native parity tests'):
            command, environment = by_label[label]
            self.assertIn('-I', command)
            self.assertNotIn('PYTHONPATH', environment)
        self.assertFalse(Path(wheel_command[-1]).exists())

    def test_failed_native_build_cannot_install_old_wheel(self) -> None:
        """A failed native command stops before installation/import/parity claims."""
        (self.root / 'local').mkdir()
        with patch.object(python_qa, 'check_tools'), patch.object(sys, 'platform', 'linux'), \
                patch.object(python_qa, 'run_stage', side_effect=subprocess.CalledProcessError(7, ['maturin'])) as stage, \
                patch('tools.validation.codec.source_identity', return_value='fixed'):
            with self.assertRaises(subprocess.CalledProcessError):
                python_qa.run_native(self.root, {})
        self.assertEqual(stage.call_count, 1)

    def test_unsupported_native_target_is_explicit(self) -> None:
        """Do not present missing Windows/macOS native evidence as a passing build."""
        with patch.object(sys, 'platform', 'win32'):
            with self.assertRaisesRegex(RuntimeError, 'designated Ubuntu'):
                python_qa.run_native(self.root, {})


if __name__ == '__main__':
    unittest.main()
