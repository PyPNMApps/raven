#!/usr/bin/env python3
#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Read the RAVEN lifecycle policy before provisioning or producing packages."""
import argparse
import hashlib
import json
import platform
import re
import sys
from datetime import date
from pathlib import Path

POLICY_PATH = Path(__file__).resolve().parents[1] / 'platform-support.json'
POLICY = json.loads(POLICY_PATH.read_text(encoding='utf-8'))


def lifecycle(family: str, version: str) -> str:
    """Classify an explicit major.minor release, including unknown future releases."""
    rule = POLICY[family]
    if version == rule['minimum']:
        return 'MINIMUM_BASELINE'
    if version in rule['supported']:
        return 'SUPPORTED'
    if re.fullmatch(r'[0-9]+\.[0-9]+', version):
        if tuple(map(int, version.split('.'))) <= tuple(map(int, rule['retired_through'].split('.'))):
            return 'RETIRED'
    return 'NOT_VALIDATED'


def local_development_exception() -> list[dict[str, str]]:
    """Read this account's approval only on its original development machine."""
    path = Path.home() / '.config/raven/development-host.json'
    if not path.is_file():
        return []
    try:
        machine = Path('/etc/machine-id').read_bytes().strip()
        approval = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return []
    if len(machine) != 32 or not isinstance(approval, dict):
        return []
    host = hashlib.sha256(b'raven:' + machine).hexdigest()
    if approval.get('host') != host or approval.get('version') != '22.04':
        return []
    return [approval]


def approved_exception(family: str, version: str, scope: str) -> bool:
    """Recognize a reviewed local exception only for its exact version, use and dates."""
    entries = POLICY['exceptions']
    if (family, version, scope) == ('ubuntu', '22.04', 'development'):
        entries = [*entries, *local_development_exception()]
    for entry in entries:
        if not isinstance(entry, dict) or (
            entry.get('project'), entry.get('family'), entry.get('version'), entry.get('scope')
        ) != ('raven', family, version, scope):
            continue
        required = ('approved_by', 'owner', 'justification', 'compatibility_obligations',
                    'validation', 'retirement_condition')
        if not all(isinstance(entry.get(field), str) and entry[field].strip() for field in required):
            raise ValueError('Incomplete RAVEN platform exception. Review its approval and obligations.')
        try:
            start = date.fromisoformat(entry['effective'])
            review = date.fromisoformat(entry['review'])
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError('RAVEN platform exception needs valid effective and review dates.') from error
        if start <= date.today() <= review:
            return True
    return False


def require_version(family: str, version: str, *, scope: str = '') -> None:
    """Raise an actionable diagnostic before a caller changes its environment."""
    state = lifecycle(family, version)
    if state in ('MINIMUM_BASELINE', 'SUPPORTED'):
        return
    if scope and approved_exception(family, version, scope):
        return
    message = f"{family} {version} is {state} for RAVEN. Supported: {', '.join(POLICY[family]['supported'])}."
    guidance = ('Use a supported Ubuntu host or VM.' if family == 'ubuntu'
                else 'Select a supported CPython interpreter and recreate the project QA environment.')
    raise ValueError(f'{message} {guidance}')


def require_ubuntu(distribution: str, version: str, machine: str, *, producer: bool = False, development: bool = False) -> None:
    """Check Ubuntu provisioning, or the stricter x64 baseline package producer."""
    if distribution != 'ubuntu':
        raise ValueError(f'{distribution} is not a supported Ubuntu environment.')
    scope = 'development' if development and not producer else ''
    require_version('ubuntu', version, scope=scope)
    rule = POLICY['ubuntu']
    if machine not in rule['development_architectures']:
        raise ValueError(f'Unsupported CPU architecture: {machine}.')
    if producer and (version != rule['minimum'] or machine != rule['package_architecture']):
        raise ValueError(f"Build Linux packages on Ubuntu {rule['minimum']} {rule['package_architecture']}.")


def require_python() -> None:
    """Validate the running interpreter, independently of the host OS."""
    if sys.implementation.name != 'cpython':
        raise ValueError('Select a supported CPython interpreter.')
    require_version('cpython', f'{sys.version_info.major}.{sys.version_info.minor}', scope='python-qa')


def main() -> int:
    """Check the selected host or interpreter without installation or network access."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='family', required=True)
    commands.add_parser('python')
    ubuntu = commands.add_parser('ubuntu')
    ubuntu.add_argument('--development', action='store_true', help='Check development provisioning')
    ubuntu.add_argument('distribution')
    ubuntu.add_argument('version')
    ubuntu.add_argument('architecture', nargs='?', default=platform.machine())
    arguments = parser.parse_args()
    try:
        if arguments.family == 'ubuntu':
            require_ubuntu(arguments.distribution, arguments.version, arguments.architecture,
                           development=arguments.development)
        else:
            require_python()
    except ValueError as error:
        parser.exit(2, f'{error}\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
