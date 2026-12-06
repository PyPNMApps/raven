#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Downstream dwell/hit histogram records with native unsigned counters."""
from dataclasses import dataclass
from enum import Enum
from functools import cached_property
from typing import ClassVar, TypeAlias, TypedDict

from ._json import JsonValue, integer, object_value, text
from .common import CounterValue, MacAddress, MeasurementKind
from .measurement import Measurement, RecordSequence


class HistogramSeries(str, Enum):
    """Separate independently sized native dwell and hit count arrays."""

    DWELL = 'dwell'
    HIT = 'hit'


@dataclass(frozen=True)
class HistogramBin:
    """One native count: series identity, original zero-based bin index and unsigned count."""

    series: HistogramSeries
    bin_index: int
    count: CounterValue


HistogramBins: TypeAlias = RecordSequence[HistogramBin]


class HistogramMetadata(TypedDict):
    """Native MAC, original symmetry code and separate series lengths; no inferred dwell time."""

    mac_address: MacAddress
    symmetry_code: int
    dwell_count: int
    hit_count: int


def _bin(value: JsonValue) -> HistogramBin:
    """Retain native series classification and full unsigned count precision."""
    fields = object_value(value)
    return HistogramBin(HistogramSeries(text(fields['series'])), integer(fields['bin_index']), integer(fields['count']))


class DsHistogram(Measurement):
    """Downstream histogram; dwell bins precede hit bins, with source ordering retained."""

    FAMILY: ClassVar[MeasurementKind] = MeasurementKind.HISTOGRAM

    @property
    def metadata(self) -> HistogramMetadata:
        """Return encoded symmetry and independent series sizes from native metadata."""
        fields = self._metadata()
        return HistogramMetadata(mac_address=text(fields['mac_address']), symmetry_code=integer(fields['symmetry_code']),
                                 dwell_count=integer(fields['dwell_count']), hit_count=integer(fields['hit_count']))

    @cached_property
    def bins(self) -> HistogramBins:
        """Read immutable dwell/hit bins through bounded native pages."""
        return self._records(_bin)
