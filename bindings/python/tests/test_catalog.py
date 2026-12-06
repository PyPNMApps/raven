#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Installed full-catalog typing, canonical Rust/CLI parity, errors and lifetime tests."""
import gc
import hashlib
import json
import os
import pickle
import struct
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Sequence
from dataclasses import FrozenInstanceError, dataclass
from pathlib import Path
from typing import TypeAlias

import raven_pnm
from raven_pnm import (
    CmtsUsOfdmaRxMer,
    ComplexSample,
    DecodedMeasurement,
    DecodeLimits,
    DsChannelEstimation,
    DsConstellationDisplay,
    DsFecSummary,
    DsHistogram,
    DsModulationProfile,
    DsOfdmRxMer,
    FecInterval,
    HistogramBin,
    LatencyInterval,
    LatencyReport,
    ParseFailure,
    PnmFile,
    PnmFileType,
    RangeScheme,
    RxMerSample,
    SkipScheme,
    SpectrumAnalysis,
    SpectrumBin,
    UsOfdmaPreEq,
    UsOfdmaPreEqLastUpdate,
    supported_formats,
)
from raven_pnm._json import JsonObject, array_value, integer, json_object, object_value
from raven_pnm._native import NativePnmFile
from raven_pnm.common import FrequencyStatus, ParseErrorCode
from raven_pnm.complex import CoefficientFormat
from raven_pnm.histogram import HistogramSeries
from raven_pnm.measurement import Measurement, RecordSequence
from raven_pnm.modulation import CarrierType

ROOT = Path(__file__).resolve().parents[3]
FIXTURES = ROOT / 'tests/fixtures/pypnm/tests/files'
CLI = Path(os.environ.get('RAVEN_TEST_CLI', ROOT / 'target/release/pnm-decode'))
MeasurementRecord: TypeAlias = RxMerSample | ComplexSample | HistogramBin | FecInterval | SpectrumBin | RangeScheme | SkipScheme | LatencyInterval
MeasurementRecords: TypeAlias = Sequence[MeasurementRecord]


@dataclass(frozen=True)
class Fixture:
    """Registered test source, expected actual class and unchanged binary input."""

    identity: PnmFileType
    wrapper: type[Measurement]
    capture_bytes: bytes


def _latency_bytes() -> bytes:
    """Build the existing synthetic Rust latency test case with sanitized MAC and exact counters."""
    capture = bytearray(b'LLD\x01\x01\x00')
    capture.extend(bytes.fromhex('00ca00000001'))
    capture.extend(struct.pack('>BI16sBH', 1, 1050, b'LLService1', 1, 100))
    capture.extend(struct.pack('>HIIQQ', 1, 1456252718, 1456252719, 2**64 - 1, 10))
    capture.extend(struct.pack('>8I', 57, 2575, 9, 3, 4, 0, 5, 6))
    return bytes(capture)


def _records(measurement: DecodedMeasurement) -> MeasurementRecords:
    """Select a typed family collection without imposing one artificial record schema."""
    if isinstance(measurement, (DsOfdmRxMer, CmtsUsOfdmaRxMer, DsChannelEstimation,
                                DsConstellationDisplay, UsOfdmaPreEq, UsOfdmaPreEqLastUpdate)):
        return measurement.samples
    if isinstance(measurement, (DsHistogram, SpectrumAnalysis)):
        return measurement.bins
    if isinstance(measurement, (DsFecSummary, LatencyReport)):
        return measurement.intervals
    return measurement.schemes


def _fixture_catalog() -> tuple[Fixture, ...]:
    """Reuse sanitized checked-in captures; source names are test expectations, never dispatch."""
    cases = (
        (PnmFileType.DS_RXMER, DsOfdmRxMer, 'rxmer.bin'),
        (PnmFileType.CHANNEL_ESTIMATION, DsChannelEstimation, 'channel_estimation.bin'),
        (PnmFileType.CONSTELLATION_DISPLAY, DsConstellationDisplay, 'const_display.bin'),
        (PnmFileType.HISTOGRAM, DsHistogram, 'histogram.bin'),
        (PnmFileType.US_PRE_EQ, UsOfdmaPreEq, 'us_pre_equalizer_coef.bin'),
        (PnmFileType.US_PRE_EQ_LAST_UPDATE, UsOfdmaPreEqLastUpdate, 'us_pre_equalizer_coef_last.bin'),
        (PnmFileType.FEC_SUMMARY, DsFecSummary, 'fec_summary.bin'),
        (PnmFileType.SPECTRUM_ANALYSIS, SpectrumAnalysis, 'spectrum_analyzer.bin'),
        (PnmFileType.MODULATION_PROFILE, DsModulationProfile, 'modulation_profile.bin'),
    )
    records = [Fixture(identity, wrapper, (FIXTURES / name).read_bytes()) for identity, wrapper, name in cases]
    records.append(Fixture(PnmFileType.CMTS_RXMER, CmtsUsOfdmaRxMer,
                          (ROOT / 'tests/fixtures/synthetic/cmts-upstream-rxmer/golden.bin').read_bytes()))
    records.append(Fixture(PnmFileType.LATENCY_REPORT, LatencyReport, _latency_bytes()))
    return tuple(records)


class CatalogTests(unittest.TestCase):
    """Exercise installed wheel behavior against native CLI output and independent literal anchors."""

    fixtures: tuple[Fixture, ...]
    documents: dict[PnmFileType, JsonObject]

    @classmethod
    def setUpClass(cls) -> None:
        """Obtain actual CLI truth once for each unchanged capture, with no production services."""
        cls.fixtures = _fixture_catalog()
        cls.documents = {}
        with tempfile.TemporaryDirectory() as folder:
            for fixture in cls.fixtures:
                path = Path(folder) / (fixture.identity.value + '.unknown-extension')
                path.write_bytes(fixture.capture_bytes)
                output = subprocess.run([str(CLI), str(path), '--stdout'], check=True, text=True, capture_output=True)
                cls.documents[fixture.identity] = json_object(output.stdout)

    def fixture(self, identity: PnmFileType) -> Fixture:
        """Return one registered test source by expected native identity."""
        return next(fixture for fixture in self.fixtures if fixture.identity is identity)

    def test_entire_native_registry_is_covered_without_python_binary_dispatch(self) -> None:
        """Every Rust-supported descriptor has an installed typed test; unsupported entries remain explicit."""
        catalog = supported_formats()
        expected = {fixture.identity for fixture in self.fixtures}
        self.assertEqual({item.file_type for item in catalog if item.decoder_supported}, expected)
        self.assertEqual({item.file_type for item in catalog}, set(PnmFileType))
        for item in catalog:
            capture = PnmFile.from_bytes(item.signature)
            self.assertEqual(capture.file_type, item.file_type)
        cmts = next(item for item in catalog if item.file_type is PnmFileType.CMTS_RXMER)
        self.assertEqual((cmts.major_version, cmts.minor_version), (2, 0))

    def test_generic_and_concrete_imports_dispatch_all_families_and_exact_json(self) -> None:
        """JSON text/values, original input and actual wrapper class agree with the core CLI."""
        for fixture in self.fixtures:
            with self.subTest(type=fixture.identity):
                capture = PnmFile.from_bytes(fixture.capture_bytes)
                self.assertEqual(capture.file_type, fixture.identity)
                self.assertIsNone(capture.diagnostic)
                measurement = capture.decode()
                self.assertIsInstance(measurement, fixture.wrapper)
                self.assertIs(measurement, capture.decode())
                self.assertEqual(measurement.header, capture.header)
                self.assertEqual(measurement.original_bytes(), fixture.capture_bytes)
                self.assertEqual(json_object(measurement.to_json()), self.documents[fixture.identity])
                concrete = fixture.wrapper.from_bytes(fixture.capture_bytes)
                self.assertEqual(concrete.to_json(), measurement.to_json())
                self.assertTrue(measurement.metadata)
                self.assertTrue(_records(measurement))
                with tempfile.TemporaryDirectory() as folder:
                    path = Path(folder) / 'filename-is-not-a-format.txt'
                    path.write_bytes(fixture.capture_bytes)
                    self.assertEqual(PnmFile.from_file(path).decode().to_json(), measurement.to_json())
                    self.assertEqual(fixture.wrapper.from_file(path).to_json(), measurement.to_json())

    def test_rust_numeric_json_and_raw_projection_parity(self) -> None:
        """Compare every projected record to actual Rust-owned measurements, not Python recomputation."""
        for fixture in self.fixtures:
            measurement = PnmFile.from_bytes(fixture.capture_bytes).decode()
            document = self.documents[fixture.identity]
            if isinstance(measurement, DsOfdmRxMer):
                values = array_value(document['values'])
                self.assertEqual([sample.rxmer_db for sample in measurement.samples], values)
                self.assertEqual([sample.raw for sample in measurement.samples], list(measurement.raw_values))
                self.assertEqual(measurement.samples[0].frequency_hz, 640000000)
                self.assertEqual(measurement.samples[0].rxmer_db, 42.75)
            elif isinstance(measurement, (DsChannelEstimation, DsConstellationDisplay, UsOfdmaPreEq, UsOfdmaPreEqLastUpdate)):
                pairs = array_value(document['iq'])
                self.assertEqual([None if not sample.valid else [sample.i, sample.q] for sample in measurement.samples], pairs)
                self.assertEqual(b''.join(sample.encoded_iq for sample in measurement.samples), measurement.raw_iq)
                if isinstance(measurement, (UsOfdmaPreEq, UsOfdmaPreEqLastUpdate)):
                    analysis = object_value(document['pre_equalization_analysis'])
                    self.assertEqual([sample.frequency_hz for sample in measurement.samples], array_value(analysis['frequencies_hz']))
                    self.assertEqual([sample.magnitude_db for sample in measurement.samples], array_value(analysis['magnitude_db']))
                    self.assertEqual([sample.group_delay_s for sample in measurement.samples],
                                     [object_value(point)['delay_s'] for point in array_value(analysis['group_delay'])])
            elif isinstance(measurement, DsHistogram):
                self.assertEqual([row.count for row in measurement.bins if row.series is HistogramSeries.DWELL], array_value(document['dwell_count_values']))
                self.assertEqual([row.count for row in measurement.bins if row.series is HistogramSeries.HIT], array_value(document['hit_count_values']))
            elif isinstance(measurement, SpectrumAnalysis):
                values = [value for segment in array_value(document['amplitude_bin_segments_float']) for value in array_value(segment)]
                self.assertEqual([row.amplitude_dbmv for row in measurement.bins], values)
                self.assertEqual(b''.join(row.encoded_amplitude for row in measurement.bins), measurement.raw_values)
                self.assertEqual(measurement.bins[0].amplitude_dbmv, -22.8)

    def test_typed_adapters_preserve_pre_refactor_contracts(self) -> None:
        """Freeze prior metadata/pages and canonical bytes; test direct native conversion for every family.

        Compatibility hashes were captured before the typed refactor, not
        regenerated from its output. Independent numerical anchors and CLI
        comparisons remain separate scientific checks.
        """
        snapshot = json_object((Path(__file__).with_name('adapter-compatibility.json')).read_text())
        cases = object_value(snapshot['cases'])
        for fixture in self.fixtures:
            with self.subTest(type=fixture.identity):
                expected = object_value(cases[fixture.identity.value])
                if 'fixture_sha256' in expected:
                    self.assertEqual(hashlib.sha256(fixture.capture_bytes).hexdigest(), expected['fixture_sha256'])
                policy = DecodeLimits()
                native = NativePnmFile.from_bytes(fixture.capture_bytes, policy.max_input_bytes,
                                                 policy.max_samples, policy.max_json_bytes).decode()
                self.assertEqual(hashlib.sha256(native.to_json().encode()).hexdigest(), expected['canonical_sha256'])
                metadata = native.metadata()
                self.assertEqual(metadata, json_object(native.metadata_json()))
                encoded = json.dumps(metadata, sort_keys=True, separators=(',', ':')).encode()
                self.assertEqual(hashlib.sha256(encoded).hexdigest(), expected['metadata_sha256'])
                self.assertEqual(native.record_count(), expected['record_count'])
                for start, fingerprint in object_value(expected['pages_sha256']).items():
                    count = min(12, native.record_count() - int(start))
                    page = json.loads(native.records_json(int(start), count))
                    encoded = json.dumps(page, sort_keys=True, separators=(',', ':')).encode()
                    self.assertEqual(hashlib.sha256(encoded).hexdigest(), fingerprint)

    def test_iq_exclusion_markers_remain_format_specific(self) -> None:
        """Only channel-estimate pairs use the exclusion marker; other Q-formats retain valid minima."""
        for identity, wrapper, expected in (
            (PnmFileType.CHANNEL_ESTIMATION, DsChannelEstimation, None),
            (PnmFileType.CONSTELLATION_DISPLAY, DsConstellationDisplay, -4.0),
            (PnmFileType.US_PRE_EQ, UsOfdmaPreEq, -4.0),
            (PnmFileType.US_PRE_EQ_LAST_UPDATE, UsOfdmaPreEqLastUpdate, -2.0),
        ):
            with self.subTest(identity=identity):
                source = self.fixture(identity).capture_bytes
                measurement = wrapper.from_bytes(source)
                raw = measurement.raw_iq
                altered = bytearray(source)
                altered[len(source)-len(raw):len(source)-len(raw)+4] = b'\x80\x00\x80\x00'
                sample = wrapper.from_bytes(bytes(altered)).samples[0]
                self.assertEqual((sample.i, sample.q), (expected, expected))
                self.assertEqual(sample.valid, expected is not None)
                self.assertEqual(sample.encoded_iq, b'\x80\x00\x80\x00')

    def test_unavailable_mer_and_invalid_grid_never_become_zero(self) -> None:
        """Native availability and separate grid diagnostics remain visible in typed records."""
        source = self.fixture(PnmFileType.DS_RXMER).capture_bytes
        measurement = DsOfdmRxMer.from_bytes(source)
        altered = bytearray(source)
        altered[len(source)-len(measurement.raw_values)] = 255
        first = DsOfdmRxMer.from_bytes(bytes(altered)).samples[0]
        self.assertIsNone(first.rxmer_db)
        self.assertFalse(first.valid)
        self.assertEqual(first.raw, 255)
        channel_source = self.fixture(PnmFileType.CHANNEL_ESTIMATION).capture_bytes
        channel = DsChannelEstimation.from_bytes(channel_source)
        invalid_grid = bytearray(channel_source)

        # Core channel-estimate layout stores spacing immediately before length/u32 and I/Q.
        invalid_grid[len(channel_source)-len(channel.raw_iq)-5] = 0
        unavailable = DsChannelEstimation.from_bytes(bytes(invalid_grid))
        self.assertEqual(unavailable.metadata['frequency_status'], FrequencyStatus.UNAVAILABLE)
        self.assertIsNotNone(unavailable.metadata['frequency_error'])
        self.assertIsNone(unavailable.samples[0].frequency_hz)
        self.assertIsNone(unavailable.samples[0].group_delay_s)
        self.assertEqual(unavailable.samples[0].i, channel.samples[0].i)

    def test_skip_unknown_and_reserved_assignments_preserve_native_meaning(self) -> None:
        """Reuse the existing Rust synthetic skip case; unknown and reserved never acquire default capacity."""
        source = self.fixture(PnmFileType.MODULATION_PROFILE).capture_bytes

        # This is the same explicit test layout as test_cm_ds_ofdm_modulation_profile.rs.
        altered = bytearray(source[:29])
        altered[17] = 1
        altered[25:29] = (8).to_bytes(4, 'big')
        altered.extend(bytes([7, 0, 5, 1, 255, 2, 0, 9]))
        measurement = DsModulationProfile.from_bytes(bytes(altered))
        scheme = measurement.schemes[0]
        self.assertIsInstance(scheme, SkipScheme)
        if isinstance(scheme, SkipScheme):
            self.assertEqual(scheme.main.code, 255)
            self.assertEqual(scheme.main.carrier_type, CarrierType.UNKNOWN)
            self.assertIsNone(scheme.main.bit_loading)
            self.assertEqual(scheme.skip.bit_loading, 2)
        self.assertFalse(measurement.metadata['profiles'][0].analysis['complete'])
        self.assertIsNone(measurement.metadata['profiles'][0].analysis['theoretical_throughput_bps'])
        altered[-4] = 3
        reserved = DsModulationProfile.from_bytes(bytes(altered)).schemes[0]
        if isinstance(reserved, SkipScheme):
            self.assertEqual(reserved.main.carrier_type, CarrierType.RESERVED)
            self.assertIsNone(reserved.main.bit_loading)

    def test_declared_profile_and_fec_counts_bound_all_flattened_records(self) -> None:
        """Compare every native FEC interval and compact modulation scheme against CLI structure."""
        fec = DsFecSummary.from_bytes(self.fixture(PnmFileType.FEC_SUMMARY).capture_bytes)
        expected = []
        for profile_value in array_value(self.documents[PnmFileType.FEC_SUMMARY]['fec_summary_data']):
            profile = object_value(profile_value)
            for ordinal, entry_value in enumerate(array_value(profile['codeword_entries'])):
                entry = object_value(entry_value)
                expected.append((integer(profile['profile_id']), ordinal, entry['timestamp'], entry['total_codewords'], entry['corrected'], entry['uncorrectable']))
        self.assertEqual([(row.profile_id, row.interval_index, row.timestamp, row.total_codewords, row.corrected, row.uncorrectable) for row in fec.intervals], expected)
        profiles = DsModulationProfile.from_bytes(self.fixture(PnmFileType.MODULATION_PROFILE).capture_bytes)
        expected_schemes = []
        for profile_value in array_value(self.documents[PnmFileType.MODULATION_PROFILE]['profiles']):
            profile = object_value(profile_value)
            for ordinal, scheme_value in enumerate(array_value(profile['schemes'])):
                scheme = object_value(scheme_value)
                expected_schemes.append((profile['profile_id'], ordinal, scheme['schema_type'], scheme['num_subcarriers']))
        self.assertEqual([(row.profile_id, row.scheme_index, row.kind.value, row.num_subcarriers) for row in profiles.schemes], expected_schemes)

    def test_profile_assignments_capacity_unknowns_and_nested_preamble(self) -> None:
        """Keep compact range/skip roles, unknown codes and native capacity/preamble contracts."""
        measurement = DsModulationProfile.from_bytes(self.fixture(PnmFileType.MODULATION_PROFILE).capture_bytes)
        document = self.documents[PnmFileType.MODULATION_PROFILE]
        source_profiles = array_value(document['profiles'])
        for profile, source in zip(measurement.metadata['profiles'], source_profiles):
            native = object_value(source)
            self.assertEqual(profile.analysis, object_value(native['analysis']) | {'excluded_overheads': tuple(array_value(object_value(native['analysis'])['excluded_overheads']))})
        plc_found = False
        for row in measurement.schemes:
            assignments = (row.assignment,) if isinstance(row, RangeScheme) else (row.main, row.skip)
            for assignment in assignments:
                if assignment.carrier_type is CarrierType.PLC:
                    plc_found = True
                    self.assertIsNotNone(assignment.preamble)
                    if assignment.preamble is not None:
                        self.assertEqual(assignment.preamble.constellation, 'bpsk')
                        self.assertEqual(assignment.preamble.bit_loading, 1)
        self.assertTrue(plc_found)

    def test_fec_latency_timestamps_counters_and_absent_header_time(self) -> None:
        """Keep interval epoch values and 64-bit latency integers exact, without fabricated header time."""
        fec = DsFecSummary.from_bytes(self.fixture(PnmFileType.FEC_SUMMARY).capture_bytes)
        self.assertIsNone(fec.header['capture_time'])
        first = fec.intervals[0]
        self.assertEqual((first.profile_id, first.timestamp, first.total_codewords, first.corrected, first.uncorrectable),
                         (255, 1762636604, 44444, 0, 0))
        latency = LatencyReport.from_bytes(_latency_bytes())
        self.assertIsNone(latency.header['capture_time'])
        self.assertEqual(latency.metadata['flows'][0].bin_edges_hundredths_ms, (100,))
        self.assertEqual(latency.metadata['flows'][0].sf_label_bytes, b'LLService1\0\0\0\0\0\0')
        interval = latency.intervals[0]
        self.assertEqual(interval.bin_counts, (2**64 - 1, 10))
        self.assertEqual((interval.snapshot_end_timestamp, interval.max_latency_us), (1456252719, 57))

    def test_complex_formats_constellation_analysis_and_channel_response(self) -> None:
        """Verify independent fixed-point anchors and existing native response/MER outputs."""
        channel = DsChannelEstimation.from_bytes(self.fixture(PnmFileType.CHANNEL_ESTIMATION).capture_bytes)
        self.assertEqual(channel.metadata['frequency_status'], FrequencyStatus.AVAILABLE)
        self.assertEqual(channel.metadata['q_format'], CoefficientFormat.S2_13)
        self.assertEqual((channel.samples[0].i, channel.samples[0].q), (-0.216552734375, -1.1671142578125))
        self.assertEqual(channel.samples[0].frequency_hz, 640000000)
        self.assertIsNotNone(channel.samples[0].group_delay_s)
        current = UsOfdmaPreEq.from_bytes(self.fixture(PnmFileType.US_PRE_EQ).capture_bytes)
        update = UsOfdmaPreEqLastUpdate.from_bytes(self.fixture(PnmFileType.US_PRE_EQ_LAST_UPDATE).capture_bytes)
        self.assertEqual(current.metadata['q_format'], CoefficientFormat.S2_13)
        self.assertEqual(update.metadata['q_format'], CoefficientFormat.S1_14)
        self.assertEqual((update.samples[0].i, update.samples[0].q), (0.03173828125, -0.169921875))
        constellation = DsConstellationDisplay.from_bytes(self.fixture(PnmFileType.CONSTELLATION_DISPLAY).capture_bytes)
        self.assertIsNone(constellation.samples[0].frequency_hz)
        analysis = object_value(self.documents[PnmFileType.CONSTELLATION_DISPLAY]['constellation_analysis'])
        self.assertEqual(constellation.metadata['analysis']['mer'], object_value(analysis['mer']))

    def test_unknown_legacy_symbol_and_version_errors_retain_inspection(self) -> None:
        """Unsupported header/payload states are separate and never fall back to another parser."""
        for data, code in ((b'BAD!\x01\x00', ParseErrorCode.UNKNOWN_TYPE),
                           (b'PNMi', ParseErrorCode.UNSUPPORTED_LAYOUT),
                           (b'PNN\x04\x02\x00' + b'\0'*4, ParseErrorCode.UNSUPPORTED_VERSION),
                           (b'PN', ParseErrorCode.TRUNCATED)):
            capture = PnmFile.from_bytes(data)
            self.assertEqual(capture.original_bytes(), data)
            diagnostic = capture.diagnostic
            self.assertIsNotNone(diagnostic)
            if diagnostic is not None:
                self.assertEqual(diagnostic.code, code)
            with self.assertRaises(ParseFailure) as failure:
                capture.decode()
            self.assertEqual(failure.exception.code, code.value)
            self.assertIsInstance(failure.exception.field, str)
            self.assertIsInstance(failure.exception.offset, int)
        symbol = PnmFile.from_bytes(b'PNN\x01\x01\x00' + b'\0'*4)
        self.assertEqual(symbol.header['capture_time'], 0)
        self.assertIsNone(symbol.diagnostic)
        with self.assertRaises(ParseFailure) as failure:
            symbol.decode()
        self.assertEqual(failure.exception.code, 'UnsupportedDecoder')

    def test_truncation_and_trailing_bytes_all_families(self) -> None:
        """Check headers, payload truncation and exact length retention across the complete catalog."""
        for fixture in self.fixtures:
            for length in (0, 3, 5, min(12, len(fixture.capture_bytes)-1), len(fixture.capture_bytes)-1):
                with self.subTest(identity=fixture.identity, length=length):
                    with self.assertRaises(ParseFailure):
                        PnmFile.from_bytes(fixture.capture_bytes[:length]).decode()
            with self.subTest(identity=fixture.identity, trailing=True):
                with self.assertRaises(ParseFailure) as failure:
                    PnmFile.from_bytes(fixture.capture_bytes + b'\0').decode()
                self.assertEqual(failure.exception.code, 'LengthMismatch')

    def test_input_sample_export_and_page_budgets_are_mandatory(self) -> None:
        """Oversized input, sample/page counts and canonical output fail rather than truncate."""
        for fixture in self.fixtures:
            with self.subTest(identity=fixture.identity):
                with self.assertRaises(ParseFailure) as failure:
                    PnmFile.from_bytes(fixture.capture_bytes, limits=DecodeLimits(max_input_bytes=4))
                self.assertEqual(failure.exception.code, 'LimitExceeded')
                with self.assertRaises(ParseFailure) as failure:
                    PnmFile.from_bytes(fixture.capture_bytes, limits=DecodeLimits(max_samples=0)).decode()
                self.assertEqual(failure.exception.code, 'LimitExceeded')
                measurement = PnmFile.from_bytes(fixture.capture_bytes, limits=DecodeLimits(max_json_bytes=8)).decode()
                with self.assertRaises(ValueError):
                    measurement.to_json()
        rows = DsOfdmRxMer.from_bytes(self.fixture(PnmFileType.DS_RXMER).capture_bytes).samples
        with self.assertRaises(ValueError):
            rows.page(0, 1025)
        with self.assertRaises(ValueError):
            rows.page(-1, 1)
        with self.assertRaises(IndexError):
            rows.page(len(rows)+1, 1)
        self.assertEqual(rows.page(len(rows), 1), ())
        for limits in ({'max_samples': -1}, {'max_samples': 1048577}, {'max_json_bytes': 0}, {'max_input_bytes': 67108865}):
            with self.assertRaises(ValueError):
                DecodeLimits(**limits)

    def test_nested_record_pages_enforce_bytes_while_indexing_stays_usable(self) -> None:
        """Large valid latency records require smaller cache pages without truncating explicit requests."""
        data = bytearray(b'LLD\x01\x01\x00' + bytes.fromhex('00ca00000001'))
        data.extend(struct.pack('>BI16sB', 1, 1050, b'LLService1', 255))
        data.extend(struct.pack('>255H', *range(1, 256)))
        data.extend(struct.pack('>HI', 256, 100))
        for timestamp in range(101, 357):
            data.extend(struct.pack('>I', timestamp))
            data.extend(struct.pack('>256Q', *([2**64-1] * 256)))
            data.extend(struct.pack('>8I', 57, 2575, 9, 3, 4, 0, 5, 6))
        latency = LatencyReport.from_bytes(bytes(data), limits=DecodeLimits(max_samples=70000))
        with self.assertRaises(ValueError):
            latency.intervals.page(0, 256)
        self.assertEqual(latency.intervals.page(0, 1)[0].bin_counts[0], 2**64-1)
        self.assertEqual(latency.intervals[0].snapshot_end_timestamp, 101)
        self.assertEqual(latency.intervals[-1].snapshot_end_timestamp, 356)

    def test_page_boundaries_lifetime_immutability_and_repeat_access(self) -> None:
        """Records remain valid after source/container destruction, with bounded lazy page access."""
        fixture = self.fixture(PnmFileType.DS_RXMER)
        file = PnmFile.from_bytes(fixture.capture_bytes)
        measurement = file.decode()
        rows = _records(measurement)
        self.assertIsInstance(rows, RecordSequence)
        expected = tuple(rows[:520])
        source = bytearray(fixture.capture_bytes)
        independent = PnmFile.from_bytes(bytes(source))
        source[:] = b'x' * len(source)
        self.assertEqual(independent.original_bytes(), fixture.capture_bytes)
        del file, measurement
        gc.collect()
        self.assertEqual(tuple(rows[:520]), expected)
        self.assertEqual(rows[-1], rows[len(rows)-1])
        self.assertEqual(tuple(rows[250:270]), expected[250:270])
        with self.assertRaises(IndexError):
            _ = rows[len(rows)]
        with self.assertRaises(FrozenInstanceError):
            setattr(rows[0], 'raw', 99)
        self.assertEqual(pickle.loads(pickle.dumps(rows[0])), rows[0])

    def test_explicit_wrapper_mismatch_and_filesystem_failures(self) -> None:
        """Reject wrong valid families and preserve I/O versus parse diagnostics."""
        with self.assertRaises(ParseFailure) as failure:
            DsHistogram.from_bytes(self.fixture(PnmFileType.DS_RXMER).capture_bytes)
        self.assertEqual(failure.exception.code, 'UnsupportedType')
        with self.assertRaises(OSError):
            PnmFile.from_file(ROOT / 'local/no-such-pnm-fixture-file')
        with self.assertRaises(OSError):
            PnmFile.from_file(ROOT / 'bindings/python')

    def test_intentional_installed_exports_and_legacy_root_imports(self) -> None:
        """Expose concise supported facade names without leaking native implementation classes."""
        expected = {'PnmFile', 'DsOfdmRxMer', 'DsChannelEstimation', 'DsConstellationDisplay', 'DsHistogram',
                    'UsOfdmaPreEq', 'UsOfdmaPreEqLastUpdate', 'DsFecSummary', 'SpectrumAnalysis',
                    'DsModulationProfile', 'CmtsUsOfdmaRxMer', 'LatencyReport', 'ParseFailure'}
        self.assertTrue(expected.issubset(raven_pnm.__all__))
        self.assertEqual(raven_pnm.__all__[:3], ['CmtsUsOfdmaRxMer', 'RxMerSample', 'ParseFailure'])
        self.assertNotIn('NativeMeasurement', raven_pnm.__all__)
        self.assertNotIn('NativePnmFile', raven_pnm.__all__)
        self.assertTrue(all(hasattr(raven_pnm, name) for name in raven_pnm.__all__))
        self.assertTrue(Path(raven_pnm.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()))
        package = Path(raven_pnm.__file__).resolve().parent
        self.assertTrue((package / 'py.typed').is_file())
        self.assertTrue((package / '_native.pyi').is_file())
