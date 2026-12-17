#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Exercise the development skill's Bash examples against disposable Git state."""

import hashlib
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

GUIDE = Path(__file__).resolve().parents[2] / 'skills/raven-development/references/incremental-development.md'


class CheckpointRecoveryTests(unittest.TestCase):
    """Verify the documented Git procedure without touching the caller's checkout."""

    def setUp(self) -> None:
        """Create a baseline and unrelated staged work outside the patch scope."""
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.environment = {key: value for key, value in os.environ.items() if not key.startswith('GIT_')}
        self.environment.update(RAVEN_PROJECT_ROOT=directory.name, GIT_CONFIG_GLOBAL=os.devnull,
                                GIT_CONFIG_NOSYSTEM='1')
        # Run the actual capture and replay snippets so stale documentation fails QA.
        self.capture, self.replay = re.findall(r'^```bash\n(.*?)^```$', GUIDE.read_text(), re.M | re.S)
        self.git('init', '--quiet')
        (self.root / '.gitignore').write_text('/local/\n')
        (self.root / 'local').mkdir()
        self.source = self.root / 'a file'
        self.source.write_text('before\n')
        self.git('add', '.gitignore', 'a file')
        self.git('-c', 'user.name=Fixture', '-c', 'user.email=test@example.invalid',
                 'commit', '--quiet', '-m', 'Fixture baseline')
        self.environment['BASELINE'] = self.git('rev-parse', 'HEAD')
        self.environment['BEFORE_TREE'] = self.git('rev-parse', 'HEAD^{tree}')
        (self.root / 'unrelated').write_text('private work\n')
        self.git('add', 'unrelated')
        self.original_index = self.git('write-tree')

    def git(self, *arguments: str) -> str:
        """Run a checked Git command with only the fixture's configuration."""
        return subprocess.check_output(['git', *arguments], cwd=self.root, env=self.environment,
                                       text=True, stderr=subprocess.STDOUT).strip()

    def example(self, block: str, *arguments: str, success: bool = True) -> str:
        """Check the expected shell outcome and confirm the real index was preserved."""
        result = subprocess.run(['bash', '-c', block, 'checkpoint', *arguments], cwd=self.root,
                                env=self.environment, text=True, capture_output=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)
        self.assertEqual(self.git('write-tree'), self.original_index)
        return result.stdout

    def save(self, name: str, *paths: str) -> list[str]:
        """Record one delta and return its ordered rehearsal arguments."""
        patch = self.root / 'local' / name
        self.environment['PATCH_PATH'] = str(patch)
        before = self.environment['BEFORE_TREE']
        digest, after = self.example(self.capture, *paths).splitlines()
        expected = hashlib.sha256(patch.read_bytes()).hexdigest()
        self.assertEqual(digest.split()[0], expected)
        self.assertNotIn('unrelated', patch.read_text())
        self.assertNotIn('local/', self.git('status', '--porcelain', '-uall'))
        self.environment['BEFORE_TREE'] = after
        return [str(patch), expected, before, after]

    def test_ordered_recovery_requires_exact_chain_and_identity(self) -> None:
        """Reject corrupt, missing, reordered or repeated deltas even on separate files."""
        self.source.write_text('changed\n')
        first = self.save('one.patch', self.source.name)
        (self.root / 'new').write_text('next\n')
        second = self.save('two.patch', 'new')
        self.example(self.replay, *first, *second)
        for chain in (second, second + first, first + first, first + second[:-1],
                      [first[0], '0' * 64, *first[2:]], [*first[:-1], first[2]]):
            with self.subTest(chain=chain):
                self.example(self.replay, *chain, success=False)
        self.environment.pop('BASELINE')
        self.example(self.replay, *first, success=False)
        self.assertEqual(self.source.read_text(), 'changed\n')

    def test_live_checks_distinguish_missing_applied_and_partial_work(self) -> None:
        """Both checks must fail for mixed content and neither may modify live work."""
        self.source.write_text('changed\n')
        extra = self.root / 'new'
        extra.write_text('new\n')
        path, *_ = self.save('delta.patch', self.source.name, 'new')
        for state, expected in (('applied', (False, True)), ('partial', (False, False)),
                                ('missing', (True, False))):
            if state == 'partial':
                extra.unlink()
            if state == 'missing':
                self.source.write_text('before\n')
            before = self.git('status', '--porcelain', '-uall')
            for flags, allowed in zip(([], ['--reverse']), expected, strict=True):
                with self.subTest(state=state, flags=flags):
                    self.example('git apply --check "$@"', *flags, '--', path, success=allowed)
            self.assertEqual(self.git('status', '--porcelain', '-uall'), before)
