# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
"""Regression tests for installed-package admission and public documentation freshness."""
import json
import shutil
import subprocess
import tempfile
import unittest
from importlib import metadata
from pathlib import Path
from unittest.mock import patch

from tools.validation import sphinx_docs, sphinx_html, sphinx_wheel

ROOT = Path(__file__).resolve().parents[2]


class SphinxDocumentationTests(unittest.TestCase):
    """Exercise failures offline without modifying the distributable checkout."""

    def test_compare_accounts_for_every_byte_and_path(self) -> None:
        """Checking leaves the public tree intact on identical and differing input."""
        with tempfile.TemporaryDirectory() as folder:
            public, candidate = Path(folder) / 'public', Path(folder) / 'candidate'
            public.mkdir()
            (public / 'same').write_bytes(b'reference')
            shutil.copytree(public, candidate)
            sphinx_docs.compare(candidate, public)
            (public / 'stale').touch()
            (candidate / 'missing').touch()
            (candidate / 'same').write_bytes(b'new')
            before = sphinx_docs.manifest(public)
            with self.assertRaisesRegex(ValueError, 'missing, same, stale'):
                sphinx_docs.compare(candidate, public)
            self.assertEqual(before, sphinx_docs.manifest(public))

    def test_generate_replaces_old_files_and_check_only_compares(self) -> None:
        """Exercise repeat generation and stale-output handling with an offline compiler fixture."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            public = root / 'docs/generated/python-api'
            public.mkdir(parents=True)
            (public / 'obsolete').touch()

            def render(command: list[str], **kwargs: object) -> None:
                destination = Path(command[-1])
                destination.mkdir()
                (destination / '.buildinfo').touch()
                (destination / 'index.html').write_bytes(b'<title>Fixture</title>')

            with patch('scripts.platform_support.require_python'), patch.object(sphinx_docs, 'verify_pins'), \
                    patch.object(sphinx_wheel, 'ensure_install'), patch.object(sphinx_docs, 'notices'), \
                    patch.object(sphinx_html, 'validate_site'), patch.object(subprocess, 'run', side_effect=render):
                sphinx_docs.build(root, check=False)
                first = sphinx_docs.manifest(public)
                self.assertEqual(set(first), {'index.html'})
                sphinx_docs.build(root, check=False)
                sphinx_docs.build(root, check=True)
                self.assertEqual(first, sphinx_docs.manifest(public))
                (public / 'index.html').write_bytes(b'out of date')
                with self.assertRaisesRegex(ValueError, 'index.html'):
                    sphinx_docs.build(root, check=True)
                self.assertEqual((public / 'index.html').read_bytes(), b'out of date')

    def test_wrong_or_missing_dependency_is_fatal(self) -> None:
        """The documentation lock is verified before any build."""
        with patch.object(metadata, 'version', return_value='0'), self.assertRaisesRegex(ValueError, 'Expected'):
            sphinx_docs.verify_pins(ROOT)
        with patch.object(metadata, 'version', side_effect=metadata.PackageNotFoundError), \
                self.assertRaises(metadata.PackageNotFoundError):
            sphinx_docs.verify_pins(ROOT)

    def test_old_source_or_wrong_install_requires_rebuild(self) -> None:
        """A matching version string alone cannot attest an installed wheel."""
        with tempfile.TemporaryDirectory() as folder:
            receipt = Path(folder) / 'receipt.json'
            receipt.write_text(json.dumps({'source_sha256': 'old'}))
            with patch.object(metadata, 'distribution') as probe:
                self.assertFalse(sphinx_wheel.matches_install(ROOT, 'new', receipt))
                probe.assert_not_called()
            with patch.object(metadata, 'distribution', side_effect=metadata.PackageNotFoundError):
                self.assertFalse(sphinx_wheel.matches_install(ROOT, 'old', receipt))

    def test_sphinx_and_wheel_failures_preserve_last_good_build(self) -> None:
        """A native build error or a Sphinx warning-as-error propagates to QA."""
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            public = root / 'docs/generated/python-api'
            public.mkdir(parents=True)
            (public / 'index.html').write_text('last successful build')
            before = sphinx_docs.manifest(public)
            with patch('scripts.platform_support.require_python'), patch.object(sphinx_docs, 'verify_pins'), \
                    patch.object(sphinx_wheel, 'ensure_install') as install, patch.object(subprocess, 'run') as run:
                install.side_effect = RuntimeError('wheel build failed')
                with self.assertRaisesRegex(RuntimeError, 'wheel build failed'):
                    sphinx_docs.build(root, check=False)
                run.assert_not_called()
                install.side_effect = None
                run.side_effect = subprocess.CalledProcessError(1, 'sphinx')
                with self.assertRaises(subprocess.CalledProcessError):
                    sphinx_docs.build(root, check=True)
                self.assertIn('-W', run.call_args.args[0])
            self.assertEqual(before, sphinx_docs.manifest(public))

    def test_broken_fragment_and_missing_asset_are_rejected(self) -> None:
        """Resolve each page at its final location while inspecting an isolated candidate."""
        public = ROOT / 'docs/generated/python-api'
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder) / 'candidate'
            shutil.copytree(public, copy)
            index = copy / 'index.html'
            original = index.read_text(encoding='utf-8')
            for link, message in (('upstream.html#missing-id', 'Broken HTML fragment'),
                                  ('_static/missing.css', 'Missing site resource')):
                with self.subTest(link=link), self.assertRaisesRegex(ValueError, message):
                    index.write_text(original + f'<a href="{link}">test</a>', encoding='utf-8')
                    sphinx_html.validate_site(copy, public, Path(folder))

    def test_full_checks_use_standalone_verifier_and_git_boundaries(self) -> None:
        """Local and hosted full checks use one read-only entry and ignore intermediates."""
        for name in ('.github/workflows/native-checks.yml', '.github/workflows/ci.yml'):
            source = (ROOT / name).read_text()
            self.assertEqual(source.count('bash scripts/generate-api-docs.sh --check'), 1)
        for path, expected in [('local/docs/sphinx/build/cache', 0), ('docs/generated/python-api/index.html', 1)]:
            self.assertEqual(subprocess.run(['git', 'check-ignore', '-q', '--no-index', path], cwd=ROOT).returncode, expected)


if __name__ == '__main__':
    unittest.main()
