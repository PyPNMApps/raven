#!/usr/bin/env python3
#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Validate RAVEN's original Markdown ARC, evidence and append-preserving history."""
import argparse
from datetime import date
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
DOCUMENTS = {
    'architecture': 'development/architecture.md',
    'requirement': 'development/requirements.md',
    'task': 'development/checklist.md',
}
RETIRED = {'Deprecated', 'Superseded', 'Removed'}
STATUSES = {
    'architecture': {'Active'} | RETIRED,
    'requirement': {'Active', 'Deferred'} | RETIRED,
    'task': {'Planned', 'In progress', 'Deferred', 'Complete'} | RETIRED,
}

# Extract the exact historical payload/digest; group 2 includes its final newline.
# One '<!-- ARC-HISTORY sha256=... -->' region is required in each original file.
HISTORY = re.compile(r'<!-- ARC-HISTORY sha256=([0-9a-f]{64}) -->\n(.*?)<!-- /ARC-HISTORY -->', re.S)
# Extract explicit stable anchors, IDs and optional titles. For example,
# '<a id="arc-req-1"></a>\n## REQ-1 — Contract\n' yields three groups.
RECORD = re.compile(r'^<a id="([a-z0-9-]+)"></a>\n## ([A-Z][A-Z0-9-]+)(?: — ([^\n]+))?\n', re.M)
# Extract inline local/remote Markdown links; groups are label and URL. This is
# the documented ARC subset, e.g. '[REQ-1](requirements.md#arc-req-1)'.
LINK = re.compile(r'\[([^\]\n]+)\]\(([^\s)]+)\)')
# Extract one-line named record fields, e.g. 'Status: Active', with two groups.
FIELD = re.compile(r'^([A-Z][A-Za-z ]+): ([^\n]+)$', re.M)


@dataclass
class Record:
    """One original Markdown record; no side database owns its state."""
    identifier: str
    kind: str
    path: str
    anchor: str
    body: str
    fields: dict
    header: str

    def links(self, field):
        """Read a named field's explicit Markdown references without inferring IDs.

        field is the documented field label; return label/target pairs, possibly
        empty. Full graph validation checks each pair and its reciprocal owner.
        """
        return LINK.findall(self.fields.get(field, ''))


def history(text):
    """Validate and remove the one byte-preserved pre-governance region.

    text is UTF-8 Markdown. Return historical text and active Markdown; reject
    missing/duplicate markers or digest mismatch rather than repairing history.
    """
    matches = list(HISTORY.finditer(text))
    if len(matches) != 1:
        raise ValueError('Each original ARC document needs one protected history region')
    match = matches[0]
    if hashlib.sha256(match[2].encode()).hexdigest() != match[1]:
        raise ValueError('Historical ARC content changed: restore the preserved record')
    return match[2], text[:match.start()] + text[match.end():]


def records(texts):
    """Load IDs/fields from the three canonical documents, preserving old IDs.

    texts maps canonical relative paths to Markdown. Return the registry and
    active texts; reject duplicates, incomplete fields and absent components.
    """
    registry, active = {}, {}
    for kind, path in DOCUMENTS.items():
        _, content = history(texts[path])
        active[path] = content
        matches = list(RECORD.finditer(content))
        if not matches:
            raise ValueError(f'{path}: no governed {kind} records')
        # A checklist mark outside protected history must not bypass record IDs,
        # owners or evidence. New records use the explicit Status field instead.
        if re.search(r'^\s*- \[[ xX]\]', content, re.M):
            raise ValueError(f'{path}: unmanaged checklist mark outside historical record')
        # Match ID-shaped level-two headings, e.g. '## REQ-42 — Orphan'. Every
        # such heading must belong to an explicitly anchored canonical record.
        headings = re.findall(r'^## ([A-Z][A-Z0-9]+(?:-[A-Z0-9]+)+)(?:\s|$)', content, re.M)
        if set(headings) != {match[2] for match in matches}:
            raise ValueError(f'{path}: unmanaged ARC ID heading')
        for index, match in enumerate(matches):
            identifier = match[2]
            if identifier in registry:
                raise ValueError(f'Duplicate ARC ID: {identifier}')
            end = matches[index + 1].start() if index + 1 < len(matches) else len(content)
            body = content[match.end():end].strip()
            pairs = FIELD.findall(body)
            if len(dict(pairs)) != len(pairs):
                raise ValueError(f'{identifier}: duplicate record field')
            fields = dict(pairs)
            if fields.get('Status') not in STATUSES[kind]:
                raise ValueError(f'{identifier}: invalid or missing status')
            if not fields.get('Changes'):
                raise ValueError(f'{identifier}: Changes must explain its origin/revision')
            if fields['Status'] in RETIRED | {'Deferred'} and fields.get('Disposition', 'None') == 'None':
                raise ValueError(f'{identifier}: {fields["Status"]} requires a disposition')
            registry[identifier] = Record(identifier, kind, path, match[1], body, fields, match[0])
    return registry, active


def anchors(text):
    """Collect explicit anchors and GitHub-style heading slugs, outside fences.

    text is Markdown. Return available fragments, retaining duplicate-heading
    suffixes and ignoring fenced sample headings; no browser/network is used.
    """
    found, counts, fence = set(), {}, None
    for line in text.splitlines():
        stripped = line.lstrip()
        if stripped.startswith(('```', '~~~')):
            marker = stripped[:3]
            fence = None if fence == marker else marker if fence is None else fence
            continue
        if fence:
            continue
        # Extract explicit HTML id/name values, e.g. id="arc-req-1" -> arc-req-1.
        found.update(re.findall(r'(?:id|name)="([^"]+)"', line))
        if stripped.startswith('#') and ' ' in stripped:
            heading = stripped.lstrip('#').strip().rstrip('#').strip().lower()
            # GitHub removes punctuation but retains word characters and hyphens;
            # whitespace becomes '-', e.g. 'Errors & limits' -> errors--limits.
            slug = re.sub(r'[^\w\- ]', '', heading).replace(' ', '-')
            count = counts.get(slug, 0)
            counts[slug] = count + 1
            found.add(slug if count == 0 else f'{slug}-{count}')
    return found


def resolve(root, source, target):
    """Resolve a portable local link and verify its file/anchor within this repo.

    root/source locate the document, target is a Markdown URL. Return a relative
    path, or None for HTTP(S). Reject escapes, private/generated active targets,
    absent files and missing fragments; historical links are handled separately.
    """
    url = urlsplit(target)
    if url.scheme in ('http', 'https', 'mailto'):
        return None
    if url.scheme or url.netloc:
        raise ValueError(f'{source}: unsupported link {target}')
    path = ((root / source).parent / unquote(url.path)).resolve() if url.path else root / source
    if not path.is_relative_to(root):
        raise ValueError(f'{source}: link escapes repository: {target}')
    relative = path.relative_to(root).as_posix()
    if (path != root and path.parts[len(root.parts)] in ('local', 'dist', 'target', 'captures')) or (
            relative.startswith('development/') and relative not in DOCUMENTS.values()):
        raise ValueError(f'{source}: active ARC cannot depend on private working files: {target}')
    if not path.exists():
        raise ValueError(f'{source}: broken link: {target}')
    if url.fragment:
        if not path.is_file() or path.suffix != '.md' or unquote(url.fragment) not in anchors(path.read_text()):
            raise ValueError(f'{source}: broken anchor: {target}')
    return relative


def evidence(root, record):
    """Check completed-task evidence against its task, success and source hashes.

    root/record select a completed task. Reuse existing validation JSON shapes;
    verify zero failures and at least one hash tied to this task's code/tests.
    Evidence remains an explicit test attestation, not proof of hosted/runtime work.
    """
    references = record.links('Evidence')
    if not references:
        raise ValueError(f'{record.identifier}: Complete requires evidence')
    owned = [resolve(root, record.path, target) for _, target in record.links('Code') + record.links('Tests')]
    for _, target in references:
        path = resolve(root, record.path, target)
        if path is None or not path.endswith('.json'):
            raise ValueError(f'{record.identifier}: evidence must be a local validation JSON')
        data = json.loads((root / path).read_text())
        if not isinstance(data, dict) or not isinstance(data.get('tests', {}), dict):
            raise ValueError(f'{record.identifier}: invalid evidence object')
        result = data.get('tests', {})
        failed = data.get('failed', result.get('failed'))
        if data.get('task') != record.identifier or failed != 0 or isinstance(failed, bool):
            raise ValueError(f'{record.identifier}: evidence task/failure result does not match')
        passed = data.get('passed', result.get('passed'))
        if passed is None:
            passed = sum(value for key, value in result.items()
                         if isinstance(value, int) and not isinstance(value, bool) and key not in ('failed', 'skipped'))
        if not isinstance(passed, int) or isinstance(passed, bool) or passed < 1 or not (data.get('executed') or result.get('command')):
            raise ValueError(f'{record.identifier}: evidence needs executed checks and positive passed count')
        removed = record.fields.get('Removed files', 'None')
        if removed != 'None' and not set(name.strip().strip('`') for name in removed.split(',')).issubset(data.get('removed_files', [])):
            raise ValueError(f'{record.identifier}: evidence must name the removed files')
        hashes = dict(data.get('source_sha256', {}))
        hashes.update({item['local']: item['local_sha256'] for item in data.get('files', [])
                       if 'local' in item and 'local_sha256' in item})
        if not hashes or not any(path == owner or path.startswith(owner.rstrip('/') + '/')
                                 for path in hashes for owner in owned if owner):
            raise ValueError(f'{record.identifier}: evidence lacks a code/test fingerprint')
        for name, expected in hashes.items():
            file = (root / name).resolve()
            if not file.is_relative_to(root) or not file.is_file() or hashlib.sha256(file.read_bytes()).hexdigest() != expected:
                raise ValueError(f'{record.identifier}: stale evidence fingerprint: {name}')


def validate_handoff(root: Path, feature: str, content: str, tasks: list[Record]) -> None:
    """Check one enrolled feature's current checkpoint against the original task.

    The feature path and Markdown come from the existing reciprocal link check.
    Only tasks linking the handoff can own it. Reject contradictory recovery
    metadata here. Git ancestry and actual authority still need local review.
    """
    sections = content.split('\n## Current handoff\n')
    if len(sections) != 2:
        raise ValueError(f'{feature}: expected exactly one current handoff')
    entries = FIELD.findall(sections[1].split('\n## ', 1)[0])
    fields = {key: value.strip() for key, value in entries}
    if len(fields) != len(entries):
        raise ValueError(f'{feature}: duplicate handoff field')
    for key in ('Checkpoint', 'Scope', 'Baseline', 'Revision', 'State', 'Verified', 'Partial',
                'Preserved', 'Validation', 'Blockers', 'Decisions', 'Next', 'Recovery', 'Commands'):
        if not fields.get(key):
            raise ValueError(f'{feature}: missing handoff {key}')
    for key in ('Builds', 'Tests', 'Local commit', 'Push', 'Release'):
        if fields.get(key) not in ('Allowed', 'Withheld', 'Consumed'):
            raise ValueError(f'{feature}: ambiguous handoff permission for {key}')
    if not re.fullmatch('[0-9a-f]{40}', fields['Baseline']):
        raise ValueError(f'{feature}: handoff needs a full baseline SHA')
    task = next((item for item in tasks if item.identifier == fields['Checkpoint']), None)
    if task is None:
        raise ValueError(f'{feature}: checkpoint must identify an enrolled task')
    states = {
        'Planned': ('Planned', 'Blocked'),
        'In progress': ('Partially implemented', 'Implemented but unverified', 'Validated', 'Blocked'),
        'Complete': ('Accepted',),
        'Deferred': ('Deferred',),
    }
    if fields['State'] not in states.get(task.fields['Status'], ()):
        raise ValueError(f'{feature}: checkpoint state contradicts ARC status')
    if fields['State'] in ('Validated', 'Accepted'):
        # Complete tasks already undergo the full evidence check in validate().
        if fields['State'] == 'Validated':
            evidence(root, task)
        receipts = {resolve(root, task.path, target) for _, target in task.links('Evidence')}
        links = LINK.findall(fields['Validation'])
        receipt = resolve(root, feature, links[0][1]) if len(links) == 1 else None
        if not receipt or receipt not in receipts or not receipt.endswith('.json'):
            raise ValueError(f'{feature}: checkpoint validation must link the task receipt')
        data = json.loads((root / receipt).read_text(encoding='utf-8'))
        if not isinstance(data, dict) or data.get('baseline_commit') != fields['Baseline']:
            raise ValueError(f'{feature}: checkpoint baseline differs from validation')


def feature_documentation(root: Path, registry: dict[str, Record]) -> None:
    """Verify optional feature owners against original ARC, audience guides and index.

    root/registry identify this checkout and its existing Markdown records. Only
    explicitly enrolled features are checked; historical legacy records remain
    unchanged. Raise ValueError for missing reciprocal ownership or guide/index
    links. No feature status database, PDE dependency or replacement ARC is used.
    """
    owners: dict[str, list[Record]] = {}
    for record in registry.values():
        if 'Feature documentation' not in record.fields:
            continue
        references = record.links('Feature documentation')
        if len(references) != 1:
            raise ValueError(f'{record.identifier}: feature documentation needs exactly one local owner')
        for _, target in references:
            feature = resolve(root, record.path, target)
            if feature is None or not feature.endswith('.md') or feature in DOCUMENTS.values():
                raise ValueError(f'{record.identifier}: feature owner must be subordinate Markdown')
            owners.setdefault(feature, []).append(record)
    for feature, records_for_feature in owners.items():
        content = (root / feature).read_text(encoding='utf-8')
        destinations = {(resolve(root, feature, target), urlsplit(target).fragment)
                        for _, target in LINK.findall(content)}
        for record in records_for_feature:
            if (record.path, record.anchor) not in destinations:
                raise ValueError(f'{feature}: feature back-link missing for {record.identifier}')
        enrolled = [item for item in records_for_feature if item.kind == 'task'
                    and urlsplit(item.links('Feature documentation')[0][1]).fragment == 'current-handoff']
        if enrolled:
            validate_handoff(root, feature, content, enrolled)
        fields = dict(FIELD.findall(content))
        for field in ('Index', 'User documentation'):
            declared = fields.get(field, '')
            if field == 'User documentation' and declared.startswith('Not applicable: ') and len(declared) > 24:
                continue
            references = LINK.findall(declared)
            if not references:
                raise ValueError(f'{feature}: feature needs {field} applicability/link')
            for _, target in references:
                destination = resolve(root, feature, target)
                if destination is None or not destination.endswith('.md') or destination == feature:
                    raise ValueError(f'{feature}: feature {field} must target local Markdown')
                reverse = {resolve(root, destination, target) for _, target in
                           LINK.findall((root / destination).read_text(encoding='utf-8'))}
                if feature not in reverse:
                    raise ValueError(f'{destination}: {field} back-link missing to {feature}')


def canonical_texts(root):
    """Read only the three original regular files at this checkout's real paths.

    root is already resolved. Return canonical text or reject redirected/missing
    components; release-note writes must never follow a link into another repo.
    """
    texts = {}
    for relative in DOCUMENTS.values():
        path = root / relative
        if path.is_symlink() or path.resolve() != path or not path.is_file():
            raise ValueError(f'Original ARC component missing or redirected: {relative}')
        texts[relative] = path.read_text()
    return texts


def _archived_evidence(root: Path, registry: dict[str, Record]) -> None:
    """Keep superseded records recoverable without admitting them as current evidence."""
    batches = {}
    current = []
    for task in registry.values():
        if 'Archived evidence' in task.fields:
            entries = task.links('Archived evidence')
            if not entries or task.kind != 'task':
                raise ValueError(f'{task.identifier}: invalid archived evidence')
            for label, link in entries:
                path = resolve(root, task.path, link)
                if (not path or not re.fullmatch(r'[1-9][0-9]* records?', label)
                        or task.identifier in batches.setdefault(path, {})):
                    raise ValueError(f'{task.identifier}: invalid archive link')
                batches[path][task.identifier] = int(label.split()[0])
    if not batches:
        return

    # The standalone release fixture has no history batches or history module.
    if __package__:
        from . import evidence_history
    else:
        import evidence_history
    for task in registry.values():
        if task.kind == 'task':
            for _, target in task.links('Evidence') + task.links('Historical evidence'):
                path = resolve(root, task.path, target)
                if path in batches:
                    raise ValueError('History batches cannot replace task receipts')
                if path and path.endswith('.json'):
                    current.append(path)
    evidence_history.validate(root, batches, current)


def validate(root, baseline=None, changed=()):
    """Validate one checkout's canonical ARC and optional Git change baseline.

    root owns all paths; baseline contains old canonical text; changed lists
    repo-relative changed paths. Return the registry on success. Raise ValueError
    for broken ownership, evidence, history, links, dependencies or orphan changes.
    """
    root = root.resolve()
    texts = canonical_texts(root)
    registry, active = records(texts)
    feature_documentation(root, registry)
    _archived_evidence(root, registry)
    relations, used_anchors = {}, set()
    for identifier, record in registry.items():
        anchor = (record.path, record.anchor)
        if anchor in used_anchors:
            raise ValueError(f'{identifier}: duplicate canonical anchor')
        used_anchors.add(anchor)
        if record.kind == 'requirement' and not record.fields.get('Contract'):
            raise ValueError(f'{identifier}: requirement needs a testable Contract')
        if record.kind == 'task' and not record.fields.get('Acceptance'):
            raise ValueError(f'{identifier}: task needs Acceptance criteria')
        for _, target in LINK.findall(record.body):
            resolve(root, record.path, target)
        for field, kind in (('Architecture', 'architecture'), ('Requirements', 'requirement'),
                            ('Tasks', 'task'), ('Depends on', 'task'), ('Replaced by', record.kind)):
            related = []
            for label, target in record.links(field):
                other = registry.get(label)
                if other is None or other.kind != kind or label == identifier:
                    raise ValueError(f'{identifier}: invalid {field} reference: {label}')
                expected = (root / record.path).parent / unquote(urlsplit(target).path)
                if expected.resolve() != root / other.path or urlsplit(target).fragment != other.anchor:
                    raise ValueError(f'{identifier}: reference must link to the original {label} anchor')
                related.append(label)
            relations[identifier, field] = related
        if record.fields['Status'] == 'Superseded' and not relations[identifier, 'Replaced by']:
            raise ValueError(f'{identifier}: Superseded requires a replacement')
        if record.kind in ('requirement', 'task') and not relations[identifier, 'Architecture']:
            raise ValueError(f'{identifier}: missing architecture owner')
        if record.kind == 'architecture' and record.fields['Status'] == 'Active' and not relations[identifier, 'Requirements']:
            raise ValueError(f'{identifier}: active architecture has no requirements')
        if record.kind == 'requirement' and record.fields['Status'] == 'Active' and not relations[identifier, 'Tasks']:
            raise ValueError(f'{identifier}: orphan active requirement')
        if record.kind == 'task' and not relations[identifier, 'Requirements']:
            raise ValueError(f'{identifier}: task has no requirement')
        removed = record.fields.get('Removed files', 'None')
        if removed != 'None':
            for name in removed.split(','):
                name = name.strip().strip('`')
                path = (root / name).resolve()
                if not name or not path.is_relative_to(root) or path.exists():
                    raise ValueError(f'{identifier}: Removed files must name absent repository paths')
        if record.kind == 'task' and (record.fields['Status'] == 'Complete' or removed != 'None'):
            if not record.links('Tests') or (not record.links('Code') and removed == 'None'):
                raise ValueError(f'{identifier}: Complete requires code and tests')
            evidence(root, record)
    for identifier, record in registry.items():
        if record.kind == 'requirement':
            for owner in relations[identifier, 'Architecture']:
                if identifier not in relations[owner, 'Requirements']:
                    raise ValueError(f'{identifier}: architecture back-link missing')
                if record.fields['Status'] == 'Active' and registry[owner].fields['Status'] in RETIRED:
                    raise ValueError(f'{identifier}: active requirement uses retired architecture')
            for task in relations[identifier, 'Tasks']:
                if identifier not in relations[task, 'Requirements']:
                    raise ValueError(f'{identifier}: checklist back-link missing')
            if record.fields['Status'] == 'Active' and all(registry[task].fields['Status'] in RETIRED
                                                          for task in relations[identifier, 'Tasks']):
                raise ValueError(f'{identifier}: active requirement has only retired tasks')
        if record.kind == 'task':
            for requirement in relations[identifier, 'Requirements']:
                if identifier not in relations[requirement, 'Tasks']:
                    raise ValueError(f'{identifier}: requirement forward-link missing')
                if record.fields['Status'] not in RETIRED and registry[requirement].fields['Status'] in RETIRED:
                    raise ValueError(f'{identifier}: active task uses retired requirement')
            owners = {owner for requirement in relations[identifier, 'Requirements']
                      for owner in relations[requirement, 'Architecture']}
            if not set(relations[identifier, 'Architecture']).issubset(owners):
                raise ValueError(f'{identifier}: checklist architecture ownership mismatch')
            if record.fields['Status'] == 'Complete' and any(registry[item].fields['Status'] != 'Complete'
                                                            for item in relations[identifier, 'Depends on']):
                raise ValueError(f'{identifier}: completed task depends on incomplete work')
            if record.fields['Status'] not in RETIRED and any(registry[item].fields['Status'] in RETIRED
                                                            for item in relations[identifier, 'Depends on']):
                raise ValueError(f'{identifier}: active task depends on retired work')
    for field in ('Depends on', 'Replaced by'):
        def visit(identifier, chain):
            if identifier in chain:
                raise ValueError(f'ARC {field} cycle: {identifier}')
            for other in relations[identifier, field]:
                visit(other, chain | {identifier})
        for identifier in registry:
            visit(identifier, set())
    if baseline:
        old, _ = records(baseline)
        for path in DOCUMENTS.values():
            if history(texts[path])[0] != history(baseline[path])[0]:
                raise ValueError(f'{path}: accepted historical content cannot be rewritten')
        missing = set(old) - set(registry)
        if missing:
            raise ValueError(f'Historical ARC ID deleted: {sorted(missing)}; retain a disposition')
        for identifier, previous in old.items():
            current = registry[identifier]
            if current.kind != previous.kind or current.anchor != previous.anchor:
                raise ValueError(f'{identifier}: original kind/anchor changed')
            if not set(previous.links('Archived evidence')).issubset(current.links('Archived evidence')):
                raise ValueError(f'{identifier}: preserve archived evidence links')
            before, after = previous.fields['Changes'], current.fields['Changes']
            if (current.body != previous.body or current.header != previous.header) and (after == before or not after.startswith(before)):
                raise ValueError(f'{identifier}: append what changed and why to Changes')
    if changed:
        changed = set(changed)
        if not set(DOCUMENTS.values()).issubset(changed):
            raise ValueError('Every change must update the original architecture, requirements and checklist')
        if baseline and any(not any(record.path == path and (identifier not in old or record.body != old[identifier].body)
                                    for identifier, record in registry.items()) for path in DOCUMENTS.values()):
            raise ValueError('Update an actual ARC record in each original document, not whitespace alone')
        # Canonical records are their own ownership layer; code/test/evidence
        # fields describe implementation, not duplicate inventories of ARC state.
        affected = set(DOCUMENTS.values())
        for identifier, record in registry.items():
            if record.kind != 'task':
                continue
            if baseline and identifier in old and record.body == old[identifier].body:
                continue
            for _, target in record.links('Code') + record.links('Tests') + record.links('Evidence'):
                path = resolve(root, record.path, target)
                if path:
                    affected.update(name for name in changed if name == path or (
                        (root / path).is_dir() and name.startswith(path.rstrip('/') + '/')))
            removed = record.fields.get('Removed files', 'None')
            if removed != 'None':
                affected.update(name.strip().strip('`') for name in removed.split(','))
        if changed - affected:
            raise ValueError(f'Changed files lack an updated checklist owner: {sorted(changed - affected)}')
    # Check the canonical forewords too; protected legacy/private links are not
    # active acceptance references and their bytes cannot be silently changed.
    for path, text in active.items():
        for _, target in LINK.findall(text):
            resolve(root, path, target)
    return registry


def prepare_release(root, version):
    """Append an authorized release candidate to the existing three ARC owners.

    root is the release helper's checkout and version its already validated
    candidate. Return changed canonical paths. This does not complete a task,
    accept hosted evidence, stage, commit, tag or publish; normal checks still run.
    """
    root = root.resolve()
    texts = canonical_texts(root)
    registry, _ = records(texts)
    selected = ('ARCH-DELIVERY', 'REQ-RELEASE-01', 'RELEASE-01')
    if registry.get('RELEASE-01') is None or registry['RELEASE-01'].fields['Status'] != 'In progress':
        raise ValueError('Release candidate requires the existing In progress RELEASE-01 record')
    changes = {}
    for identifier in selected:
        record = registry[identifier]
        original = texts[record.path]
        before = 'Changes: ' + record.fields['Changes']
        after = before + f' {date.today().isoformat()} — Prepare candidate v{version}; publication/installed acceptance is not asserted.'
        if original.count(record.header) != 1:
            raise ValueError(f'{identifier}: ambiguous Changes field; review canonical record')
        start = original.index(record.header)
        following = RECORD.search(original, start + len(record.header))
        end = following.start() if following else len(original)
        section = original[start:end]
        changes[record.path] = original[:start] + section.replace(before, after, 1) + original[end:]
    for path, content in changes.items():
        (root / path).write_text(content)
    return list(changes)


def git_baseline(root, reference):
    """Read immutable canonical history from Git without fetching or changing refs.

    reference is a commit/ref. Return text and changed paths, allowing initial
    enrollment only when none of the three original paths existed at that ref.
    Unknown refs or partial canonical deletion fail closed.
    """
    if not reference or set(reference) == {'0'}:
        reference = 'HEAD^'
    reference = subprocess.check_output(['git', '-C', str(root), 'rev-parse', '--verify',
                                         '--end-of-options', f'{reference}^{{commit}}']).decode().strip()
    baseline = {}
    for path in DOCUMENTS.values():
        present = subprocess.check_output(['git', '-C', str(root), 'ls-tree', '--name-only', reference, '--', path])
        if present:
            baseline[path] = subprocess.check_output(['git', '-C', str(root), 'show', f'{reference}:{path}']).decode()
    if baseline and len(baseline) != len(DOCUMENTS):
        raise ValueError('Partial canonical ARC baseline; do not drop an original component')
    names = subprocess.check_output(['git', '-C', str(root), 'diff', '--name-only', '-z', reference]).decode().split('\0')
    names += subprocess.check_output(['git', '-C', str(root), 'ls-files', '--others', '--exclude-standard', '-z']).decode().split('\0')
    return baseline or None, set(names) - {''}


def main():
    """Run read-only local/CI ARC checks; propagate a nonzero validation result.

    --base-ref selects history; --check-changes additionally requires changed-file
    ownership and edits to all original ARC components. No files or refs are written.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-ref', help='History baseline; defaults to origin/master when available, otherwise HEAD')
    parser.add_argument('--check-changes', action='store_true')
    args = parser.parse_args()
    try:
        reference = args.base_ref
        if reference is None:
            remote = subprocess.run(['git', '-C', str(ROOT), 'rev-parse', '--verify', 'origin/master^{commit}'], capture_output=True)
            reference = 'origin/master' if remote.returncode == 0 else 'HEAD'
        baseline, changed = git_baseline(ROOT, reference)
        registry = validate(ROOT, baseline, changed if args.check_changes else ())
        deferred = [item.identifier for item in registry.values() if item.fields['Status'] == 'Deferred']
        print(f'ARC: {len(registry)} records; history, traceability, links and evidence pass.')
        if deferred:
            print('Explicit deferred dispositions: ' + ', '.join(deferred))
    except (ValueError, OSError, KeyError, subprocess.SubprocessError) as error:
        print(f'ARC ERROR: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
