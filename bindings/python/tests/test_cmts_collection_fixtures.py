#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Installed file-layer API and codec fidelity for the mixed synthetic collection."""

import hashlib
import unittest
from pathlib import Path

from raven_pnm import CodecDocument, ParseFailure, PnmFile
from raven_pnm._json import array_value, json_object, object_value, text

ROOT = Path(__file__).resolve().parents[3]
FIXTURES = ROOT / "tests/fixtures/synthetic/cmts-rxmer-collection"


class CmtsCollectionFixtureTests(unittest.TestCase):
    """Retain Python import/wire contracts while collection calculations stay in Rust."""

    def test_mixed_fixture_manifest_hashes_and_native_positive_negative_contracts(self) -> None:
        """Keep all valid raw files exact and reject the deliberately truncated capture."""
        manifest = json_object((FIXTURES / "manifest.json").read_text())
        for entry in array_value(manifest["files"]):
            fixture = object_value(entry)
            with self.subTest(path=fixture["path"]):
                original = (FIXTURES / text(fixture["path"])).read_bytes()
                self.assertEqual(hashlib.sha256(original).hexdigest(), text(fixture["sha256"]))
                if text(fixture["path"]).endswith("truncated-pnn105.bin"):
                    with self.assertRaises(ParseFailure) as failure:
                        PnmFile.from_bytes(original).decode()
                    self.assertEqual(failure.exception.code, "Truncated")
                    continue
                document = CodecDocument.from_bytes(original)
                encoded = CodecDocument.from_json(document.to_json()).to_bytes()
                self.assertEqual(encoded, original)
                self.assertEqual(document.decode().to_json(), PnmFile.from_bytes(original).decode().to_json())
