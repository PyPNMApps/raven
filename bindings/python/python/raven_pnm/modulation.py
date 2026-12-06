#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Compact native modulation assignments and existing Rust capacity analysis."""
from dataclasses import dataclass, field
from enum import Enum
from functools import cached_property
from typing import ClassVar, Literal, TypeAlias, TypedDict

from ._json import (
    JsonObject,
    JsonValue,
    array_value,
    boolean,
    integer,
    number,
    object_value,
    optional_integer,
    optional_number,
    optional_text,
    text,
)
from .common import (
    ChannelId,
    FrequencyHz,
    MacAddress,
    MeasurementKind,
    ProfileId,
    SubcarrierIndex,
)
from .measurement import Measurement, RecordSequence


class CarrierType(str, Enum):
    """Existing Rust assignment roles; preserve reserved and unknown separately."""

    DATA = 'data'
    ZERO_BIT_LOADED = 'zero_bit_loaded'
    CONTINUOUS_PILOT = 'continuous_pilot'
    EXCLUSION = 'exclusion'
    PLC = 'plc'
    RESERVED = 'reserved'
    UNKNOWN = 'unknown'


class SchemeKind(str, Enum):
    """Supported compressed assignment structures, selected by the native parser."""

    RANGE = 'range'
    SKIP = 'skip'


@dataclass(frozen=True)
class PreambleParameters:
    """Rust PLC preamble constellation, bits per symbol and ideal Shannon reference."""

    constellation: str
    bit_loading: int
    shannon_minimum_mer_db: float


@dataclass(frozen=True)
class ModulationAssignment:
    """Native code and semantic interpretation, with no Python assignment lookup table.

    bit_loading describes constellation bits, not necessarily user data. Nullable
    constellation, ideal Shannon reference and preamble retain Rust's availability.
    The ideal reference is not a measured MER or a receiver operating threshold.
    """

    code: int
    name: str
    bit_loading: int | None
    constellation: str | None
    shannon_minimum_mer_db: float | None
    preamble: PreambleParameters | None
    carrier_type: CarrierType


@dataclass(frozen=True)
class RangeScheme:
    """One compact contiguous assignment, retaining source profile and scheme order."""

    profile_id: ProfileId
    scheme_index: int
    assignment: ModulationAssignment
    num_subcarriers: int
    kind: Literal[SchemeKind.RANGE] = field(default=SchemeKind.RANGE, init=False)


@dataclass(frozen=True)
class SkipScheme:
    """Native alternating main/skip assignment without expanding its carrier array."""

    profile_id: ProfileId
    scheme_index: int
    main: ModulationAssignment
    skip: ModulationAssignment
    num_subcarriers: int
    kind: Literal[SchemeKind.SKIP] = field(default=SchemeKind.SKIP, init=False)


ModulationScheme: TypeAlias = RangeScheme | SkipScheme
ModulationSchemes: TypeAlias = RecordSequence[ModulationScheme]
ExcludedOverheads: TypeAlias = tuple[str, ...]


class ProfileCapacity(TypedDict):
    """Existing Rust ideal useful-symbol capacity; null rates remain explicitly unknown."""

    data_subcarrier_count: int
    data_bits_per_symbol: int
    data_bandwidth_hz: FrequencyHz | None
    theoretical_throughput_bps: int | None
    useful_symbol_duration_s: float | None
    unclassified_subcarrier_count: int
    complete: bool
    basis: str
    excluded_overheads: ExcludedOverheads


@dataclass(frozen=True)
class ModulationProfile:
    """Native profile identity, compact scheme count and copied Rust capacity results."""

    profile_id: ProfileId
    scheme_count: int
    analysis: ProfileCapacity


ModulationProfiles: TypeAlias = tuple[ModulationProfile, ...]


class ModulationMetadata(TypedDict):
    """Native source/carrier grid and immutable profile summaries, including empty profiles."""

    channel_id: ChannelId
    mac_address: MacAddress
    subcarrier_zero_frequency_hz: FrequencyHz
    first_active_subcarrier_index: SubcarrierIndex
    subcarrier_spacing_hz: FrequencyHz
    profile_count: int
    profiles: ModulationProfiles


def _preamble(value: JsonValue) -> PreambleParameters | None:
    """Preserve the existing nested native PLC preamble model instead of guessing text."""
    if value is None:
        return None
    fields = object_value(value)
    return PreambleParameters(text(fields['constellation']), integer(fields['bit_loading']), number(fields['shannon_minimum_mer_db']))


def _assignment(fields: JsonObject, prefix: str = '') -> ModulationAssignment:
    """Read native semantic fields, preserving unsupported numeric codes without defaulting."""
    return ModulationAssignment(integer(fields[prefix + 'modulation_order_code']), text(fields[prefix + 'modulation_order']),
        optional_integer(fields[prefix + 'bit_loading']), optional_text(fields[prefix + 'constellation']),
        optional_number(fields[prefix + 'shannon_minimum_mer_db']), _preamble(fields[prefix + 'preamble']),
        CarrierType(text(fields[prefix + 'carrier_type'])))


def _scheme(value: JsonValue) -> ModulationScheme:
    """Construct the native-dispatched immutable range/skip variant without bit-loading math."""
    record = object_value(value)
    scheme = object_value(record['scheme'])
    kind = SchemeKind(text(scheme['schema_type']))
    profile_id, ordinal = integer(record['profile_id']), integer(record['scheme_index'])
    count = integer(scheme['num_subcarriers'])
    match kind:
        case SchemeKind.RANGE:
            return RangeScheme(profile_id, ordinal, _assignment(scheme), count)
        case SchemeKind.SKIP:
            return SkipScheme(profile_id, ordinal, _assignment(scheme, 'main_'), _assignment(scheme, 'skip_'), count)


def _profile(value: JsonValue) -> ModulationProfile:
    """Wrap existing Rust capacity fields; never estimate capacity independently in Python."""
    fields = object_value(value)
    analysis = object_value(fields['analysis'])
    capacity = ProfileCapacity(data_subcarrier_count=integer(analysis['data_subcarrier_count']),
        data_bits_per_symbol=integer(analysis['data_bits_per_symbol']), data_bandwidth_hz=optional_integer(analysis['data_bandwidth_hz']),
        theoretical_throughput_bps=optional_integer(analysis['theoretical_throughput_bps']),
        useful_symbol_duration_s=optional_number(analysis['useful_symbol_duration_s']),
        unclassified_subcarrier_count=integer(analysis['unclassified_subcarrier_count']), complete=boolean(analysis['complete']),
        basis=text(analysis['basis']), excluded_overheads=tuple(text(overhead) for overhead in array_value(analysis['excluded_overheads'])))
    return ModulationProfile(integer(fields['profile_id']), integer(fields['scheme_count']), capacity)


class DsModulationProfile(Measurement):
    """Compressed downstream profiles with native assignment semantics and gross capacity."""

    FAMILY: ClassVar[MeasurementKind] = MeasurementKind.MODULATION

    @property
    def metadata(self) -> ModulationMetadata:
        """Return native grid and profile summaries; unknown assignments retain null rates."""
        fields = self._metadata()
        return ModulationMetadata(channel_id=integer(fields['channel_id']), mac_address=text(fields['mac_address']),
            subcarrier_zero_frequency_hz=integer(fields['subcarrier_zero_frequency_hz']),
            first_active_subcarrier_index=integer(fields['first_active_subcarrier_index']),
            subcarrier_spacing_hz=integer(fields['subcarrier_spacing_hz']), profile_count=integer(fields['profile_count']),
            profiles=tuple(_profile(value) for value in array_value(fields['profiles'])))

    @cached_property
    def schemes(self) -> ModulationSchemes:
        """Read compact typed range/skip records in profile/source order through native pages."""
        return self._records(_scheme)
