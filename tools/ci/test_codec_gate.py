#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Source-bound codec gates and conservative benchmark policy using isolated repositories."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.validation import codec
from tools.validation.changes import ChangeSelection, snapshot
from tools.validation.codec_benchmark import (
    BenchmarkAPI,
    BenchmarkReport,
    Distribution,
    FixtureMeasurement,
    compare,
    memory_finding,
)

ROOT = Path(__file__).resolve().parents[2]


class CodecGateTests(unittest.TestCase):
    """No failed native/golden/parity check can authorize Git operations or stale reuse."""

    def setUp(self) -> None:
        """Own a small real Git checkout and ignored local output directory."""
        area = tempfile.TemporaryDirectory()
        self.addCleanup(area.cleanup)
        self.root = Path(area.name)
        self.git("init", "--initial-branch=master")
        self.git("config", "user.name", "QA fixture")
        self.git("config", "user.email", "qa@example.invalid")
        (self.root / ".gitignore").write_text("local/\n")
        (self.root / "source.rs").write_text("initial")
        self.git("add", "--all")
        self.git("commit", "-m", "initial")
        (self.root / "source.rs").write_text("pending source change")
        self.receipt = self.root / "local/validation/save.json"

    def git(self, *arguments: str) -> str:
        """Execute local fixture Git only; no remote is configured or contacted."""
        return subprocess.check_output(
            ["git", "-C", str(self.root), *arguments],
            stderr=subprocess.DEVNULL,
            text=True,
        )

    def test_relevant_unknown_and_docs_routing(self) -> None:
        """Golden/shared/unknown inputs cannot be mistaken for proven unrelated docs/UI."""
        for path, selected in [
            ("crates/core/src/pnm/codec/mod.rs", True),
            ("bindings/python/src/codec.rs", True),
            ("tests/fixtures/codec/golden.json", True),
            ("tools/validation/check.py", True),
            ("unknown-owner.py", True),
            ("docs/development/features/a.md", False),
            ("apps/qt/qml/Main.qml", False),
        ]:
            selection = ChangeSelection(
                head="head",
                baseline="base",
                changed=[path],
                route="full",
                reason="fixture",
            )
            self.assertEqual(codec.related(selection), selected)
            selection["baseline"] = None
            self.assertTrue(codec.related(selection))

    def test_rust_and_python_failures_are_preserved(self) -> None:
        """Each failure leaves a failed source-bound receipt, never a success token."""
        for reason in (
            "Rust golden failure",
            "Python parity failure",
            "Missing mandatory tool",
        ):
            with (
                patch.object(codec, "run_stage"),
                patch.object(codec, "correctness", side_effect=RuntimeError(reason)),
            ):
                with self.assertRaisesRegex(RuntimeError, reason):
                    codec.save(self.root, self.receipt)
            result = json.loads(self.receipt.read_text())
            self.assertEqual(result["status"], "failed")
            self.assertIn(reason, result["error"])
            with self.assertRaises(RuntimeError):
                codec.verify(self.root, self.receipt)

    def test_stale_receipt_and_mutation_during_checks_fail(self) -> None:
        """Both end-of-test and immediately-before-commit guards reject changed inputs."""
        with patch.object(codec, "run_stage"), patch.object(codec, "correctness"):
            codec.save(self.root, self.receipt)
            codec.verify(self.root, self.receipt)
        (self.root / "source.rs").write_text("changed")
        with self.assertRaisesRegex(RuntimeError, "stale"):
            codec.verify(self.root, self.receipt)

        def mutate(*arguments: object) -> None:
            (self.root / "source.rs").write_text("changed again")

        with (
            patch.object(codec, "run_stage"),
            patch.object(codec, "correctness", side_effect=mutate),
        ):
            with self.assertRaisesRegex(RuntimeError, "inputs changed"):
                codec.save(self.root, self.receipt)

    def test_stale_compiled_artifacts_block_benchmarking(self) -> None:
        """Source, driver and installed extension changes each invalidate tested-build evidence."""
        driver = self.root / "driver"
        extension = self.root / "extension.so"
        driver.write_bytes(b"tested driver")
        extension.write_bytes(b"tested extension")
        with (
            patch.object(
                codec, "source_identity", return_value="tested source"
            ) as source,
            patch.object(codec, "driver_path", return_value=driver),
            patch(
                "tools.validation.codec.subprocess.check_output",
                return_value=str(extension),
            ),
        ):
            codec.record_build(self.root, {})
            codec.verify_build(self.root, {})
            source.return_value = "changed source"
            with self.assertRaisesRegex(RuntimeError, "stale"):
                codec.verify_build(self.root, {})
            source.return_value = "tested source"
            driver.write_bytes(b"replaced driver")
            with self.assertRaisesRegex(RuntimeError, "stale"):
                codec.verify_build(self.root, {})
            driver.write_bytes(b"tested driver")
            extension.write_bytes(b"replaced extension")
            with self.assertRaisesRegex(RuntimeError, "stale"):
                codec.verify_build(self.root, {})

    def test_correctness_reuses_authoritative_suites_and_blocks_python_after_rust_failure(
        self,
    ) -> None:
        """Fast save runs the same core target/installed codec suite; failures stop dependent work."""
        with (
            patch.object(codec, "run_stage") as stage,
            patch.object(codec, "run_native") as native,
        ):
            codec.correctness(self.root, {})
        targets = [str(item.args[1]) for item in stage.call_args_list]
        self.assertTrue(any("test_pnm_codec" in target for target in targets))
        self.assertTrue(any("codec_cli" in target for target in targets))
        self.assertEqual(native.call_args.kwargs, {"pattern": "test_codec.py"})
        with (
            patch.object(codec, "run_stage", side_effect=RuntimeError("golden")),
            patch.object(codec, "run_native") as native,
        ):
            with self.assertRaises(RuntimeError):
                codec.correctness(self.root, {})
        native.assert_not_called()

    def test_local_performance_history_is_ignored_and_does_not_change_source_identity(
        self,
    ) -> None:
        """Normal staging omits all local timing/machine artifacts, including a baseline candidate."""
        before = snapshot(self.root)
        directory = self.root / "local/benchmarks/pnm-codec"
        directory.mkdir(parents=True)
        (directory / "history.jsonl").write_text('{"private":"machine measurements"}\n')
        self.assertEqual(snapshot(self.root), before)
        self.git("add", "--all")
        self.assertNotIn("benchmarks", self.git("ls-files"))

    def test_validation_uses_checkout_python_from_an_unactivated_shell(self) -> None:
        """Exercise both bootstrap routes without allowing a broken local venv to fall back."""
        for name in ("scripts/validation-python.sh", "scripts/platform_support.py", "platform-support.json"):
            dest = self.root / name
            dest.parent.mkdir(exist_ok=True, parents=True)
            shutil.copy2(ROOT / name, dest)
        launcher = self.root / "scripts/validation-python.sh"
        binary = self.root / "shell bin"
        binary.mkdir()
        host = binary / "python3"
        host.write_text("#!/bin/bash\nexec " + shlex_quote(sys.executable) + ' "$@"\n')
        host.chmod(0o755)
        env = dict(os.environ, PATH=str(binary) + os.pathsep + os.environ["PATH"])
        command = ["bash", str(launcher), "-c", "import sys,tomllib; print(sys.prefix)"]
        host_result = subprocess.run(command, env=env, check=True, capture_output=True, text=True)
        self.assertEqual(Path(host_result.stdout.strip()), Path(sys.prefix))
        host.write_text("#!/bin/bash\necho wrong-interpreter >&2\nexit 50\n")
        qa_env = self.root / "local/python-qa"
        subprocess.run([sys.executable, "-m", "venv", "--without-pip", str(qa_env)], check=True)
        child = ["bash", str(launcher), "-c",
                 "import subprocess; subprocess.run(['python', '-c', "
                 "'import sys,tomllib; print(sys.prefix)'], check=True)"]
        for invocation in (command, child):
            local_result = subprocess.run(invocation, env=env, check=True, capture_output=True, text=True)
            self.assertEqual(Path(local_result.stdout.strip()).resolve(), qa_env.resolve())
        policy_file = self.root / "platform-support.json"
        policy = json.loads(policy_file.read_text())
        policy["cpython"].update(minimum="9.0", supported=["9.0"], retired_through="8.9")
        policy_file.write_text(json.dumps(policy))
        retired = subprocess.run(command, env=env, capture_output=True, text=True)
        self.assertNotEqual(retired.returncode, 0)
        self.assertIn("RETIRED", retired.stderr)
        self.assertEqual(retired.stdout, "")
        executable = qa_env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        executable.unlink()
        broken = subprocess.run(command, env=env, capture_output=True, text=True)
        self.assertNotEqual(broken.returncode, 0)
        self.assertIn("QA interpreter missing", broken.stderr)
        self.assertNotIn("wrong-interpreter", broken.stderr)

    def test_actual_save_helper_cannot_commit_after_gate_failure(self) -> None:
        """A real copied helper invokes the new gate before commit; test shim replaces expensive work only."""
        for name in ("tools/git", "tools/security", "tools/validation", "scripts"):
            (self.root / name).mkdir(parents=True, exist_ok=True)
        shutil.copy2(
            ROOT / "tools/git/git-save.sh", self.root / "tools/git/git-save.sh"
        )
        for dependency in ("scripts/validation-python.sh", "scripts/platform_support.py", "platform-support.json"):
            shutil.copy2(ROOT / dependency, self.root / dependency)
        for file in (ROOT / "tools/validation").glob("*.py"):
            shutil.copy2(file, self.root / "tools/validation" / file.name)
        (self.root / "tools/security/pnm-mac-updater.py").write_text("pass\n")
        binary = self.root / "bin"
        binary.mkdir()
        shim = binary / "python3"
        program = """import os,sys
from unittest.mock import patch
from tools.validation import codec
reason=os.environ['GATE_FAILURE']
with patch.object(codec,'run_stage'),patch.object(codec,'correctness',side_effect=RuntimeError(reason) if reason!='pass' else None):
    raise SystemExit(codec.main())
"""
        wrapper = self.root / "test_gate.py"
        wrapper.write_text(program)
        shim.write_text(
            '#!/bin/bash\nif [[ "$1" == -m ]]; then\n  shift 2\n  exec '
            + shlex_quote(sys.executable)
            + " "
            + shlex_quote(str(wrapper))
            + ' "$@"\nfi\nexec '
            + shlex_quote(sys.executable)
            + ' "$@"\n'
        )
        shim.chmod(0o755)
        before = self.git("rev-parse", "HEAD")
        private = self.root / "local/benchmarks/pnm-codec"
        private.mkdir(parents=True, exist_ok=True)
        (private / "history.jsonl").write_text("private benchmark fixture")
        for reason in (
            "controlled Rust golden failure",
            "controlled Python parity failure",
            "missing mandatory tool",
            "pass",
        ):
            result = subprocess.run(
                [
                    "bash",
                    "tools/git/git-save.sh",
                    "--commit-msg",
                    "Feature: Controlled gate test",
                ],
                cwd=self.root,
                env=dict(
                    os.environ,
                    PATH=str(binary) + os.pathsep + os.environ["PATH"],
                    GATE_FAILURE=reason,
                ),
                text=True,
                capture_output=True,
            )
            if reason == "pass":
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertNotEqual(self.git("rev-parse", "HEAD"), before)
                self.assertNotIn("benchmarks", self.git("ls-files"))
            else:
                self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn(reason, result.stderr)
                self.assertEqual(self.git("rev-parse", "HEAD"), before)


def shlex_quote(value: str) -> str:
    """Quote test-only shell command arguments without interpreting paths as shell code."""
    import shlex

    return shlex.quote(value)


class BenchmarkPolicyTests(unittest.TestCase):
    """No accepted comparison without compatible conditions or repeatable distributions."""

    def report(self, median: int, mad: int = 1) -> BenchmarkReport:
        """Construct typed independent policy inputs; this is not a measured performance result."""
        timing = Distribution(
            samples=5,
            iterations=1,
            minimum_ns=median - 2,
            median_ns=median,
            maximum_ns=median + 2,
            p95_ns=None,
            mad_ns=mad,
            throughput_mib_s=1.0,
        )
        row = FixtureMeasurement(
            api=BenchmarkAPI.RUST,
            operations={"decode": timing},
            rss_bytes=[100] * 8,
            peak_rss_bytes=100,
            native_allocation_count=None,
            python_traced_current_bytes=None,
            python_traced_peak_bytes=None,
            file_type="PNN4",
            fixture_sha256="fixture",
            input_bytes=10,
            memory_finding="fixture",
        )
        return BenchmarkReport(
            schema_version=1,
            commit="source",
            source_sha256="hash",
            utc="time",
            compatibility="same",
            machine={},
            results=[row],
            comparison="unestablished",
        )

    def test_baseline_missing_or_incompatible_is_unestablished(self) -> None:
        """A candidate or another machine never silently establishes accepted performance."""
        current = self.report(100)
        self.assertEqual(compare(None, current), "unestablished")
        previous = self.report(100)
        previous["compatibility"] = "other"
        self.assertEqual(compare(previous, current), "unestablished")

    def test_distribution_policy_distinguishes_noise_and_gross_regression(self) -> None:
        """Relative shifts need nonoverlapping distributions; caller confirms a second run."""
        self.assertEqual(compare(self.report(100), self.report(110)), "compatible")
        self.assertEqual(compare(self.report(100), self.report(300)), "regression")
        self.assertEqual(
            compare(self.report(100, 100), self.report(300, 100)), "inconclusive"
        )
        self.assertIn("overlap", memory_finding([100] * 8))
        self.assertIn(
            "inconclusive", memory_finding([100, 100, 100, 100, 100, 100, 200, 200])
        )
