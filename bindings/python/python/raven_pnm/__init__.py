#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Optional Python presentation for the authoritative native Rust decoder."""
from functools import cached_property
from os import PathLike

from ._native import NativeCapture, ParseFailure
from .rxmer import (
    JsonValue,
    RxMerSample,
    RxMerStatistics,
    _json_object,
    _object,
    _sample,
    _statistics,
)


class CmtsUsOfdmaRxMer:
    """Own a native snapshot; Python formats results and performs no decoding or DSP."""
    def __init__(self, native: NativeCapture) -> None:
        """Wrap an already validated immutable Rust snapshot without copying its byte buffer."""
        self._native: NativeCapture = native
        self._decoded: dict[str, JsonValue] = _json_object(native.to_json())

    @classmethod
    def from_bytes(cls, data: bytes) -> 'CmtsUsOfdmaRxMer':
        """Decode through Rust; raise structured ParseFailure or serialization ValueError."""
        return cls(NativeCapture.from_bytes(data))

    @classmethod
    def from_file(cls, path: str | PathLike[str]) -> 'CmtsUsOfdmaRxMer':
        """Read bounded input; raise OSError, ParseFailure or serialization ValueError."""
        return cls(NativeCapture.from_file(path))

    @property
    def header(self) -> dict[str, JsonValue]:
        """Return canonical common-header metadata, with file and protocol versions distinct."""
        return dict(_object(self._decoded['pnm_header']))

    @property
    def metadata(self) -> dict[str, JsonValue]:
        """Return canonical measurement metadata without creating another sample array."""
        return {key: value for key, value in self._decoded.items() if key != 'samples'}

    @cached_property
    def samples(self) -> tuple[RxMerSample, ...]:
        """Present Rust-decoded records as typed values; no frequency or MER math occurs here."""
        samples = self._decoded['samples']
        if not isinstance(samples, list):
            raise ValueError('Rust presentation contract requires a sample array')
        return tuple(_sample(sample) for sample in samples)

    @property
    def raw_values(self) -> bytes:
        """Return original encoded sample octets, preserving unavailable markers."""
        return self._native.raw_values()

    @property
    def frequency_axis(self) -> tuple[int, ...]:
        """Return Rust-calculated Hz centers, including unavailable carrier positions."""
        return tuple(sample.frequency_hz for sample in self.samples)

    @property
    def statistics(self) -> RxMerStatistics:
        """Return Rust descriptive statistics; no Python averaging is performed."""
        return _statistics(self._native.statistics_json())

    def to_json(self) -> str:
        """Export the exact canonical Rust representation shared with CLI output."""
        return self._native.to_json()

    def original_bytes(self) -> bytes:
        """Return a new bytes object containing the unmodified original capture."""
        return self._native.original_bytes()

__all__ = ['CmtsUsOfdmaRxMer', 'RxMerSample', 'ParseFailure']
