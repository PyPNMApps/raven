#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Typed presentation of Rust-owned RxMER results; no decoding or DSP."""
import json
from dataclasses import dataclass
from enum import Enum
from typing import TypeAlias, TypedDict

# Open metadata is canonical JSON, not an invented closed measurement schema.
JsonValue: TypeAlias = str | int | float | bool | None | list['JsonValue'] | dict[str, 'JsonValue']
FrequencyHz: TypeAlias = int
SubcarrierIndex: TypeAlias = int
RxMerDb: TypeAlias = float


class _SampleStatus(str, Enum):
    """Mirror Rust SampleStatus strings; preserve numeric wire encodings in Rust."""

    VALID = 'valid'
    UNAVAILABLE = 'unavailable'


@dataclass(frozen=True)
class RxMerSample:
    """One Rust-decoded carrier; Hz/dB units, raw octet and explicit unavailable state.

    These aliases describe units without asserting new validation or wire widths.
    Rust validates/scales the source; Python retains its missing values verbatim.
    """

    subcarrier_index: SubcarrierIndex
    frequency_hz: FrequencyHz
    raw: int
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


def _json_object(serialized: str) -> dict[str, JsonValue]:
    """Read native-generated JSON, checking only presentation shape, not PNM semantics."""
    decoded: JsonValue = json.loads(serialized)
    return _object(decoded)


def _object(decoded: JsonValue) -> dict[str, JsonValue]:
    if not isinstance(decoded, dict):
        raise ValueError('Rust presentation contract requires a JSON object')
    return decoded


def _integer(decoded: JsonValue) -> int:
    if not isinstance(decoded, int) or isinstance(decoded, bool):
        raise ValueError('Rust presentation contract requires an integer')
    return decoded


def _reading(decoded: JsonValue) -> RxMerDb | None:
    if decoded is None:
        return None
    if not isinstance(decoded, (int, float)) or isinstance(decoded, bool):
        raise ValueError('Rust presentation contract requires a nullable dB reading')
    return decoded


def _sample(decoded: JsonValue) -> RxMerSample:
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
    summary = _json_object(serialized)
    return RxMerStatistics(
        sample_count=_integer(summary['sample_count']), valid_count=_integer(summary['valid_count']),
        unavailable_count=_integer(summary['unavailable_count']), minimum_db=_reading(summary['minimum_db']),
        arithmetic_mean_db=_reading(summary['arithmetic_mean_db']), maximum_db=_reading(summary['maximum_db']),
    )
