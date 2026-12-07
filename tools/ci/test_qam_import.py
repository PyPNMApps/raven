#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Verify the directly imported PyPNM resources used by the Rust QAM build."""

import hashlib
import json
import unittest
from datetime import date
from pathlib import Path

QAM_DIRECTORY = Path(__file__).resolve().parents[2] / "crates/core/resources/qam-table"


class QamImportTests(unittest.TestCase):
    """Check the shipped source boundary and exact bytes against reviewed provenance."""

    def test_provenance_identifies_the_import(self) -> None:
        """Require a reproducible PyPNM source location, commit and dated import."""
        manifest = json.loads((QAM_DIRECTORY / "provenance.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["repository"], "https://github.com/PyPNMApps/PyPNM")
        self.assertEqual(manifest["source"], "PyPNM/src/pypnm/support/qam-table")
        self.assertRegex(manifest["commit"], r"^[0-9a-f]{40}$")
        imported_on = manifest["imported_on"]
        self.assertEqual(date.fromisoformat(imported_on).isoformat(), imported_on)

    def test_component_inventory_and_upstream_bytes(self) -> None:
        """Catch missing, extra or changed tables, including the uncompiled 8-QAM table."""
        manifest = json.loads((QAM_DIRECTORY / "provenance.json").read_text(encoding="utf-8"))
        resources = manifest["files"]
        notices = manifest["license_files"]
        self.assertIn("ConstellationScalingFactors.txt", resources)
        self.assertIn("8QAM_table.txt", resources)
        self.assertEqual(set(notices), {"LICENSE", "NOTICE"})
        self.assertTrue(resources.keys().isdisjoint(notices))
        hashes = resources | notices
        files = {entry.name: entry for entry in QAM_DIRECTORY.iterdir()}
        self.assertEqual(files.keys(), hashes.keys() | {"README.md", "provenance.json"})
        for name, expected in hashes.items():
            with self.subTest(file=name):
                path = files[name]
                self.assertFalse(path.is_symlink())
                self.assertTrue(path.is_file())
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), expected)
