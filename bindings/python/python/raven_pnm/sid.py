# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
"""Experimental downstream FBC analysis delegated to the Rust PNM core.

Call analyze(SpectrumAnalysis.from_file(path)) for an exploratory scan.
Only supply a reference after checking device, time and plan relevance.
Candidates do not establish a physical diagnosis or calibrated confidence.
"""
import json
from collections.abc import Sequence
from dataclasses import dataclass, field
from enum import IntEnum, StrEnum

from .spectrum import SpectrumAnalysis


class BinUse(IntEnum):
    """Original bin eligibility. Unknown, excluded and unavailable split runs."""

    UNKNOWN = 0
    DOWNSTREAM = 1
    UNAVAILABLE = 2
    EXCLUDED = 3


class Status(StrEnum):
    """Native report completion state, independent of experimental maturity."""

    COMPLETED = 'completed'
    NO_CANDIDATES = 'no_candidates'
    INSUFFICIENT_EVIDENCE = 'insufficient_evidence'
    TRUNCATED = 'truncated'


class Shape(StrEnum):
    """Experimental candidate labels returned by Rust."""

    TILT = 'tilt'
    ROLL_ON = 'roll_on'
    ROLL_OFF = 'roll_off'
    FLAT_LOSS = 'flat_loss'
    SUCKOUT = 'suckout'
    PEAKING = 'peaking'
    NARROWBAND_INGRESS = 'narrowband_ingress'
    FILTER_LIKE = 'filter_like'
    ADJACENCY = 'adjacency'
    RIPPLE = 'ripple'
    COMPOUND_RIPPLE = 'compound_ripple'
    FLOOR_ELEVATION = 'floor_elevation'


@dataclass(frozen=True)
class Config:
    """Physical analysis settings validated by Rust."""

    span_hz: int = 150_000
    min_change_db: float = 3.0
    expected_slope_db_per_mhz: float = 0.0


@dataclass(frozen=True)
class Source:
    """Exact acquisition provenance. No Python grid reconstruction."""

    mac_address: tuple[int, ...]
    channel_id: int
    format_version: tuple[int, ...]
    capture_time: int | None
    reference_time: int | None
    bin_count: int
    first_segment_center_hz: int
    last_segment_center_hz: int
    segment_span_hz: int
    bins_per_segment: int
    spacing_hz: float
    rbw_hz: float
    encoded_enbw: int
    window_code: int


@dataclass(frozen=True)
class BinRange:
    """Zero-based, inclusive original indices and corresponding bin centers."""

    first_bin: int
    last_bin: int
    first_center_hz: int
    last_center_hz: int


@dataclass(frozen=True)
class Candidate:
    """One candidate with all measured ranges and native engineering metrics."""

    shape: Shape
    method: str
    ranges: tuple[BinRange, ...]
    change_db: float
    threshold_db: float
    slope_db_per_mhz: float | None
    periods_hz: tuple[float, ...]


@dataclass(frozen=True)
class Report:
    """Experimental, immutable view of a versioned Rust analysis."""

    schema_version: str
    algorithm: str
    maturity: str
    status: Status
    source: Source
    config: Config
    analyzed_ranges: tuple[BinRange, ...]
    candidates: tuple[Candidate, ...]
    unique_affected_bins: int
    limitations: tuple[str, ...]
    _json: str = field(repr=False)

    def to_json(self) -> str:
        """Return the original Rust serialization without reformatting."""
        return self._json


def analyze(capture: SpectrumAnalysis, *, selection: Sequence[BinUse] | None = None,
            reference: SpectrumAnalysis | None = None, config: Config = Config()) -> Report:
    """Run experimental Rust SID on a decoded spectrum.

    A missing mask requests exploratory analysis. Use one BinUse per original
    sample when context is known. Invalid settings, masks and incompatible
    references raise ValueError. Insufficient evidence is a report status.
    """
    if not isinstance(capture, SpectrumAnalysis) or (reference is not None and not isinstance(reference, SpectrumAnalysis)):
        raise TypeError('SID requires SpectrumAnalysis inputs')
    mask = None
    if selection is not None:
        if len(selection) != len(capture.bins):
            raise ValueError('MaskLength')
        if any(not isinstance(value, BinUse) for value in selection):
            raise ValueError('InvalidBinUse')
        mask = bytes(selection)
    if type(config.span_hz) is not int or not 0 < config.span_hz <= 0xffffffff:
        raise ValueError('InvalidConfiguration')
    text = capture._native.sid_json(config.span_hz, config.min_change_db, config.expected_slope_db_per_mhz,
                                    mask, reference._native if reference is not None else None)
    data = json.loads(text)
    source = data['source']
    source['mac_address'] = tuple(source['mac_address'])
    source['format_version'] = tuple(source['format_version'])
    candidates = tuple(Candidate(Shape(item['shape']), item['method'],
                                 tuple(BinRange(**r) for r in item['ranges']),
                                 item['change_db'], item['threshold_db'], item['slope_db_per_mhz'],
                                 tuple(item['periods_hz'])) for item in data['candidates'])
    return Report(data['schema_version'], data['algorithm'], data['maturity'], Status(data['status']),
                  Source(**source), Config(**data['config']), tuple(BinRange(**r) for r in data['analyzed_ranges']),
                  candidates, data['unique_affected_bins'], tuple(data['limitations']), text)
