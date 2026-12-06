#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Typed optional Python facade over the authoritative native Rust PNM catalog."""
from ._native import ParseFailure
from .codec import CodecDocument
from .common import (
    DecodeLimits,
    FormatDescriptor,
    ParseDiagnostic,
    ParseErrorCode,
    PnmFileType,
    PnmHeader,
    supported_formats,
)
from .complex import (
    ComplexSample,
    DsChannelEstimation,
    DsConstellationDisplay,
    UsOfdmaPreEq,
    UsOfdmaPreEqLastUpdate,
)
from .fec import DsFecSummary, FecInterval
from .file import DecodedMeasurement, PnmFile
from .histogram import DsHistogram, HistogramBin
from .latency import LatencyInterval, LatencyReport
from .modulation import DsModulationProfile, RangeScheme, SkipScheme
from .rxmer import CmtsUsOfdmaRxMer, DsOfdmRxMer, RxMerSample
from .spectrum import SpectrumAnalysis, SpectrumBin

# Retain legacy exports first; new intentional facade names follow by responsibility.
__all__ = [
    'CmtsUsOfdmaRxMer', 'RxMerSample',
    'ParseFailure', 'PnmFile',
    'DecodeLimits', 'PnmFileType',
    'PnmHeader', 'ParseDiagnostic',
    'ParseErrorCode', 'FormatDescriptor',
    'supported_formats', 'DsOfdmRxMer',
    'DsChannelEstimation', 'DsConstellationDisplay',
    'DsHistogram', 'UsOfdmaPreEq',
    'UsOfdmaPreEqLastUpdate', 'DsFecSummary',
    'SpectrumAnalysis', 'DsModulationProfile',
    'LatencyReport', 'ComplexSample',
    'HistogramBin', 'FecInterval',
    'SpectrumBin', 'RangeScheme',
    'SkipScheme', 'LatencyInterval',
    'DecodedMeasurement', 'CodecDocument',
]
