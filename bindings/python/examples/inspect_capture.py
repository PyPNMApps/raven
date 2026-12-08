#!/usr/bin/env python3
#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Inspect a local PNM capture with an independently installed raven-pnm wheel."""
import argparse
import sys
from pathlib import Path

from raven_pnm import CmtsUsOfdmaRxMer, DsOfdmRxMer, ParseFailure, PnmFile


def main() -> int:
    """Print identity and measured RxMER when present; keep file and decode errors distinct."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('capture', type=Path, help='Binary capture; identity comes from its header')
    args = parser.parse_args()
    try:
        capture = PnmFile.from_file(args.capture)
        measurement = capture.decode()
    except OSError as error:
        print(f'Cannot read capture: {error}', file=sys.stderr)
        return 1
    except ParseFailure as error:
        print(f'{error.code} at byte {error.offset} ({error.field})', file=sys.stderr)
        return 2

    print(type(measurement).__name__)
    if isinstance(measurement, (DsOfdmRxMer, CmtsUsOfdmaRxMer)):
        for sample in measurement.samples[:5]:
            level = 'unavailable' if sample.rxmer_db is None else f'{sample.rxmer_db:g} dB'
            print(f'Carrier {sample.subcarrier_index} at {sample.frequency_hz} Hz: {level}')
        if isinstance(measurement, CmtsUsOfdmaRxMer):
            print('Capture statistics:', measurement.statistics)
    else:
        print(measurement.header)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
