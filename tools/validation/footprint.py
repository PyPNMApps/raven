# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
"""Check feature footprint records and their candidate-specific measurement evidence."""
import hashlib
import json
import re
import subprocess
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from tools.development import arc

ROOT = Path(__file__).resolve().parents[2]
FEATURES = Path('docs/development/features')
TEMPLATE = Path('docs/development/templates/arc-software-resource-footprint.md')
AREAS = (
    'Scope and applicability', 'Architecture and resource ownership', 'Source-code footprint',
    'Build and packaging footprint', 'Dependency inventory', 'Runtime memory',
    'Allocation and scalability', 'Processes, threads and tasks', 'CPU utilization and scheduling',
    'Resource lifecycle', 'Operational stability and soak testing', 'Resource budgets',
    'Optimization history', 'Measurement reproduction', 'Release candidate reconciliation',
    'Outstanding verification gaps',
)
CLASSES = {'Measured', 'Calculated', 'Estimated', 'Open', 'Inapplicable'}


@dataclass(frozen=True)
class CandidateGate:
    """Name the canonical task and observations required on each applicable package target."""

    task: str
    observations: tuple[str, ...]
    platforms: tuple[str, ...]


def canonical_id(root: Path, record: Path, fields: Mapping[str, str], field: str, document: str) -> str:
    """Require a single link naming its actual original ARC record and anchor."""
    links = arc.LINK.findall(fields.get(field, ''))
    if len(links) == 1:
        label, target = links[0]
        if (target.endswith('#arc-' + label.lower())
                and arc.resolve(root, record.as_posix(), target) == 'development/' + document):
            return str(label)
    raise ValueError(f'{record}: missing canonical {field} link')


def check_record(root: Path, record: Path) -> CandidateGate:
    """Read a compact Markdown record, checking owners, evidence and explicit applicability."""
    content = (root / record).read_text(encoding='utf-8')
    fields = dict(arc.FIELD.findall(content))
    requirement = canonical_id(root, record, fields, 'Requirement', 'requirements.md')
    task = canonical_id(root, record, fields, 'Release gate', 'checklist.md')
    checklist = (root / 'development/checklist.md').read_text(encoding='utf-8')
    body = checklist.partition(f'<a id="arc-{task.lower()}"></a>')[2].split('<a id=', 1)[0]
    requirements = dict(arc.FIELD.findall(body)).get('Requirements', '')
    if requirement not in dict(arc.LINK.findall(requirements)):
        raise ValueError(f'{record}: canonical release gate does not own {requirement}')
    if not re.fullmatch(r'[0-9a-f]{40}', fields.get('Baseline', '')):
        raise ValueError(f'{record}: supply the baseline commit')
    found: list[str] = []
    for line in content.splitlines():
        if not line.startswith('| ') or line.startswith('| Area |'):
            continue
        cells = [cell.strip() for cell in line.strip('|').split('|')]
        if len(cells) != 7 or not all(cells):
            raise ValueError(f'{record}: each row needs seven populated fields including owner and evidence')
        area, _, classification, status, value, evidence, _ = cells
        if classification not in CLASSES or status not in {'Planned', 'Verified', 'Reviewed'}:
            raise ValueError(f'{record}: invalid classification or verification for {area}')
        if classification == 'Open' and (value != 'Unknown' or status != 'Planned'):
            raise ValueError(f'{record}: Open requires Unknown and planned verification')
        if status == 'Verified' and classification not in {'Measured', 'Calculated'}:
            raise ValueError(f'{record}: unsupported verified claim for {area}')
        if classification in {'Measured', 'Calculated'}:
            targets = arc.LINK.findall(evidence)
            if not targets or not all(arc.resolve(root, record.as_posix(), target) for _, target in targets):
                raise ValueError(f'{record}: {area} needs reproducible local evidence')
        found.append(area)
    if tuple(found) != AREAS:
        raise ValueError(f'{record}: missing, duplicated or out-of-order footprint section')
    observations = fields.get('Candidate observations', '')
    platforms = fields.get('Candidate platforms', '')
    if observations == 'Inapplicable' and platforms == 'Inapplicable':
        return CandidateGate(task, (), ())
    if (not re.fullmatch(r'[a-z][a-z0-9-]*(, [a-z][a-z0-9-]*)*', observations)
            or not platforms or not set(platforms.split(', ')) <= {'Linux', 'Darwin', 'Windows'}):
        raise ValueError(f'{record}: declare required observations and native target systems')
    return CandidateGate(task, tuple(observations.split(', ')), tuple(platforms.split(', ')))


def records(root: Path) -> list[CandidateGate]:
    """Discover records beside their feature design and validate the reusable template."""
    template = (root / TEMPLATE).read_text(encoding='utf-8')
    for area in AREAS:
        anchor = area.lower().replace(',', '').replace(' ', '-')
        heading = f'## {area}\n'
        section = template.partition(heading)[2].split('\n## ', 1)[0]
        labels = ('Owner:', 'Classification:', 'Verification:', 'Evidence or plan:', 'Limitations:')
        if (not all(label in section for label in labels) or f'](#{anchor})' not in template):
            raise ValueError(f'{TEMPLATE}: missing section or contents link for {area}')
    paths = sorted((root / FEATURES).glob('*/footprint.md'))
    if not paths:
        raise ValueError('Missing registered footprint adoption record')
    gates = [check_record(root, path.relative_to(root)) for path in paths]
    if len({gate.task for gate in gates}) != len(gates):
        raise ValueError('Multiple footprint records for one release gate')
    return gates


def verify_candidate(directory: Path, gate: CandidateGate, revision: str, system: str, architecture: str,
                     artifacts: Mapping[str, str]) -> None:
    """Bind reviewed observations to exact package bytes, target and candidate source."""
    receipt = directory / f'{gate.task.lower()}-footprint.json'
    data = json.loads(receipt.read_text(encoding='utf-8'))
    if (data['revision'] != revision or data['system'] != system or data['architecture'] != architecture
            or data['task'] != gate.task or data['artifacts'] != artifacts):
        raise ValueError(f'{receipt.name}: stale source, package identity or target')
    observations = data['observations']
    if set(observations) != set(gate.observations):
        raise ValueError(f'{receipt.name}: missing or unexpected candidate observation')
    for name in gate.observations:
        observation = observations[name]
        file = observation['summary']
        if (not isinstance(file, str) or Path(file).name != file or file in {'.', '..', receipt.name}
                or (directory / file).is_symlink() or not (directory / file).is_file()
                or not (directory / file).stat().st_size
                or hashlib.sha256((directory / file).read_bytes()).hexdigest() != observation['sha256']):
            raise ValueError(f'{receipt.name}: missing or changed measurement summary for {name}')
        if (observation['classification'] not in {'Measured', 'Calculated'}
                or observation['decision'] != 'Pass' or not isinstance(observation['reviewer'], str)
                or not observation['reviewer'].strip()):
            raise ValueError(f'{receipt.name}: {name} lacks reviewed passing evidence')


def check_packages(root: Path, directory: Path, system: str, architecture: str, artifacts: Mapping[str, str]) -> None:
    """Reconcile applicable feature observations within the existing package-verification gate."""
    for gate in records(root):
        if gate.platforms and (system, architecture) not in {
                ('Linux', 'x64'), ('Windows', 'x64'), ('Darwin', 'x64'), ('Darwin', 'arm64')}:
            raise ValueError('Candidate footprint requires a known native package target')
        if system in gate.platforms:
            revision = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
            verify_candidate(directory, gate, revision, system, architecture, artifacts)


if __name__ == '__main__':
    print(f'PASS: footprint template and {len(records(ROOT))} feature record(s)')
