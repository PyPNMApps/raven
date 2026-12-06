#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Shared Python header, policy and identity contracts for the native PNM facade."""
from dataclasses import dataclass
from enum import Enum
from typing import TypeAlias, TypedDict

from ._json import (
    array_value,
    boolean,
    integer,
    json_object,
    object_value,
    optional_integer,
    text,
)
from ._native import catalog_json

# Descriptive aliases retain the core's representations; they add no validation.
FrequencyHz: TypeAlias = int
SubcarrierIndex: TypeAlias = int
ChannelId: TypeAlias = int
ProfileId: TypeAlias = int
CaptureTime: TypeAlias = int
CounterValue: TypeAlias = int
PacketCount: TypeAlias = int
MacAddress: TypeAlias = str
FrequencyAxis: TypeAlias = tuple[FrequencyHz, ...]


class PnmFileType(str, Enum):
    """Exact native registry tags; recognition alone does not mean decoding support."""

    SYMBOL_CAPTURE = 'PNN1'
    CHANNEL_ESTIMATION = 'PNN2'
    CONSTELLATION_DISPLAY = 'PNN3'
    DS_RXMER = 'PNN4'
    HISTOGRAM = 'PNN5'
    US_PRE_EQ = 'PNN6'
    US_PRE_EQ_LAST_UPDATE = 'PNN7'
    FEC_SUMMARY = 'PNN8'
    SPECTRUM_ANALYSIS = 'PNN9'
    MODULATION_PROFILE = 'PNN10'
    CMTS_RXMER = 'PNN105'
    LEGACY_CMTS_RXMER = 'PNM105'
    LATENCY_REPORT = 'LLD01'


class MeasurementKind(str, Enum):
    """Native-dispatched presentation families; never a Python binary registry."""

    DS_RXMER = 'ds_ofdm_rxmer'
    CHANNEL_ESTIMATION = 'ds_channel_estimation'
    CONSTELLATION = 'ds_constellation_display'
    HISTOGRAM = 'ds_histogram'
    US_PRE_EQ = 'us_ofdma_pre_eq'
    US_PRE_EQ_LAST_UPDATE = 'us_ofdma_pre_eq_last_update'
    FEC = 'ds_fec_summary'
    SPECTRUM = 'spectrum_analysis'
    MODULATION = 'ds_modulation_profile'
    CMTS_RXMER = 'cmts_us_ofdma_rxmer'
    LATENCY = 'latency_report'


class ParseErrorCode(str, Enum):
    """Existing Rust failure categories, including distinct unsupported states."""

    INVALID_FIELD = 'InvalidField'
    TRUNCATED = 'Truncated'
    UNKNOWN_TYPE = 'UnsupportedType'
    UNSUPPORTED_VERSION = 'UnsupportedVersion'
    UNSUPPORTED_LAYOUT = 'UnsupportedLayout'
    UNSUPPORTED_DECODER = 'UnsupportedDecoder'
    LIMIT_EXCEEDED = 'LimitExceeded'
    LENGTH_MISMATCH = 'LengthMismatch'
    ARITHMETIC_OVERFLOW = 'ArithmeticOverflow'


class FrequencyStatus(str, Enum):
    """Whether the existing Rust grid owner could supply physical frequencies."""

    AVAILABLE = 'available'
    UNAVAILABLE = 'unavailable'


class PnmHeader(TypedDict):
    """Canonical common header; capture_time is epoch seconds or legitimately None."""

    file_type: str
    file_type_version: int
    major_version: int
    minor_version: int
    capture_time: CaptureTime | None


@dataclass(frozen=True)
class ParseDiagnostic:
    """Inspectable original Rust error with code, source field, byte offset and text."""

    code: ParseErrorCode
    field: str
    offset: int
    message: str


@dataclass(frozen=True)
class FormatDescriptor:
    """One registry-owned identity and evidenced header version; None means unsupported."""

    file_type: PnmFileType
    signature: bytes
    decoder_supported: bool
    major_version: int | None
    minor_version: int | None


FormatCatalog: TypeAlias = tuple[FormatDescriptor, ...]
_native_catalog = json_object(catalog_json())
_native_limits = object_value(_native_catalog['limits'])
DEFAULT_MAX_INPUT_BYTES = integer(_native_limits['max_input_bytes'])
CMTS_MAX_INPUT_BYTES = integer(_native_limits['legacy_cmts_max_input_bytes'])
DEFAULT_MAX_SAMPLES = integer(_native_limits['max_samples'])
DEFAULT_MAX_JSON_BYTES = integer(_native_limits['max_json_bytes'])
MAX_SAMPLE_BUDGET = integer(_native_limits['sample_ceiling'])
MAX_PAGE_RECORDS = integer(_native_limits['max_page_records'])


@dataclass(frozen=True)
class DecodeLimits:
    """Application budgets, distinct from DOCSIS protocol limits.

    max_input_bytes bounds the retained original file (default/ceiling 64 MiB).
    max_samples uses the core default 65,536 and a binding ceiling of 1,048,576;
    nested formats count their containers/records through the existing core policy.
    max_json_bytes bounds explicit canonical export (default/ceiling 32 MiB).
    Native record pages independently cap 1024 records and 1 MiB per response.
    """

    max_input_bytes: int = DEFAULT_MAX_INPUT_BYTES
    max_samples: int = DEFAULT_MAX_SAMPLES
    max_json_bytes: int = DEFAULT_MAX_JSON_BYTES

    def __post_init__(self) -> None:
        """Reject malformed policy values before crossing into native code."""
        for name, value, lower, upper in (
            ('max_input_bytes', self.max_input_bytes, 0, DEFAULT_MAX_INPUT_BYTES),
            ('max_samples', self.max_samples, 0, MAX_SAMPLE_BUDGET),
            ('max_json_bytes', self.max_json_bytes, 1, DEFAULT_MAX_JSON_BYTES),
        ):
            if type(value) is not int or not lower <= value <= upper:
                raise ValueError(f'{name} must be an integer from {lower} through {upper}')


def supported_formats() -> FormatCatalog:
    """Return immutable descriptors supplied by Rust, including header-only identities.

    No files, network or protocol parsing occurs in Python. Unknown versions and
    legacy layouts are still diagnosed by the native common-header owner.
    """
    formats = []
    for value in array_value(_native_catalog['formats']):
        descriptor = object_value(value)
        formats.append(FormatDescriptor(
            PnmFileType(text(descriptor['file_type'])),
            bytes(integer(octet) for octet in array_value(descriptor['signature'])),
            boolean(descriptor['decoder_supported']), optional_integer(descriptor['major']),
            optional_integer(descriptor['minor']),
        ))
    return tuple(formats)


def _header(serialized: str) -> PnmHeader:
    """Adapt canonical Rust header fields without reinterpreting their units/layout."""
    header = object_value(json_object(serialized)['pnm_header'])
    return PnmHeader(file_type=text(header['file_type']), file_type_version=integer(header['file_type_version']),
                     major_version=integer(header['major_version']), minor_version=integer(header['minor_version']),
                     capture_time=optional_integer(header['capture_time']))


def _diagnostic(serialized: str) -> ParseDiagnostic:
    """Retain original native error categories and offsets, with no fallback defaults."""
    diagnostic = json_object(serialized)
    return ParseDiagnostic(ParseErrorCode(text(diagnostic['code'])), text(diagnostic['field']),
                           integer(diagnostic['offset']), text(diagnostic['message']))
