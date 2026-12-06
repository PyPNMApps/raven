#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Standard PNN9 amplitude bins and acquisition metadata, using native frequency mapping."""
from dataclasses import dataclass
from functools import cached_property
from typing import ClassVar, TypeAlias, TypedDict

from ._json import (
    JsonValue,
    integer,
    number,
    object_value,
    octets,
    optional_integer,
    optional_number,
    optional_text,
    text,
)
from .common import ChannelId, FrequencyHz, FrequencyStatus, MacAddress, MeasurementKind
from .measurement import Measurement, RecordSequence

AmplitudeDbmv: TypeAlias = float


@dataclass(frozen=True)
class SpectrumBin:
    """One source bin with dBmV amplitude and optional native integer-Hz center.

    sample_index is the flattened ordinal; segment_index/bin_index retain original
    segmentation, including a partial final segment. encoded_amplitude is the
    unchanged two-byte payload, not a Python-decoded signed integer.
    """

    sample_index: int
    segment_index: int
    bin_index: int
    frequency_hz: FrequencyHz | None
    amplitude_dbmv: AmplitudeDbmv
    encoded_amplitude: bytes


SpectrumBins: TypeAlias = RecordSequence[SpectrumBin]


class SpectrumMetadata(TypedDict):
    """Native standard-spectrum settings; encoded ENBW/window codes stay unmodified."""

    channel_id: ChannelId
    mac_address: MacAddress
    first_segment_center_frequency_hz: FrequencyHz
    last_segment_center_frequency_hz: FrequencyHz
    segment_frequency_span_hz: FrequencyHz
    bins_per_segment: int
    encoded_enbw: int
    window_function_code: int
    sample_count: int
    resolution_bandwidth_hz: float | None
    frequency_status: FrequencyStatus
    frequency_error: str | None


def _bin(value: JsonValue) -> SpectrumBin:
    """Wrap native amplitudes/frequencies without Python frequency or power calculations."""
    fields = object_value(value)
    return SpectrumBin(integer(fields['sample_index']), integer(fields['segment_index']), integer(fields['bin_index']),
                       optional_integer(fields['frequency_hz']), number(fields['amplitude_dbmv']), octets(fields['encoded_amplitude']))


class SpectrumAnalysis(Measurement):
    """Standard DOCSIS PNN9 spectrum; unverified vendor formats remain unsupported."""

    FAMILY: ClassVar[MeasurementKind] = MeasurementKind.SPECTRUM

    @property
    def metadata(self) -> SpectrumMetadata:
        """Return acquisition fields and explicit existing-native grid/RBW availability."""
        fields = self._metadata()
        return SpectrumMetadata(channel_id=integer(fields['channel_id']), mac_address=text(fields['mac_address']),
            first_segment_center_frequency_hz=integer(fields['first_segment_center_frequency_hz']),
            last_segment_center_frequency_hz=integer(fields['last_segment_center_frequency_hz']),
            segment_frequency_span_hz=integer(fields['segment_frequency_span_hz']),
            bins_per_segment=integer(fields['bins_per_segment']), encoded_enbw=integer(fields['encoded_enbw']),
            window_function_code=integer(fields['window_function_code']), sample_count=integer(fields['sample_count']),
            resolution_bandwidth_hz=optional_number(fields['resolution_bandwidth_hz']),
            frequency_status=FrequencyStatus(text(fields['frequency_status'])), frequency_error=optional_text(fields['frequency_error']))

    @cached_property
    def bins(self) -> SpectrumBins:
        """Access native dBmV bins through bounded immutable pages."""
        return self._records(_bin)

    @property
    def raw_values(self) -> bytes:
        """Copy exact original amplitude octets, preserving signed wire encodings."""
        return self._native.raw_values()
