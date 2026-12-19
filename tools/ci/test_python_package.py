#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Standalone wheel contents and no-publication build workflow regressions."""

import hashlib
import json
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from tools.validation.python_package import audit_wheel, build_wheel


class PythonPackageTests(unittest.TestCase):
    """Archive audits reject desktop dependencies, missing native APIs and unsafe paths."""

    def test_wheel_license_inventory_tracks_native_lock(self) -> None:
        """Require a license review when the binding dependency graph changes."""
        binding = Path(__file__).resolve().parents[2] / "bindings/python"
        provenance = binding / "python/raven_pnm/license-provenance.json"
        reviewed = json.loads(provenance.read_bytes())
        # Git may check the lock out with CRLF on Windows.
        lock = (binding / "Cargo.lock").read_text(encoding="utf-8").encode("utf-8")
        self.assertEqual(hashlib.sha256(lock).hexdigest(), reviewed["native_lock_sha256"])

    def test_windows_checkout_preserves_reviewed_wheel_license_bytes(self) -> None:
        """Apply real Git checkout filters before checking the reviewed wheel license hash."""
        root = Path(__file__).resolve().parents[2]
        bundle = Path("bindings/python/python/raven_pnm/THIRD_PARTY_LICENSES.txt")
        provenance = json.loads((root / bundle.with_name("license-provenance.json")).read_bytes())
        with tempfile.TemporaryDirectory() as directory:
            git = ["git", "-C", directory, "-c", "core.autocrlf=true"]
            subprocess.run([*git, "init", "--quiet"], check=True)
            (Path(directory) / ".gitattributes").write_bytes((root / ".gitattributes").read_bytes())
            blob = subprocess.check_output(
                [*git, "hash-object", "-w", "--stdin"], input=(root / bundle).read_bytes()
            ).decode("ascii").strip()
            installed_bytes = subprocess.check_output(
                [*git, "cat-file", "--filters", "--path=" + bundle.as_posix(), blob]
            )
        self.assertEqual(hashlib.sha256(installed_bytes).hexdigest(), provenance["bundle_sha256"])

    def test_compiler_mismatch_prevents_wheel_build(self) -> None:
        """Reject a mismatched Cargo environment before invoking maturin or writing output."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            destination = root / "wheel"
            with patch("tools.validation.python_package.verify_rust", side_effect=ValueError("wrong rustc")), patch(
                "tools.validation.python_package.run_stage"
            ) as build:
                with self.assertRaisesRegex(ValueError, "wrong rustc"):
                    build_wheel(root, root / "python", destination, {})
                build.assert_not_called()
            self.assertFalse(destination.exists())

    def wheel(self, root: Path, extra: str | None = None) -> Path:
        """Create a deliberately tiny structural fixture, not a claimed runnable native wheel."""
        path = root / "raven_pnm-0.0.0-cp312-abi3-linux_x86_64.whl"
        with zipfile.ZipFile(path, "w") as archive:
            for name in (
                "__init__.py",
                "codec.py",
                "py.typed",
                "_native.pyi",
                "_native.abi3.so",
            ):
                archive.writestr("raven_pnm/" + name, b"fixture")
            archive.writestr("raven_pnm/NOTICE", b"fixture notice")
            archive.writestr("raven_pnm/THIRD_PARTY_LICENSES.txt", b"fixture license")
            archive.writestr(
                "raven_pnm/license-provenance.json",
                json.dumps(
                    {"bundle_sha256": hashlib.sha256(b"fixture license").hexdigest()}
                ),
            )
            if extra is not None:
                archive.writestr(extra, b"fixture")
        return path

    def test_api_only_archive_is_accepted(self) -> None:
        """Audit fixed content responsibilities; installed tests establish actual execution."""
        with tempfile.TemporaryDirectory() as directory:
            audit_wheel(self.wheel(Path(directory)))

    def test_desktop_payload_and_unsafe_paths_fail(self) -> None:
        """No Qt, application source or traversal entry can enter the standalone distribution."""
        for name in (
            "apps/qt/Main.qml",
            "raven_pnm/Qt6Core.dll",
            "../escape",
            "raven_pnm/../escape",
        ):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                with self.assertRaises(ValueError):
                    audit_wheel(self.wheel(Path(directory), name))

    def test_unknown_abi_or_missing_extension_fails(self) -> None:
        """Native package acceptance cannot silently use a different interpreter contract."""
        with tempfile.TemporaryDirectory() as directory:
            path = self.wheel(Path(directory))
            wrong = path.with_name(path.name.replace("cp312-abi3", "cp311-cp311"))
            path.rename(wrong)
            with self.assertRaises(ValueError):
                audit_wheel(wrong)
        with tempfile.TemporaryDirectory() as directory:
            path = self.wheel(Path(directory))
            with zipfile.ZipFile(path) as original:
                entries = {name: original.read(name) for name in original.namelist()}
            del entries["raven_pnm/_native.abi3.so"]
            with zipfile.ZipFile(path, "w") as archive:
                for name, data in entries.items():
                    archive.writestr(name, data)
            with self.assertRaisesRegex(ValueError, "native extension"):
                audit_wheel(path)

    def test_build_workflow_is_manual_and_has_no_publisher(self) -> None:
        """Prepared platform configuration does not publish packages or build the desktop."""
        workflow = (
            Path(__file__).resolve().parents[2] / ".github/workflows/python-package.yml"
        ).read_text()
        self.assertIn("workflow_dispatch:", workflow)
        self.assertNotIn("pypi", workflow.lower())
        self.assertNotIn("qt-desktop", workflow)
        for target in ("ubuntu-24.04", "windows-2022", "macos-15", "macos-15-intel"):
            self.assertIn(target, workflow)
