#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Native cache reuse preserves executables and cannot write outside build trees."""
import importlib.util
import io
from contextlib import redirect_stdout
import os
import sys
import json
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location('native_cache', Path(__file__).resolve().parents[2] / 'scripts/ci/native_cache.py')
CACHE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CACHE)


class NativeCacheTests(unittest.TestCase):
    """Exercise real archives in isolated directories without Cargo or GitHub."""

    def test_round_trip_preserves_mode_and_relative_internal_link(self):
        """Restore runnable build scripts and CXX-Qt header links across tag builds."""
        with tempfile.TemporaryDirectory() as directory, patch.object(CACHE, 'identity', return_value='fixture'):
            root = Path(directory)
            (root / 'local').mkdir()
            executable = root / 'apps/qt/target/debug/build/helper'
            executable.parent.mkdir(parents=True)
            executable.write_bytes(b'synthetic executable')
            executable.chmod(0o755)
            link = root / 'apps/qt/target/debug/alias'
            link.symlink_to(executable)
            with patch.object(CACHE, 'ROOT', root):
                CACHE.pack(root / 'archive')
                executable.write_bytes(b'old')
                CACHE.restore(root / 'archive')
                self.assertEqual(executable.read_bytes(), b'synthetic executable')
                self.assertEqual(executable.stat().st_mode & 0o777, 0o755)
                self.assertTrue(link.is_symlink())
                self.assertFalse(link.readlink().is_absolute())
                self.assertEqual(link.read_bytes(), executable.read_bytes())

    def test_unsafe_members_and_links_do_not_change_existing_outputs(self):
        """Reject traversal, outside links, devices, overlap and excessive sizes."""
        variants = [('../outside', 'file', ''), ('/absolute', 'file', ''),
                    ('docs/source.rs', 'file', ''), ('target/link', 'link', '/etc/passwd'),
                    ('target/link', 'link', '../../outside'), ('target/pipe', 'fifo', ''),
                    ('target/repeat', 'duplicate', ''), ('target/large', 'large', '')]
        for name, kind, target in variants:
            with self.subTest(kind=kind, name=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / 'local').mkdir()
                original = root / 'target/original'
                original.parent.mkdir()
                original.write_text('preserved')
                source = root / 'archive'
                source.mkdir()
                (source / 'identity.json').write_text(json.dumps({'fingerprint': 'fixture'}))
                with tarfile.open(source / 'native.tar.gz', 'w:gz') as archive:
                    member = tarfile.TarInfo(name)
                    if kind == 'link':
                        member.type = tarfile.SYMTYPE
                        member.linkname = target
                        archive.addfile(member)
                    elif kind == 'fifo':
                        member.type = tarfile.FIFOTYPE
                        archive.addfile(member)
                    else:
                        member.size = 2
                        archive.addfile(member, io.BytesIO(b'ab'))
                        if kind == 'duplicate':
                            archive.addfile(member, io.BytesIO(b'ab'))
                limit = 1 if kind == 'large' else CACHE.MAX_BYTES
                with patch.object(CACHE, 'ROOT', root), patch.object(CACHE, 'identity', return_value='fixture'), patch.object(CACHE, 'MAX_BYTES', limit):
                    with self.assertRaises(ValueError):
                        CACHE.restore(source)
                self.assertEqual(original.read_text(), 'preserved')
                self.assertFalse((root / 'outside').exists())

    def test_only_dependency_outputs_are_reused(self):
        """Do not carry workspace binaries/tests or incremental caches across tags."""
        names = {'pnm', 'raven', 'test_rxmer'}
        for path in ('target/debug/deps/test_rxmer-abc', 'target/debug/deps/libpnm-abc.rlib',
                     'apps/qt/target/debug/build/raven-abc/out/file',
                     'target/debug/incremental/session/file', 'target/debug/examples/example'):
            self.assertFalse(CACHE.reusable(path, names), path)
        for path in ('apps/qt/target/debug/deps/libcxx_qt_lib-abc.rlib',
                     'apps/qt/target/release/build/cxx-qt-lib-abc/out/file',
                     'local/ccache/abc/file'):
            self.assertTrue(CACHE.reusable(path, names), path)

    def test_build_environment_changes_invalidate_compiled_dependency_cache(self):
        """Never mix debug/incremental/deployment inputs under one native key."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            helper = root / 'scripts/qt-sdk.py'
            helper.parent.mkdir()
            helper.write_text('synthetic pinned SDK helper')
            with patch.object(CACHE, 'ROOT', root), \
                    patch.object(CACHE, 'run', return_value='synthetic compiler'), \
                    patch.dict(os.environ, {}, clear=True):
                initial = CACHE.identity()
                for key in ('CARGO_PROFILE_DEV_DEBUG', 'CARGO_PROFILE_TEST_DEBUG', 'CARGO_INCREMENTAL',
                            'MACOSX_DEPLOYMENT_TARGET'):
                    with self.subTest(setting=key), patch.dict(os.environ, {key: '0'}):
                        self.assertNotEqual(CACHE.identity(), initial)

    def test_fingerprint_mismatch_keeps_current_outputs(self):
        """A toolchain/ABI mismatch is a normal cold fallback, never a test skip."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'identity.json').write_text(json.dumps({'fingerprint': 'other'}))
            with patch.object(CACHE, 'identity', return_value='fixture'):
                CACHE.restore(root)

    def test_failed_cache_export_is_not_uploaded_or_a_test_bypass(self):
        """Oversized/broken optional exports do not invalidate tested packages."""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'github-output'
            diagnostics = io.StringIO()
            with patch.dict(os.environ, {'GITHUB_OUTPUT': str(output)}), \
                    patch.object(sys, 'argv', ['native_cache.py', 'pack']), \
                    patch.object(CACHE, 'workspace_artifacts', return_value=set()), \
                    patch.object(CACHE, 'pack', side_effect=ValueError('synthetic size limit')), \
                    redirect_stdout(diagnostics):
                CACHE.main()
            self.assertEqual(output.read_text(), 'ready=false\n')
            self.assertIn('::warning::Native cache export unavailable: synthetic size limit',
                          diagnostics.getvalue())

    def test_source_selection_requires_successful_workflow_ancestor_tag(self):
        """Ignore branch runs, non-ancestor commits and expired/missing artifacts."""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'output'
            candidates = [
                {'id': 1, 'head_branch': 'master', 'head_sha': 'a' * 40},
                {'id': 2, 'head_branch': 'v0.1.0', 'head_sha': 'b' * 40},
                {'id': 3, 'head_branch': 'v0.2.0', 'head_sha': 'c' * 40},
                {'id': 4, 'head_branch': 'v0.3.0', 'head_sha': 'd' * 40},
            ]
            def run(*arguments):
                if arguments[0] == 'git':
                    return 'false\n'
                if 'workflows/' in arguments[-1]:
                    self.assertIn('event=push&status=success', arguments[-1])
                    return json.dumps({'workflow_runs': candidates})
                expired = '/3/' in arguments[-1]
                return json.dumps({'artifacts': [{'name': CACHE.ARTIFACT_NAME + '-fixture', 'expired': expired, 'size_in_bytes': 100}]})
            with patch.object(CACHE.platform, 'system', return_value='Linux'), patch.object(CACHE, 'identity', return_value='fixture'), patch.object(CACHE, 'run', side_effect=run), patch.object(CACHE.subprocess, 'run') as git:
                git.side_effect = [type('Result', (), {'returncode': value})() for value in (1, 0, 0)]
                CACHE.select_run('owner/repo', output)
            self.assertEqual(output.read_text(), 'run_id=4\nartifact_name=' + CACHE.ARTIFACT_NAME + '-fixture\n')

    def test_unregistered_workflow_is_a_cache_miss_in_a_new_repository(self):
        """A manual-only workflow returning 404 must not block a cold build."""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'output'
            def run(*arguments):
                if arguments[0] == 'git':
                    return 'false\n'
                if 'ubuntu-deb-temp.yml' in arguments[-1]:
                    raise CACHE.subprocess.CalledProcessError(
                        1, arguments, stderr='gh: Not Found (HTTP 404)')
                return json.dumps({'workflow_runs': []})
            with patch.object(CACHE.platform, 'system', return_value='Linux'), \
                    patch.object(CACHE, 'identity', return_value='fixture'), \
                    patch.object(CACHE, 'run', side_effect=run):
                CACHE.select_run('owner/repo', output)
            self.assertEqual(output.read_text(),
                             'run_id=\nartifact_name=' + CACHE.ARTIFACT_NAME + '-fixture\n')

    def test_workflow_permission_and_server_errors_still_fail(self):
        """A cache miss must not conceal authorization or service failures."""
        for status in (403, 500):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as directory:
                output = Path(directory) / 'output'
                failure = CACHE.subprocess.CalledProcessError(
                    1, ['gh', 'api'], stderr=f'gh: request failed (HTTP {status})')
                with patch.object(CACHE, 'run', side_effect=['false\n', failure]):
                    with self.assertRaises(CACHE.subprocess.CalledProcessError):
                        CACHE.select_run('owner/repo', output)
                self.assertFalse(output.exists())

    def test_shallow_checkout_rejected_before_github_lookup(self):
        """Do not silently miss every ancestor when checkout has one commit."""
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(CACHE, 'run', return_value='true\n') as command:
            output = Path(directory) / 'output'
            with self.assertRaisesRegex(ValueError, 'fetch-depth: 0'):
                CACHE.select_run('owner/repo', output)
            self.assertEqual(command.call_count, 1)
            self.assertFalse(output.exists())

    def test_macos_artifact_is_separate_from_ubuntu_and_other_architecture(self):
        """Never select Linux or another Mac architecture's dependency archive."""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'output'
            candidate = {'id': 7, 'head_branch': 'v0.2.4', 'head_sha': 'a' * 40}
            def run(*arguments):
                if arguments[0] == 'git':
                    return 'false\n'
                if 'workflows/' in arguments[-1]:
                    return json.dumps({'workflow_runs': [candidate]})
                return json.dumps({'artifacts': [
                    {'name': prefix + '-' + fingerprint, 'expired': False, 'size_in_bytes': 100}
                    for prefix, fingerprint in ((CACHE.ARTIFACT_NAME, 'fixture'),
                                                (CACHE.MACOS_ARTIFACT_NAME, 'other-architecture'))]})
            with patch.object(CACHE.platform, 'system', return_value='Darwin'), \
                    patch.object(CACHE, 'identity', return_value='fixture'), \
                    patch.object(CACHE, 'run', side_effect=run), \
                    patch.object(CACHE.subprocess, 'run') as git:
                git.return_value.returncode = 0
                CACHE.select_run('owner/repo', output)
            self.assertEqual(output.read_text(), 'run_id=\nartifact_name=macos-native-build-cache-fixture\n')

    def test_macos_selects_matching_successful_ancestor_artifact(self):
        """Mac caches use the same commit provenance gate as Ubuntu caches."""
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'output'
            def run(*arguments):
                if arguments[0] == 'git':
                    return 'false\n'
                if 'workflows/' in arguments[-1]:
                    return json.dumps({'workflow_runs': [
                        {'id': 7, 'head_branch': 'v0.2.4', 'head_sha': 'a' * 40}]})
                return json.dumps({'artifacts': [
                    {'name': 'macos-native-build-cache-fixture', 'expired': False, 'size_in_bytes': 100}]})
            with patch.object(CACHE.platform, 'system', return_value='Darwin'), \
                    patch.object(CACHE, 'identity', return_value='fixture'), \
                    patch.object(CACHE, 'run', side_effect=run), \
                    patch.object(CACHE.subprocess, 'run') as git:
                git.return_value.returncode = 0
                CACHE.select_run('owner/repo', output)
                git.assert_called_once_with(['git', 'merge-base', '--is-ancestor', 'a' * 40, 'HEAD'],
                                            cwd=CACHE.ROOT, capture_output=True)
            self.assertEqual(output.read_text(), 'run_id=7\nartifact_name=macos-native-build-cache-fixture\n')


if __name__ == '__main__':
    unittest.main()
