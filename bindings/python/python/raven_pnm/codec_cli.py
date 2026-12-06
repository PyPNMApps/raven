#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Standalone Python CLI backed by the same native Rust codec; no desktop dependency."""

import argparse
import sys
from enum import Enum
from pathlib import Path

from . import CodecDocument, ParseFailure, PnmFile


class CodecOperation(str, Enum):
    """Explicit conversion directions; ordinary analysis JSON is never guessed as codec input."""

    DECODE = "decode"
    ENCODE = "encode"


def main() -> int:
    """Convert a selected bounded input and write new output or stdout.

    Native input reading and protocol operations remain in Rust. Output files
    use exclusive creation, never overwrite inputs, and contain exact bytes.
    Failures print concise diagnostics and return nonzero without a desktop.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "operation", choices=[operation.value for operation in CodecOperation]
    )
    parser.add_argument("input", type=Path)
    parser.add_argument(
        "--output", type=Path, help="New output file; defaults to stdout"
    )
    args = parser.parse_args()
    try:
        original = PnmFile.from_file(args.input).original_bytes()
        operation = CodecOperation(args.operation)
        if operation is CodecOperation.DECODE:
            output = CodecDocument.from_bytes(original).to_json().encode() + b"\n"
        else:
            output = CodecDocument.from_json(original.decode("utf-8")).to_bytes()
        if args.output is None:
            sys.stdout.buffer.write(output)
        else:
            with args.output.open("xb") as stream:
                stream.write(output)
    except (ParseFailure, OSError, UnicodeError, ValueError) as error:
        print("raven-pnm-codec:", error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
