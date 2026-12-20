#!/usr/bin/env python3
#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Regression tests for optional native caching and mandatory release checks."""
import hashlib
import io
import os
import shutil
import subprocess
import tarfile
import tempfile
import textwrap
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from scripts.ci import compiler_cache as cache

FLOWS = Path(__file__).resolve().parents[2] / ".github/workflows"


class CompilerCacheTests(unittest.TestCase):
    """Exercise the runner file protocol without downloads or native SDKs."""

    def setUp(self) -> None:
        """Use separate command, path and environment files for each test."""
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.env = self.root / "env"
        self.output = self.root / "output"
        self.path = self.root / "path"
        self.output.touch()
        self.enterContext(patch.dict(os.environ, RUNNER_OS="macOS", RUNNER_ARCH="X64",
                                    RUNNER_TEMP=temp.name, GITHUB_WORKSPACE=temp.name,
                                    GITHUB_ENV=str(self.env), GITHUB_OUTPUT=str(self.output),
                                    GITHUB_PATH=str(self.path), DISABLE_CCACHE="false"))
        self.log = self.enterContext(redirect_stdout(io.StringIO()))

    def test_existing_compiler_probes_then_activation(self) -> None:
        """Probe both languages without activating a wrapper before restore."""
        with patch.object(shutil, "which", return_value="/usr/bin/ccache"), \
                patch.object(subprocess, "run") as run:
            cache.main("discover")
            self.assertEqual(self.output.read_text(), "available=true\n")
            self.assertEqual(self.env.read_text(), "CC=cc\nCXX=c++\n")
            self.assertEqual([c.args[0][1] for c in run.call_args_list], ["--version", "cc", "c++"])
            cache.main("initialize")
            self.assertIn("enabled=true", self.output.read_text())
            self.assertIn("CC=ccache cc\nCXX=ccache c++", self.env.read_text())
            self.assertIn("CCACHE_COMPILERCHECK=content", self.env.read_text())
            cache.main("stats")
            self.assertEqual([c.args[0][1] for c in run.call_args_list[-2:]],
                             ["--zero-stats", "--show-stats"])
            self.assertTrue(all(c.kwargs["timeout"] > 0 for c in run.call_args_list))

    def test_rejected_installed_binary_and_unavailable_download(self) -> None:
        """An unusable runner tool and failed download leave ordinary compilers."""
        with patch.object(shutil, "which", return_value="/invalid/ccache"), \
                patch.object(subprocess, "run", side_effect=[OSError(), subprocess.TimeoutExpired("curl", 35)]) as run:
            cache.main("discover")
            self.assertEqual(run.call_args.args[0][0], "curl")
        self.assertFalse(self.path.exists())
        self.assertFalse(self.output.read_text())
        self.assertIn("warning", self.log.getvalue())
        self.assertEqual(self.env.read_text(), "CC=cc\nCXX=c++\n")

    def test_verified_binary(self) -> None:
        """Verify that only the matching executable reaches the private path."""
        archive = self.root / "ccache.tar.gz"
        with tarfile.open(archive, "w:gz") as tar:
            member = tarfile.TarInfo(f"ccache-{cache.VERSION}-darwin/ccache")
            member.size = 4
            tar.addfile(member, io.BytesIO(b"test"))
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        with patch.object(subprocess, "run"), patch.dict(cache.DIGESTS, darwin="bad"):
            with self.assertRaisesRegex(ValueError, "checksum"):
                cache._prebuilt(self.root, "darwin")
            self.assertFalse((self.root / "ccache").exists())
            cache.DIGESTS["darwin"] = digest
            binary = cache._prebuilt(self.root, "darwin")
            self.assertEqual(binary.read_bytes(), b"test")
            self.assertEqual(cache.ARCHIVES["macOS", "ARM64"], cache.ARCHIVES["macOS", "X64"])

    def test_prebuilt_activation_and_statistics_failure(self) -> None:
        """Publish the private directory after a probe and tolerate failed stats."""
        with patch.object(shutil, "which", return_value=None), \
                patch.object(cache, "_prebuilt", return_value=self.root / "ccache") as fetch, \
                patch.object(cache, "_probe") as probe:
            cache.main("discover")
            self.assertEqual(fetch.call_args.args[1], "darwin")
            probe.assert_called_once()
            self.assertEqual(self.path.read_text().strip(), str(fetch.call_args.args[0]))
            self.assertEqual(self.output.read_text(), "available=true\n")
        with patch.object(subprocess, "run", side_effect=subprocess.CalledProcessError(127, "ccache")):
            cache.main("stats")
        self.assertIn("Statistics unavailable", self.log.getvalue())

    def test_initialization_failure(self) -> None:
        """Keep stale wrappers cleared even when restored statistics fail."""
        with patch.object(shutil, "which", return_value="/bin/ccache"), \
                patch.object(cache, "_probe"), patch.object(subprocess, "run", side_effect=OSError()):
            cache.main("discover")
            cache.main("initialize")
        self.assertNotIn("enabled=true", self.output.read_text())
        self.assertEqual(self.env.read_text(), "CC=cc\nCXX=c++\n")

    def test_forced_uncached(self) -> None:
        """Explicit uncached qualification never probes or downloads binaries."""
        with patch.dict(os.environ, DISABLE_CCACHE="true"), patch.object(subprocess, "run") as run:
            cache.main("discover")
            run.assert_not_called()
        self.assertEqual(self.env.read_text(), "CC=cc\nCXX=c++\n")
        self.assertFalse(self.output.read_text())

    def test_only_optional_cache_steps_may_continue(self) -> None:
        """Ensure the standalone and shared jobs never tolerate a failed build."""
        for name in ("native-checks.yml", "ubuntu-deb-temp.yml"):
            workflow = (FLOWS / name).read_text()
            self.assertNotIn("brew install", workflow)
            self.assertNotIn(" ccache ", workflow)
            self.assertLess(workflow.index("native_cache.py restore"), workflow.index("compiler_cache.py initialize"))
            self.assertIn("steps.compiler-cache-init.outputs.enabled == 'true'", workflow)
            self.assertIn("steps.native-cache-download.outcome == 'success'", workflow)
            for step in workflow.split("      - name: ")[1:]:
                if "continue-on-error: true" in step:
                    self.assertTrue("cache" in step, step)
                    self.assertNotIn("cargo build", step)
                    self.assertNotIn("scripts/release/", step)
                    self.assertNotIn("scripts/qt-sdk.py check", step)
            self.assertIn("timeout-minutes: 60", workflow)

    def test_required_checks_reject_incomplete_packages(self) -> None:
        """Execute the aggregate shell gate for success, cancellation and failure."""
        workflow = (FLOWS / "ci.yml").read_text()
        gate = textwrap.dedent(workflow.split("      - name: Require every stage to succeed")[1].split("run: |")[1])
        env = dict(os.environ, CODEQL_RESULT="success", QUALITY_RESULT="success", VALIDATION_ROUTE="full",
                   PREFLIGHT_RESULT="skipped", NATIVE_RESULT="success", BASELINE_RESULT="success",
                   PACKAGE_RELEASE="true", RUN_NATIVE="true")
        for key, value in (("NATIVE_RESULT", "success"), ("NATIVE_RESULT", "failure"),
                           ("NATIVE_RESULT", "cancelled"), ("BASELINE_RESULT", "skipped"),
                           ("RUN_NATIVE", "false"), ("CODEQL_RESULT", "failure")):
            result = subprocess.run(["bash", "-e", "-c", gate], env={**env, key: value}, check=False)
            self.assertEqual(result.returncode == 0, value == "success", (key, value))
