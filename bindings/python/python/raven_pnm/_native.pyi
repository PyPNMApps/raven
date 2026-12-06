#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Public native signatures; implementation and scientific validation stay in Rust."""
from os import PathLike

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
