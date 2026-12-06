#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Typed presentation of Rust-owned RxMER results; no decoding or DSP."""
from dataclasses import dataclass
from enum import Enum
from functools import cached_property
from os import PathLike
from typing import ClassVar, TypeAlias, TypedDict

from ._json import (
    JsonValue,
    array_value,
    optional_text,
    text,
)
from ._json import (
    integer as _integer,
)
from ._json import (
    json_object as _json_object,
)
from ._json import (
    object_value as _object,
)
from ._json import (
    optional_number as _reading,
)
from ._native import NativeCapture, NativeMeasurement, NativePnmFile
from .common import (
    CMTS_MAX_INPUT_BYTES,
    ChannelId,
    DecodeLimits,
    FrequencyAxis,
    FrequencyHz,
    MacAddress,
    MeasurementKind,
    PnmHeader,
    SubcarrierIndex,
)
from .measurement import Measurement, RecordSequence

# Original unsigned 8-bit RxMER payload code, validated by Rust before presentation.
EncodedRxMerByte: TypeAlias = int
RxMerDb: TypeAlias = float


class _SampleStatus(str, Enum):
    """Mirror Rust SampleStatus strings; preserve numeric wire encodings in Rust."""

    VALID = 'valid'
    UNAVAILABLE = 'unavailable'


@dataclass(frozen=True)
class RxMerSample:
    """One Rust-decoded carrier; Hz/dB units, raw octet and explicit unavailable state.

    Attributes:
        subcarrier_index: Physical carrier index supplied by Rust.
        frequency_hz: Carrier center frequency in Hz, calculated by Rust.
        raw: Original unsigned 8-bit RxMER code from the PNM payload (0–255),
            before scaling. Codes 0–254 encode quarter-dB readings: for example,
            144 represents 36.0 dB. Code 255 (0xFF) marks an unavailable reading.
        rxmer_db: Rust-decoded RxMER in dB, or None for an unavailable reading.
        valid: Whether Rust identifies the reading as available and valid.
        status: Stable Rust status string: "valid" or "unavailable".

    The aliases describe meaning; Python int does not enforce the encoded range.
    Rust validates/scales the source; Python preserves the original code and None.
    """

    subcarrier_index: SubcarrierIndex
    frequency_hz: FrequencyHz
    #: Original encoded PNM RxMER byte; 0–254 are quarter-dB codes, 255 is unavailable.
    raw: EncodedRxMerByte
    rxmer_db: RxMerDb | None
    valid: bool
    status: str


class RxMerStatistics(TypedDict):
    """Rust descriptive statistics; absent dB readings remain None, never zero."""

    sample_count: int
    valid_count: int
    unavailable_count: int
    minimum_db: RxMerDb | None
    arithmetic_mean_db: RxMerDb | None
    maximum_db: RxMerDb | None


def _sample(decoded: JsonValue) -> RxMerSample:
    """Wrap native raw/decoded MER and physical carrier coordinates without DSP."""
    record = _object(decoded)
    valid, status = record['valid'], record['status']
    if not isinstance(valid, bool) or not isinstance(status, str):
        raise ValueError('Rust presentation contract requires boolean validity and string status')
    return RxMerSample(
        subcarrier_index=_integer(record['subcarrier_index']),
        frequency_hz=_integer(record['frequency_hz']), raw=_integer(record['raw']),
        rxmer_db=_reading(record['rxmer_db']), valid=valid, status=_SampleStatus(status).value,
    )


def _statistics(serialized: str) -> RxMerStatistics:
    """Adapt authoritative native counts and nullable dB statistics."""
    summary = _json_object(serialized)
    return RxMerStatistics(
        sample_count=_integer(summary['sample_count']), valid_count=_integer(summary['valid_count']),
        unavailable_count=_integer(summary['unavailable_count']), minimum_db=_reading(summary['minimum_db']),
        arithmetic_mean_db=_reading(summary['arithmetic_mean_db']), maximum_db=_reading(summary['maximum_db']),
    )


class DsRxMerMetadata(TypedDict):
    """Downstream device/grid fields; frequencies and byte lengths have explicit units."""

    channel_id: ChannelId
    mac_address: MacAddress
    subcarrier_zero_frequency_hz: FrequencyHz
    first_active_subcarrier_index: SubcarrierIndex
    subcarrier_spacing_hz: FrequencyHz
    sample_count: int
    data_length_bytes: int


class CmtsRxMerMetadata(TypedDict):
    """Compatibility metadata matching canonical CMTS JSON except its sample array."""

    pnm_header: PnmHeader
    measurement_type: str
    device_role: str
    channel_direction: str
    docsis_version_context: str | None
    file_type_identifier: str
    if_index: int
    ccap_id: str
    ccap_id_raw: list[int]
    rpd_id: list[int]
    rpd_port: int
    cm_mac_address: MacAddress
    number_of_averages: int
    pre_eq_raw: int
    subcarrier_zero_frequency_hz: FrequencyHz
    first_active_subcarrier_index: SubcarrierIndex
    subcarrier_spacing_khz: int
    sample_count: int
    value_units: str


RxMerSamples: TypeAlias = RecordSequence[RxMerSample]
RxMerSampleTuple: TypeAlias = tuple[RxMerSample, ...]


class DsOfdmRxMer(Measurement):
    """Downstream RxMER with native physical grid, raw codes and nullable dB readings."""

    FAMILY: ClassVar[MeasurementKind] = MeasurementKind.DS_RXMER

    @property
    def metadata(self) -> DsRxMerMetadata:
        """Return copied native device/grid metadata without decoding samples in Python."""
        fields = self._metadata()
        return DsRxMerMetadata(channel_id=_integer(fields['channel_id']), mac_address=text(fields['mac_address']),
            subcarrier_zero_frequency_hz=_integer(fields['subcarrier_zero_frequency_hz']),
            first_active_subcarrier_index=_integer(fields['first_active_subcarrier_index']),
            subcarrier_spacing_hz=_integer(fields['subcarrier_spacing_hz']), sample_count=_integer(fields['sample_count']),
            data_length_bytes=_integer(fields['data_length_bytes']))

    @cached_property
    def samples(self) -> RxMerSamples:
        """Access source-ordered immutable samples through bounded native pages."""
        return self._records(_sample)

    @property
    def raw_values(self) -> bytes:
        """Copy original encoded MER octets, preserving unavailable 255 markers."""
        return self._native.raw_values()


class CmtsUsOfdmaRxMer(Measurement):
    """Compatible CMTS API backed by the common Rust dispatch and immutable snapshot.

    Existing root imports, tuple samples, metadata dictionaries, errors and the
    65,833-byte default input budget are retained. Generic PnmFile decoding uses
    its explicitly selected policy instead. The legacy NativeCapture constructor
    remains accepted; converting that private native object explicitly copies its
    original bytes once before sharing the new immutable snapshot.
    """

    FAMILY: ClassVar[MeasurementKind] = MeasurementKind.CMTS_RXMER

    def __init__(self, native: NativeCapture | NativeMeasurement) -> None:
        """Retain a native snapshot, adapting the existing NativeCapture input compatibly."""
        if isinstance(native, NativeCapture):
            policy = DecodeLimits(max_input_bytes=CMTS_MAX_INPUT_BYTES)
            native = NativePnmFile.from_bytes(native.original_bytes(), policy.max_input_bytes,
                                              policy.max_samples, policy.max_json_bytes).decode()
        super().__init__(native)

    @classmethod
    def from_bytes(cls, data: bytes, *, limits: DecodeLimits | None = None) -> 'CmtsUsOfdmaRxMer':
        """Decode through Rust; retain the legacy default input bound and structured errors."""
        policy = limits if limits is not None else DecodeLimits(max_input_bytes=CMTS_MAX_INPUT_BYTES)
        return super().from_bytes(data, limits=policy)

    @classmethod
    def from_file(cls, path: str | PathLike[str], *, limits: DecodeLimits | None = None) -> 'CmtsUsOfdmaRxMer':
        """Read bounded input through Rust; retain OSError/ParseFailure separation."""
        policy = limits if limits is not None else DecodeLimits(max_input_bytes=CMTS_MAX_INPUT_BYTES)
        return super().from_file(path, limits=policy)

    @property
    def metadata(self) -> CmtsRxMerMetadata:
        """Return the established canonical metadata dictionary with exact wire values."""
        fields = self._metadata()
        return CmtsRxMerMetadata(
            pnm_header=self.header, measurement_type=text(fields['measurement_type']),
            device_role=text(fields['device_role']), channel_direction=text(fields['channel_direction']),
            docsis_version_context=optional_text(fields['docsis_version_context']), file_type_identifier=text(fields['file_type_identifier']),
            if_index=_integer(fields['if_index']), ccap_id=text(fields['ccap_id']),
            ccap_id_raw=[_integer(value) for value in array_value(fields['ccap_id_raw'])],
            rpd_id=[_integer(value) for value in array_value(fields['rpd_id'])],
            rpd_port=_integer(fields['rpd_port']), cm_mac_address=text(fields['cm_mac_address']),
            number_of_averages=_integer(fields['number_of_averages']), pre_eq_raw=_integer(fields['pre_eq_raw']),
            subcarrier_zero_frequency_hz=_integer(fields['subcarrier_zero_frequency_hz']),
            first_active_subcarrier_index=_integer(fields['first_active_subcarrier_index']),
            subcarrier_spacing_khz=_integer(fields['subcarrier_spacing_khz']),
            sample_count=_integer(fields['sample_count']), value_units=text(fields['value_units']),
        )

    @cached_property
    def samples(self) -> RxMerSampleTuple:
        """Explicitly materialize the legacy immutable sample tuple from bounded pages."""
        return tuple(self._records(_sample))

    @property
    def raw_values(self) -> bytes:
        """Copy original encoded MER octets, retaining their unavailable markers."""
        return self._native.raw_values()

    @property
    def frequency_axis(self) -> FrequencyAxis:
        """Return the compatible tuple of Rust-calculated physical Hz centers."""
        return tuple(sample.frequency_hz for sample in self.samples)

    @property
    def statistics(self) -> RxMerStatistics:
        """Return Rust descriptive statistics; unavailable dB summaries remain None."""
        return _statistics(self._native.statistics_json())
