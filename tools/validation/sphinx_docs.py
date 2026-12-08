#!/usr/bin/env python3
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
"""Generate or compare RAVEN's distributable Python API reference."""
import argparse
import hashlib
import os
import subprocess
import sys
import tempfile
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def verify_pins(root: Path) -> None:
    """Fail before generation when the approved documentation environment is incomplete."""
    for line in (root / 'tools/validation/sphinx-requirements.txt').read_text().splitlines():
        if line.startswith('#') or not line.strip():
            continue
        spec, _, windows = line.partition(';')
        if windows and sys.platform != 'win32':
            continue
        name, expected = spec.strip().split('==')
        if metadata.version(name) != expected:
            raise ValueError(f'Expected {name}=={expected}; rerun Python QA --setup')


def manifest(directory: Path) -> dict[str, str]:
    """Fingerprint every distributable file, including static assets and search data."""
    result = {}
    for path in sorted(directory.rglob('*')):
        if path.is_symlink():
            raise ValueError(f'Unexpected documentation symlink: {path}')
        if path.is_file():
            result[path.relative_to(directory).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def compare(candidate: Path, public: Path) -> None:
    """Report missing, added and changed paths without modifying either tree."""
    expected, actual = manifest(candidate), manifest(public)
    changed = sorted(name for name in expected.keys() | actual.keys() if expected.get(name) != actual.get(name))
    if changed:
        raise ValueError('Stale generated Python reference; run scripts/generate-api-docs.sh: ' + ', '.join(changed))


def notices(candidate: Path) -> None:
    """Keep upstream copyright and redistribution terms with generated theme/search assets."""
    names = {'Sphinx': 'LICENSE.rst', 'alabaster': 'LICENSE.rst', 'Pygments': 'LICENSE', 'snowballstemmer': 'COPYING'}
    contents = []
    for name, filename in names.items():
        dist = metadata.distribution(name)
        matches = [p for p in dist.files or () if '.dist-info/' in str(p) and p.name == filename]
        item, = matches
        contents.append(f'{name} {dist.version}\n\n' + item.read_text(encoding='utf-8'))
    (candidate / 'third-party-notices.txt').write_text('\n\n'.join(contents), encoding='utf-8', newline='\n')


def build(root: Path, check: bool) -> None:
    """Build in isolation, validate, then compare or replace the entire public tree."""
    from scripts.platform_support import require_python
    from tools.validation.sphinx_html import validate_site
    from tools.validation.sphinx_wheel import ensure_install

    require_python()
    verify_pins(root)
    work = root / 'local/docs/sphinx'
    work.mkdir(parents=True, exist_ok=True)
    package = ensure_install(root, work)
    public = root / 'docs/generated/python-api'
    if public.is_symlink() or public.parent.is_symlink():
        raise ValueError('Public documentation must be a project-owned directory')
    with tempfile.TemporaryDirectory(dir=work) as directory:
        stage = Path(directory)
        candidate = stage / 'html'
        env = {key: value for key, value in os.environ.items() if key not in ('PYTHONPATH', 'PYTHONHOME')}
        env.update(SOURCE_DATE_EPOCH='946684800', PYTHONHASHSEED='0', TZ='UTC', PYTHONUTF8='1')
        subprocess.run([sys.executable, '-s', '-P', '-B', '-m', 'sphinx', '-b', 'html', '-E', '-a', '-W',
                        '--keep-going', '-d', str(stage / 'doctrees'), str(root / 'docs/python-api'), str(candidate)],
                       env=env, cwd=stage, check=True)
        (candidate / '.buildinfo').unlink()
        notices(candidate)
        # Git and browsers must see identical distributable bytes on native Windows checkouts too.
        for path in candidate.rglob('*'):
            if path.suffix in ('.html', '.js', '.css', '.svg', '.txt'):
                content = path.read_bytes()
                if b'\r\n' in content:
                    path.write_bytes(content.replace(b'\r\n', b'\n'))
        validate_site(candidate, public, package)
        if check:
            compare(candidate, public)
        else:
            public.parent.mkdir(parents=True, exist_ok=True)
            previous = stage / 'previous'
            if public.exists():
                public.rename(previous)
            try:
                candidate.rename(public)
            except BaseException:
                if previous.exists():
                    previous.rename(public)
                raise
    print('Python API reference ' + ('matches committed output.' if check else 'generated.'))


if __name__ == '__main__':
    sys.path.append(str(ROOT))
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--generate', action='store_true', help='replace the public site after validation (default)')
    modes.add_argument('--check', action='store_true', help='compare the entire tree without replacing it')
    build(ROOT, parser.parse_args().check)
