#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Installed Rust/Python golden codec parity, lossless wire edits and failure contracts."""

import hashlib
import json
import os
import subprocess
import unittest
from pathlib import Path

from raven_pnm import (
    CmtsUsOfdmaRxMer,
    CodecDocument,
    DecodeLimits,
    ParseFailure,
    PnmFile,
)
from raven_pnm._json import array_value, integer, json_object, object_value

ROOT = Path(__file__).resolve().parents[3]


class CodecTests(unittest.TestCase):
    """Run every golden entirely in memory after fixture loading, preserving canonical analysis."""

    def test_golden_cycle_and_rust_cli_parity_all_families(self) -> None:
        """Compare B0/B1/B2 and T1/T2 plus exact output from the independent Rust CLI surface."""
        manifest = json_object((ROOT / "tests/fixtures/codec/golden.json").read_text())
        for item in array_value(manifest["fixtures"]):
            fixture = object_value(item)
            with self.subTest(type=fixture["file_type"]):
                source = ROOT / str(fixture["path"])
                original = source.read_bytes()
                self.assertEqual(
                    hashlib.sha256(original).hexdigest(), fixture["sha256"]
                )
                first = CodecDocument.from_bytes(original)
                text = first.to_json()
                reconstructed = CodecDocument.from_json(text)
                binary = reconstructed.to_bytes()
                self.assertEqual(original, binary)
                second = CodecDocument.from_bytes(binary)
                self.assertEqual(text, second.to_json())
                self.assertEqual(
                    binary, CodecDocument.from_json(second.to_json()).to_bytes()
                )
                measurement = PnmFile.from_bytes(original).decode()
                self.assertEqual(measurement.to_json(), second.decode().to_json())
                self.assertEqual(measurement.to_codec().to_json(), text)
                self.assertEqual(
                    PnmFile.from_bytes(original).to_codec().to_json(), text
                )
                document = json_object(text)
                self.assertEqual(integer(document["schema_version"]), 1)
                self.assertEqual(
                    object_value(document["measurement"])["kind"], fixture["file_type"]
                )
                cli = Path(
                    os.environ.get(
                        "RAVEN_CODEC_DRIVER",
                        ROOT
                        / "target/release/examples"
                        / ("pnm_codec.exe" if os.name == "nt" else "pnm_codec"),
                    )
                )
                result = subprocess.run(
                    [str(cli), "inspect"],
                    input=original,
                    check=True,
                    capture_output=True,
                )
                native = json_object(result.stdout.decode())
                self.assertEqual(native["codec_json"], text)
                self.assertEqual(
                    bytes(integer(v) for v in array_value(native["encoded"])), binary
                )

    def test_edited_raw_values_use_real_encoder_not_saved_input(self) -> None:
        """Construct changed values through lossless JSON and verify existing Rust scientific interpretation."""
        capture = CodecDocument.from_bytes(
            (ROOT / "tests/fixtures/pypnm/tests/files/rxmer.bin").read_bytes()
        )
        document = json_object(capture.to_json())
        fields = object_value(object_value(document["measurement"])["fields"])
        raw = array_value(fields["raw_samples"])
        raw[0:2] = [144, 255]
        changed = CodecDocument.from_json(json.dumps(document))
        measured = json_object(changed.decode().to_json())
        self.assertEqual(array_value(measured["values"])[:2], [36.0, None])
        self.assertNotEqual(changed.to_bytes(), capture.to_bytes())

    def test_json_shape_schema_limits_and_structured_errors(self) -> None:
        """Keep strict typed text and every selected resource budget authoritative in Rust."""
        source = (
            ROOT / "tests/fixtures/synthetic/cmts-upstream-rxmer/golden.bin"
        ).read_bytes()
        doc = CodecDocument.from_bytes(source)
        for text in (
            "{}",
            '{"schema_version": true}',
            doc.to_json().replace('"schema_version": 1', '"schema_version": 99'),
            doc.to_json().replace(
                '"schema_version": 1', '"unexpected":1,"schema_version": 1'
            ),
        ):
            with self.assertRaises(ParseFailure):
                CodecDocument.from_json(text)
        for limits in (DecodeLimits(max_input_bytes=4), DecodeLimits(max_samples=0)):
            with self.assertRaises(ParseFailure) as failure:
                CodecDocument.from_bytes(source, limits=limits)
            self.assertEqual(failure.exception.code, "LimitExceeded")
        with self.assertRaises(ParseFailure):
            CodecDocument.from_json(
                doc.to_json(), limits=DecodeLimits(max_json_bytes=8)
            )
        del source
        self.assertEqual(
            doc.to_bytes(), CodecDocument.from_json(doc.to_json()).to_bytes()
        )

    def test_standalone_module_cli_decodes_without_desktop_and_preserves_binary(
        self,
    ) -> None:
        """The wheel's console interface works with only Python and the native core."""
        import sys
        import tempfile

        source = ROOT / "tests/fixtures/synthetic/cmts-upstream-rxmer/golden.bin"
        decoded = subprocess.run(
            [sys.executable, "-I", "-m", "raven_pnm.codec_cli", "decode", str(source)],
            check=True,
            capture_output=True,
        )
        with tempfile.TemporaryDirectory() as directory:
            text = Path(directory) / "capture.codec.json"
            text.write_bytes(decoded.stdout)
            restored = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    "-m",
                    "raven_pnm.codec_cli",
                    "encode",
                    str(text),
                ],
                check=True,
                capture_output=True,
            )
            self.assertEqual(restored.stdout, source.read_bytes())
            output = Path(directory) / "restored.bin"
            result = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    "-m",
                    "raven_pnm.codec_cli",
                    "encode",
                    str(text),
                    "--output",
                    str(output),
                ],
                capture_output=True,
            )
            self.assertEqual(result.returncode, 0)
            self.assertEqual(output.read_bytes(), source.read_bytes())
            self.assertNotEqual(
                subprocess.run(
                    [
                        sys.executable,
                        "-I",
                        "-m",
                        "raven_pnm.codec_cli",
                        "encode",
                        str(text),
                        "--output",
                        str(output),
                    ],
                    capture_output=True,
                ).returncode,
                0,
            )

    def test_cmts_raw_padding_minor_and_unknown_wire_code_survive_text(self) -> None:
        """CMTS native reconstruction retains vendor minor, opaque padding and raw PreEq value."""
        original = (
            ROOT / "tests/fixtures/synthetic/cmts-upstream-rxmer/golden.bin"
        ).read_bytes()
        text = json_object(CodecDocument.from_bytes(original).to_json())
        object_value(object_value(text["header"])["format_version"])["minor"] = 37
        fields = object_value(object_value(text["measurement"])["fields"])
        array_value(fields["ccap_id_raw"])[-1] = 171
        fields["pre_eq_raw"] = 17
        document = CodecDocument.from_json(json.dumps(text))
        self.assertEqual(
            document.to_json(), CodecDocument.from_bytes(document.to_bytes()).to_json()
        )
        measured = document.decode()
        if not isinstance(measured, CmtsUsOfdmaRxMer):
            self.fail("Expected a CMTS measurement")
        self.assertEqual(measured.metadata["pre_eq_raw"], 17)
