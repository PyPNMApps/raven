#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Standalone wheel contents and no-publication build workflow regressions."""

import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from tools.validation.python_package import audit_wheel, build_wheel


class PythonPackageTests(unittest.TestCase):
    """Archive audits reject desktop dependencies, missing native APIs and unsafe paths."""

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
