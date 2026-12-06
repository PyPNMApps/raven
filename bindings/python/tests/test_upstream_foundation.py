#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Installed native parity for coherent synthetic OFDMA input captures."""

import hashlib
import os
import subprocess
import unittest
from pathlib import Path

from raven_pnm import (
    CmtsUsOfdmaRxMer,
    CodecDocument,
    PnmFile,
    UsOfdmaPreEq,
    UsOfdmaPreEqLastUpdate,
)
from raven_pnm._json import array_value, integer, json_object, object_value, text

ROOT = Path(__file__).resolve().parents[3]
FIXTURES = ROOT / "tests/fixtures/synthetic/upstream-foundation"


class UpstreamFoundationTests(unittest.TestCase):
    """Verify new captures against literal expectations and the installed Rust codec."""

    def test_manifest_hashes_byte_cycles_and_independent_cli_parity(self) -> None:
        """Preserve full-channel bytes, source identities and current/last distinctions."""
        manifest = json_object((FIXTURES / "manifest.json").read_text())
        driver = Path(os.environ.get("RAVEN_CODEC_DRIVER", ROOT / "target/release/examples" / ("pnm_codec.exe" if os.name == "nt" else "pnm_codec")))
        for entry in array_value(manifest["files"]):
            fixture = object_value(entry)
            with self.subTest(path=fixture["path"]):
                original = (FIXTURES / text(fixture["path"])).read_bytes()
                self.assertEqual(hashlib.sha256(original).hexdigest(), text(fixture["sha256"]))
                self.assertEqual(len(original), integer(fixture["byte_count"]))
                first = CodecDocument.from_bytes(original)
                wire = first.to_json()
                rebuilt = CodecDocument.from_json(wire).to_bytes()
                self.assertEqual(original, rebuilt)
                self.assertEqual(wire, CodecDocument.from_bytes(rebuilt).to_json())
                measurement = PnmFile.from_bytes(original).decode()
                self.assertEqual(measurement.to_json(), first.decode().to_json())
                result = subprocess.run([str(driver), "inspect"], input=original, capture_output=True, check=True)
                native = json_object(result.stdout.decode())
                self.assertEqual(native["codec_json"], wire)
                self.assertEqual(bytes(integer(value) for value in array_value(native["encoded"])), original)
                if isinstance(measurement, CmtsUsOfdmaRxMer):
                    self.assertEqual(len(measurement.samples), 3800)
                    self.assertEqual(measurement.samples[-1].frequency_hz, 108_675_000)
                    self.assertEqual(measurement.statistics["arithmetic_mean_db"], 36.0)
                if text(fixture["path"]) == "pre-eq-b-last-update.bin":
                    self.assertIsInstance(measurement, UsOfdmaPreEqLastUpdate)
                elif text(fixture["pnm_type"]) == "PNN6":
                    self.assertIsInstance(measurement, UsOfdmaPreEq)
                if isinstance(measurement, (UsOfdmaPreEq, UsOfdmaPreEqLastUpdate)):
                    self.assertEqual(measurement.metadata["sample_count"], 3800)
                    self.assertEqual(measurement.metadata["cmts_mac_address"], "00:ca:00:00:00:01")
                    self.assertEqual(measurement.raw_iq, original[34:])
