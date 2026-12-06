#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Generic file identification and typed presentation dispatch from native Rust results."""
from os import PathLike
from typing import TYPE_CHECKING, TypeAlias

from ._native import NativeMeasurement, NativePnmFile
from .common import (
    DecodeLimits,
    MeasurementKind,
    ParseDiagnostic,
    PnmFileType,
    PnmHeader,
    _diagnostic,
    _header,
)
from .complex import (
    DsChannelEstimation,
    DsConstellationDisplay,
    UsOfdmaPreEq,
    UsOfdmaPreEqLastUpdate,
)
from .fec import DsFecSummary
from .histogram import DsHistogram
from .latency import LatencyReport
from .modulation import DsModulationProfile
from .rxmer import CmtsUsOfdmaRxMer, DsOfdmRxMer
from .spectrum import SpectrumAnalysis

if TYPE_CHECKING:
    from .codec import CodecDocument

DecodedMeasurement: TypeAlias = (
    DsOfdmRxMer | DsChannelEstimation | DsConstellationDisplay | DsHistogram |
    UsOfdmaPreEq | UsOfdmaPreEqLastUpdate | DsFecSummary | SpectrumAnalysis |
    DsModulationProfile | CmtsUsOfdmaRxMer | LatencyReport
)


def _measurement(native: NativeMeasurement) -> DecodedMeasurement:
    """Select presentation by Rust's decoded variant, never by Python signature/version logic."""
    kind = MeasurementKind(native.family())
    if kind is MeasurementKind.DS_RXMER:
        return DsOfdmRxMer(native)
    if kind is MeasurementKind.CHANNEL_ESTIMATION:
        return DsChannelEstimation(native)
    if kind is MeasurementKind.CONSTELLATION:
        return DsConstellationDisplay(native)
    if kind is MeasurementKind.HISTOGRAM:
        return DsHistogram(native)
    if kind is MeasurementKind.US_PRE_EQ:
        return UsOfdmaPreEq(native)
    if kind is MeasurementKind.US_PRE_EQ_LAST_UPDATE:
        return UsOfdmaPreEqLastUpdate(native)
    if kind is MeasurementKind.FEC:
        return DsFecSummary(native)
    if kind is MeasurementKind.SPECTRUM:
        return SpectrumAnalysis(native)
    if kind is MeasurementKind.MODULATION:
        return DsModulationProfile(native)
    if kind is MeasurementKind.CMTS_RXMER:
        return CmtsUsOfdmaRxMer(native)
    if kind is MeasurementKind.LATENCY:
        return LatencyReport(native)
    raise ValueError('Native presentation family has no registered Python wrapper')


class PnmFile:
    """Inspectable owned PNM input, including unknown/header-only/unsupported captures.

    Construction applies input budgets but retains unsupported-header diagnostics.
    Header access and decode raise original Rust ParseFailure. Successful decode
    is cached so repeated calls share the same immutable native measurement.
    """

    def __init__(self, native: NativePnmFile) -> None:
        """Retain one native original-byte owner without decoding measurement payloads."""
        self._native: NativePnmFile = native
        self._decoded: DecodedMeasurement | None = None

    @classmethod
    def from_bytes(cls, capture_bytes: bytes, *, limits: DecodeLimits | None = None) -> 'PnmFile':
        """Own complete input bytes under explicit limits; never infer type from a filename."""
        policy = limits if limits is not None else DecodeLimits()
        return cls(NativePnmFile.from_bytes(capture_bytes, policy.max_input_bytes, policy.max_samples, policy.max_json_bytes))

    @classmethod
    def from_file(cls, path: str | PathLike[str], *, limits: DecodeLimits | None = None) -> 'PnmFile':
        """Read one bounded regular file through Rust; preserve OSError versus ParseFailure."""
        policy = limits if limits is not None else DecodeLimits()
        return cls(NativePnmFile.from_file(path, policy.max_input_bytes, policy.max_samples, policy.max_json_bytes))

    @property
    def file_type(self) -> PnmFileType | None:
        """Return Rust's exact recognized tag, or None for an unknown/short signature."""
        tag = self._native.file_type()
        if tag is None:
            return None
        return PnmFileType(tag)

    @property
    def header(self) -> PnmHeader:
        """Return canonical common metadata; malformed/unsupported headers raise ParseFailure."""
        return _header(self._native.header_json())

    @property
    def diagnostic(self) -> ParseDiagnostic | None:
        """Inspect original first-tier errors while retaining original bytes for diagnostics."""
        diagnostic = self._native.diagnostic_json()
        if diagnostic is None:
            return None
        return _diagnostic(diagnostic)

    def decode(self) -> DecodedMeasurement:
        """Dispatch once in Rust and return the corresponding typed Python measurement.

        Header-only Symbol Capture raises UnsupportedDecoder, without discarding
        its valid header. No fallback parser, fabricated empty data or encoder.
        """
        if self._decoded is None:
            self._decoded = _measurement(self._native.decode())
        return self._decoded

    def to_codec(self, *, limits: DecodeLimits | None = None) -> 'CodecDocument':
        """Copy exact native wire fields into an owned, validated reconstruction model.

        This explicit O(n) conversion is distinct from original-byte retention.
        The new codec operation uses its explicit limits or default DecodeLimits.
        Unsupported input retains the existing structured Rust diagnostics.
        """
        from .codec import CodecDocument
        return CodecDocument.from_bytes(self.original_bytes(), limits=limits)

    def original_bytes(self) -> bytes:
        """Return an explicit independent copy, even for unknown or malformed headers."""
        return self._native.original_bytes()
