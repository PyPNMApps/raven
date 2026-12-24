# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
"""Installed experimental SID binding and original-capture regressions."""
import json
import unittest
from pathlib import Path

from raven_pnm import ParseFailure, SpectrumAnalysis
from raven_pnm.sid import (
    Band,
    BinUse,
    Config,
    Context,
    Status,
    analyze,
    analyze_evidence,
)

FILES = Path(__file__).resolve().parents[3] / 'tests/fixtures/pypnm/tests/files'


class SidTests(unittest.TestCase):
    """The native report is separate from both PNN9 measurement representations."""

    def test_original_and_analysis(self) -> None:
        """Exercise the public Sphinx example and inspect native, unrounded provenance."""
        capture = SpectrumAnalysis.from_file(FILES / 'spectrum_analyzer.bin')
        original = capture.to_json()
        report = analyze(capture)
        self.assertEqual(report.maturity, 'experimental')
        self.assertEqual(report.source.spacing_hz, 29296.875)
        self.assertEqual(report.source.bin_count, len(capture.bins))
        self.assertEqual(report.to_json(), analyze(capture).to_json())
        self.assertEqual(json.loads(report.to_json())['unique_affected_bins'], report.unique_affected_bins)
        self.assertEqual(original, capture.to_json())
        self.assertEqual(capture.to_codec().to_bytes(), capture.original_bytes())

    def test_mask_and_pairing(self) -> None:
        """A matched identical spectrum has no changes. A masked one has no evidence."""
        capture = SpectrumAnalysis.from_file(FILES / 'spectrum_analyzer.bin')
        mask = [BinUse.UNKNOWN] * len(capture.bins)
        self.assertEqual(analyze(capture, selection=mask).status, Status.INSUFFICIENT_EVIDENCE)
        mask[5100:5300] = [BinUse.DOWNSTREAM] * 200
        result = analyze(capture, reference=capture, selection=mask)
        self.assertEqual(result.status, Status.NO_CANDIDATES)
        self.assertEqual(result.analyzed_ranges[0].first_bin, 5100)
        self.assertEqual(result.analyzed_ranges[0].last_bin, 5299)
        self.assertEqual(result.source.reference_time, result.source.capture_time)

    def test_invalid_inputs(self) -> None:
        """Report native parser errors separately from invalid analysis settings."""
        capture = SpectrumAnalysis.from_file(FILES / 'spectrum_analyzer.bin')
        with self.assertRaises(ParseFailure):
            SpectrumAnalysis.from_bytes(capture.original_bytes()[:-1])
        with self.assertRaises(ParseFailure):
            SpectrumAnalysis.from_file(FILES / 'rxmer.bin')
        with self.assertRaisesRegex(ValueError, 'MaskLength'):
            analyze(capture, selection=[])
        with self.assertRaisesRegex(ValueError, 'InvalidConfiguration'):
            analyze(capture, config=Config(min_change_db=float('nan')))

    def test_expanded_native(self) -> None:
        """Check nested bytes, original membership, unavailable inputs and bad context."""
        capture = SpectrumAnalysis.from_file(FILES / 'spectrum_analyzer.bin')
        context = Context(bands=(Band(0, 2000000000, 'sample'),))
        report = analyze_evidence(capture, context=context)
        self.assertEqual(report.schema_version, '2.0')
        self.assertEqual(report.baseline.to_json(), analyze(capture).to_json())
        self.assertEqual(report.to_json(), analyze_evidence(capture, context=context).to_json())
        self.assertEqual(len(report.findings), len(json.loads(report.to_json())['findings']))
        for finding in report.findings:
            self.assertEqual(finding.overlapping_bands, ('sample',))
            self.assertEqual(finding.bin_count, sum(r.last_bin - r.first_bin + 1 for r in finding.ranges))
        masked = analyze_evidence(capture, selection=[BinUse.UNKNOWN] * len(capture.bins))
        self.assertEqual(masked.status, Status.INSUFFICIENT_EVIDENCE)
        with self.assertRaisesRegex(ValueError, 'InvalidConfiguration'):
            analyze_evidence(capture, context=Context(carriers_hz=(0,)))
