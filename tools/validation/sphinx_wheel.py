# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
"""Admit only the installed public package backed by a current-source build."""
import hashlib
import importlib
import json
import os
import sys
import tempfile
import zipfile
from importlib import metadata
from pathlib import Path

from tools.validation.codec import source_identity
from tools.validation.python_package import build_wheel
from tools.validation.python_qa import interpreter


def matches_install(root: Path, source: str, receipt: Path) -> bool:
    """Compare a build attestation, native binary and installed façade/stubs to the checkout."""
    try:
        record = json.loads(receipt.read_bytes())
        if record['source_sha256'] != source:
            return False
        dist = metadata.distribution('raven-pnm')
        package = Path(str(dist.locate_file('raven_pnm'))).resolve()
        if not package.is_relative_to(Path(sys.prefix).resolve()) or dist.version != (root / 'VERSION').read_text().strip():
            return False
        originals = root / 'bindings/python/python/raven_pnm'
        for suffix in ('*.py', '*.pyi', 'py.typed'):
            expected = {p.name: p.read_bytes() for p in originals.glob(suffix)}
            if not expected or expected != {p.name: p.read_bytes() for p in package.glob(suffix)}:
                return False
        extensions = [p for p in package.glob('_native.*') if p.suffix in ('.so', '.pyd')]
        return len(extensions) == 1 and hashlib.sha256(extensions[0].read_bytes()).hexdigest() == record['extension_sha256']
    except (OSError, ValueError, KeyError, TypeError, metadata.PackageNotFoundError):
        return False


def ensure_install(root: Path, work: Path) -> Path:
    """Reuse native QA's tested wheel or build/install one with the same audited packaging owner."""
    import subprocess

    env = os.environ.copy()
    source = source_identity(root, env)
    receipt = work / 'wheel.json'
    if not any(matches_install(root, source, path) for path in (root / 'local/validation/codec-build.json', receipt)):
        with tempfile.TemporaryDirectory(dir=work) as temporary:
            wheel = build_wheel(root, interpreter(root), Path(temporary), env)
            with zipfile.ZipFile(wheel) as archive:
                native, = [name for name in archive.namelist()
                           if name.startswith('raven_pnm/_native.') and name.endswith(('.so', '.pyd'))]
                digest = hashlib.sha256(archive.read(native)).hexdigest()
            if source_identity(root, env) != source:
                raise RuntimeError('API sources changed during the wheel build')
            subprocess.run([sys.executable, '-I', '-m', 'pip', 'install', '--no-index',
                            '--no-deps', '--force-reinstall', str(wheel)], check=True)
            receipt.write_text(json.dumps({'source_sha256': source, 'extension_sha256': digest}), encoding='utf-8')
        if not matches_install(root, source, receipt):
            raise ValueError('Installed package differs from its current-source wheel')
    native_path = Path(importlib.import_module('raven_pnm._native').__file__ or '').resolve()
    expected = Path(str(metadata.distribution('raven-pnm').locate_file('raven_pnm'))).resolve()
    if native_path.parent != expected or native_path.suffix not in ('.so', '.pyd'):
        raise ValueError('Expected the installed native extension')
    print(f'Current-source wheel {metadata.version("raven-pnm")} verified ({source[:12]})', flush=True)
    return expected
