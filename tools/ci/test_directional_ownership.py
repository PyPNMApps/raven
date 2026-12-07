#!/usr/bin/env python3
#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Protect directional owners, compatibility imports and single Qt registration."""
import json
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAP = ROOT / 'docs/development/features/direction-workspaces/migration-map.json'


class DirectionalOwnershipTests(unittest.TestCase):
    """Verify physical ownership without substituting for scientific/native tests."""

    def test_qml_compatibility_paths_are_embedded_but_not_registered_twice(self) -> None:
        """Old source/resource URLs forward to exactly one registered implementation."""
        build = (ROOT / 'apps/qt/build.rs').read_text()
        aliases = {entry.attrib['alias']: entry.text for group in
                   ET.parse(ROOT / 'apps/qt/branding.qrc').getroot()
                   if group.attrib['prefix'] == '/qt/qml/Pnm/Viewer' for entry in group}
        for entry in json.loads(MAP.read_text())['entries']:
            old, new = entry['original'], entry['proposed']
            if not old.endswith('.qml'):
                continue
            with self.subTest(component=old):
                original = Path(old).relative_to('apps/qt').as_posix()
                actual = Path(new).relative_to('apps/qt').as_posix()
                self.assertEqual(build.count('"' + actual + '"'), 1)
                self.assertNotIn('"' + original + '"', build)
                self.assertEqual(aliases[original], original)
                facade = (ROOT / old).read_text()
                self.assertIn(' as Implementation', facade)
                self.assertIn('Implementation.' + Path(old).stem + ' {}', facade)
                self.assertNotIn('function ', facade)

    def test_actual_qml_imports_do_not_depend_on_legacy_root_facades(self) -> None:
        """Shared property/control types resolve through their canonical directories."""
        facades = {entry['original'] for entry in json.loads(MAP.read_text())['entries']}
        qml_root = ROOT / 'apps/qt/qml'
        for source in qml_root.rglob('*.qml'):
            if source.relative_to(ROOT).as_posix() in facades:
                continue
            for target in re.findall(r'^import "([^"]+)"', source.read_text(), re.M):
                destination = (source.parent / target).resolve()
                with self.subTest(source=source, target=target):
                    self.assertTrue(destination.is_dir())
                    self.assertNotEqual(destination, qml_root)

    def test_rust_legacy_paths_are_explicit_reexports(self) -> None:
        """Public paths stay present; scientific implementations exist only in owners."""
        for entry in json.loads(MAP.read_text())['entries']:
            old, new = entry['original'], entry['proposed']
            if not old.endswith('.rs'):
                continue
            with self.subTest(source=old):
                facade = (ROOT / old).read_text()
                self.assertIn('pub use crate::pnm::analysis::', facade)
                self.assertNotIn('pub struct ', facade)
                self.assertNotIn('pub fn ', facade)
                self.assertTrue((ROOT / new).is_file())
                self.assertGreater((ROOT / new).stat().st_size, len(facade))

    def test_registered_qml_type_names_remain_unique(self) -> None:
        """A moved type cannot accidentally acquire a second URI registration."""
        build = (ROOT / 'apps/qt/build.rs').read_text()
        paths = re.findall(r'"(qml/[^\"]+\.qml)"', build)
        names = [Path(path).stem for path in paths]
        self.assertEqual(len(names), len(set(names)))
        self.assertIn('"Pnm.Viewer"', build)
        self.assertIn('qml/Main.qml', paths)


if __name__ == '__main__':
    unittest.main()
