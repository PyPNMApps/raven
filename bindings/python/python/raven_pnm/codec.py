#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Owned lossless reconstruction API; Rust alone reads and writes protocol fields."""

from typing import TypeAlias

from ._native import NativeCodec
from .common import DecodeLimits
from .file import DecodedMeasurement, PnmFile

CodecJson: TypeAlias = str
EncodedPnmBytes: TypeAlias = bytes


class CodecDocument:
    """Immutable native reconstruction fields with explicit lossless JSON/binary output.

    Existing measurement.to_json() remains analysis JSON. This document's JSON
    retains encoded integers, padding and reserved fields; it can be reconstructed
    independently of an original binary file. It introduces no Python encoder.
    """

    def __init__(self, native: NativeCodec, limits: DecodeLimits) -> None:
        """Retain the native owned document and the original explicit resource policy."""
        self._native: NativeCodec = native
        self._limits: DecodeLimits = limits

    @classmethod
    def from_bytes(
        cls, capture_bytes: bytes, *, limits: DecodeLimits | None = None
    ) -> "CodecDocument":
        """Decode exact wire fields through Rust; ParseFailure preserves source diagnostics."""
        policy = limits if limits is not None else DecodeLimits()
        return cls(
            NativeCodec.from_bytes(
                capture_bytes,
                policy.max_input_bytes,
                policy.max_samples,
                policy.max_json_bytes,
            ),
            policy,
        )

    @classmethod
    def from_json(
        cls, text: str, *, limits: DecodeLimits | None = None
    ) -> "CodecDocument":
        """Validate strict lossless JSON and its binary interpretation through Rust.

        Unknown fields, malformed types, unsupported schema/version and invalid
        encoded fields raise ParseFailure; no analysis-JSON fallback occurs.
        """
        policy = limits if limits is not None else DecodeLimits()
        return cls(
            NativeCodec.from_json(
                text, policy.max_input_bytes, policy.max_samples, policy.max_json_bytes
            ),
            policy,
        )

    def to_json(self) -> CodecJson:
        """Return versioned native codec JSON; validation and output limits remain authoritative."""
        return self._native.to_json()

    def to_bytes(self) -> EncodedPnmBytes:
        """Rebuild an independent binary through Rust; no original-byte passthrough or encoder in Python."""
        return self._native.to_bytes()

    def decode(self) -> DecodedMeasurement:
        """Decode newly encoded bytes into the existing typed measurement API.

        This explicit O(n) operation owns a new native measurement snapshot.
        Scientific values and canonical analysis JSON retain their existing owner.
        """
        return PnmFile.from_bytes(self.to_bytes(), limits=self._limits).decode()
