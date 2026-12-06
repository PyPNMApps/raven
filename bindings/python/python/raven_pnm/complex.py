#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Measured complex coefficients/symbols and existing native response analyses."""
from dataclasses import dataclass
from enum import Enum
from functools import cached_property
from typing import ClassVar, TypeAlias, TypedDict

from ._json import (
    JsonObject,
    JsonValue,
    array_value,
    boolean,
    integer,
    number,
    object_value,
    octets,
    optional_integer,
    optional_number,
    optional_text,
    text,
)
from .common import (
    ChannelId,
    FrequencyHz,
    FrequencyStatus,
    MacAddress,
    MeasurementKind,
    PnmFileType,
    SubcarrierIndex,
)
from .measurement import Measurement, RecordSequence

IqComponent: TypeAlias = float
MagnitudeDb: TypeAlias = float
GroupDelaySeconds: TypeAlias = float
EncodedIqBytes: TypeAlias = bytes


class CoefficientFormat(str, Enum):
    """Native fixed-point interpretation; encoded widths remain Rust-owned."""

    S2_13 = 's2.13'
    S1_14 = 's1.14'


class MerStatus(str, Enum):
    """Existing Rust MER availability/exception statuses, without guessed thresholds."""

    AVAILABLE = 'available'
    PERFECT_REFERENCE = 'perfect_reference'
    NO_SAMPLES = 'no_samples'
    INVALID_SAMPLES = 'invalid_samples'
    SAMPLE_COUNT_MISMATCH = 'sample_count_mismatch'
    ZERO_SIGNAL_POWER = 'zero_signal_power'
    NON_FINITE_RESULT = 'non_finite_result'
    UNSUPPORTED_MODULATION = 'unsupported_modulation'


@dataclass(frozen=True)
class ComplexSample:
    """One immutable complex observation in its original native reference plane.

    sample_index is the zero-based capture ordinal. subcarrier_index/frequency_hz
    are None for time-ordered constellation symbols or unavailable native grids.
    encoded_iq retains four original network-order octets, without Python decoding.
    i/q are native fixed-point amplitudes; excluded channel-estimate pairs are None.
    valid preserves native availability. magnitude_db and group_delay_s are the
    existing Rust response results, absent when not applicable or undefined.
    """

    sample_index: int
    subcarrier_index: SubcarrierIndex | None
    frequency_hz: FrequencyHz | None
    encoded_iq: EncodedIqBytes
    i: IqComponent | None
    q: IqComponent | None
    valid: bool
    magnitude_db: MagnitudeDb | None
    group_delay_s: GroupDelaySeconds | None


ComplexSamples: TypeAlias = RecordSequence[ComplexSample]


class ComplexGridMetadata(TypedDict):
    """Native device/carrier settings; q_format and frequency failures are explicit."""

    channel_id: ChannelId
    mac_address: MacAddress
    subcarrier_zero_frequency_hz: FrequencyHz
    first_active_subcarrier_index: SubcarrierIndex
    subcarrier_spacing_hz: FrequencyHz
    sample_count: int
    data_length_bytes: int
    q_format: CoefficientFormat
    frequency_status: FrequencyStatus
    frequency_error: str | None


class PreEqualizationMetadata(ComplexGridMetadata):
    """Upstream coefficient origin and CMTS identity, distinct from measured TX power."""

    cmts_mac_address: MacAddress
    source_type: PnmFileType


class MerResult(TypedDict):
    """Rust full-capture MER/EVM; powers are in its documented amplitude reference."""

    mer_db: float | None
    sample_count: int
    signal_power: float | None
    error_power: float | None
    rms_evm_percent: float | None
    calculation_status: MerStatus


@dataclass(frozen=True)
class ConstellationReference:
    """Native reference summary; measured samples are never normalized a second time."""

    order: int
    bit_loading: int
    scale_factor: float


class ConstellationAnalysis(TypedDict):
    """Existing Rust reference/decision metadata and measured MER/EVM results."""

    reference: ConstellationReference | None
    decision_rule: str
    normalization: str
    soft_samples_rescaled: bool
    mer: MerResult


class ConstellationMetadata(TypedDict):
    """Constellation acquisition metadata; symbols have no invented per-sample frequency."""

    channel_id: ChannelId
    mac_address: MacAddress
    subcarrier_zero_frequency_hz: FrequencyHz
    subcarrier_spacing_hz: FrequencyHz
    actual_modulation_order: int
    num_sample_symbols: int
    sample_count: int
    data_length_bytes: int
    q_format: CoefficientFormat
    analysis: ConstellationAnalysis


def _complex_sample(value: JsonValue) -> ComplexSample:
    """Adapt one native pair and response result; retain excluded values explicitly."""
    fields = object_value(value)
    pair = fields['iq']
    in_phase = quadrature = None
    if pair is not None:
        components = array_value(pair)
        if len(components) != 2:
            raise ValueError('Native I/Q projection requires two components')
        in_phase, quadrature = number(components[0]), number(components[1])
    return ComplexSample(integer(fields['sample_index']), optional_integer(fields['subcarrier_index']),
        optional_integer(fields['frequency_hz']), octets(fields['encoded_iq']), in_phase, quadrature,
        boolean(fields['valid']), optional_number(fields['magnitude_db']), optional_number(fields['group_delay_s']))


def _grid(fields: JsonObject) -> ComplexGridMetadata:
    """Copy validated native grid metadata; do not derive frequencies in Python."""
    return ComplexGridMetadata(channel_id=integer(fields['channel_id']), mac_address=text(fields['mac_address']),
        subcarrier_zero_frequency_hz=integer(fields['subcarrier_zero_frequency_hz']),
        first_active_subcarrier_index=integer(fields['first_active_subcarrier_index']),
        subcarrier_spacing_hz=integer(fields['subcarrier_spacing_hz']), sample_count=integer(fields['sample_count']),
        data_length_bytes=integer(fields['data_length_bytes']), q_format=CoefficientFormat(text(fields['q_format'])),
        frequency_status=FrequencyStatus(text(fields['frequency_status'])), frequency_error=optional_text(fields['frequency_error']))


def _pre_eq_metadata(fields: JsonObject) -> PreEqualizationMetadata:
    """Retain the native correction format, source identity and matching CMTS address."""
    return PreEqualizationMetadata(**_grid(fields), cmts_mac_address=text(fields['cmts_mac_address']),
                                  source_type=PnmFileType(text(fields['source_type'])))


def _constellation_analysis(value: JsonValue) -> ConstellationAnalysis:
    """Present the native summary without serializing large QAM reference arrays."""
    fields = object_value(value)
    reference_value = fields['reference']
    reference = None
    if reference_value is not None:
        native_reference = object_value(reference_value)
        reference = ConstellationReference(integer(native_reference['order']), integer(native_reference['bit_loading']), number(native_reference['scale_factor']))
    mer = object_value(fields['mer'])
    return ConstellationAnalysis(reference=reference, decision_rule=text(fields['decision_rule']),
        normalization=text(fields['normalization']), soft_samples_rescaled=boolean(fields['soft_samples_rescaled']),
        mer=MerResult(mer_db=optional_number(mer['mer_db']), sample_count=integer(mer['sample_count']),
            signal_power=optional_number(mer['signal_power']), error_power=optional_number(mer['error_power']),
            rms_evm_percent=optional_number(mer['rms_evm_percent']), calculation_status=MerStatus(text(mer['calculation_status']))))


class _ComplexMeasurement(Measurement):
    """Share only actual I/Q presentation behavior across the complex families."""

    @cached_property
    def samples(self) -> ComplexSamples:
        """Read native I/Q and applicable response values through bounded pages."""
        return self._records(_complex_sample)

    @property
    def raw_iq(self) -> EncodedIqBytes:
        """Copy original encoded I/Q octets without reinterpreting their Q-format."""
        return self._native.raw_values()


class DsChannelEstimation(_ComplexMeasurement):
    """Downstream channel estimates, exclusion gaps and native magnitude/group delay."""

    FAMILY: ClassVar[MeasurementKind] = MeasurementKind.CHANNEL_ESTIMATION

    @property
    def metadata(self) -> ComplexGridMetadata:
        """Return native grid/reference metadata and explicit grid-analysis availability."""
        return _grid(self._metadata())


class UsOfdmaPreEq(_ComplexMeasurement):
    """Current upstream s2.13 coefficients and their Rust-derived correction response."""

    FAMILY: ClassVar[MeasurementKind] = MeasurementKind.US_PRE_EQ

    @property
    def metadata(self) -> PreEqualizationMetadata:
        """Return source, format, frequency and CM/CMTS identities from Rust."""
        return _pre_eq_metadata(self._metadata())


class UsOfdmaPreEqLastUpdate(_ComplexMeasurement):
    """Last-update upstream s1.14 correction; remains distinct from the current capture."""

    FAMILY: ClassVar[MeasurementKind] = MeasurementKind.US_PRE_EQ_LAST_UPDATE

    @property
    def metadata(self) -> PreEqualizationMetadata:
        """Return the last-update source identity and native response-grid status."""
        return _pre_eq_metadata(self._metadata())


class DsConstellationDisplay(_ComplexMeasurement):
    """Measured constellation symbols with existing Rust reference and MER/EVM analysis."""

    FAMILY: ClassVar[MeasurementKind] = MeasurementKind.CONSTELLATION

    @property
    def metadata(self) -> ConstellationMetadata:
        """Return acquisition settings and native analysis without changing measured I/Q."""
        fields = self._metadata()
        return ConstellationMetadata(channel_id=integer(fields['channel_id']), mac_address=text(fields['mac_address']),
            subcarrier_zero_frequency_hz=integer(fields['subcarrier_zero_frequency_hz']),
            subcarrier_spacing_hz=integer(fields['subcarrier_spacing_hz']), actual_modulation_order=integer(fields['actual_modulation_order']),
            num_sample_symbols=integer(fields['num_sample_symbols']), sample_count=integer(fields['sample_count']),
            data_length_bytes=integer(fields['data_length_bytes']), q_format=CoefficientFormat(text(fields['q_format'])),
            analysis=_constellation_analysis(fields['analysis']))
