#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Public native signatures; implementation and scientific validation stay in Rust."""
from os import PathLike

from ._json import JsonObject

class ParseFailure(Exception):
    """Rust parser failure with stable code, field and original byte offset."""
    code: str
    field: str
    offset: int

class NativeCapture:
    """Immutable native source/decoded snapshot with bounded file and JSON access."""
    @staticmethod
    def from_bytes(data: bytes) -> NativeCapture:
        """Decode bytes; raise ParseFailure or serialization ValueError."""
        ...
    @staticmethod
    def from_file(path: str | PathLike[str]) -> NativeCapture:
        """Read bounded file; raise OSError, ParseFailure or serialization ValueError."""
        ...
    def to_json(self) -> str:
        """Return cached canonical Rust JSON without further serialization."""
        ...
    def statistics_json(self) -> str:
        """Return canonical Rust counts and nullable dB statistics."""
        ...
    def raw_values(self) -> bytes:
        """Copy original sample octets, including unavailable markers."""
        ...
    def original_bytes(self) -> bytes:
        """Copy the unmodified complete source capture."""
        ...

class NativePnmFile:
    """Owned original input with native common-header inspection and decoder dispatch."""
    @staticmethod
    def from_bytes(data: bytes, max_input_bytes: int, max_samples: int, max_json_bytes: int) -> NativePnmFile:
        """Own bounded bytes, preserving unknown-header diagnostics for inspection."""
        ...
    @staticmethod
    def from_file(path: str | PathLike[str], max_input_bytes: int, max_samples: int, max_json_bytes: int) -> NativePnmFile:
        """Read a bounded regular file; raise OSError or structured size failure."""
        ...
    def file_type(self) -> str | None:
        """Return the exact central-registry tag or None for unknown signatures."""
        ...
    def header_json(self) -> str:
        """Return canonical header fields or the original structured Rust failure."""
        ...
    def diagnostic_json(self) -> str | None:
        """Return an inspectable first-tier diagnostic, retaining original byte offsets."""
        ...
    def decode(self) -> NativeMeasurement:
        """Run the sole core dispatch and share original ownership with typed projections."""
        ...
    def original_bytes(self) -> bytes:
        """Copy unmodified original bytes, including unsupported/malformed inputs."""
        ...

class NativeMeasurement:
    """Immutable native projection with shared source bytes and bounded record pages."""
    def sid_json(self, span_hz: int, min_change_db: float, expected_slope: float,
                 mask: bytes | None = None, reference: NativeMeasurement | None = None,
                 context_json: str | None = None) -> str:
        """Return the unchanged Rust experimental FBC analysis JSON."""
        ...
    def family(self) -> str:
        """Return the actual Rust-decoded presentation family."""
        ...
    def require_family(self, family: str) -> None:
        """Raise structured UnsupportedType if the selected wrapper family differs."""
        ...
    def header_json(self) -> str:
        """Serialize only canonical common-header fields."""
        ...
    def metadata_json(self) -> str:
        """Return bounded native metadata, excluding complete measurement arrays."""
        ...
    def metadata(self) -> JsonObject:
        """Copy typed native metadata directly, preserving its budget and field schema."""
        ...
    def record_count(self) -> int:
        """Return record count without materializing Python data."""
        ...
    def records_json(self, start: int, count: int) -> str:
        """Return at most 1024 records and 1 MiB; invalid bounds fail explicitly."""
        ...
    def to_json(self) -> str:
        """Run exact core canonical export; output budgets raise ValueError."""
        ...
    def raw_values(self) -> bytes:
        """Copy original scalar/IQ/spectrum octets; unsupported families raise TypeError."""
        ...
    def statistics_json(self) -> str:
        """Return existing Rust CMTS statistics; other families raise TypeError."""
        ...
    def original_bytes(self) -> bytes:
        """Copy retained complete original bytes independently of native object lifetime."""
        ...

def catalog_json() -> str:
    """Describe the authoritative Rust registry and binding application budgets."""
    ...


class NativeCodec:
    """Immutable Rust lossless reconstruction model; all binary work stays native."""
    @staticmethod
    def from_bytes(data: bytes, max_input_bytes: int, max_samples: int, max_json_bytes: int) -> NativeCodec:
        """Decode exact wire fields under explicit budgets."""
        ...
    @staticmethod
    def from_json(text: str, max_input_bytes: int, max_samples: int, max_json_bytes: int) -> NativeCodec:
        """Reconstruct and validate strict versioned codec JSON."""
        ...
    def to_json(self) -> str:
        """Return bounded native codec JSON, preserving encoded integer values."""
        ...
    def to_bytes(self) -> bytes:
        """Encode a complete independent binary with structured native diagnostics."""
        ...
