#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Run the external integration guide against the installed wheel and public fixtures."""
import ast
import inspect
import pydoc
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import raven_pnm
from raven_pnm import CodecDocument, PnmFile

ROOT = Path(__file__).resolve().parents[3]
EXAMPLE = ROOT / 'bindings/python/examples/inspect_capture.py'
GOLDEN = ROOT / 'tests/fixtures/synthetic/cmts-upstream-rxmer/golden.bin'


class PublicGuideTests(unittest.TestCase):
    """Exercise the documented consumer paths independently of desktop or live equipment."""

    def test_example_from_an_external_directory(self) -> None:
        """Keep a valid zero, an unavailable carrier and parse/file errors distinguishable."""
        with TemporaryDirectory() as directory:
            consumer = Path(directory)
            script = consumer / EXAMPLE.name
            shutil.copyfile(EXAMPLE, script)
            # Deliberately give the capture an unrelated name; wire identity must win.
            capture = consumer / 'input.data'
            shutil.copyfile(GOLDEN, capture)
            command = [sys.executable, '-I', str(script), capture.name]
            result = subprocess.run(command, cwd=consumer, capture_output=True, text=True, check=True)
            self.assertIn('CmtsUsOfdmaRxMer', result.stdout)
            self.assertIn(' Hz: 0 dB', result.stdout)
            self.assertIn(' Hz: unavailable', result.stdout)
            self.assertIn("'arithmetic_mean_db': 21.875", result.stdout)
            capture.write_bytes(b'x')
            invalid = subprocess.run(command, cwd=consumer, capture_output=True, text=True)
            self.assertEqual(invalid.returncode, 2)
            self.assertIn('at byte', invalid.stderr)
            capture.unlink()
            missing = subprocess.run(command, cwd=consumer, capture_output=True, text=True)
            self.assertEqual(missing.returncode, 1)
            self.assertIn('Cannot read capture', missing.stderr)

    def test_reference_and_codec_factories(self) -> None:
        """Verify documented keyword-only limits, real reference symbols and lossless export."""
        for factory, required in ((PnmFile.from_file, 'path'), (PnmFile.from_bytes, 'capture_bytes'),
                                  (CodecDocument.from_json, 'text')):
            parameters = inspect.signature(factory).parameters
            self.assertEqual(list(parameters), [required, 'limits'])
            self.assertIs(parameters['limits'].kind, inspect.Parameter.KEYWORD_ONLY)
            self.assertIsNone(parameters['limits'].default)
        reference = pydoc.HTMLDoc().docmodule(raven_pnm)
        for name in raven_pnm.__all__:
            with self.subTest(name=name):
                self.assertTrue(hasattr(raven_pnm, name))
                self.assertIn(name, reference)
        package = Path(raven_pnm.__file__).parent
        stub = ast.parse((package / '_native.pyi').read_text(encoding='utf-8'))
        failure = next(node for node in stub.body if isinstance(node, ast.ClassDef)
                       and node.name == 'ParseFailure')
        fields = {node.target.id for node in failure.body if isinstance(node, ast.AnnAssign)
                  and isinstance(node.target, ast.Name)}
        self.assertEqual(fields, {'code', 'field', 'offset'})
        wire = PnmFile.from_file(GOLDEN)
        restored = CodecDocument.from_json(wire.to_codec().to_json())
        self.assertEqual(restored.to_bytes(), GOLDEN.read_bytes())
        self.assertEqual(restored.decode().to_json(), wire.decode().to_json())
