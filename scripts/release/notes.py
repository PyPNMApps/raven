#!/usr/bin/env python3
#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Render an installation-focused draft page from a verified release index."""
import argparse
import json
from pathlib import Path
import re
from urllib.parse import quote

from common import PRODUCT, MAX_PACKAGE_BYTES, ROOT, release_version
from collect import EXPECTED_TARGETS
from verify import verify
from platform_support import POLICY

PLATFORMS = {
    ('Linux', 'x64'): 'Ubuntu ' + ' / '.join(POLICY['ubuntu']['supported']) + ' x64',
    ('Windows', 'x64'): 'Windows x64',
    ('Darwin', 'arm64'): 'macOS Apple Silicon (arm64)',
    ('Darwin', 'x64'): 'macOS Intel (x64)',
}


def render(template, manifests, version, tag, repository, ubuntu_only=False, partial=False):
    """Render a tag-pinned page without uploading or changing release state.

    Args:
        template: Markdown with the documented uppercase template tokens.
        manifests: Verified platform manifests produced by collect.py.
        version: Validated canonical VERSION string.
        tag: Stable release tag, which must equal v plus version.
        repository: GitHub owner/name used for download and source links.
        ubuntu_only: Explicit temporary scope; require the paired Ubuntu DEBs.
        partial: Explicitly allow a nonempty subset and list missing platforms.
    Returns:
        Markdown with measured download sizes and links to the verified assets.
    Raises:
        ValueError: Tag mismatch, unsafe names, incomplete/mixed targets,
            invalid artifact sizes, missing installers/CLI or unknown tokens.
    """
    if tag != 'v' + version:
        raise ValueError('Release tag does not match VERSION')
    # Whole owner/name validation; PyPNMApps/raven passes.
    # Two name segments exclude URLs, whitespace and extra slashes.
    if not re.fullmatch(r'[A-Za-z0-9_-]+/[A-Za-z0-9_.-]+', repository):
        raise ValueError('Expected a GitHub owner/repository')
    platforms = PLATFORMS
    expected_targets = EXPECTED_TARGETS
    if ubuntu_only:
        platforms = {('Linux', 'x64'): f"Ubuntu {POLICY['ubuntu']['minimum']} x64 only"}
        expected_targets = set(platforms)
    required_packages = {
        ('Linux', 'x64'): {f'raven_{version}_amd64.deb', f'pnm-decode_{version}_amd64.deb'},
        ('Windows', 'x64'): {f'RAVEN-{version}-windows-x64.msi'},
        ('Darwin', 'arm64'): {f'RAVEN-{version}-macos-arm64.dmg'},
        ('Darwin', 'x64'): {f'RAVEN-{version}-macos-x64.dmg'},
    }
    base = 'https://github.com/' + repository
    download = base + '/releases/download/' + tag + '/'
    targets = {}
    names = set()
    for manifest in manifests:
        target = (manifest['system'], manifest['architecture'])
        if target in targets or target not in expected_targets:
            raise ValueError('Duplicate or unexpected release target')
        if manifest['version'] != version:
            raise ValueError('Mixed release versions')
        viewer, cli = [], []
        for artifact in manifest['artifacts']:
            name, size = artifact['name'], artifact['bytes']
            # Whole asset basename, e.g. pnm-decode_1.2.3_amd64.deb;
            # exclude separators, Markdown punctuation and whitespace.
            if not re.fullmatch(r'[A-Za-z0-9_.-]+', name) or name in ('.', '..') or name in names:
                raise ValueError('Unsafe or duplicate release asset name')
            if type(size) is not int or not 0 < size <= MAX_PACKAGE_BYTES:
                raise ValueError('Invalid package download size')
            names.add(name)
            if name.startswith('pnm-decode-') and name.endswith(('.tar.gz', '.zip')):
                continue
            link = f'[{name}]({download}{quote(name)}) ({size / 1_000_000:.2f} MB)'
            if name.startswith('pnm-decode'):
                cli.append(link)
            elif name.startswith(('RAVEN-', 'raven_')):
                viewer.append(link)
            else:
                raise ValueError('Unrecognized release package')
        if ubuntu_only and not {
            f'raven_{version}_amd64.deb',
            f'pnm-decode_{version}_amd64.deb',
        }.issubset(names):
            raise ValueError('Ubuntu draft requires matching viewer and CLI DEBs')
        if len(viewer) != 1:
            raise ValueError('Each target needs one viewer installer')
        target_names = {artifact['name'] for artifact in manifest['artifacts']}
        if not required_packages[target].issubset(target_names):
            raise ValueError('Target installer or CLI package missing; require MSI/DMG/DEB for the correct architecture')
        cli_description = '<br>'.join(cli) or 'Included in desktop installer'
        targets[target] = ' | '.join((platforms[target], '<br>'.join(viewer), cli_description))
    if not targets or (not partial and set(targets) != expected_targets):
        raise ValueError('Incomplete release platform set')
    table = ['| Platform | Desktop installer | CLI |', '| --- | --- | --- |']
    table.extend('| ' + targets[target] + ' |' for target in platforms if target in targets)
    replacements = {
        '{{TAG}}': tag,
        '{{VERSION}}': version,
        '{{ASSET_TABLE}}': '\n'.join(table),
        '{{SOURCE_URL}}': base + '/blob/' + tag,
        '{{RUNS_URL}}': base + '/actions?query=' + quote('event:push branch:' + tag),
        '{{UNAVAILABLE_PLATFORMS}}': ', '.join(PLATFORMS[target] for target in PLATFORMS if target not in targets) or 'None; see failed workflow checks.',
    }
    for token, value in replacements.items():
        template = template.replace(token, value)
    if '{{' in template or '}}' in template:
        raise ValueError('Unresolved release-page template token')
    return template


def main():
    """Write a fresh release-page Markdown file from validated local metadata.

    Resolve source files from ROOT; never overwrite output, publish, install,
    create tags or send GitHub requests. Return nonzero on invalid metadata.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--assets', type=Path, required=True, help='Verified collected asset directory')
    parser.add_argument('--tag', required=True)
    parser.add_argument('--repository', default=PRODUCT['repository'])
    parser.add_argument('--output', type=Path, required=True)
    scope = parser.add_mutually_exclusive_group()
    scope.add_argument('--ubuntu-only', action='store_true',
                        help='Render a temporary Ubuntu-only draft from verified packages')
    scope.add_argument('--partial', action='store_true')
    args = parser.parse_args()
    try:
        if args.ubuntu_only:
            manifests = [verify(args.assets)]
            template_path = ROOT / 'docs/release/ubuntu-deb-notes.md'
        else:
            manifests = json.loads((args.assets / 'release-index.json').read_text(encoding='utf-8'))
            template_path = ROOT / 'docs/release/release-notes.md'
            if args.partial:
                template_path = ROOT / 'docs/release/partial-notes.md'
        template = template_path.read_text(encoding='utf-8')
        notes = render(template, manifests, release_version(), args.tag, args.repository,
                       ubuntu_only=args.ubuntu_only, partial=args.partial)
        with args.output.open('x', encoding='utf-8') as output:
            output.write(notes)
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(1, f'ERROR: {error}\n')


if __name__ == '__main__':
    main()
