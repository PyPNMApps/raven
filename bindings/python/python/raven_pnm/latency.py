#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Native latency flow metadata and interval counters with exact 64-bit packet counts."""
from dataclasses import dataclass
from functools import cached_property
from typing import ClassVar, TypeAlias, TypedDict

from ._json import JsonValue, array_value, integer, object_value, octets, text
from .common import CaptureTime, CounterValue, MacAddress, MeasurementKind, PacketCount
from .measurement import Measurement, RecordSequence

ServiceFlowId: TypeAlias = int
LatencyMicroseconds: TypeAlias = int
LatencyBinEdges: TypeAlias = tuple[int, ...]
PacketCounts: TypeAlias = tuple[PacketCount, ...]


@dataclass(frozen=True)
class LatencyFlow:
    """Native flow descriptor; label bytes/padding are retained without guessed Unicode.

    bin_edges_hundredths_ms keeps original hundredth-ms edge integers, while
    first_snapshot_start_timestamp is epoch seconds. snapshot_count is source count.
    """

    sf_id: ServiceFlowId
    sf_label_bytes: bytes
    bin_edges_hundredths_ms: LatencyBinEdges
    first_snapshot_start_timestamp: CaptureTime
    snapshot_count: int


@dataclass(frozen=True)
class LatencyInterval:
    """One flow snapshot with native epoch time, microsecond latency and packet counters.

    bin_counts preserve unsigned 64-bit values as Python ints without float
    conversion. Remaining counters, including reserved, retain original fields.
    """

    sf_id: ServiceFlowId
    snapshot_index: int
    snapshot_end_timestamp: CaptureTime
    bin_counts: PacketCounts
    max_latency_us: LatencyMicroseconds
    num_histogram_updates: CounterValue
    sanctioned_pkts: CounterValue
    dropped_pkts: CounterValue
    total_ect0_pkts: CounterValue
    reserved: CounterValue
    total_ect1_pkts: CounterValue
    ce_marked_ect1_pkts: CounterValue


LatencyFlows: TypeAlias = tuple[LatencyFlow, ...]
LatencyIntervals: TypeAlias = RecordSequence[LatencyInterval]


class LatencyMetadata(TypedDict):
    """Source MAC and immutable per-flow settings; common-header capture time is absent."""

    mac_address: MacAddress
    flow_count: int
    flows: LatencyFlows


def _flow(value: JsonValue) -> LatencyFlow:
    """Retain native label bytes, edge units and timestamps without reinterpretation."""
    fields = object_value(value)
    return LatencyFlow(integer(fields['sf_id']), octets(fields['sf_label_bytes']),
        tuple(integer(edge) for edge in array_value(fields['bin_edges_hundredths_ms'])),
        integer(fields['first_snapshot_start_timestamp']), integer(fields['snapshot_count']))


def _interval(value: JsonValue) -> LatencyInterval:
    """Copy native integer counters directly, including values larger than 2**53."""
    fields = object_value(value)
    return LatencyInterval(integer(fields['sf_id']), integer(fields['snapshot_index']),
        integer(fields['snapshot_end_timestamp']), tuple(integer(count) for count in array_value(fields['bin_counts'])),
        integer(fields['max_latency_us']), integer(fields['num_histogram_updates']),
        integer(fields['sanctioned_pkts']), integer(fields['dropped_pkts']), integer(fields['total_ect0_pkts']),
        integer(fields['reserved']), integer(fields['total_ect1_pkts']), integer(fields['ce_marked_ect1_pkts']))


class LatencyReport(Measurement):
    """Rust-supported LLD01 latency data; current acceptance is synthetic-only."""

    FAMILY: ClassVar[MeasurementKind] = MeasurementKind.LATENCY

    @property
    def metadata(self) -> LatencyMetadata:
        """Return immutable flow configuration and exact source identity."""
        fields = self._metadata()
        return LatencyMetadata(mac_address=text(fields['mac_address']), flow_count=integer(fields['flow_count']),
                               flows=tuple(_flow(value) for value in array_value(fields['flows'])))

    @cached_property
    def intervals(self) -> LatencyIntervals:
        """Read native snapshot counters through bounded pages; no float narrowing."""
        return self._records(_interval)
