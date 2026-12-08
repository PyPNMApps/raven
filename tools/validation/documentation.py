#!/usr/bin/env python3
#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Check changed documentation with the existing ARC link/anchor owner."""
import argparse
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.development import arc
from tools.validation.changes import git, paths


def link_destination(root: Path, source: str, target: str) -> str | None:
    """Resolve local links including the two URL tokens in release-page templates."""
    if source in ('docs/release/release-notes.md', 'docs/release/partial-notes.md',
                  'docs/release/ubuntu-deb-notes.md'):
        if target == '{{RUNS_URL}}':
            return None
        if target.startswith('{{SOURCE_URL}}/'):
            target = '../../' + target.removeprefix('{{SOURCE_URL}}/')
    destination: str | None = arc.resolve(root, source, target)
    return destination


def check(root: Path, changed: Sequence[str]) -> dict[str, int]:
    """Validate changed Markdown links and Bash examples without running examples.

    root/changed identify repository inputs. Preserve historical ARC regions.
    Check inbound links to deleted documents as well. Return counts; propagate
    missing links, shell syntax/lint failures and malformed fenced examples.
    """
    links = blocks = 0
    removed = {name for name in changed if name.endswith('.md') and not (root / name).exists()}
    for name in changed:
        path = root / name
        if path.suffix != '.md' or not path.is_file():
            continue
        text = path.read_text(encoding='utf-8')
        if name in arc.DOCUMENTS.values():
            _, text = arc.history(text)
        fence: tuple[str, str] | None = None
        example: list[str] = []
        prose = []
        for line in text.splitlines():
            stripped = line.lstrip()
            if stripped.startswith(('```', '~~~')):
                marker = stripped[:3]
                if fence is None:
                    fence = (marker, stripped[3:].strip())
                    example = []
                elif marker == fence[0]:
                    if fence[1] in ('bash', 'sh', 'shell'):
                        source = '\n'.join(example) + '\n'
                        for command in (['bash', '-n'], ['shellcheck', '--shell=bash', '-']):
                            result = subprocess.run(command, input=source, text=True, capture_output=True)
                            if result.returncode:
                                raise ValueError(f'{name}: shell example {blocks + 1}: '
                                                 f'{result.stdout}{result.stderr}')
                        blocks += 1
                    fence = None
                continue
            if fence is not None:
                example.append(line)
            else:
                if not line.expandtabs(4).startswith('    ') and stripped.rstrip() in (r'\[', r'\]'):
                    raise ValueError(f'{name}: use $$ or a math fence for GitHub display math')
                prose.append(line)
        if fence is not None:
            raise ValueError(f'Unclosed code fence: {name}')
        for _, target in arc.LINK.findall('\n'.join(prose)):
            if link_destination(root, name, target) is not None:
                links += 1
    if removed:
        for name in paths(git(root, 'ls-files', '-z')):
            path = root / name
            if not name.endswith('.md') or not path.is_file():
                continue
            text = path.read_text(encoding='utf-8')
            if name in arc.DOCUMENTS.values():
                _, text = arc.history(text)
            for _, target in arc.LINK.findall(text):
                url = urlsplit(target)
                if url.scheme or not url.path:
                    continue
                destination = (path.parent / unquote(url.path)).resolve()
                if destination.is_relative_to(root) and destination.relative_to(root).as_posix() in removed:
                    raise ValueError(f'{name}: link to removed document: {target}')
    print(f'Documentation: {links} local links; {blocks} Bash/ShellCheck examples passed.', flush=True)
    return {'local_links': links, 'bash_examples': blocks}


def main() -> None:
    """Lint changed documentation for CI without claiming application validation.

    --base-ref identifies the immutable CI event baseline. Fail on invalid links
    or executable examples; this linter is separate from the required push gate.
    """
    from tools.validation.changes import classify
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-ref')
    args = parser.parse_args()
    check(ROOT, classify(ROOT, base_ref=args.base_ref)['changed'])


if __name__ == '__main__':
    main()
