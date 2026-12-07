#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Exercise the checkout's shared exclusions with Git's own ignore engine."""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[3]


class GitIgnoreTests(unittest.TestCase):
    """Check local outputs, legitimate inputs and the actual repository index."""

    def test_shared_rules_in_a_clean_checkout(self) -> None:
        """Test stageable files without tool-generated or developer-specific rules."""
        generated = (
            "build/example.o", "target/debug/deps/artifact", "apps/qt/target/debug/artifact",
            "local/python-qa/pyvenv.cfg", "local/benchmarks/pnm-codec/result.json",
            ".ruff_cache/CACHEDIR.TAG", "bindings/python/.ruff_cache/CACHEDIR.TAG",
            ".mypy_cache/CACHEDIR.TAG", "bindings/python/.mypy_cache/CACHEDIR.TAG",
            "local/mypy-cache/entry.json", "bindings/python/local/mypy-cache/entry.json",
        )
        visible = (
            "crates/core/build/qam_boundaries.rs", "tests/fixtures/codec/latency.bin",
            "bindings/python/pyproject.toml", "bindings/python/local/example.json",
            "development/architecture.md", "development/requirements.md", "development/checklist.md",
        )
        with tempfile.TemporaryDirectory() as directory:
            checkout = Path(directory)
            git = ["git", "-c", "core.excludesFile=" + os.devnull]
            subprocess.run([*git, "init", "--quiet", "--template="], cwd=checkout, check=True)
            shutil.copyfile(PROJECT / ".gitignore", checkout / ".gitignore")
            for name in (*generated, *visible):
                path = checkout / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.touch()

            # Verbose output identifies the rule owner even for otherwise hidden caches.
            matches = subprocess.check_output(
                [*git, "check-ignore", "--no-index", "-v", "--", *generated],
                cwd=checkout, text=True,
            ).splitlines()
            self.assertEqual(len(matches), len(generated))
            for match, name in zip(matches, generated):
                rule, matched = match.split("\t", 1)
                self.assertEqual(matched, name)
                self.assertEqual(rule.split(":", 1)[0], ".gitignore")

            # Exercise the same stage-all operation as git-save in the disposable checkout.
            subprocess.run([*git, "add", "--all"], cwd=checkout, check=True)
            staged = subprocess.check_output([*git, "ls-files"], cwd=checkout, text=True)
            self.assertEqual(set(staged.splitlines()), {".gitignore", *visible})

    def test_project_index_contains_no_linter_or_type_checker_cache(self) -> None:
        """Detect tracked caches independently of whether Git would ignore new files."""
        cache_paths = (":(glob)**/.ruff_cache/**", ":(glob)**/.mypy_cache/**",
                       ":(glob)**/local/mypy-cache/**")
        tracked = subprocess.check_output(["git", "ls-files", "--", *cache_paths],
                                          cwd=PROJECT, text=True)
        self.assertEqual(tracked, "", "Review each tracked cache with its owner")
