#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Exercise native toolchain contracts without installing tools or querying upstream."""

import os
import re
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.platform_support import POLICY
from tools.validation.toolchain import (
    ROOT,
    rust_channel,
    verify_declarations,
    verify_rust,
)


class ToolchainTests(unittest.TestCase):
    """Exercise both the real declarations and isolated incompatible candidates."""

    def setUp(self) -> None:
        """Copy only the manifests needed by the contract checker."""
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        sources = [
            "Cargo.toml", "Cargo.lock", "rust-toolchain.toml",
            "apps/qt/Cargo.toml", "apps/qt/Cargo.lock",
            "bindings/python/Cargo.toml", "bindings/python/Cargo.lock",
            "bindings/python/pyproject.toml", "tools/validation/python-requirements.txt",
        ]
        sources.extend(str(path.relative_to(ROOT)) for path in (ROOT / "crates").glob("*/Cargo.toml"))
        sources.extend(["apps/viewer/Cargo.toml", "tests/fixtures/Cargo.toml"])
        for source in sources:
            destination = self.root / source
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / source, destination)

    def test_native_declarations(self) -> None:
        """Check the actual project including independent desktop and Python workspaces."""
        verify_declarations(ROOT)

    def test_moving_and_prerelease_channels(self) -> None:
        """Require major, minor and patch even if rustup could resolve a floating pin."""
        for version in ("stable", "nightly", "1.100", "1.100.1-beta.1"):
            with self.subTest(version=version):
                (self.root / "rust-toolchain.toml").write_text(f'[toolchain]\nchannel="{version}"\n')
                with self.assertRaisesRegex(ValueError, "exact stable"):
                    rust_channel(self.root)

    def test_per_crate_compiler_floor(self) -> None:
        """Reject independent manifests that drift above or below the shared floor."""
        manifest = self.root / "bindings/python/Cargo.toml"
        for minimum in ("1.70", "99.0"):
            manifest.write_text(f'[package]\nrust-version = "{minimum}"\n')
            with self.assertRaisesRegex(ValueError, "bindings/python/Cargo.toml"):
                verify_declarations(self.root)

    def test_compiler_below_workspace_minimum(self) -> None:
        """A selected compiler older than the common minimum cannot build the workspace."""
        (self.root / "rust-toolchain.toml").write_text('[toolchain]\nchannel="1.0.0"\n')
        with self.assertRaisesRegex(ValueError, "must match the selected compiler"):
            verify_declarations(self.root)

    def test_compiler_one_patch_below_minimum(self) -> None:
        """A matching major and minor must not hide an unsupported patch."""
        manifest = self.root / "rust-toolchain.toml"
        manifest.write_text('[toolchain]\nchannel="1.100.0"\n')
        with self.assertRaisesRegex(ValueError, "must match the selected compiler"):
            verify_declarations(self.root)

    def test_lowering_every_first_party_floor_still_fails(self) -> None:
        """Agreement among manifests cannot silently lower the selected patch floor."""
        selected = rust_channel(self.root)
        for name in ("Cargo.toml", "apps/qt/Cargo.toml", "bindings/python/Cargo.toml"):
            path = self.root / name
            path.write_text(path.read_text().replace(f'rust-version = "{selected}"', 'rust-version = "1.100.0"'))
        with self.assertRaisesRegex(ValueError, "must match the selected compiler"):
            verify_declarations(self.root)

    def test_current_source_guides_agree_with_compiler_selection(self) -> None:
        """Check version claims at current build entry points, leaving dated evidence independent."""
        guides = {
            "docs/development/rust.md": "## Use pnm from another crate",
            "docs/install/development.md": None,
            "docs/install/source.md": None,
            "docs/python-api/installation.rst": None,
            "bindings/python/README.md": None,
        }
        selected = rust_channel(ROOT)
        for name, end_heading in guides.items():
            with self.subTest(name=name):
                text = (ROOT / name).read_text(encoding="utf-8")
                if end_heading:
                    text = text.partition(end_heading)[0]
                if name == "bindings/python/README.md":
                    text = text.split("## Build a wheel from source", 1)[1].split("\n## ", 1)[0]
                versions = re.findall(r"(?:Rust[: ]+|supports compilation from )(\d+\.\d+(?:\.\d+)?)", text)
                self.assertEqual(set(versions), {selected})

    def test_serializer_lock_drift(self) -> None:
        """Reject a missing, different or ambiguous native serializer selection."""
        lock = self.root / "bindings/python/Cargo.lock"
        package = '[[package]]\nname = "serde_json"\nversion = "99.0.0"\n'
        for contents in ('package = []', package, package * 2):
            with self.subTest(contents=contents):
                lock.write_text(contents)
                with self.assertRaisesRegex(ValueError, "serde_json"):
                    verify_declarations(self.root)

    def test_unlocked_pep517_build(self) -> None:
        """Pip source builds must enforce the binding lock just like release builds."""
        metadata = self.root / "bindings/python/pyproject.toml"
        metadata.write_text(metadata.read_text().replace("locked = true", "locked = false"))
        with self.assertRaisesRegex(ValueError, "Cargo.lock"):
            verify_declarations(self.root)

    def test_wheel_builder_drift(self) -> None:
        """The isolated development builder must match the PEP 517 pin."""
        (self.root / "tools/validation/python-requirements.txt").write_text("maturin==99.0\n")
        with self.assertRaisesRegex(ValueError, "maturin"):
            verify_declarations(self.root)

    def test_effective_compiler_and_cargo(self) -> None:
        """Check the executables in use even if an environment override selected another."""
        selected = rust_channel(self.root)
        for outputs in ([f"rustc {selected}", "cargo 1.0.0"], ["rustc 1.0.0"]):
            with patch("tools.validation.toolchain.subprocess.check_output", side_effect=outputs):
                with self.assertRaisesRegex(ValueError, "Expected"):
                    verify_rust(self.root)

    def test_cargo_compiler_override_is_probed(self) -> None:
        """A selected Cargo compiler can differ from the rustc found on PATH."""
        with patch.dict(os.environ, RUSTC="other-rustc"), patch(
            "tools.validation.toolchain.subprocess.check_output", return_value="rustc 99.0.0"
        ) as probe:
            with self.assertRaisesRegex(ValueError, "Expected rustc"):
                verify_rust(self.root)
            self.assertEqual(probe.call_args.args[0], ["other-rustc", "--version"])

    def test_build_workflows_verify_contracts(self) -> None:
        """Every native build workflow checks the selected tools before building."""
        for name in ("ci", "native-checks", "python-package", "ubuntu-deb-temp"):
            workflow = (ROOT / ".github/workflows" / f"{name}.yml").read_text()
            self.assertIn("tools/validation/toolchain.py check", workflow, name)

    def test_ci_bootstrap_interpreters(self) -> None:
        """Compare setup-python literals on every desktop and wheel producer to the OS policy."""
        for path in (ROOT / ".github/workflows").glob("*.yml"):
            for value in re.findall(r"^\s+python-version: (.+)$", path.read_text(), re.MULTILINE):
                if value == "${{ matrix.python }}":
                    self.assertEqual(path.name, "python-package.yml")
                else:
                    self.assertEqual(value.strip("'\""), POLICY["cpython"]["minimum"], path.name)
