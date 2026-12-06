#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Shared immutable native ownership and bounded typed record access."""
import json
from collections.abc import Callable, Iterator, Sequence
from os import PathLike
from typing import TYPE_CHECKING, ClassVar, Generic, TypeAlias, TypeVar, overload

from ._json import JsonObject, JsonValue, array_value
from ._native import NativeMeasurement, NativePnmFile
from .common import MAX_PAGE_RECORDS, DecodeLimits, MeasurementKind, PnmHeader, _header

if TYPE_CHECKING:
    from .codec import CodecDocument

RecordT = TypeVar('RecordT', covariant=True)
MeasurementT = TypeVar('MeasurementT', bound='Measurement')

# slice is runtime-generic only on newer interpreters; retain Python 3.10 support.
if TYPE_CHECKING:
    RecordSlice: TypeAlias = slice[int | None, int | None, int | None]
else:
    RecordSlice = slice


class RecordSequence(Sequence[RecordT], Generic[RecordT]):
    """Read-only records with one bounded native-page cache per sequence.

    Retains native ownership after the file or measurement facade is released.
    Integer access is bounded; slicing/tuple conversion explicitly materializes
    the selected records. No Python decoding, interpolation or scaling occurs.
    """

    def __init__(self, native: NativeMeasurement, convert: Callable[[JsonValue], RecordT]) -> None:
        """Retain the immutable owner and conversion function without loading records."""
        self._native: NativeMeasurement = native
        self._convert: Callable[[JsonValue], RecordT] = convert
        self._cache_start: int = -1
        self._cache: tuple[RecordT, ...] = ()

    def __len__(self) -> int:
        """Return native count without allocating a Python measurement array."""
        return self._native.record_count()

    @overload
    def __getitem__(self, index: int) -> RecordT: ...
    @overload
    def __getitem__(self, index: RecordSlice) -> tuple[RecordT, ...]: ...
    def __getitem__(self, index: int | RecordSlice) -> RecordT | tuple[RecordT, ...]:
        """Read one record or explicitly copy a slice; out-of-range indices raise IndexError."""
        if isinstance(index, slice):
            return tuple(self[position] for position in range(*index.indices(len(self))))
        position = index
        if position < 0:
            position += len(self)
        if position < 0 or position >= len(self):
            raise IndexError('Measurement record index out of range')
        if not self._cache_start <= position < self._cache_start + len(self._cache):
            self._cache = self._load_page(position)
            self._cache_start = position
        return self._cache[position - self._cache_start]

    def _load_page(self, start: int) -> tuple[RecordT, ...]:
        """Shrink only the internal cache page when nested records exceed the byte budget.

        The caller requested one indexed record, not a fixed page size. Native
        ValueError is retried down to one record; actual conversion errors are
        never retried or hidden. Explicit page() requests keep their exact limits.
        """
        count = min(256, MAX_PAGE_RECORDS)
        while True:
            try:
                serialized = self._native.records_json(start, count)
                break
            except ValueError:
                if count <= 1:
                    raise
                count //= 2
        decoded: JsonValue = json.loads(serialized)
        return tuple(self._convert(value) for value in array_value(decoded))

    def __iter__(self) -> Iterator[RecordT]:
        """Iterate in source order while retaining at most one cached record page."""
        for index in range(len(self)):
            yield self[index]

    def page(self, start: int = 0, count: int = 256) -> tuple[RecordT, ...]:
        """Materialize one bounded page; native count/JSON limits remain authoritative.

        Negative arguments or more than 1024 records raise ValueError. A start
        beyond the native count raises IndexError. Page serialization is capped
        at 1 MiB and can fail explicitly for large nested latency records.
        """
        if type(start) is not int or type(count) is not int or start < 0 or count < 0:
            raise ValueError('Record start/count must be nonnegative integers')
        decoded: JsonValue = json.loads(self._native.records_json(start, count))
        return tuple(self._convert(value) for value in array_value(decoded))


class Measurement:
    """Common native snapshot owner; concrete subclasses supply their record contracts."""

    FAMILY: ClassVar[MeasurementKind]

    def __init__(self, native: NativeMeasurement) -> None:
        """Retain the selected native measurement; reject a different family explicitly."""
        native.require_family(self.FAMILY.value)
        self._native: NativeMeasurement = native

    @classmethod
    def from_bytes(cls: type[MeasurementT], capture_bytes: bytes, *, limits: DecodeLimits | None = None) -> MeasurementT:
        """Decode complete bytes with Rust and enforce this concrete family.

        Raises ParseFailure for source/limit/type errors and ValueError for invalid
        policy. Owns one native original-byte copy; no Python parser is involved.
        """
        policy = limits if limits is not None else DecodeLimits()
        native = NativePnmFile.from_bytes(capture_bytes, policy.max_input_bytes, policy.max_samples, policy.max_json_bytes)
        return cls(native.decode())

    @classmethod
    def from_file(cls: type[MeasurementT], path: str | PathLike[str], *, limits: DecodeLimits | None = None) -> MeasurementT:
        """Read/decode a bounded regular file through Rust; preserve OSError versus ParseFailure."""
        policy = limits if limits is not None else DecodeLimits()
        native = NativePnmFile.from_file(path, policy.max_input_bytes, policy.max_samples, policy.max_json_bytes)
        return cls(native.decode())

    @property
    def header(self) -> PnmHeader:
        """Return a canonical header copy; absent epoch time stays None."""
        return _header(self._native.header_json())

    def to_json(self) -> str:
        """Export exact Rust canonical JSON on request, raising ValueError on output limits.

        Revalidates/serializes the retained original input in Rust, O(n) work;
        does not cache an additional full JSON representation.
        """
        return self._native.to_json()

    def to_codec(self, *, limits: DecodeLimits | None = None) -> 'CodecDocument':
        """Copy exact native wire fields into an owned, validated reconstruction model.

        This explicit O(n) conversion is distinct from original-byte retention.
        The new codec operation uses its explicit limits or default DecodeLimits.
        Unsupported input retains the existing structured Rust diagnostics.
        """
        from .codec import CodecDocument
        return CodecDocument.from_bytes(self.original_bytes(), limits=limits)

    def original_bytes(self) -> bytes:
        """Return an explicit independent copy of the complete original capture."""
        return self._native.original_bytes()

    def _metadata(self) -> JsonObject:
        """Read bounded native metadata without serializing complete record arrays."""
        return self._native.metadata()

    def _records(self, convert: Callable[[JsonValue], RecordT]) -> RecordSequence[RecordT]:
        """Create a typed read-only sequence sharing this native snapshot's lifetime."""
        return RecordSequence(self._native, convert)
