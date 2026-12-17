#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Exercise the original ARC graph/history/evidence in disposable repositories."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location('raven_arc', Path(__file__).resolve().parents[1] / 'development/arc.py')
ARC = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = ARC
SPEC.loader.exec_module(ARC)


def document(kind, content):
    """Wrap fixture history exactly as the original documents are enrolled."""
    old = f'# Original {kind}\n\n- [x] Historical assertion, not new acceptance.\n'
    digest = hashlib.sha256(old.encode()).hexdigest()
    return f'<!-- ARC-HISTORY sha256={digest} -->\n{old}<!-- /ARC-HISTORY -->\n\n{content}'


def record(identifier, **fields):
    """Write the documented Markdown subset, with explicit persistent anchors."""
    body = f'<a id="arc-{identifier.lower()}"></a>\n## {identifier} — Fixture\n\n'
    return body + ''.join(f'{name.replace("_", " ")}: {value}\n' for name, value in fields.items())


class ArcTests(unittest.TestCase):
    """Reject concrete graph/history defects without running Cargo or host setup."""

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        (self.root / 'development').mkdir()
        (self.root / 'source.py').write_text('original code\n')
        (self.root / 'tests.py').write_text('independent tests\n')
        self.docs = {
            'development/architecture.md': document('architecture', record('ARCH-1', Status='Active',
                Requirements='[REQ-1](requirements.md#arc-req-1)', Changes='Initial owner.')),
            'development/requirements.md': document('requirements', record('REQ-1', Status='Active',
                Contract='The fixture MUST preserve source bytes.', Architecture='[ARCH-1](architecture.md#arc-arch-1)',
                Tasks='[TASK-1](checklist.md#arc-task-1)', Changes='Initial contract.')),
            'development/checklist.md': document('checklist', record('TASK-1', Status='Complete',
                Acceptance='The independent fixture checks pass.', Architecture='[ARCH-1](architecture.md#arc-arch-1)',
                Requirements='[REQ-1](requirements.md#arc-req-1)', Depends_on='None',
                Code='[source](../source.py)', Tests='[tests](../tests.py)', Evidence='[result](../evidence.json)',
                Changes='Initial task.')),
        }
        self.write()
        self.result = {'task': 'TASK-1', 'failed': 0, 'passed': 1, 'executed': ['Independent fixture acceptance.'],
                       'source_sha256': {'source.py': hashlib.sha256((self.root / 'source.py').read_bytes()).hexdigest()}}
        self.evidence()

    def write(self):
        for path, content in self.docs.items():
            (self.root / path).write_text(content)

    def evidence(self):
        (self.root / 'evidence.json').write_text(json.dumps(self.result))

    def replace(self, path, before, after):
        self.docs[path] = self.docs[path].replace(before, after)
        self.write()

    def rejects(self, message, **kwargs):
        with self.assertRaisesRegex(ValueError, message):
            ARC.validate(self.root, **kwargs)

    def feature(self) -> Path:
        """Enroll one subordinate fixture with exact ARC, index and user-guide backlinks."""
        docs = self.root / 'docs'
        docs.mkdir()
        feature = docs / 'feature.md'
        links = []
        for identifier, path in (('ARCH-1', 'architecture'), ('REQ-1', 'requirements'), ('TASK-1', 'checklist')):
            links.append(f'[{identifier}](../development/{path}.md#arc-{identifier.lower()})')
            self.docs[f'development/{path}.md'] += '\nFeature documentation: [feature](../docs/feature.md)\n'
        self.write()
        feature.write_text('# Feature\n\n' + ' '.join(links) +
                           '\nIndex: [index](README.md)\nUser documentation: [guide](../guide.md)\n')
        (docs / 'README.md').write_text('[feature](feature.md)\n')
        (self.root / 'guide.md').write_text('[design](docs/feature.md)\n')
        return feature

    def handoff(self) -> Path:
        """Bind one feature to its completed task and baseline-bound receipt."""
        feature = self.feature()
        self.replace('development/checklist.md', 'feature.md)', 'feature.md#current-handoff)')
        self.result['baseline_commit'] = 'a' * 40
        self.evidence()
        feature.write_text(feature.read_text() + """
## Current handoff

Checkpoint: TASK-1
Scope: Fixture
Baseline: aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
Revision: Introducing commit
State: Accepted
Verified: Fixture acceptance
Partial: None
Preserved: Introducing commit
Validation: [receipt](../evidence.json)
Blockers: None
Decisions: None
Next: Wait for a new authorized task
Recovery: Inspect Git and verify the receipt
Commands: Run the focused ARC tests
Builds: Withheld
Tests: Allowed
Local commit: Consumed
Push: Withheld
Release: Withheld
""")
        return feature

    def test_handoff_checks_current_owner_state_and_evidence(self) -> None:
        """Require a single recoverable checkpoint without enrolling historical features."""
        feature = self.handoff()
        original = feature.read_text()
        ARC.validate(self.root)
        for before, after, expected in (
                ('Checkpoint: TASK-1', '', 'missing handoff Checkpoint'),
                ('Checkpoint: TASK-1', 'Checkpoint: REQ-1', 'enrolled task'),
                ('Next: Wait', 'Later: Wait', 'missing handoff Next'),
                ('Recovery: Inspect', 'Notes: Inspect', 'missing handoff Recovery'),
                ('## Current handoff', '## Current handoff\n\n## Current handoff', 'exactly one'),
                ('Tests: Allowed', 'Tests: Maybe', 'permission for Tests'),
                ('Release: Withheld', 'Push: Allowed', 'duplicate handoff field'),
                ('Local commit: Consumed', '', 'permission for Local commit'),
                ('State: Accepted', 'State: Validated', 'contradicts ARC'),
                ('../evidence.json', '../source.py', 'task receipt'),
                ('a' * 40, 'b' * 40, 'baseline differs'),
                ('a' * 40, 'abcdef', 'full baseline')):
            with self.subTest(change=before):
                feature.write_text(original.replace(before, after))
                self.rejects(expected)

    def test_unfinished_handoff_cannot_claim_acceptance_or_unverified_results(self) -> None:
        """Require fresh evidence even for validated work awaiting acceptance."""
        feature = self.handoff()
        self.replace('development/checklist.md', 'Status: Complete', 'Status: In progress')
        self.rejects('contradicts ARC')
        feature.write_text(feature.read_text().replace('State: Accepted', 'State: Validated'))
        ARC.validate(self.root)
        (self.root / 'source.py').write_text('unverified change')
        self.rejects('stale evidence')
        self.replace('development/checklist.md', '[result](../evidence.json)', 'None')
        self.rejects('requires evidence')

    def test_subordinate_feature_has_reciprocal_original_owners(self) -> None:
        """One feature owner links canonical IDs without becoming another ARC authority."""
        self.feature()
        self.assertEqual(len(ARC.validate(self.root)), 3)

    def test_feature_requires_exact_arc_record_backlink(self) -> None:
        """A link to the right document but wrong record does not establish ownership."""
        feature = self.feature()
        feature.write_text(feature.read_text().replace('[REQ-1](../development/requirements.md#arc-req-1)', 'Unlinked requirement'))
        self.rejects('feature back-link missing for REQ-1')

    def test_feature_rejects_competing_technical_owners(self) -> None:
        """Multiple declarations cannot establish competing subordinate design owners."""
        self.feature()
        self.docs['development/architecture.md'] = self.docs['development/architecture.md'].replace(
            'Feature documentation: [feature](../docs/feature.md)',
            'Feature documentation: [feature](../docs/feature.md), [other](../guide.md)')
        self.write()
        self.rejects('feature documentation needs exactly one local owner')

    def test_feature_cannot_replace_an_original_arc_component(self) -> None:
        """A canonical component cannot double as its own subordinate feature owner."""
        self.feature()
        self.docs['development/architecture.md'] = self.docs['development/architecture.md'].replace(
            'Feature documentation: [feature](../docs/feature.md)',
            'Feature documentation: [canonical](architecture.md)')
        self.write()
        self.rejects('feature owner must be subordinate Markdown')

    def test_feature_user_guide_requires_reverse_link(self) -> None:
        """Current reader-facing guidance must lead back to its technical owner."""
        self.feature()
        (self.root / 'guide.md').write_text('# Guide without ownership\n')
        self.rejects('User documentation back-link missing')

    def test_feature_index_requires_reverse_link(self) -> None:
        """An existing index file without a feature entry cannot establish discoverability."""
        self.feature()
        (self.root / 'docs/README.md').write_text('# Empty index\n')
        self.rejects('Index back-link missing')

    def test_feature_requires_user_applicability(self) -> None:
        """Unexplained missing user documentation cannot be silently exempted."""
        feature = self.feature()
        feature.write_text(feature.read_text().replace('User documentation: [guide](../guide.md)', ''))
        self.rejects('feature needs User documentation')

    def test_internal_feature_can_document_user_guide_inapplicability(self) -> None:
        """A scoped internal-only reason is accepted without inventing a user guide."""
        feature = self.feature()
        feature.write_text(feature.read_text().replace('User documentation: [guide](../guide.md)',
                           'User documentation: Not applicable: Internal cache ownership with no user-facing behavior.'))
        self.assertEqual(len(ARC.validate(self.root)), 3)

    def test_complete_original_graph_and_evidence_pass(self):
        self.assertEqual(len(ARC.validate(self.root)), 3)

    def test_duplicate_ids_and_anchors_fail(self):
        original = copy.deepcopy(self.docs)
        self.docs['development/architecture.md'] += self.docs['development/architecture.md'].split('<!-- /ARC-HISTORY -->')[1]
        self.write()
        self.rejects('Duplicate ARC ID')
        self.docs = original
        duplicate_anchor = record('ARCH-2', Status='Active',
            Requirements='[REQ-1](requirements.md#arc-req-1)', Changes='Second owner.')
        self.docs['development/architecture.md'] += '\n' + duplicate_anchor.replace('arc-arch-2', 'arc-arch-1')
        self.write()
        self.rejects('duplicate canonical anchor')

    def test_missing_architecture_and_orphan_requirement_fail(self):
        for before, after, message in (
                ('Architecture: [ARCH-1](architecture.md#arc-arch-1)', 'Architecture: None', 'missing architecture'),
                ('Tasks: [TASK-1](checklist.md#arc-task-1)', 'Tasks: None', 'orphan active requirement')):
            with self.subTest(case=message):
                saved = copy.deepcopy(self.docs)
                self.replace('development/requirements.md', before, after)
                self.rejects(message)
                self.docs = saved
                self.write()

    def test_forward_and_backward_links_are_required(self):
        self.replace('development/architecture.md', 'Requirements: [REQ-1](requirements.md#arc-req-1)', 'Requirements: None')
        self.rejects('active architecture has no requirements')

    def test_missing_reference_and_broken_anchor_fail(self):
        self.replace('development/checklist.md', '../tests.py', '../absent.py')
        self.rejects('broken link')
        self.replace('development/checklist.md', '../absent.py', '../tests.py')
        self.replace('development/checklist.md', 'requirements.md#arc-req-1', 'requirements.md#absent')
        self.rejects('broken anchor')

    def test_completed_task_needs_current_successful_evidence(self):
        for key, value, message in (('failed', 1, 'failure result'), ('task', 'OTHER', 'task/failure'),
                                    ('passed', 0, 'positive passed count'), ('executed', [], 'executed checks')):
            with self.subTest(field=key):
                old = self.result[key]
                self.result[key] = value
                self.evidence()
                self.rejects(message)
                self.result[key] = old
        self.evidence()
        (self.root / 'source.py').write_text('changed without revalidation\n')
        self.rejects('stale evidence')

    def test_missing_completed_evidence_fails(self):
        self.replace('development/checklist.md', 'Evidence: [result](../evidence.json)', 'Evidence: None')
        self.rejects('requires evidence')

    def test_deferred_requirement_has_an_explicit_disposition(self):
        self.replace('development/requirements.md', 'Status: Active', 'Status: Deferred')
        self.rejects('requires a disposition')
        self.replace('development/requirements.md', 'Status: Deferred', 'Status: Deferred\nDisposition: Await independent acceptance evidence.')
        ARC.validate(self.root)

    def test_supersession_preserves_the_original_id_and_requires_replacement(self):
        self.replace('development/requirements.md', 'Status: Active', 'Status: Superseded\nDisposition: The compatible fixture is replaced.')
        self.rejects('requires a replacement')

    def test_explicit_supersession_with_reciprocal_replacement_passes(self):
        baseline = copy.deepcopy(self.docs)
        self.replace('development/architecture.md', 'Requirements: [REQ-1](requirements.md#arc-req-1)',
                     'Requirements: [REQ-1](requirements.md#arc-req-1), [REQ-2](requirements.md#arc-req-2)')
        self.replace('development/architecture.md', 'Changes: Initial owner.', 'Changes: Initial owner. Add replacement ownership.')
        self.replace('development/requirements.md', 'Status: Active',
                     'Status: Superseded\nDisposition: Replaced by an explicit compatible successor.\nReplaced by: [REQ-2](requirements.md#arc-req-2)')
        self.replace('development/requirements.md', 'Tasks: [TASK-1](checklist.md#arc-task-1)', 'Tasks: None')
        self.replace('development/requirements.md', 'Changes: Initial contract.', 'Changes: Initial contract. Retain the historical contract.')
        self.docs['development/requirements.md'] += '\n' + record('REQ-2', Status='Active',
            Contract='The replacement MUST preserve source bytes and units.',
            Architecture='[ARCH-1](architecture.md#arc-arch-1)', Tasks='[TASK-1](checklist.md#arc-task-1)',
            Changes='Add compatible successor.')
        self.replace('development/checklist.md', 'Requirements: [REQ-1](requirements.md#arc-req-1)',
                     'Requirements: [REQ-2](requirements.md#arc-req-2)')
        self.replace('development/checklist.md', 'Changes: Initial task.', 'Changes: Initial task. Validate the successor contract.')
        ARC.validate(self.root, baseline)

    def test_removal_keeps_original_ids_and_checks_absent_code_with_evidence(self):
        baseline = copy.deepcopy(self.docs)
        for path in self.docs:
            self.replace(path, 'Status: Active', 'Status: Removed\nDisposition: Feature removed without replacement.')
            self.replace(path, 'Status: Complete', 'Status: Removed\nDisposition: Feature removed without replacement.')
            self.docs[path] = self.docs[path].replace('Changes: Initial owner.', 'Changes: Initial owner. Remove feature.')
            self.docs[path] = self.docs[path].replace('Changes: Initial contract.', 'Changes: Initial contract. Remove feature.')
            self.docs[path] = self.docs[path].replace('Changes: Initial task.', 'Changes: Initial task. Verify removal.')
        self.replace('development/checklist.md', 'Code: [source](../source.py)', 'Code: None\nRemoved files: `source.py`')
        (self.root / 'source.py').unlink()
        self.result['removed_files'] = ['source.py']
        self.result['source_sha256'] = {'tests.py': hashlib.sha256((self.root / 'tests.py').read_bytes()).hexdigest()}
        self.evidence()
        ARC.validate(self.root, baseline)

    def test_deprecation_and_removal_require_disposition(self):
        for status in ('Deprecated', 'Removed'):
            with self.subTest(status=status):
                saved = self.docs['development/checklist.md']
                self.replace('development/checklist.md', 'Status: Complete', f'Status: {status}')
                self.rejects('requires a disposition')
                self.docs['development/checklist.md'] = saved
                self.write()

    def test_accepted_ids_cannot_disappear(self):
        baseline = copy.deepcopy(self.docs)
        self.replace('development/checklist.md', 'TASK-1', 'TASK-2')
        self.replace('development/checklist.md', 'arc-task-1', 'arc-task-2')
        self.replace('development/requirements.md', 'TASK-1', 'TASK-2')
        self.replace('development/requirements.md', 'arc-task-1', 'arc-task-2')
        self.result['task'] = 'TASK-2'
        self.evidence()
        self.rejects('Historical ARC ID deleted', baseline=baseline)

    def test_history_digest_and_git_baseline_reject_accidental_deletions(self):
        baseline = copy.deepcopy(self.docs)
        self.replace('development/architecture.md', 'Historical assertion', 'Deleted assertion')
        self.rejects('Historical ARC content changed')
        path = 'development/architecture.md'
        old, content = self.docs[path].split('<!-- /ARC-HISTORY -->')
        old = old.split('-->\n', 1)[1]
        digest = hashlib.sha256(old.encode()).hexdigest()
        self.docs[path] = f'<!-- ARC-HISTORY sha256={digest} -->\n{old}<!-- /ARC-HISTORY -->{content}'
        self.write()
        self.rejects('accepted historical content cannot be rewritten', baseline=baseline)

    def test_modification_requires_append_preserving_change_reason(self):
        baseline = copy.deepcopy(self.docs)
        self.replace('development/requirements.md', 'preserve source bytes', 'preserve source bytes and units')
        self.rejects('append what changed and why', baseline=baseline)
        self.replace('development/requirements.md', 'Changes: Initial contract.', 'Changes: Initial contract. Clarify units for the existing owner.')
        ARC.validate(self.root, baseline)

    def test_changes_require_all_three_original_records_and_task_ownership(self):
        self.rejects('Every change must update', changed=['source.py'])
        self.rejects('lack an updated checklist owner', changed=[*ARC.DOCUMENTS.values(), 'orphan.py'])

    def test_dependency_cycles_fail(self):
        self.replace('development/checklist.md', 'Depends on: None', 'Depends on: [TASK-1](checklist.md#arc-task-1)')
        self.rejects('invalid Depends on')

    def test_two_task_dependency_cycle_fails(self):
        self.replace('development/checklist.md', 'Status: Complete', 'Status: Planned')
        self.replace('development/checklist.md', 'Depends on: None', 'Depends on: [TASK-2](checklist.md#arc-task-2)')
        self.docs['development/checklist.md'] += '\n' + record('TASK-2', Status='Planned',
            Acceptance='An independent second check passes.', Architecture='[ARCH-1](architecture.md#arc-arch-1)',
            Requirements='[REQ-1](requirements.md#arc-req-1)', Depends_on='[TASK-1](checklist.md#arc-task-1)', Changes='Plan second task.')
        self.replace('development/requirements.md', 'Tasks: [TASK-1](checklist.md#arc-task-1)',
                     'Tasks: [TASK-1](checklist.md#arc-task-1), [TASK-2](checklist.md#arc-task-2)')
        self.rejects('cycle')

    def test_private_active_links_and_repository_escapes_fail(self):
        (self.root / 'local').mkdir()
        (self.root / 'local/private.md').write_text('private source')
        self.replace('development/checklist.md', '../tests.py', '../local/private.md')
        self.rejects('private working files')
        with self.assertRaisesRegex(ValueError, 'escapes repository'):
            ARC.resolve(self.root, 'development/checklist.md', '../../outside.md')

    def test_new_checkboxes_and_unanchored_requirements_cannot_bypass_graph(self):
        saved = copy.deepcopy(self.docs)
        self.docs['development/checklist.md'] += '\n- [x] No requirement or evidence.\n'
        self.write()
        self.rejects('unmanaged checklist')
        self.docs = saved
        self.docs['development/requirements.md'] += '\n## REQ-ORPHAN\n\nStatus: Active\n'
        self.write()
        self.rejects('unmanaged ARC ID')

    def test_real_git_baseline_is_read_without_modifying_refs_or_index(self):
        subprocess.run(['git', 'init', '-q', str(self.root)], check=True)
        subprocess.run(['git', '-C', str(self.root), 'add', '.'], check=True)
        subprocess.run(['git', '-C', str(self.root), '-c', 'user.name=ARC fixture', '-c',
                        'user.email=arc@example.test', 'commit', '-qm', 'fixture baseline'], check=True)
        baseline, changed = ARC.git_baseline(self.root, 'HEAD')
        self.assertFalse(changed)
        ARC.validate(self.root, baseline)

    def test_release_candidate_updates_original_owners_without_accepting_completion(self):
        replacements = {'ARCH-1': 'ARCH-DELIVERY', 'arc-arch-1': 'arc-arch-delivery',
                        'REQ-1': 'REQ-RELEASE-01', 'arc-req-1': 'arc-req-release-01',
                        'TASK-1': 'RELEASE-01', 'arc-task-1': 'arc-release-01'}
        for path in self.docs:
            for before, after in replacements.items():
                self.docs[path] = self.docs[path].replace(before, after)
        self.replace('development/checklist.md', 'Status: Complete', 'Status: In progress')
        (self.root / 'VERSION').write_text('0.6.2\n')
        self.replace('development/checklist.md', 'Code: [source](../source.py)', 'Code: [source](../source.py), [version](../VERSION)')
        # Other owners can legitimately have the same Changes text. Candidate
        # notes must update the selected record, not a global matching line.
        self.docs['development/architecture.md'] += '\n' + record('ARCH-OTHER', Status='Active',
            Requirements='[REQ-RELEASE-01](requirements.md#arc-req-release-01)', Changes='Initial owner.')
        self.write()
        baseline = copy.deepcopy(self.docs)
        paths = ARC.prepare_release(self.root, '0.6.2')
        self.assertEqual(set(paths), set(ARC.DOCUMENTS.values()))
        for path in paths:
            after = (self.root / path).read_text()
            self.assertIn('Prepare candidate v0.6.2', after)
            self.assertEqual(ARC.history(after)[0], ARC.history(baseline[path])[0])
        current = ARC.validate(self.root, baseline, [*paths, 'VERSION'])
        self.assertEqual(current['RELEASE-01'].fields['Status'], 'In progress')
        self.assertEqual(current['ARCH-OTHER'].fields['Changes'], 'Initial owner.')

    def test_release_candidate_requires_existing_in_progress_record(self):
        originals = {path: (self.root / path).read_bytes() for path in ARC.DOCUMENTS.values()}
        with self.assertRaisesRegex(ValueError, 'In progress RELEASE-01'):
            ARC.prepare_release(self.root, '0.6.2')
        self.assertEqual(originals, {path: (self.root / path).read_bytes() for path in ARC.DOCUMENTS.values()})


if __name__ == '__main__':
    unittest.main()
