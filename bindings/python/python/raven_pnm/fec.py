#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Downstream FEC interval counters and profile identities from native decoding."""
from dataclasses import dataclass
from functools import cached_property
from typing import ClassVar, TypeAlias, TypedDict

from ._json import JsonValue, array_value, integer, object_value, text
from .common import (
    CaptureTime,
    ChannelId,
    CounterValue,
    MacAddress,
    MeasurementKind,
    ProfileId,
)
from .measurement import Measurement, RecordSequence


@dataclass(frozen=True)
class FecInterval:
    """One profile interval: epoch seconds and original unsigned codeword counters."""

    profile_id: ProfileId
    interval_index: int
    timestamp: CaptureTime
    total_codewords: CounterValue
    corrected: CounterValue
    uncorrectable: CounterValue


@dataclass(frozen=True)
class FecProfile:
    """Native profile identity and interval count, including empty profiles."""

    profile_id: ProfileId
    interval_count: int


FecIntervals: TypeAlias = RecordSequence[FecInterval]
FecProfiles: TypeAlias = tuple[FecProfile, ...]


class FecMetadata(TypedDict):
    """FEC origin and profiles; header capture time remains absent for this format."""

    channel_id: ChannelId
    mac_address: MacAddress
    summary_type_code: int
    profile_count: int
    profiles: FecProfiles


def _interval(value: JsonValue) -> FecInterval:
    """Copy native interval fields without deriving or normalizing counters."""
    fields = object_value(value)
    return FecInterval(integer(fields['profile_id']), integer(fields['interval_index']), integer(fields['timestamp']),
                       integer(fields['total_codewords']), integer(fields['corrected']), integer(fields['uncorrectable']))


def _profile(value: JsonValue) -> FecProfile:
    """Preserve profile IDs even when their interval sequence is empty."""
    fields = object_value(value)
    return FecProfile(integer(fields['profile_id']), integer(fields['interval_count']))


class DsFecSummary(Measurement):
    """Timestamped downstream FEC intervals, ordered by source profile and interval."""

    FAMILY: ClassVar[MeasurementKind] = MeasurementKind.FEC

    @property
    def metadata(self) -> FecMetadata:
        """Return original summary selection and immutable native profile descriptors."""
        fields = self._metadata()
        return FecMetadata(channel_id=integer(fields['channel_id']), mac_address=text(fields['mac_address']),
            summary_type_code=integer(fields['summary_type_code']), profile_count=integer(fields['profile_count']),
            profiles=tuple(_profile(value) for value in array_value(fields['profiles'])))

    @cached_property
    def intervals(self) -> FecIntervals:
        """Read full-precision counters and epoch times without expanding all profiles."""
        return self._records(_interval)
