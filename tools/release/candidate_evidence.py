#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Derive candidate receipts only for verified release metadata changes."""
from datetime import date
import hashlib
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import arc
from versions import LOCKS, MANIFESTS, synchronize

PROVENANCE = 'bindings/python/python/raven_pnm/license-provenance.json'


def digest(data: bytes) -> str:
    """Return the same byte fingerprint used by the original ARC."""
    return hashlib.sha256(data).hexdigest()


def version_inputs(root: Path, parent: str, version: str) -> dict[str, str]:
    """Replay synchronization on committed inputs and reject other changes.

    Return pre-bump hashes for files that match the exact generated candidate.
    """
    before = {}
    with TemporaryDirectory() as directory:
        copy = Path(directory)
        for name in ('VERSION', *MANIFESTS, *LOCKS):
            data = subprocess.check_output(['git', 'show', f'{parent}:{name}'], cwd=root)
            before[name] = digest(data)
            (copy / name).parent.mkdir(parents=True, exist_ok=True)
            (copy / name).write_bytes(data)
        synchronize(copy, version, write=True)
        for name in before:
            if (copy / name).read_bytes() != (root / name).read_bytes():
                raise ValueError(f'Unexpected change outside version synchronization: {name}')
    return before


def update_record(text: str, record: arc.Record, target: str, version: str) -> str:
    """Keep the old evidence link and append the reason for the new receipt."""
    fields = record.fields
    old = fields['Evidence']
    history = fields.get('Historical evidence')
    body = record.body
    if history:
        body = body.replace('Historical evidence: ' + history,
                            'Historical evidence: ' + history + ', ' + old, 1)
    replacement = f'Evidence: [Candidate v{version}](../{target})'
    if not history:
        replacement = 'Historical evidence: ' + old + '\n' + replacement
    body = body.replace('Evidence: ' + old, replacement, 1)
    changes = 'Changes: ' + fields['Changes']
    body = body.replace(changes, changes + f' {date.today()} — Verify v{version} candidate metadata.', 1)
    if text.count(record.body) != 1:
        raise ValueError(f'Ambiguous checklist record: {record.identifier}')
    return text.replace(record.body, body, 1)


def prepare_evidence(root: Path, parent: str, version: str) -> list[str]:
    """Plan wheel provenance and ARC updates before writing any receipt.

    The caller runs the full gate on the returned files before staging them.
    Historical test counts and release qualification are never carried forward.
    """
    before = version_inputs(root, parent, version)
    pending = {}
    provenance = root / PROVENANCE
    if provenance.is_symlink() or provenance.resolve() != provenance:
        raise ValueError('Refusing redirected license provenance')
    if provenance.exists():
        inventory = json.loads(provenance.read_bytes())
        lock = 'bindings/python/Cargo.lock'
        if inventory['native_lock_sha256'] != before[lock]:
            raise ValueError('Review wheel licenses against the pre-bump binding lock')
        before[PROVENANCE] = digest(provenance.read_bytes())
        inventory['native_lock_sha256'] = digest((root / lock).read_bytes())
        pending[PROVENANCE] = json.dumps(inventory, indent=2, ensure_ascii=False) + '\n'

    texts = arc.canonical_texts(root)
    registry, _ = arc.records(texts)
    checklist = arc.DOCUMENTS['task']
    text = texts[checklist]
    receipts = []
    for record in registry.values():
        if record.kind != 'task' or record.fields['Status'] != 'Complete':
            continue
        for _, link in record.links('Evidence'):
            source = arc.resolve(root, checklist, link)
            data = json.loads((root / source).read_bytes())
            target = f'docs/development/release-validation/v{version}/{record.identifier.lower()}.json'
            receipts.append((record, source, target, data))

    # Accepted handoffs reference the active receipt and retain the feature baseline.
    for record, source, target, data in receipts:
        if not data.get('source_sha256', {}).keys() & before.keys():
            continue
        for _, link in record.links('Feature documentation'):
            if not link.endswith('#current-handoff'):
                continue
            path = arc.resolve(root, checklist, link)
            original = (root / path).read_text()
            prefix, marker, section = original.partition('## Current handoff\n')
            validation = dict(arc.FIELD.findall(section.split('\n## ', 1)[0]))['Validation']
            old = arc.LINK.findall(validation)[0][1]
            if arc.resolve(root, path, old) != source:
                raise ValueError(f'Unexpected handoff receipt: {path}')
            new = os.path.relpath(target, Path(path).parent).replace(os.sep, '/')
            before[path] = digest((root / path).read_bytes())
            pending[path] = prefix + marker + section.replace('Validation: ' + validation,
                'Validation: ' + validation.replace(old, new), 1)

    for record, source, target, data in receipts:
        hashes = data.get('source_sha256', {})
        changed = sorted(hashes.keys() & before.keys())
        if not changed:
            continue
        if (len(record.links('Evidence')) != 1 or (root / target).exists()
                or (root / target).resolve() != root / target or data.get('files')
                or data.get('task') != record.identifier or data.get('removed_files')):
            raise ValueError(f'Review candidate evidence for {record.identifier}')
        for name in changed:
            if hashes[name] != before[name]:
                raise ValueError(f'{record.identifier}: stale pre-bump evidence: {name}')
            hashes[name] = digest(pending[name].encode() if name in pending else (root / name).read_bytes())
        receipt = {
            'task': record.identifier, 'date': str(date.today()), 'release_candidate': f'v{version}',
            'baseline_commit': data.get('baseline_commit', parent), 'release_parent': parent,
            'prior_evidence': {'path': source, 'sha256': digest((root / source).read_bytes())},
            'changed_fingerprints': changed, 'source_sha256': hashes,
            'tests': {'passed': 1, 'failed': 0},
            'executed': ['Replayed versions.synchronize against release_parent and compared all '
                         'candidate metadata bytes. Only version metadata and derived references '
                         'are covered. Scientific and platform evidence remains in prior_evidence.'],
        }
        pending[target] = json.dumps(receipt, indent=2) + '\n'
        text = update_record(text, record, target, version)
    for name, content in pending.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')
    (root / checklist).write_text(text, encoding='utf-8')
    return list(pending)
