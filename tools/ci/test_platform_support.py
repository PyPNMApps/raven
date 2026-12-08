#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Cross-check native compatibility declarations against the RAVEN policy."""
import json
import re
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.platform_support import POLICY, lifecycle, require_ubuntu, require_version


class PlatformSupportTests(unittest.TestCase):
    """Exercise retired, supported and future environments without provisioning."""

    def test_ubuntu_lifecycle(self) -> None:
        """Only approved LTS versions on the supported CPU architectures qualify."""
        for version in ('18.04', '20.04', '22.04'):
            with self.assertRaisesRegex(ValueError, 'RETIRED.*24.04'):
                require_ubuntu('ubuntu', version, 'x86_64')
        for version in ('24.04', '26.04'):
            for machine in ('x86_64', 'aarch64'):
                require_ubuntu('ubuntu', version, machine)
        for version in ('24.10', '28.04', 'rolling', ''):
            with self.assertRaisesRegex(ValueError, 'NOT_VALIDATED'):
                require_ubuntu('ubuntu', version, 'x86_64')
        for distribution, machine in [('debian', 'x86_64'), ('ubuntu', 'riscv64')]:
            with self.assertRaises(ValueError):
                require_ubuntu(distribution, '24.04', machine)
        require_ubuntu('ubuntu', '24.04', 'x86_64', producer=True)
        for version, machine in [('26.04', 'x86_64'), ('24.04', 'aarch64')]:
            with self.assertRaisesRegex(ValueError, 'Build Linux packages'):
                require_ubuntu('ubuntu', version, machine, producer=True)

    def test_cpython_lifecycle(self) -> None:
        """Historical and future interpreters must not silently gain admission."""
        self.assertEqual(lifecycle('cpython', '3.12'), 'MINIMUM_BASELINE')
        for version in ('3.9', '3.10', '3.11'):
            with self.assertRaisesRegex(ValueError, 'RETIRED'):
                require_version('cpython', version)
        for version in ('3.12', '3.13', '3.14'):
            require_version('cpython', version)
        for version in ('3.15', '4.0', 'unknown'):
            with self.assertRaisesRegex(ValueError, 'NOT_VALIDATED'):
                require_version('cpython', version)

    def test_reviewed_exception_is_limited_to_its_declared_scope(self) -> None:
        """A development waiver may never promote an interpreter, package or release."""
        today = date.today()
        entry = dict(project='raven', family='cpython', version='3.11', scope='python-qa',
                     approved_by='fixture reviewer', owner='fixture maintainer', justification='test',
                     compatibility_obligations='fixture only', validation='fixture suite',
                     retirement_condition='end of fixture', effective=str(today), review=str(today))
        with patch.dict(POLICY, exceptions=[entry]):
            require_version('cpython', '3.11', scope='python-qa')
            self.assertEqual(lifecycle('cpython', '3.11'), 'RETIRED')
            with self.assertRaisesRegex(ValueError, 'RETIRED'):
                require_version('cpython', '3.11')
            with self.assertRaisesRegex(ValueError, 'RETIRED'):
                require_version('cpython', '3.10', scope='python-qa')
            entry['review'] = str(today - timedelta(days=1))
            with self.assertRaisesRegex(ValueError, 'RETIRED'):
                require_version('cpython', '3.11', scope='python-qa')
            entry.update(family='ubuntu', version='22.04', scope='development', review=str(today))
            require_ubuntu('ubuntu', '22.04', 'x86_64', development=True)
            with self.assertRaisesRegex(ValueError, 'RETIRED'):
                require_ubuntu('ubuntu', '22.04', 'x86_64', producer=True)
            entry.pop('approved_by')
            with self.assertRaisesRegex(ValueError, 'Incomplete'):
                require_ubuntu('ubuntu', '22.04', 'x86_64', development=True)

    def test_python_native_declarations(self) -> None:
        """Reject drift in installability, ABI, tool targeting and wheel test coverage."""
        rule = POLICY['cpython']
        minimum = rule['minimum']
        latest_major, latest_minor = map(int, rule['supported'][-1].split('.'))
        specifier = f'>={minimum},<{latest_major}.{latest_minor + 1}'
        self.assertIn(f'requires-python = "{specifier}"', (ROOT / 'bindings/python/pyproject.toml').read_text())
        digits = minimum.replace('.', '')
        self.assertIn(f'abi3-py{digits}', (ROOT / 'bindings/python/Cargo.toml').read_text())
        configuration = (ROOT / 'pyproject.toml').read_text()
        self.assertIn(f'target-version = "py{digits}"', configuration)
        self.assertIn(f'python_version = "{minimum}"', configuration)
        wheel = (ROOT / '.github/workflows/python-package.yml').read_text()
        self.assertIn(f"python-version: '{minimum}'", wheel)
        expected = ', '.join(repr(version) for version in rule['supported'] if version != minimum)
        self.assertIn(f'python: [{expected}]', wheel)

    def test_native_release_matrices(self) -> None:
        """Keep both CI call paths, producer, lifecycle and independent native targets aligned."""
        flows = ROOT / '.github/workflows'
        native = (flows / 'native-checks.yml').read_text()
        ci = (flows / 'ci.yml').read_text()
        ubuntu = ['ubuntu-' + version for version in POLICY['ubuntu']['supported']]
        others = ['windows-2022', 'macos-15', 'macos-15-intel']
        all_hosts = ubuntu + others
        self.assertEqual(json.loads(re.search(r"default: '(\[.*?\])'", native)[1]), all_hosts)
        self.assertIn('os: [' + ', '.join(ubuntu) + ']', native)
        calls = [json.loads(value) for value in re.findall(r"'(\[\"ubuntu-[^']+\])'", ci)]
        self.assertEqual(calls, [[ubuntu[0]], all_hosts[1:], all_hosts])
        for workflow in flows.glob('*.yml'):
            self.assertNotIn('ubuntu-22.04', workflow.read_text(), workflow.name)
