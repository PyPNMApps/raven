#!/usr/bin/env python3
#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Pack or read immutable historical ARC receipts without extracting files."""
import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from collections.abc import Iterable
from pathlib import Path

DIRECTORY = 'docs/development/evidence-history'
LIMIT = 16 * 1024 * 1024
DIGEST = re.compile('[0-9a-f]{64}')


def _digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _path(name: str) -> bool:
    return (isinstance(name, str) and name.startswith('docs/development/') and name.endswith('.json')
            and not name.startswith(DIRECTORY + '/') and '\\' not in name and ':' not in name
            and all(part not in ('', '.', '..') for part in name.split('/')))


def _pairs(items: list) -> dict:
    result = dict(items)
    if len(items) != len(result):
        raise ValueError('Duplicate JSON key in evidence')
    return result


def _original(record: dict) -> bytes:
    return (json.dumps(record, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode()


def pack(items: dict[str, tuple[str, str, bytes]]) -> bytes:
    """Intern repeated file and digest pairs in a reviewed batch.

    Items map original paths to task, link label and Git bytes. Require exact
    reconstruction, including key order and trailing newline. Return UTF-8 JSON.
    """
    sources = {}
    rows = []
    for name, (task, label, raw) in sorted(items.items()):
        record = json.loads(raw, object_pairs_hook=_pairs)
        if not isinstance(record, dict) or record.get('task') != task or _original(record) != raw:
            raise ValueError(f'Cannot preserve receipt: {name}')
        fingerprints = record.get('source_sha256')
        if not isinstance(fingerprints, dict):
            raise ValueError(f'No source map: {name}')
        record['source_sha256'] = [sources.setdefault(pair, len(sources)) for pair in fingerprints.items()]
        rows.append({'path': name, 'label': label, 'sha256': _digest(raw), 'record': record})

    # One source or receipt per line keeps diffs and searches manageable.
    def lines(values: Iterable[object]) -> str:
        return ',\n'.join(json.dumps(v, ensure_ascii=False, separators=(',', ':')) for v in values)

    raw = ('{"version":1,"sources":[\n' + lines(sources) + '\n],"receipts":[\n' + lines(rows) + '\n]}\n').encode()
    if unpack(raw) != items:
        raise ValueError('Receipt reconstruction failed')
    return raw


def unpack(raw: bytes) -> dict[str, tuple[str, str, bytes]]:
    """Check batch structure, references and every original SHA-256.

    Return task, historical label and original bytes by path. Reject malformed
    or oversized data. Paths are identifiers and never extraction destinations.
    """
    if len(raw) > LIMIT:
        raise ValueError('Oversized history batch')
    batch = json.loads(raw, object_pairs_hook=_pairs)
    if (not isinstance(batch, dict) or set(batch) != {'version', 'sources', 'receipts'}
            or type(batch['version']) is not int or batch['version'] != 1
            or not isinstance(batch['sources'], list) or not isinstance(batch['receipts'], list)
            or not batch['receipts']):
        raise ValueError('Invalid history batch')
    sources = batch['sources']
    for pair in sources:
        if (not isinstance(pair, list) or len(pair) != 2 or not all(isinstance(v, str) for v in pair)
                or not DIGEST.fullmatch(pair[1])):
            raise ValueError('Invalid historical fingerprint')
    result = {}
    total = 0
    for row in batch['receipts']:
        if not isinstance(row, dict) or set(row) != {'path', 'label', 'sha256', 'record'}:
            raise ValueError('Invalid history entry')
        name, record, label = row['path'], row['record'], row['label']
        if (not _path(name) or name in result or not isinstance(record, dict)
                or not isinstance(record.get('task'), str) or not isinstance(label, str)):
            raise ValueError('Invalid or duplicate historical receipt')
        indices = record.get('source_sha256')
        if (not isinstance(indices, list) or len(indices) > len(sources)
                or any(type(i) is not int or not 0 <= i < len(sources) for i in indices)):
            raise ValueError(f'Invalid historical source index: {name}')
        fingerprints = dict(sources[i] for i in indices)
        if len(fingerprints) != len(indices):
            raise ValueError(f'Repeated historical source: {name}')
        record['source_sha256'] = fingerprints
        original = _original(record)
        total += len(original)
        if total > LIMIT or _digest(original) != row['sha256']:
            raise ValueError(f'Invalid historical bytes: {name}')
        result[name] = (record['task'], label, original)
    return result


def read_batch(path: Path) -> dict[str, tuple[str, str, bytes]]:
    """Verify a content-addressed batch independently of local Git history.

    Accept LF and checkout-converted CRLF for the container. The original
    receipt hashes always cover the exact bytes recovered from the batch.
    """
    if path.is_symlink() or not path.is_file() or path.stat().st_size > LIMIT:
        raise ValueError(f'Invalid history file: {path}')
    raw = path.read_bytes().replace(b'\r\n', b'\n')
    if path.name != _digest(raw) + '.json':
        raise ValueError(f'History batch fingerprint mismatch: {path}')
    return unpack(raw)


def validate(root: Path, batches: dict[str, dict[str, int]], current: list[str]) -> None:
    """Match archived task counts, paths and predecessor hashes to the checklist.

    Batches map repository paths to task counts. Current receipts still undergo
    their own acceptance checks in ARC. Historical sources may have since changed.
    """
    archived = {}
    predecessors = []
    for path, expected in batches.items():
        if Path(path).parent.as_posix() != DIRECTORY:
            raise ValueError(f'Unexpected history location: {path}')
        items = read_batch(root / path)
        if Counter(task for task, _, _ in items.values()) != expected:
            raise ValueError(f'Historical task counts differ: {path}')
        for name, (task, _, raw) in items.items():
            if name in archived or (root / name).exists():
                raise ValueError(f'Ambiguous historical path: {name}')
            archived[name] = (task, _digest(raw))
            record = json.loads(raw)
            if 'prior_evidence' in record:
                predecessors.append((task, record['prior_evidence']))

    for path in current:
        data = json.loads((root / path).read_bytes())
        if isinstance(data, dict) and 'prior_evidence' in data:
            predecessors.append((data.get('task'), data['prior_evidence']))
    for task, prior in predecessors:
        if isinstance(prior, dict) and prior.get('path') in archived:
            if archived[prior['path']] != (task, prior.get('sha256')):
                raise ValueError(f'Invalid archived predecessor: {prior["path"]}')


def main() -> None:
    """List or print historical receipts, or pack a reviewed JSON manifest.

    The manifest maps original relative paths to [task, link label]. Read from
    the repository root and send results to stdout. Never modify tracked files.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path, help='Batch or input manifest')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--show', metavar='ORIGINAL_PATH')
    mode.add_argument('--pack', action='store_true')
    args = parser.parse_args()
    if args.pack:
        items = {}
        root = Path(__file__).resolve().parents[2]
        for name, (task, label) in json.loads(args.file.read_bytes(), object_pairs_hook=_pairs).items():
            path = root / name
            if not _path(name) or path.resolve() != path or path.stat().st_size > LIMIT:
                parser.error(f'Invalid receipt path: {name}')
            items[name] = (task, label, path.read_bytes().replace(b'\r\n', b'\n'))
        sys.stdout.buffer.write(pack(items))
        return
    items = read_batch(args.file)
    if args.show:
        if args.show not in items:
            parser.error('Unknown historical receipt')
        sys.stdout.buffer.write(items[args.show][2])
    else:
        for name, (task, label, _) in items.items():
            print(task, name, label, sep='\t')


if __name__ == '__main__':
    main()
