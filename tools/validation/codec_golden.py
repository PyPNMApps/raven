#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Independent golden-fixture audit; this is test evidence, never a production decoder."""

import hashlib
import json
import struct
from dataclasses import dataclass
from pathlib import Path
from typing import TypeAlias

GoldenFixtures: TypeAlias = tuple["GoldenFixture", ...]


@dataclass(frozen=True)
class GoldenFixture:
    """Immutable published test identity/hash with its specification provenance."""

    file_type: str
    path: Path
    sha256: str
    size_bytes: int
    major: int
    minor: int
    evidence: str


def fixtures(root: Path) -> GoldenFixtures:
    """Load and hash-check every golden without generating or repairing expected data."""
    document = json.loads((root / "tests/fixtures/codec/golden.json").read_text())
    result = []
    for item in document["fixtures"]:
        path = root / item["path"]
        if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError("Golden source must be a local regular fixture")
        capture = path.read_bytes()
        if (
            len(capture) != item["bytes"]
            or hashlib.sha256(capture).hexdigest() != item["sha256"]
        ):
            raise ValueError(
                "Golden hash/size changed; never regenerate expected bytes during tests"
            )
        result.append(
            GoldenFixture(
                item["file_type"],
                path,
                item["sha256"],
                item["bytes"],
                item["major"],
                item["minor"],
                item["evidence"],
            )
        )
    return tuple(result)


class WireAudit:
    """Small independent big-endian cursor used only to audit normative field widths/order."""

    def __init__(self, capture: bytes) -> None:
        """Retain one already loaded golden for the audit lifetime."""
        self.capture = capture
        self.position = 0

    def octets(self, length: int) -> bytes:
        """Consume exactly length bytes, rejecting truncation independently of Rust."""
        end = self.position + length
        if length < 0 or end > len(self.capture):
            raise ValueError("Golden is truncated")
        result = self.capture[self.position : end]
        self.position = end
        return result

    def integer(self, width: int) -> int:
        """Read an explicitly sized unsigned network-order field for structural audit."""
        return int.from_bytes(self.octets(width), "big")

    def payload(self, width: int) -> bytes:
        """Consume a u32-byte-length array and verify its independent wire element size."""
        length = self.integer(4)
        if length % width:
            raise ValueError("Golden payload element width mismatch")
        return self.octets(length)


def audit(fixture: GoldenFixture, capture: bytes) -> None:
    """Audit all encoded fields/counts to EOF using pinned table sequences, not codec output.

    Scientific literal anchors remain in the dedicated parser and installed
    suites. This independently checks structure, label/padding widths, protocol
    lengths, signed IQ/amplitude alignment and every nested count.
    """
    wire = WireAudit(capture)
    signature = wire.octets(4)
    tag = signature[:3].decode("ascii") + (
        f"{signature[3]:02d}" if signature[:3] == b"LLD" else str(signature[3])
    )
    if tag != fixture.file_type or (wire.integer(1), wire.integer(1)) != (
        fixture.major,
        fixture.minor,
    ):
        raise ValueError("Golden identity/version mismatch")
    if tag not in ("PNN8", "LLD1", "LLD01"):
        wire.integer(4)
    if tag == "PNN105":
        wire.integer(4)
        label = wire.octets(256)
        if b"\0" not in label:
            raise ValueError("CCAP identifier has no terminator")
        wire.octets(6)
        wire.integer(1)
        wire.octets(6)
        wire.integer(2)
        wire.integer(1)
        wire.integer(4)
        wire.integer(2)
        wire.integer(1)
        wire.payload(1)
    elif tag in ("PNN4", "PNN2", "PNN6", "PNN7"):
        wire.integer(1)
        wire.octets(6)
        if tag in ("PNN6", "PNN7"):
            wire.octets(6)
        wire.integer(4)
        wire.integer(2)
        wire.integer(1)
        raw = wire.payload(1 if tag == "PNN4" else 4)
        if tag == "PNN4" and (raw[0], len(raw)) != (171, 7480):
            raise ValueError("Independent RxMER raw/count anchor mismatch")
        if tag == "PNN2" and struct.unpack(">hh", raw[:4]) != (-1774, -9561):
            raise ValueError("Independent signed IQ anchor mismatch")
    elif tag == "PNN3":
        wire.integer(1)
        wire.octets(6)
        wire.integer(4)
        wire.integer(2)
        wire.integer(2)
        wire.integer(1)
        wire.payload(4)
    elif tag == "PNN5":
        wire.octets(6)
        wire.integer(1)
        wire.payload(4)
        wire.payload(4)
    elif tag == "PNN8":
        wire.integer(1)
        wire.octets(6)
        wire.integer(1)
        for _ in range(wire.integer(1)):
            wire.integer(1)
            wire.octets(wire.integer(2) * 16)
    elif tag == "PNN9":
        wire.integer(1)
        wire.octets(6)
        for _ in range(3):
            wire.integer(4)
        for _ in range(3):
            wire.integer(2)
        if struct.unpack(">h", wire.payload(2)[:2])[0] != -2280:
            raise ValueError("Independent signed spectrum anchor mismatch")
    elif tag == "PNN10":
        wire.integer(1)
        wire.octets(6)
        profiles = wire.integer(1)
        wire.integer(4)
        wire.integer(2)
        wire.integer(1)
        body = WireAudit(wire.payload(1))
        for _ in range(profiles):
            body.integer(1)
            schemes = WireAudit(body.octets(body.integer(2)))
            while schemes.position < len(schemes.capture):
                kind = schemes.integer(1)
                if kind not in (0, 1):
                    raise ValueError("Unverified golden modulation scheme")
                schemes.octets(3 if kind == 0 else 4)
        if body.position != len(body.capture):
            raise ValueError("Golden profile count mismatch")
    elif tag in ("LLD1", "LLD01"):
        wire.octets(6)
        for _ in range(wire.integer(1)):
            wire.integer(4)
            wire.octets(16)
            edges = wire.integer(1)
            wire.octets(edges * 2)
            snapshots = wire.integer(2)
            wire.integer(4)
            wire.octets(snapshots * (4 + (edges + 1) * 8 + 8 * 4))
    else:
        raise ValueError("Golden family has no independent audit")
    if wire.position != len(capture):
        raise ValueError("Golden has trailing bytes")


def main() -> None:
    """Audit tracked golden hashes/fields without generating captures or expected data."""
    root = Path(__file__).resolve().parents[2]
    golden = fixtures(root)
    for fixture in golden:
        audit(fixture, fixture.path.read_bytes())
    print("Independent codec golden audit:", len(golden), "verified fixtures")


if __name__ == "__main__":
    main()
