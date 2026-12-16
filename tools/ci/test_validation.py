#!/usr/bin/env python3
#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Adversarial validation selection, documentation and process-lifecycle tests."""
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.validation.changes import classify, documentation_path, snapshot
from tools.validation.documentation import check
from tools.validation.execution import parallel, run_stage
from tools.validation import check as gate
from tools.validation import codeql


class ChangeSelectionTests(unittest.TestCase):
    """Real disposable Git histories must not hide application changes."""

    def setUp(self):
        """Create an isolated baseline and tracking ref without a remote/network."""
        # The real push gate exports its fetched commit. That commit belongs to
        # the caller's checkout, not this disposable repository's Git history.
        environment = patch.dict(os.environ, RAVEN_VALIDATION_BASE_REF='')
        environment.start()
        self.addCleanup(environment.stop)
        area = tempfile.TemporaryDirectory()
        self.addCleanup(area.cleanup)
        self.root = Path(area.name)
        self.git('init', '--initial-branch=master')
        self.git('config', 'user.name', 'Validation fixture')
        self.git('config', 'user.email', 'validation@example.invalid')
        self.write('.gitignore', 'local/\n')
        self.write('README.md', '# Original\n')
        self.write('source.rs', 'fn main() {}\n')
        self.commit()
        self.base = self.git('rev-parse', 'HEAD').strip()
        self.git('update-ref', 'refs/remotes/origin/master', self.base)

    def git(self, *arguments):
        """Run fixture-only Git without mutating developer configuration."""
        return subprocess.check_output(['git', '-C', str(self.root), *arguments],
                                       env=dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull,
                                                GIT_CONFIG_NOSYSTEM='1'), stderr=subprocess.PIPE, text=True)

    def write(self, name, text):
        """Write a fixture input and create only fixture parent directories."""
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def commit(self):
        """Commit disposable fixture bytes to establish a real history range."""
        self.git('add', '--all')
        self.git('commit', '-m', 'Fixture input')

    def test_docs_and_untracked_docs_select_docs(self):
        """Include committed and untracked documentation in the selected route."""
        self.write('README.md', '# Changed\n')
        self.commit()
        self.write('docs/development/new.md', '# New\n')
        selected = classify(self.root)
        self.assertEqual(selected['route'], 'docs')
        self.assertEqual(set(selected['changed']), {'README.md', 'docs/development/new.md'})

    def test_full_range_includes_earlier_code_commit(self):
        """The last documentation commit cannot conceal earlier incoming code."""
        self.write('source.rs', 'fn changed() {}\n')
        self.commit()
        self.write('README.md', '# Last docs commit\n')
        self.commit()
        self.assertEqual(classify(self.root)['route'], 'full')

    def test_multiple_documentation_commits_keep_exact_path_spelling(self):
        """Spaces and newlines in names must survive a multi-commit Git range."""
        self.write('docs/development/first file.md', '# First\n')
        self.commit()
        self.write('docs/development/new\nline.md', '# Second\n')
        self.commit()
        selection = classify(self.root)
        self.assertEqual(selection['route'], 'docs')
        self.assertIn('docs/development/new\nline.md', selection['changed'])

    def test_reverted_source_in_range_still_requires_full(self):
        """Inspect incoming history even when later commits restore source bytes."""
        self.write('source.rs', 'fn changed() {}\n')
        self.commit()
        self.write('source.rs', 'fn main() {}\n')
        self.write('README.md', '# Docs\n')
        self.commit()
        self.assertEqual(classify(self.root)['route'], 'full')

    def test_staged_unstaged_and_untracked_source_require_full(self):
        """Working-tree inputs count independently of the committed history."""
        for mode in ('staged', 'unstaged', 'untracked'):
            with self.subTest(mode=mode):
                self.git('reset', '--hard', self.base)
                self.git('clean', '-fd')
                name = 'source.rs'
                if mode == 'untracked':
                    name = 'new.rs'
                self.write(name, 'changed\n')
                if mode == 'staged':
                    self.git('add', name)
                    self.write(name, 'fn main() {}\n')
                self.assertEqual(classify(self.root)['route'], 'full')

    def test_unknown_policy_runtime_and_json_inputs_require_full(self):
        """Extensions cannot classify runtime Markdown, schemas or policy as docs."""
        for name in ('AGENTS.md', 'skills/example/SKILL.md', 'apps/qt/prompt.md',
                     'docs/cli/usage.md', 'docs/reference/schema.json', 'Cargo.toml',
                     'docs/ui/images/test.png', 'unknown.md', '.github/workflows/ci.yml'):
            with self.subTest(name=name):
                self.assertFalse(documentation_path(name))
        self.assertTrue(documentation_path('development/checklist.md'))
        self.assertTrue(documentation_path('docs/development/arc-validation.json'))

    def test_deleted_and_renamed_source_require_full(self):
        """Renaming source into documentation must retain the original input path."""
        self.git('mv', 'source.rs', 'docs.md')
        self.assertEqual(classify(self.root)['route'], 'full')
        self.git('reset', '--hard', self.base)
        (self.root / 'source.rs').unlink()
        self.assertEqual(classify(self.root)['route'], 'full')

    def test_missing_nonancestor_and_release_never_select_docs(self):
        """Only a verified ancestor can enable docs and releases always stay full."""
        self.write('README.md', '# Changed\n')
        self.assertEqual(classify(self.root, release=True)['route'], 'full')
        self.assertEqual(classify(self.root, base_ref='missing')['route'], 'full')
        self.git('checkout', '--orphan', 'other')
        self.commit()
        other = self.git('rev-parse', 'HEAD').strip()
        self.git('checkout', 'master')
        self.assertEqual(classify(self.root, base_ref=other)['route'], 'full')

    def test_symlink_document_is_not_a_docs_input(self):
        """A redirected Markdown input cannot authorize reduced validation."""
        (self.root / 'docs/development').mkdir(parents=True)
        (self.root / 'docs/development/redirect.md').symlink_to(self.root / 'source.rs')
        self.assertEqual(classify(self.root)['route'], 'full')

    def test_snapshot_detects_bytes_index_branch_and_untracked(self):
        """Do not rely solely on clean status, filenames, timestamps or sizes."""
        before = snapshot(self.root)
        old = (self.root / 'README.md').stat()
        self.write('README.md', '# Differnt\n')
        os.utime(self.root / 'README.md', ns=(old.st_atime_ns, old.st_mtime_ns))
        self.assertNotEqual(snapshot(self.root), before)
        self.git('reset', '--hard', self.base)
        self.assertEqual(snapshot(self.root), before)
        self.git('checkout', '-b', 'new-branch')
        self.assertNotEqual(snapshot(self.root), before)
        self.git('checkout', 'master')
        self.write('docs/development/new.md', '# Untracked\n')
        self.assertNotEqual(snapshot(self.root), before)
        unstaged = snapshot(self.root)
        self.git('add', '.')
        self.assertNotEqual(snapshot(self.root), unstaged)

    def test_ignored_generated_reports_do_not_invalidate_inputs(self):
        """Validation's own ignored output must not invalidate a passing run."""
        before = snapshot(self.root)
        self.write('local/report.json', '{}\n')
        self.assertEqual(snapshot(self.root), before)

    def test_document_links_shell_and_deleted_inbound_links(self):
        """Lint examples without executing them and catch dangling old URLs."""
        self.write('docs/development/new.md', '# Target\n')
        self.write('README.md', '[target](docs/development/new.md#target)\n```bash\nprintf ok\n```\n')
        result = check(self.root, ['README.md'])
        self.assertEqual(result, {'local_links': 1, 'bash_examples': 1})
        self.write('README.md', '[missing](missing.md)\n')
        with self.assertRaisesRegex(ValueError, 'broken link'):
            check(self.root, ['README.md'])
        self.write('README.md', '```bash\nif then\n```\n')
        with self.assertRaisesRegex(ValueError, 'README.md: shell example'):
            check(self.root, ['README.md'])
        self.write('README.md', '[target](docs/development/new.md)\n')
        self.commit()
        (self.root / 'docs/development/new.md').unlink()
        with self.assertRaisesRegex(ValueError, 'removed document'):
            check(self.root, ['docs/development/new.md'])

    def test_docs_gate_never_calls_cargo_and_release_always_calls_full(self):
        """The same required entry selects docs automatically, never for a tag."""
        self.write('README.md', '# Changed\n')
        for arguments, ref_type, expected in (([], 'branch', 'docs'), (['--release'], 'branch', 'full'), ([], 'tag', 'full')):
            with self.subTest(arguments=arguments, ref_type=ref_type), patch.object(gate, 'ROOT', self.root), \
                    patch.object(sys, 'argv', ['check.py', *arguments]), \
                    patch.dict(os.environ, GITHUB_REF_TYPE=ref_type), \
                    patch.object(gate, 'run_stage') as stage, \
                    patch.object(gate, 'check_documentation', return_value={}), \
                    patch.object(gate, 'full') as full, redirect_stdout(io.StringIO()):
                self.assertEqual(gate.main(), 0)
                self.assertEqual(full.called, expected == 'full')
                self.assertEqual([call.args[0] for call in stage.call_args_list],
                                 ['Original ARC', 'Resource footprint', 'Fixture hygiene'])

    def test_push_baseline_does_not_leak_into_disposable_git_tests(self):
        """Exercise gate tests under the actual exported push-helper setting."""
        outer_baseline = subprocess.check_output(
            ['git', '-C', str(ROOT), 'rev-parse', 'HEAD'], text=True).strip()
        cases = ('test_docs_gate_never_calls_cargo_and_release_always_calls_full',
                 'test_gate_rejects_changed_source_after_documentation_checks',
                 'test_source_edit_during_classification_cannot_enter_docs_snapshot')
        result = subprocess.run(
            [sys.executable, '-B', '-m', 'unittest',
             *('tools.ci.test_validation.ChangeSelectionTests.' + case for case in cases)],
            cwd=ROOT, text=True, capture_output=True,
            env=dict(os.environ, RAVEN_VALIDATION_BASE_REF=outer_baseline,
                     GITHUB_REF_TYPE='branch'))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_gate_rejects_changed_source_after_documentation_checks(self):
        """A docs route cannot accept a source change made while checks run."""
        self.write('README.md', '# Changed\n')
        def mutate(*arguments):
            self.write('source.rs', 'changed during validation\n')
            return {}
        with patch.object(gate, 'ROOT', self.root), patch.object(sys, 'argv', ['check.py']), \
                patch.dict(os.environ, GITHUB_REF_TYPE='branch'), \
                patch.object(gate, 'run_stage'), patch.object(gate, 'check_documentation', side_effect=mutate), \
                patch.object(gate, 'full') as full, \
                redirect_stdout(io.StringIO()):
            self.assertEqual(gate.main(), 1)
            full.assert_not_called()

    def test_source_edit_during_classification_cannot_enter_docs_snapshot(self):
        """Snapshot before selection, not after an attacker could add source."""
        self.write('README.md', '# Changed\n')
        original = gate.classify
        def mutate_selection(*arguments):
            selected = original(*arguments)
            self.write('source.rs', 'changed in classification window\n')
            return selected
        with patch.object(gate, 'ROOT', self.root), patch.object(sys, 'argv', ['check.py']), \
                patch.dict(os.environ, GITHUB_REF_TYPE='branch'), \
                patch.object(gate, 'classify', side_effect=mutate_selection), \
                patch.object(gate, 'run_stage'), patch.object(gate, 'check_documentation', return_value={}), \
                patch.object(gate, 'full') as full, \
                redirect_stdout(io.StringIO()):
            self.assertEqual(gate.main(), 1)
            full.assert_not_called()


class WorkflowRouteTests(unittest.TestCase):
    """Execute the actual required-job shell policy with controlled job results."""

    def test_separate_codeql_uploads_preserve_release_gate(self) -> None:
        """Every language has its own report and feeds the existing publication check."""
        workflow = (ROOT / '.github/workflows/ci.yml').read_text()
        scan = workflow.split('  scan:\n', 1)[1].split('  codeql:\n', 1)[0]
        for setting in ('fail-fast: false', 'language: [rust, python, actions]',
                        'languages: ${{ matrix.language }}', 'category: /language:${{ matrix.language }}',
                        "if: github.event_name != 'pull_request'", 'SARIF_ID: ${{ steps.analysis.outputs.sarif-id }}',
                        'run: python3 tools/validation/codeql.py'):
            self.assertIn(setting, scan)
        join = workflow.split('  codeql:\n', 1)[1].split('  quality:\n', 1)[0]
        for setting in ('name: CodeQL', 'needs: scan', 'if: always()', '${{ needs.scan.result }}',
                        'run: test "$SCAN_RESULT" = success'):
            self.assertIn(setting, join)

    def test_processed_codeql_upload_requires_matching_rule_coverage(self) -> None:
        """Only this tag's exact upload counts, and zero findings is valid."""
        record = dict(sarif_id='upload', ref='refs/tags/v1', commit_sha='abc', category='/language:rust',
                      rules_count=8, results_count=0, error='', warning='')
        args = ('owner/repo', 'upload', record['ref'], 'abc', '/language:rust')
        with patch.object(codeql.subprocess, 'check_output') as lookup, patch.object(codeql.time, 'sleep'):
            for delta in ({'error': 'Unknown Error'}, {'warning': 'Partial coverage'}, {'rules_count': 0},
                          {'rules_count': None}, {'ref': 'refs/heads/master'}, {'commit_sha': 'def'},
                          {'sarif_id': 'previous'}, {'category': '/language:python'}):
                with self.subTest(delta=delta), self.assertRaises(ValueError):
                    lookup.return_value = json.dumps([record | delta]).encode()
                    codeql.verify_upload(*args)
            for records in ([], [record, record]):
                lookup.return_value = json.dumps(records).encode()
                with self.assertRaises(ValueError):
                    codeql.verify_upload(*args)
            lookup.side_effect = [b'[]', json.dumps([record]).encode()]
            with redirect_stdout(io.StringIO()):
                codeql.verify_upload(*args)
            self.assertIn('sarif_id=upload', lookup.call_args.args[0])
            lookup.reset_mock()
            with self.assertRaises(ValueError):
                codeql.verify_upload('owner/repo', '', record['ref'], 'abc', '/language:rust')
            lookup.assert_not_called()

    def test_branch_preflight_can_overlap_codeql(self) -> None:
        """Check the workflow edges that permit overlap and enforce the final join."""
        workflow = (ROOT / '.github/workflows/ci.yml').read_text()
        preflight = workflow.split('  desktop-preflight:\n', 1)[1].split('  native-baseline:\n', 1)[0]
        self.assertIn('    needs: [quality]\n', preflight)
        self.assertIn("if: inputs.run_native_checks != true && needs.quality.outputs.route != 'docs'", preflight)
        required = workflow.split('  required:\n', 1)[1]
        self.assertIn('needs: [codeql, quality, desktop-preflight, native-baseline, native]', required)

    def test_isolated_rust_setup_publishes_only_verified_toolchains(self) -> None:
        """Run the hosted shell step with a disposable runner and failing rustup.

        A retry must use fresh storage, and a missing component must stop the
        job before downstream steps can inherit an incomplete toolchain.
        """
        workflow = (ROOT / '.github/workflows/ci.yml').read_text()
        step = workflow.split('      - name: Install pinned Rust toolchain\n', 1)[1].split('      - name:', 1)[0]
        self.assertIn("if: steps.validation-route.outputs.route != 'docs'", step)
        script = textwrap.dedent(step.split('        run: |\n', 1)[1])
        with tempfile.TemporaryDirectory() as directory:
            runner = Path(directory)
            github_env = runner / 'github-env'
            github_env.touch()
            environment = dict(os.environ, RUNNER_TEMP=directory, GITHUB_ENV=str(github_env))
            rustup = 'rustup() { [ -d "$RUSTUP_HOME" ] && [ "$*" != "$FAIL_COMMAND" ]; }\n'
            for failure in ('toolchain install --no-self-update', 'which cargo-clippy', 'which rustfmt', '', ''):
                with self.subTest(failure=failure):
                    before = github_env.read_text()
                    result = subprocess.run(['bash', '-ec', rustup + script], capture_output=True,
                                            env=dict(environment, FAIL_COMMAND=failure))
                    self.assertEqual(result.returncode == 0, not failure)
                    if failure:
                        self.assertEqual(github_env.read_text(), before)
            homes = [Path(line.removeprefix('RUSTUP_HOME=')) for line in github_env.read_text().splitlines()]
            self.assertEqual(len(homes), 2)
            self.assertNotEqual(homes[0], homes[1])
            self.assertTrue(all(home.parent == runner and home.is_dir() for home in homes))

    def test_required_job_enforces_selected_scope_and_release_matrix(self):
        """Docs omit preflight only intentionally; full/native failures block."""
        workflow = (ROOT / '.github/workflows/ci.yml').read_text()
        script = textwrap.dedent(workflow.split('  required:\n', 1)[1].split('        run: |\n', 1)[1])
        baseline = dict(os.environ, VALIDATION_ROUTE='full', CODEQL_RESULT='success',
                        QUALITY_RESULT='success', PREFLIGHT_RESULT='success', BASELINE_RESULT='skipped',
                        PACKAGE_RELEASE='false', NATIVE_RESULT='skipped', RUN_NATIVE='false')
        cases = [({}, True), ({'VALIDATION_ROUTE':'docs','PREFLIGHT_RESULT':'skipped'}, True),
                 ({'VALIDATION_ROUTE':'unknown'}, False), ({'PREFLIGHT_RESULT':'skipped'}, False),
                 ({'VALIDATION_ROUTE':'docs'}, False), ({'CODEQL_RESULT':'failure'}, False),
                 ({'QUALITY_RESULT':'failure'}, False), ({'PREFLIGHT_RESULT':'failure'}, False),
                 ({'CODEQL_RESULT':'cancelled'}, False),
                 ({'RUN_NATIVE':'true','NATIVE_RESULT':'success','PREFLIGHT_RESULT':'skipped'}, True),
                 ({'RUN_NATIVE':'true','NATIVE_RESULT':'failure','PREFLIGHT_RESULT':'skipped'}, False),
                 ({'RUN_NATIVE':'true','NATIVE_RESULT':'success','PREFLIGHT_RESULT':'skipped',
                   'PACKAGE_RELEASE':'true','BASELINE_RESULT':'success'}, True),
                 ({'RUN_NATIVE':'true','NATIVE_RESULT':'success','PREFLIGHT_RESULT':'skipped',
                   'PACKAGE_RELEASE':'true','BASELINE_RESULT':'skipped'}, False),
                 ({'VALIDATION_ROUTE':'docs','RUN_NATIVE':'true','NATIVE_RESULT':'success',
                   'PREFLIGHT_RESULT':'skipped'}, False)]
        for overrides, expected in cases:
            with self.subTest(overrides=overrides):
                result = subprocess.run(['bash','-e','-c',script], env=dict(baseline, **overrides),
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode == 0, expected, result.stderr)


class ExecutionTests(unittest.TestCase):
    """Measure real fixture children and prove failed lanes cannot orphan work."""

    def test_artifact_counts_timing_and_readable_diagnostics(self):
        """Count actual Cargo events without dumping JSON into human output."""
        events = [{'reason': 'compiler-artifact', 'fresh': True},
                  {'reason': 'compiler-artifact', 'fresh': False},
                  {'reason': 'build-script-executed', 'env': ['fixture internal metadata']},
                  {'reason': 'compiler-message', 'message': {'rendered': 'readable warning\n'}},
                  {'reason': 'build-finished', 'success': True}]
        command = [sys.executable, '-c', 'import sys;print(sys.argv[1]);print("test passed")',
                   '\n'.join(json.dumps(event) for event in events)]
        output = io.StringIO()
        real_popen = subprocess.Popen
        def emit_fixture_events(ignored, **options):
            return real_popen(command, **options)
        with patch('tools.validation.execution.subprocess.Popen', side_effect=emit_fixture_events), \
                redirect_stdout(output):
            result = run_stage('Fixture', ['cargo', 'build'], ROOT, {})
        self.assertEqual(result['rebuilt_units'], 1)
        self.assertEqual(result['fresh_units'], 1)
        self.assertIn('readable warning', output.getvalue())
        self.assertNotIn('compiler-artifact', output.getvalue())
        self.assertNotIn('fixture internal metadata', output.getvalue())
        self.assertIn('execution_seconds', result)

    def test_cargo_diagnostics_survive_a_legacy_windows_console(self):
        """Render Unicode on a narrow console and retain the original Cargo exit code."""
        diagnostic = "source contains ␍"
        event = json.dumps({"reason": "compiler-message", "message": {"rendered": diagnostic + "\n"}})
        command = [sys.executable, "-c", "import sys;print(sys.argv[1]);sys.exit(19)", event]
        real_popen = subprocess.Popen
        with tempfile.TemporaryDirectory() as directory, io.BytesIO() as raw:
            with io.TextIOWrapper(raw, encoding="cp1252", write_through=True) as console:
                environment = dict(os.environ, RAVEN_VALIDATION_LOG_DIR=directory)
                with patch("tools.validation.execution.subprocess.Popen",
                           side_effect=lambda _, **options: real_popen(command, **options)), \
                        redirect_stdout(console), self.assertRaises(subprocess.CalledProcessError) as failure:
                    run_stage("Compiler diagnostic", ["cargo", "test"], ROOT, environment)
                self.assertIn(r"source contains \u240d", raw.getvalue().decode("cp1252"))
            self.assertEqual(failure.exception.returncode, 19)
            report = (Path(directory) / "compiler-diagnostic.log").read_text(encoding="utf-8")
            self.assertEqual(json.loads(report)["message"]["rendered"], diagnostic + "\n")

    def test_parallel_success_and_failure_are_propagated(self):
        """Both lanes finish successfully or a nonzero exit fails validation."""
        output = io.StringIO()
        def success():
            run_stage('Success', [sys.executable, '-c', 'print("ok")'], ROOT, {})
        def fail():
            run_stage('Failure', [sys.executable, '-c', 'raise SystemExit(17)'], ROOT, {})
        with redirect_stdout(output):
            parallel(success, success)
            with self.assertRaises(subprocess.CalledProcessError):
                parallel(success, fail)
            parallel(success, success)

    @unittest.skipUnless(os.name == 'posix', 'Process-group lifecycle is POSIX-specific')
    def test_failed_lane_stops_and_joins_other_worker(self):
        """A failed stage terminates the active child and returns promptly."""
        with tempfile.TemporaryDirectory() as folder:
            marker = Path(folder) / 'ready'
            def active():
                run_stage('Active fixture', [sys.executable, '-c',
                    'import pathlib,sys,time;pathlib.Path(sys.argv[1]).write_text(str(__import__("os").getpid()));time.sleep(60)',
                    str(marker)], ROOT, {})
            def failure():
                deadline = time.monotonic() + 5
                while not marker.exists():
                    if time.monotonic() > deadline:
                        raise RuntimeError('Fixture did not start')
                    time.sleep(0.01)
                raise ValueError('Intentional failure')
            started = time.monotonic()
            with redirect_stdout(io.StringIO()):
                with self.assertRaisesRegex(ValueError, 'Intentional failure'):
                    parallel(active, failure)
            self.assertLess(time.monotonic() - started, 10)
            with self.assertRaises(ProcessLookupError):
                os.kill(int(marker.read_text()), 0)

    @unittest.skipUnless(os.name == 'posix', 'Process-group lifecycle is POSIX-specific')
    def test_cancellation_unwinds_nested_validation_commands(self):
        """Stopping a Qt-style parent must also stop its separately grouped child."""
        with tempfile.TemporaryDirectory() as directory:
            marker = Path(directory) / 'nested.pid'
            program = ('from tools.validation.execution import install_termination_handler,run_stage;'
                       'import sys;install_termination_handler();'
                       'run_stage("Nested",[sys.executable,"-c",'
                       '"import pathlib,os,sys,time;pathlib.Path(sys.argv[1]).write_text(str(os.getpid()));time.sleep(60)",sys.argv[1]],'
                       '".",{})')
            def active():
                run_stage('Nested parent', [sys.executable, '-c', program, str(marker)], ROOT, {})
            def failure():
                deadline = time.monotonic() + 5
                while not marker.exists():
                    if time.monotonic() > deadline:
                        raise RuntimeError('Nested fixture did not start')
                    time.sleep(0.01)
                raise ValueError('Nested cancellation')
            with redirect_stdout(io.StringIO()):
                with self.assertRaisesRegex(ValueError, 'Nested cancellation'):
                    parallel(active, failure)
            with self.assertRaises(ProcessLookupError):
                os.kill(int(marker.read_text()), 0)

    def test_failed_stage_retains_timing_and_exit_code(self):
        """Failure reports must describe the failed attempt rather than success."""
        with tempfile.TemporaryDirectory() as directory, redirect_stdout(io.StringIO()):
            with self.assertRaises(subprocess.CalledProcessError):
                run_stage('Failed fixture', [sys.executable, '-c', 'raise SystemExit(19)'], ROOT,
                          dict(os.environ, RAVEN_VALIDATION_LOG_DIR=directory))
            report = json.loads((Path(directory) / 'failed-fixture.json').read_text())
            self.assertEqual(report['exit_code'], 19)
            self.assertGreaterEqual(report['seconds'], 0)


if __name__ == '__main__':
    unittest.main()
