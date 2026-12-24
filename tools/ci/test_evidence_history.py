#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Exercise ARC history validation in isolated, history-free checkouts."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.development import arc
from tools.development import evidence_history as history


class HistoryTests(unittest.TestCase):
    """Require original bytes and task identity independently of current acceptance."""

    def setUp(self) -> None:
        """Create one historical receipt and a counted task link in a temporary tree."""
        self.workspace = tempfile.TemporaryDirectory()
        self.addCleanup(self.workspace.cleanup)
        self.root = Path(self.workspace.name)
        self.name = 'docs/development/old.json'
        self.data = {'task': 'CHECK-1', 'scope': 'μs', 'source_sha256': {'test.py': 'a' * 64}}
        self.raw = (json.dumps(self.data, ensure_ascii=False, indent=2) + '\n').encode()
        self.items = {self.name: ('CHECK-1', 'old', self.raw)}
        self.batch = history.pack(self.items)
        self.path = history.DIRECTORY + '/' + hashlib.sha256(self.batch).hexdigest() + '.json'
        self.file = self.root / self.path
        self.file.parent.mkdir(parents=True)
        self.file.write_bytes(self.batch)
        self.record = arc.Record('CHECK-1', 'task', 'development/checklist.md', 'check', '',
                                 {'Archived evidence': f'[1 record](../{self.path})'}, '')

    def check(self) -> None:
        """Exercise the same checklist path used in ARC graph validation."""
        arc._archived_evidence(self.root, {'CHECK-1': self.record})

    def test_exact_recovery_and_shared_sources(self) -> None:
        """Round-trip UTF-8 and share one repeated fingerprint across records."""
        self.check()
        self.file.write_bytes(self.batch.replace(b'\n', b'\r\n'))
        self.assertEqual(history.read_batch(self.file), self.items)
        self.items['docs/development/older.json'] = ('CHECK-1', 'other', self.raw)
        packed = history.pack(self.items)
        self.assertEqual(len(json.loads(packed)['sources']), 1)
        self.assertEqual(history.unpack(packed), self.items)

    def test_rejects_changed_archive_or_reconstructed_bytes(self) -> None:
        """Independently detect container and reconstructed receipt corruption."""
        self.file.write_bytes(self.batch + b' ')
        with self.assertRaisesRegex(ValueError, 'fingerprint'):
            self.check()
        with self.assertRaisesRegex(ValueError, 'historical bytes'):
            history.unpack(self.batch.replace(b'test.py', b'other.py'))
        with self.assertRaisesRegex(ValueError, 'preserve'):
            history.pack({self.name: ('CHECK-1', 'label', self.raw.rstrip())})

    def test_bad_indices_duplicates_and_unsafe_paths(self) -> None:
        """Reject negative, boolean, repeated and out-of-range references and escaping paths."""
        for indices in ([-1], [True], [1], [0, 0], ['0']):
            batch = json.loads(self.batch)
            batch['receipts'][0]['record']['source_sha256'] = indices
            with self.subTest(indices=indices), self.assertRaises(ValueError):
                history.unpack(json.dumps(batch).encode())
        batch = json.loads(self.batch)
        batch['receipts'] *= 2
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            history.unpack(json.dumps(batch).encode())
        with self.assertRaisesRegex(ValueError, 'historical receipt'):
            history.unpack(self.batch.replace(b'old.json', b'../evil.json'))

    def test_owner_count_and_ambiguity(self) -> None:
        """Reject a task count mismatch and any duplicate standalone copy."""
        self.record.fields['Archived evidence'] = f'[2 records](../{self.path})'
        with self.assertRaisesRegex(ValueError, 'task counts'):
            self.check()
        self.record.fields['Archived evidence'] = f'[1 record](../{self.path})'
        (self.root / self.name).write_bytes(self.raw)
        with self.assertRaisesRegex(ValueError, 'Ambiguous'):
            self.check()

    def test_archived_predecessor_and_current_acceptance(self) -> None:
        """Check predecessor hashes while retaining the separate current success requirement."""
        self.record.fields['Evidence'] = f'[receipt](../{self.path})'
        with self.assertRaisesRegex(ValueError, 'cannot replace'):
            self.check()
        self.record.fields['Evidence'] = '[receipt](../current.json)'
        data = {'task': 'CHECK-1', 'prior_evidence': {'path': self.name, 'sha256': 'a' * 64}}
        current = self.root / 'current.json'
        current.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, 'predecessor'):
            self.check()
        data['prior_evidence']['sha256'] = hashlib.sha256(self.raw).hexdigest()
        current.write_text(json.dumps(data))
        self.check()
        with self.assertRaisesRegex(ValueError, 'failure result'):
            arc.evidence(self.root, self.record)
