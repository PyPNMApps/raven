#!/usr/bin/env python3
#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Exercise release transactions against disposable local bare Git remotes."""
import os
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/release'))
from versions import LOCKS, MANIFESTS, synchronize


class ReleaseTests(unittest.TestCase):
    """Verify real Git objects, failed validation, atomic uploads and recovery."""

    def setUp(self):
        """Create a normalized synthetic checkout and local-only origin."""
        temporary = tempfile.TemporaryDirectory(prefix='pnm release tests ')
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.root = self.base / 'work'
        self.root.mkdir()
        self.origin = self.base / 'origin.git'
        self.trace = self.base / 'validation-trace'
        self.environment = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull,
                                GIT_CONFIG_NOSYSTEM='1', RELEASE_TEST_TRACE=str(self.trace),
                                RELEASE_TEST_MODE='pass')
        for name in (*MANIFESTS, *LOCKS, 'tools/release/versions.py', 'tools/release/candidate_evidence.py',
                     'tools/git/git-push.sh', 'tools/git/push-release.py'):
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / name, target)
        synchronize(self.root, '0.1.0', write=True)
        (self.root / '.gitignore').write_text('__pycache__/\n*.pyc\n')
        (self.root / 'README.md').write_text('Synthetic release fixture\n')
        (self.root / 'scripts').mkdir()
        (self.root / 'scripts/check-before-push.sh').write_text('''#!/bin/bash
set -euo pipefail
cat VERSION >> "$RELEASE_TEST_TRACE"
printf '%s\\n' "$*" >> "$RELEASE_TEST_TRACE.flags"
python3 tools/release/versions.py
case "$RELEASE_TEST_MODE" in
  fail) exit 17 ;;
  dirty) echo unexpected >> README.md ;;
  version-change) echo '# unexpected dependency edit' >> crates/core/Cargo.toml ;;
esac
''')
        self.git('init', '--initial-branch=master')
        self.git('config', 'user.name', 'Release Test')
        self.git('config', 'user.email', 'release@example.invalid')
        self.git('add', '.')
        self.git('commit', '-m', 'Synthetic baseline')
        self.git('init', '--bare', '--initial-branch=master', str(self.origin))
        self.git('remote', 'add', 'origin', str(self.origin))
        self.git('push', 'origin', 'master')
        self.start = self.git('rev-parse', 'HEAD').stdout.strip()

    def git(self, *arguments, check=True, remote=False):
        """Run real Git only in the disposable checkout or its local origin."""
        return subprocess.run(['git', '-C', str(self.origin if remote else self.root), *arguments],
                              env=self.environment, text=True, capture_output=True, check=check)

    def run_helper(self, *arguments):
        """Invoke the public shell helper from outside its checkout."""
        return subprocess.run(['bash', str(self.root / 'tools/git/git-push.sh'), *arguments],
                              cwd=self.base, env=self.environment, text=True,
                              capture_output=True, timeout=30)

    def assert_origin_unchanged(self):
        """Require no remote release commit or tag after a rejected operation."""
        self.assertEqual(self.git('rev-parse', 'master', remote=True).stdout.strip(), self.start)
        self.assertEqual(self.git('tag', '--list', remote=True).stdout.strip(), '')

    def test_patch_release_and_published_noop(self):
        """Validate the bumped tree and publish matching annotated objects once."""
        result = self.run_helper('--tag-patch')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.trace.read_text(), '0.1.1\n')
        self.assertEqual(Path(str(self.trace) + '.flags').read_text(), '--release\n')
        self.assertEqual((self.root / 'VERSION').read_text(), '0.1.1\n')
        self.assertEqual(synchronize(self.root, '0.1.1'), [])
        commit = self.git('rev-parse', 'HEAD').stdout.strip()
        self.assertNotEqual(commit, self.start)
        message = self.git('show', '-s', '--format=%B', commit).stdout.rstrip('\n').splitlines()
        self.assertEqual(message, ['Release RAVEN v0.1.1', '',
                                  '- Synchronize VERSION and Cargo metadata',
                                  '- Record the validated release candidate',
                                  '- Tests: Full local release gate passed'])
        self.assertTrue(all(len(line) <= 60 for line in message))
        self.assertEqual(self.git('status', '--porcelain').stdout, '')
        self.assertEqual(self.git('cat-file', '-t', 'v0.1.1').stdout.strip(), 'tag')
        self.assertEqual(self.git('rev-parse', 'v0.1.1^{commit}', remote=True).stdout.strip(), commit)
        self.assertEqual(self.git('rev-parse', 'master', remote=True).stdout.strip(), commit)
        result = self.run_helper('--tag-patch')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('Nothing to release', result.stdout)
        self.assertEqual(self.trace.read_text(), '0.1.1\n')

    def test_replay_refuses_dependency_edits(self):
        """A metadata check must never approve unrelated changes in a bumped lock."""
        sys.path.insert(0, str(ROOT / 'tools/development'))
        self.addCleanup(sys.path.pop, 0)
        from candidate_evidence import version_inputs

        synchronize(self.root, '0.1.1', write=True)
        lock = self.root / 'Cargo.lock'
        lock.write_text(lock.read_text() + '# unrelated change\n')
        with self.assertRaisesRegex(ValueError, 'Unexpected change'):
            version_inputs(self.root, self.start, '0.1.1')

    def test_original_arc_candidate_notes_are_checked_and_committed(self):
        """Release intent updates all original records without certifying completion."""
        target = self.root / 'tools/development/arc.py'
        target.parent.mkdir(parents=True)
        shutil.copy2(ROOT / 'tools/development/arc.py', target)
        (self.root / 'development').mkdir()
        history = '# Historical fixture\n'
        digest = hashlib.sha256(history.encode()).hexdigest()
        prefix = f'<!-- ARC-HISTORY sha256={digest} -->\n{history}<!-- /ARC-HISTORY -->\n\n'
        code = ', '.join(f'[{name}](../{name})' for name in ('VERSION', *MANIFESTS, *LOCKS))
        records = {
            'architecture.md': '''<a id="arc-arch-delivery"></a>
## ARCH-DELIVERY — Original release owner

Status: Active
Requirements: [REQ-RELEASE-01](requirements.md#arc-req-release-01)
Changes: Initial fixture architecture.
''',
            'requirements.md': '''<a id="arc-req-release-01"></a>
## REQ-RELEASE-01 — Synchronized release contract

Status: Active
Contract: Version metadata MUST match the checked candidate.
Architecture: [ARCH-DELIVERY](architecture.md#arc-arch-delivery)
Tasks: [RELEASE-01](checklist.md#arc-release-01)
Changes: Initial fixture requirement.
''',
            'checklist.md': '''<a id="arc-release-01"></a>
## RELEASE-01 — Candidate validation

Status: In progress
Acceptance: Validate candidate before committing and publishing.
Architecture: [ARCH-DELIVERY](architecture.md#arc-arch-delivery)
Requirements: [REQ-RELEASE-01](requirements.md#arc-req-release-01)
Depends on: None
Code: ''' + code + '''
Changes: Initial fixture task.
''',
        }
        records['requirements.md'] = records['requirements.md'].replace(
            'Tasks: ', 'Tasks: [CODEC-01](checklist.md#arc-codec-01), ')
        records['checklist.md'] += """
<a id="arc-codec-01"></a>
## CODEC-01 — Lock-bound acceptance

Status: Complete
Acceptance: Protect existing codec behavior.
Architecture: [ARCH-DELIVERY](architecture.md#arc-arch-delivery)
Requirements: [REQ-RELEASE-01](requirements.md#arc-req-release-01)
Depends on: None
Code: [root lock](../Cargo.lock), [wheel](../bindings/python/python/raven_pnm/license-provenance.json)
Tests: [gate](../scripts/check-before-push.sh)
Evidence: [prior](../prior.json)
Changes: Accepted.
"""
        prior = json.dumps(dict(task='CODEC-01', passed=1, failed=0, executed=['fixture'],
                                source_sha256={'Cargo.lock': hashlib.sha256((self.root / 'Cargo.lock').read_bytes()).hexdigest()}))
        (self.root / 'prior.json').write_text(prior)
        provenance = self.root / 'bindings/python/python/raven_pnm/license-provenance.json'
        provenance.parent.mkdir(parents=True)
        lock = self.root / 'bindings/python/Cargo.lock'
        provenance.write_text(json.dumps(dict(native_lock_sha256=hashlib.sha256(lock.read_bytes()).hexdigest())))
        for name, content in records.items():
            (self.root / 'development' / name).write_text(prefix + content)
        check = self.root / 'scripts/check-before-push.sh'
        check.write_text(check.read_text() + '\npython3 tools/development/arc.py --check-changes --base-ref HEAD\n')
        self.git('add', '.')
        self.git('commit', '-m', 'Enroll original fixture ARC')
        self.git('push', 'origin', 'master')
        result = self.run_helper('--tag-patch')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.git('status', '--porcelain').stdout, '')
        self.assertEqual((self.root / 'prior.json').read_text(), prior)
        receipt = json.loads((self.root / 'docs/development/release-validation/v0.1.1/codec-01.json').read_bytes())
        self.assertEqual(receipt['prior_evidence']['sha256'], hashlib.sha256(prior.encode()).hexdigest())
        self.assertEqual(json.loads(provenance.read_bytes())['native_lock_sha256'],
                         hashlib.sha256(lock.read_bytes()).hexdigest())
        for name in records:
            text = (self.root / 'development' / name).read_text()
            self.assertIn('Prepare candidate v0.1.1', text)
            self.assertIn(prefix, text)
        self.assertIn('Status: In progress', (self.root / 'development/checklist.md').read_text())

    def publish_baseline(self):
        """Publish the synthetic baseline so force tests start at a stable tag."""
        self.git('tag', '-a', 'v0.1.0', '-m', 'Published baseline')
        self.git('push', 'origin', 'refs/tags/v0.1.0')

    def test_force_published_release_bumps_and_validates_again(self):
        """Allow consecutive clean releases without rewriting existing tags."""
        result = self.run_helper('--tag-patch')
        self.assertEqual(result.returncode, 0, result.stderr)
        previous = self.git('rev-parse', 'v0.1.1', remote=True).stdout.strip()
        result = self.run_helper('--force', '--tag-patch')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.trace.read_text(), '0.1.1\n0.1.2\n')
        self.assertEqual((self.root / 'VERSION').read_text(), '0.1.2\n')
        self.assertEqual(self.git('rev-parse', 'v0.1.1', remote=True).stdout.strip(), previous)
        self.assertEqual(self.git('rev-parse', 'v0.1.2^{commit}', remote=True).stdout.strip(),
                         self.git('rev-parse', 'HEAD').stdout.strip())
        self.assertEqual(self.git('status', '--porcelain').stdout, '')

    def test_force_dry_run_does_not_mutate_published_checkout(self):
        """Preview an intentional fresh patch without checks or ref changes."""
        self.publish_baseline()
        result = self.run_helper('--tag-patch', '--force', '--dry-run')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('0.1.0 -> 0.1.1', result.stdout)
        self.assertEqual(self.git('rev-parse', 'HEAD').stdout.strip(), self.start)
        self.assertEqual(self.git('status', '--porcelain').stdout, '')
        self.assertEqual(self.git('tag', '--list', remote=True).stdout.strip(), 'v0.1.0')
        self.assertFalse(self.trace.exists())

    def test_force_still_stops_on_failed_validation(self):
        """A forced release must validate before creating or pushing a tag."""
        self.publish_baseline()
        self.environment['RELEASE_TEST_MODE'] = 'fail'
        result = self.run_helper('--tag-patch', '--force')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.trace.read_text(), '0.1.1\n')
        self.assertEqual(self.git('rev-parse', 'master', remote=True).stdout.strip(), self.start)
        self.assertEqual(self.git('tag', '--list', remote=True).stdout.strip(), 'v0.1.0')
        self.assertEqual(self.git('rev-parse', 'HEAD').stdout.strip(), self.start)

    def test_force_still_rejects_dirty_tree_and_tag_collision(self):
        """Force only overrides the published-HEAD no-op, not other guards."""
        self.publish_baseline()
        unrelated = self.root / 'user-work'
        unrelated.write_text('Uncommitted work')
        result = self.run_helper('--tag-patch', '--force')
        self.assertNotEqual(result.returncode, 0)
        unrelated.unlink()
        self.git('tag', 'v0.1.1')
        result = self.run_helper('--tag-patch', '--force')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('already exists', result.stderr)
        self.assertFalse(self.trace.exists())
        self.assertEqual(self.git('status', '--porcelain').stdout, '')
        self.assertEqual(self.git('tag', '--list', remote=True).stdout.strip(), 'v0.1.0')

    def test_force_does_not_skip_unpublished_release_recovery(self):
        """Preserve an unpushed release tag and require explicit --tag recovery."""
        self.git('tag', '-a', 'v0.1.0', '-m', 'Pending baseline')
        result = self.run_helper('--tag-patch', '--force')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('already tagged', result.stderr)
        self.assertFalse(self.trace.exists())
        self.assert_origin_unchanged()

    def test_minor_and_major_modes_reset_lower_components(self):
        """Exercise each public bump mode through real manifests and Git refs."""
        for option, expected in [('--tag-minor', '0.2.0'), ('--tag-major', '1.0.0')]:
            if option == '--tag-major':
                (self.root / 'README.md').write_text('Next development change\n')
                self.git('add', 'README.md')
                self.git('commit', '-m', 'Another development change')
            result = self.run_helper(option)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((self.root / 'VERSION').read_text().strip(), expected)
            self.assertEqual(synchronize(self.root, expected), [])
            self.assertEqual(self.git('cat-file', '-t', f'v{expected}', remote=True).stdout.strip(), 'tag')

    def test_dry_run_leaves_files_refs_and_checks_untouched(self):
        """A release preview reads origin but creates no candidate or tag."""
        result = self.run_helper('--tag-patch', '--dry-run')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('0.1.0 -> 0.1.1', result.stdout)
        self.assertEqual(self.git('status', '--porcelain').stdout, '')
        self.assertEqual(self.git('rev-parse', 'HEAD').stdout.strip(), self.start)
        self.assertFalse(self.trace.exists())
        self.assertEqual(self.git('tag', '--list').stdout, '')
        self.assert_origin_unchanged()

    def test_failed_checks_preserve_candidate_without_commit_tag_or_push(self):
        """Validation failure retains version edits for review and stops upload."""
        self.environment['RELEASE_TEST_MODE'] = 'fail'
        result = self.run_helper('--tag-patch')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.trace.read_text(), '0.1.1\n')
        self.assertEqual((self.root / 'VERSION').read_text().strip(), '0.1.1')
        self.assertEqual(self.git('rev-parse', 'HEAD').stdout.strip(), self.start)
        self.assertEqual(self.git('tag', '--list').stdout, '')
        self.assert_origin_unchanged()

    def test_check_side_effects_stop_before_commit(self):
        """Reject unrelated changes and edits within expected version files."""
        self.environment['RELEASE_TEST_MODE'] = 'version-change'
        result = self.run_helper('--tag-patch')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('changed during validation', result.stderr)
        self.assertEqual(self.git('rev-parse', 'HEAD').stdout.strip(), self.start)
        self.assert_origin_unchanged()

    def test_unrelated_validation_changes_stop_before_commit(self):
        """Even a successful check cannot add unrelated files to a release."""
        self.environment['RELEASE_TEST_MODE'] = 'dirty'
        result = self.run_helper('--tag-patch')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('working tree changed', result.stderr)
        self.assertEqual(self.git('rev-parse', 'HEAD').stdout.strip(), self.start)
        self.assert_origin_unchanged()

    def test_atomic_failure_preserves_refs_and_retry_does_not_bump(self):
        """A rejected tag cannot upload only master; --tag recovers the same release."""
        hook = self.origin / 'hooks/update'
        hook.write_text('#!/bin/sh\ncase "$1" in refs/tags/*) exit 1 ;; esac\nexit 0\n')
        hook.chmod(0o755)
        result = self.run_helper('--tag-patch')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('--tag v0.1.1', result.stderr)
        self.assert_origin_unchanged()
        pending = self.git('rev-parse', 'HEAD').stdout.strip()
        self.assertEqual(self.git('rev-parse', 'v0.1.1^{commit}').stdout.strip(), pending)
        result = self.run_helper('--tag-patch')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('already tagged', result.stderr)
        hook.unlink()
        result = self.run_helper('--tag', 'v0.1.1')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.git('rev-parse', 'master', remote=True).stdout.strip(), pending)
        self.assertEqual(self.git('rev-parse', 'v0.1.1^{commit}', remote=True).stdout.strip(), pending)
        self.assertEqual((self.root / 'VERSION').read_text().strip(), '0.1.1')
        self.assertEqual(self.trace.read_text(), '0.1.1\n0.1.1\n')

    def test_existing_first_tag_publishes_without_bump(self):
        """Support the initial v0.1.0 release and make a repeated push a no-op."""
        self.git('tag', '-a', 'v0.1.0', '-m', 'Initial release')
        result = self.run_helper('--tag', 'v0.1.0')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.git('rev-parse', 'HEAD').stdout.strip(), self.start)
        self.assertEqual(self.trace.read_text(), '0.1.0\n')
        self.assertEqual(self.git('rev-parse', 'v0.1.0^{commit}', remote=True).stdout.strip(), self.start)
        result = self.run_helper('--tag', 'v0.1.0')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.trace.read_text(), '0.1.0\n')

    def test_unrelated_tags_are_not_followed(self):
        """Explicit refspecs and no-follow-tags override ambient push settings."""
        self.git('tag', '-a', 'v9.9.9', '-m', 'Unrelated tag')
        self.git('config', 'push.followTags', 'true')
        result = self.run_helper('--tag-patch')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.git('tag', '--list', remote=True).stdout.strip(), 'v0.1.1')

    def test_behind_origin_stops_before_version_changes(self):
        """An upstream commit must not be silently bypassed by release preparation."""
        other = self.base / 'other checkout'
        self.git('clone', str(self.origin), str(other))
        (other / 'README.md').write_text('New upstream change\n')
        self.git('-C', str(other), 'add', 'README.md')
        self.git('-C', str(other), '-c', 'user.name=Release Test',
                 '-c', 'user.email=release@example.invalid', 'commit', '-m', 'Upstream change')
        self.git('-C', str(other), 'push', 'origin', 'master')
        remote_commit = self.git('rev-parse', 'master', remote=True).stdout.strip()
        result = self.run_helper('--tag-patch')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('behind or diverged', result.stderr)
        self.assertFalse(self.trace.exists())
        self.assertEqual(self.git('status', '--porcelain').stdout, '')
        self.assertEqual(self.git('rev-parse', 'master', remote=True).stdout.strip(), remote_commit)

    def test_commit_failure_retains_staged_candidate(self):
        """A failing commit hook leaves reviewable version changes without a tag."""
        hook = self.root / '.git/hooks/pre-commit'
        hook.write_text('#!/bin/sh\nexit 1\n')
        hook.chmod(0o755)
        result = self.run_helper('--tag-patch')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.git('rev-parse', 'HEAD').stdout.strip(), self.start)
        self.assertEqual(self.git('tag', '--list').stdout, '')
        self.assertEqual((self.root / 'VERSION').read_text().strip(), '0.1.1')
        self.assertTrue(self.git('diff', '--cached', '--name-only').stdout)
        self.assert_origin_unchanged()

    def test_rewritten_commit_message_blocks_tag_and_push(self):
        """A successful hook cannot substitute an unreviewed release message."""
        hook = self.root / '.git/hooks/commit-msg'
        hook.write_text('#!/bin/sh\nprintf "Documentation: Fixture rewrite\\n" > "$1"\n')
        hook.chmod(0o755)
        result = self.run_helper('--tag-patch')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Release commit message changed', result.stderr)
        self.assertNotEqual(self.git('rev-parse', 'HEAD').stdout.strip(), self.start)
        self.assertEqual(self.git('tag', '--list').stdout, '')
        self.assertEqual((self.root / 'VERSION').read_text().strip(), '0.1.1')
        self.assert_origin_unchanged()

    def test_prepared_release_subjects_without_tag_require_recovery(self):
        """Both new and historical release commits must not be bumped twice."""
        for subject in ('Release RAVEN v0.1.0', 'Refactor: Release RAVEN v0.1.0'):
            with self.subTest(subject=subject):
                self.git('commit', '--allow-empty', '-m', subject, '-m',
                         '- Preserve the prepared candidate\n- Tests: Fixture gate passed')
                result = self.run_helper('--tag-patch')
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('release commit without its tag', result.stderr)
                self.assertFalse(self.trace.exists())
                self.assertEqual((self.root / 'VERSION').read_text().strip(), '0.1.0')
                self.assertEqual(self.git('tag', '--list').stdout, '')
                self.assert_origin_unchanged()

    def test_local_and_remote_tag_collisions_are_immutable(self):
        """An occupied target version fails before changing any metadata."""
        self.git('tag', 'v0.1.1')
        result = self.run_helper('--tag-patch')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('already exists', result.stderr)
        self.git('push', 'origin', 'refs/tags/v0.1.1')
        self.git('tag', '-d', 'v0.1.1')
        result = self.run_helper('--tag-patch')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('already exists', result.stderr)
        self.assertEqual(self.git('status', '--porcelain').stdout, '')
        self.assertFalse(self.trace.exists())

    def test_existing_tag_mismatch_is_rejected(self):
        """Never replace an origin tag even if its target commit is identical."""
        self.git('tag', '-a', 'v0.1.0', '-m', 'Origin annotation')
        self.git('push', 'origin', 'refs/tags/v0.1.0')
        original = self.git('rev-parse', 'v0.1.0', remote=True).stdout.strip()
        self.git('tag', '-d', 'v0.1.0')
        self.git('tag', '-a', 'v0.1.0', '-m', 'Different local annotation')
        result = self.run_helper('--tag', 'v0.1.0')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Remote tag differs', result.stderr)
        self.assertEqual(self.git('rev-parse', 'v0.1.0', remote=True).stdout.strip(), original)
        self.assertFalse(self.trace.exists())

    def test_dirty_checkout_is_rejected(self):
        """Do not include tracked, staged or untracked work in version preparation."""
        (self.root / 'untracked').write_text('User work\n')
        result = self.run_helper('--tag-patch')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.root / 'VERSION').read_text().strip(), '0.1.0')
        self.assertFalse(self.trace.exists())
        self.assert_origin_unchanged()

    def test_non_master_release_is_rejected(self):
        """Tag workflow ancestry requires master, even though branch-only allows main."""
        self.git('switch', '-c', 'main')
        result = self.run_helper('--tag-patch')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.trace.exists())
        self.assert_origin_unchanged()

    def test_version_drift_is_rejected_before_checks(self):
        """Consistently committed version metadata is required before bumping."""
        (self.root / 'VERSION').write_text('0.1.2\n')
        self.git('add', 'VERSION')
        self.git('commit', '-m', 'Synthetic drift')
        result = self.run_helper('--tag-patch')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('consistent VERSION', result.stderr)
        self.assertFalse(self.trace.exists())
        self.assert_origin_unchanged()

    def test_mirror_remote_is_rejected(self):
        """Prevent remote mirror configuration from widening the pushed ref set."""
        self.git('config', 'remote.origin.mirror', 'true')
        result = self.run_helper('--tag-patch')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('mirror', result.stderr)
        self.assertFalse(self.trace.exists())
        self.assert_origin_unchanged()

    def test_invalid_modes_and_missing_tags_do_not_modify_checkout(self):
        """Reject conflicting/invalid modes and nonmatching or missing tag identities."""
        for arguments in [('--tag-patch', '--tag-minor'), ('--tag',), ('--dry-run',),
                          ('--tag', 'bad'), ('--tag', 'v0.2.0'), ('--tag', 'v0.1.0'),
                          ('--force',), ('--master', '--force'), ('--tag', 'v0.1.0', '--force')]:
            with self.subTest(arguments=arguments):
                result = self.run_helper(*arguments)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(self.git('status', '--porcelain').stdout, '')
                self.assertFalse(self.trace.exists())
        self.assert_origin_unchanged()


if __name__ == '__main__':
    unittest.main()
