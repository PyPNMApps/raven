#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Exercise the local Qt linker policy independently of host LLD availability."""
import platform
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

TARGET = 'CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_'
MANIFEST = 'apps/qt/Cargo.toml'


@unittest.skipUnless(platform.system() == 'Linux' and platform.machine() == 'x86_64',
                     'The fallback applies to Linux x86_64 only')
class QtLinkerTests(unittest.TestCase):
    """Inspect the environment seen by Cargo in an isolated checkout."""

    def setUp(self) -> None:
        """Provide a stub Cargo and a search path without system linker tools."""
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.launcher = self.root / 'scripts/cargo-local.sh'
        self.launcher.parent.mkdir()
        shutil.copyfile(Path(__file__).parents[1] / 'cargo-local.sh', self.launcher)
        self.bin = self.root / 'local/cargo/bin'
        self.bin.mkdir(parents=True)
        (self.bin / 'dirname').symlink_to('/usr/bin/dirname')
        (self.root / MANIFEST).parent.mkdir(parents=True)
        (self.root / MANIFEST).touch()
        cargo = self.bin / 'cargo'
        cargo.write_text(f'#!/bin/sh\necho "${{{TARGET}RUSTFLAGS-unset}}"\n', encoding='utf-8')
        cargo.chmod(0o755)

    def flags(self, *args: str, **env: str) -> str:
        """Return the effective target flags for the given Cargo arguments and overrides."""
        return subprocess.check_output(['/bin/bash', self.launcher, 'rustc', *args],
                                       env={'PATH': str(self.bin), **env}, text=True).strip()

    def test_linux_qt_without_lld(self) -> None:
        """Cover the relative validation path and absolute desktop launcher path."""
        for args in [('--manifest-path', MANIFEST), (f'--manifest-path={self.root / MANIFEST}',)]:
            self.assertEqual(self.flags(*args), '-C link-arg=-fuse-ld=lld')

    def test_other_workspaces_and_forwarded_arguments(self) -> None:
        """Keep non-Qt builds and application arguments unchanged."""
        self.assertEqual(self.flags('--manifest-path', 'Cargo.toml'), 'unset')
        self.assertEqual(self.flags('--', '--manifest-path', MANIFEST), 'unset')

    def test_preserve_explicit_flags_and_installed_lld(self) -> None:
        """Leave explicit toolchain choices and normal installer setups alone."""
        args = ('--manifest-path', MANIFEST)
        for key in ['RUSTFLAGS', 'CARGO_ENCODED_RUSTFLAGS', 'CARGO_BUILD_RUSTFLAGS', TARGET + 'LINKER']:
            self.assertEqual(self.flags(*args, **{key: 'custom'}), 'unset')
        self.assertEqual(self.flags(*args, **{TARGET + 'RUSTFLAGS': 'custom'}), 'custom')
        (self.bin / 'lld').symlink_to('/bin/true')
        self.assertEqual(self.flags(*args), 'unset')
