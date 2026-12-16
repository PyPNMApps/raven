# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
"""Exercise footprint acceptance with temporary records and exact candidate bytes."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.validation import footprint


class ResourceFootprintTests(unittest.TestCase):
    """Validate record content separately from artifact identity and reviewer judgments."""

    def setUp(self) -> None:
        """Construct a small checkout with canonical anchors and a native candidate."""
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.record = footprint.FEATURES / 'resource-footprint/footprint.md'
        for name in (self.record, self.record.with_name('source-comparison.md'), footprint.TEMPLATE, Path('development/checklist.md'),
                     Path('development/requirements.md')):
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes((footprint.ROOT / name).read_bytes())
        self.source = (self.root / self.record).read_text()
        self.gate = footprint.CandidateGate('TASK-01', ('peak',), ('Linux',))
        self.revision = '1' * 40
        self.artifacts = {'test.deb': hashlib.sha256(b'package').hexdigest()}
        self.report = self.root / 'peak.md'
        self.report.write_bytes(b'VM native process sampled peak 5 MiB')
        self.observation = dict(summary='peak.md', sha256=hashlib.sha256(self.report.read_bytes()).hexdigest(),
                                classification='Measured', reviewer='QA', decision='Pass')
        self.receipt = dict(task='TASK-01', revision=self.revision, system='Linux', architecture='x64',
                            artifacts=self.artifacts, observations={'peak': self.observation})

    def change(self, before: str, after: str) -> None:
        """Mutate only the temporary record, using the original as each case's baseline."""
        self.assertIn(before, self.source)
        (self.root / self.record).write_text(self.source.replace(before, after, 1))

    def verify(self) -> None:
        """Reconcile a candidate against the independently supplied target and package set."""
        (self.root / 'task-01-footprint.json').write_text(json.dumps(self.receipt))
        footprint.verify_candidate(self.root, self.gate, self.revision, 'Linux', 'x64', self.artifacts)

    def test_template_and_registered_record(self) -> None:
        """Planning succeeds without a package or profiler and fails if a section goes missing."""
        self.assertEqual(footprint.records(self.root)[0].observations, ())
        template = self.root / footprint.TEMPLATE
        template.write_text(template.read_text().replace('## Runtime memory\n', '## Unexpected\n'))
        with self.assertRaisesRegex(ValueError, 'missing section'):
            footprint.records(self.root)

    def test_record_rejections(self) -> None:
        """Require ownership, baseline, explicit classes, evidence and both original ARC links."""
        for before, after, reason in (
            ('| Scope and applicability | Developer |', '| Scope and applicability | |', 'seven populated'),
            ('Baseline: ', 'Before: ', 'baseline'),
            ('| Open | Planned | Unknown |', '| Open | Planned | 0 MiB |', 'Open requires'),
            ('| Open | Planned |', '| Guessed | Planned |', 'invalid classification'),
            ('| Estimated | Reviewed |', '| Measured | Reviewed |', 'local evidence'),
            ('| Estimated | Reviewed |', '| Estimated | Verified |', 'unsupported verified'),
            ('Requirement: ', 'Contract: ', 'Requirement link'),
            ('Release gate: ', 'Gate: ', 'Release gate link'),
            ('[REQ-FOOTPRINT-01](../../../../development/requirements.md#arc-req-footprint-01)',
             '[REQ-SIZE-01](../../../../development/requirements.md#arc-req-size-01)', 'does not own'),
            ('Candidate platforms: Inapplicable', 'Candidate platforms: Linux', 'required observations'),
        ):
            with self.subTest(reason=reason):
                self.change(before, after)
                with self.assertRaisesRegex(ValueError, reason):
                    footprint.check_record(self.root, self.record)

    def test_acceptance_requires_bound_artifacts(self) -> None:
        """Reject changed packages, target, revision, missing samples summary and missing required metrics."""
        self.verify()
        for field, value in (('revision', '2' * 40), ('artifacts', {'other.deb': '0' * 64}),
                             ('system', 'Windows'), ('architecture', 'arm64'), ('observations', {})):
            with self.subTest(field=field), patch.dict(self.receipt, {field: value}), self.assertRaises(ValueError):
                self.verify()

    def test_measurement_integrity_and_review(self) -> None:
        """An unsigned decision, estimate, unreviewed budget, absent report or changed bytes cannot pass."""
        for field, value in (('decision', 'Pending'), ('decision', 'Fail'), ('reviewer', ''),
                             ('classification', 'Estimated'), ('summary', '../unexpected'), ('sha256', '0' * 64)):
            with self.subTest(field=field), patch.dict(self.observation, {field: value}), self.assertRaises(ValueError):
                self.verify()
        self.report.unlink()
        with self.assertRaisesRegex(ValueError, 'missing or changed'):
            self.verify()

    def test_platform_specific_release_gate(self) -> None:
        """Require evidence only on declared targets and reject an unidentified platform."""
        self.change('Candidate observations: Inapplicable\nCandidate platforms: Inapplicable',
                    'Candidate observations: peak\nCandidate platforms: Linux')
        footprint.check_packages(self.root, self.root, 'Darwin', 'arm64', self.artifacts)
        with self.assertRaises(ValueError):
            footprint.check_packages(self.root, self.root, '', '', self.artifacts)
        with patch('tools.validation.footprint.subprocess.check_output', return_value=self.revision), \
                self.assertRaises(FileNotFoundError):
            footprint.check_packages(self.root, self.root, 'Linux', 'x64', self.artifacts)
