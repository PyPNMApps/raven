#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Narrow native-generated JSON shapes without interpreting PNM bytes or units."""
import json
from typing import TypeAlias

JsonValue: TypeAlias = str | int | float | bool | None | list['JsonValue'] | dict[str, 'JsonValue']
JsonObject: TypeAlias = dict[str, JsonValue]


def json_object(serialized: str) -> JsonObject:
    """Read a native-generated metadata object; malformed shape raises ValueError."""
    decoded: JsonValue = json.loads(serialized)
    return object_value(decoded)


def object_value(decoded: JsonValue) -> JsonObject:
    """Require an object at the presentation boundary; do not validate PNM again."""
    if not isinstance(decoded, dict):
        raise ValueError('Native presentation contract requires a JSON object')
    return decoded


def array_value(decoded: JsonValue) -> list[JsonValue]:
    """Require an array, preserving its order and all missing values."""
    if not isinstance(decoded, list):
        raise ValueError('Native presentation contract requires a JSON array')
    return decoded


def integer(decoded: JsonValue) -> int:
    """Require an integer without accepting booleans or narrowing 64-bit counts."""
    if not isinstance(decoded, int) or isinstance(decoded, bool):
        raise ValueError('Native presentation contract requires an integer')
    return decoded


def number(decoded: JsonValue) -> float:
    """Require an already scaled native number, without recalculating its units."""
    if not isinstance(decoded, (int, float)) or isinstance(decoded, bool):
        raise ValueError('Native presentation contract requires a number')
    return decoded


def optional_number(decoded: JsonValue) -> float | None:
    """Preserve a legitimate missing reading instead of fabricating zero."""
    if decoded is None:
        return None
    return number(decoded)


def optional_integer(decoded: JsonValue) -> int | None:
    """Preserve absent timestamps/frequencies while checking available values."""
    if decoded is None:
        return None
    return integer(decoded)


def text(decoded: JsonValue) -> str:
    """Require a native string identifier, without normalization or defaults."""
    if not isinstance(decoded, str):
        raise ValueError('Native presentation contract requires a string')
    return decoded


def optional_text(decoded: JsonValue) -> str | None:
    """Preserve absent native diagnostics/reference identifiers."""
    if decoded is None:
        return None
    return text(decoded)


def boolean(decoded: JsonValue) -> bool:
    """Require explicit native Boolean validity; never infer it from a number."""
    if not isinstance(decoded, bool):
        raise ValueError('Native presentation contract requires a boolean')
    return decoded


def octets(decoded: JsonValue) -> bytes:
    """Copy original native octets into Python bytes; no byte-order decoding."""
    return bytes(integer(value) for value in array_value(decoded))
