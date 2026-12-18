#!/usr/bin/env python3
#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Exercise installer control flow in an isolated checkout with fake host tools."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[2]


class InstallerTests(unittest.TestCase):
    """Prevent system changes while checking installer modes and repeat setup."""

    def setUp(self) -> None:
        """Copy installer inputs and supply a supported fake Ubuntu host."""
        self.workspace = tempfile.TemporaryDirectory()
        self.addCleanup(self.workspace.cleanup)
        self.project = Path(self.workspace.name)
        for relative in ("install.sh", "scripts/install-development.sh", "scripts/platform_support.py", "platform-support.json", "tools/development/project_environment.py",
                         "scripts/fetch-development-dependencies.sh", "scripts/cargo-local.sh",
                         "tools/validation/toolchain.py", "rust-toolchain.toml"):
            destination = self.project / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(PROJECT_DIR / relative, destination)
        # Replace only the OS evidence source inside the disposable test copy.
        script = self.project / "scripts/install-development.sh"
        script.write_text(script.read_text().replace(
            "source /etc/os-release",
            "ID=ubuntu; VERSION_ID=24.04; PRETTY_NAME='Test Ubuntu'"))
        self.bin_dir = self.project / "fake-bin"
        self.bin_dir.mkdir()
        self.environment = dict(os.environ, PATH=f"{self.bin_dir}:{os.environ['PATH']}", HOME=str(self.project / "home"), XDG_CONFIG_HOME=str(self.project / "home/.config"))
        (self.project / "home").mkdir()
        self.command("uname", 'case "$1" in -s) echo Linux;; -m) echo x86_64;; esac')
        self.command("dpkg-query", "printf 'install ok installed'")

        # Model only the QA helper boundary; installer tests never download pip.
        self.command("python3", 'if [[ "$*" == *tools/validation/python_qa.py* ]]; then '
                     'printf "%s\\n" "$*" >> "' + str(self.project / 'qa-calls') + '"; exit 0; fi\n'
                     'exec "' + sys.executable + '" "$@"')
        for command in ("sudo", "curl"):
            self.command(command, f'echo {command} >> "{self.project}/forbidden"; exit 99')

    def command(self, name: str, body: str) -> None:
        """Create an executable fake host command for this isolated scenario."""
        target = self.bin_dir / name
        target.write_text(f"#!/bin/bash\n{body}\n")
        target.chmod(0o755)

    def run_installer(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        """Run from outside the checkout and return captured output/status."""
        return subprocess.run(
            ["bash", str(self.project / "install.sh"), *arguments],
            cwd="/tmp", env=self.environment, text=True, capture_output=True)

    def test_help_and_invalid_arguments(self) -> None:
        """Help succeeds; missing mode, unknown and conflicting options fail."""
        self.assertEqual(self.run_installer("--help").returncode, 0)
        for arguments in ((), ("--unknown",), ("--check",),
                          ("--development", "--check", "--dry-run")):
            self.assertEqual(self.run_installer(*arguments).returncode, 2)

    def test_dry_run_does_not_write_or_download(self) -> None:
        """Planning succeeds despite missing tools and does not create local/."""
        result = self.run_installer("--development", "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.project / "local").exists())
        self.assertFalse((self.project / "forbidden").exists())

    def test_floating_rust_pin_fails_before_provisioning(self) -> None:
        """A moving compiler must fail before any package installation or local writes."""
        (self.project / "rust-toolchain.toml").write_text('[toolchain]\nchannel="stable"\n')
        result = self.run_installer("--development", "--dry-run")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("exact stable", result.stderr)
        self.assertFalse((self.project / "forbidden").exists())
        self.assertFalse((self.project / "local").exists())

    def test_compiler_override_stops_before_installation(self) -> None:
        """A conflicting caller toolchain must fail before privileged or local setup."""
        self.environment["RUSTUP_TOOLCHAIN"] = "nightly"
        result = self.run_installer("--development")
        self.assertEqual(result.returncode, 2)
        self.assertIn("RUSTUP_TOOLCHAIN conflicts", result.stderr)
        self.assertFalse((self.project / "forbidden").exists())

    def test_native_qualified_compiler_override(self) -> None:
        """Accept the matching rustup host-qualified name from a developer shell."""
        selected = tomllib.loads((self.project / "rust-toolchain.toml").read_text())["toolchain"]["channel"]
        self.environment["RUSTUP_TOOLCHAIN"] = f"{selected}-x86_64-unknown-linux-gnu"
        result = self.run_installer("--development", "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.project / "local").exists())

    def test_missing_python_qa_fails_read_only_check(self) -> None:
        """Ready Rust cannot conceal missing mandatory local Python tooling."""
        target = self.project / "local/cargo/bin/rustup"
        target.parent.mkdir(parents=True)
        target.write_text("#!/bin/bash\nexit 0\n")
        target.chmod(0o755)
        self.command("python3", 'if [[ "$*" == *tools/validation/python_qa.py* ]]; then exit 17; fi\n'
                     'exec "' + sys.executable + '" "$@"')
        result = self.run_installer("--development", "--check")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn('Pinned local Python QA ready: 0', result.stdout)
        self.assertFalse((self.project / "forbidden").exists())
        self.assertFalse((self.project / 'local/python-qa').exists())

    def test_check_reports_missing_tools(self) -> None:
        """Checking an incomplete checkout fails without installation."""
        result = self.run_installer("--development", "--check")
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertFalse((self.project / "local").exists())
        self.assertFalse((self.project / "forbidden").exists())

    def test_unsupported_architecture(self) -> None:
        """Reject unsupported architectures before changing the environment."""
        self.command("uname", 'case "$1" in -s) echo Linux;; -m) echo riscv64;; esac')
        self.assertEqual(self.run_installer("--development").returncode, 2)
        self.assertFalse((self.project / "forbidden").exists())

    def test_retired_and_future_ubuntu_stop_before_setup(self) -> None:
        """Report the support decision before downloads, sudo or local writes."""
        script = self.project / "scripts/install-development.sh"
        baseline = script.read_text()
        for version, state in (("20.04", "RETIRED"), ("22.04", "RETIRED"), ("28.04", "NOT_VALIDATED")):
            with self.subTest(version=version):
                script.write_text(baseline.replace("VERSION_ID=24.04", "VERSION_ID=" + version))
                result = self.run_installer("--development")
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn(state, result.stderr)
                self.assertIn("24.04", result.stderr)
                self.assertFalse((self.project / "forbidden").exists())
                self.assertFalse((self.project / "local").exists())

    def test_jammy_development_packages(self) -> None:
        """Exercise the older GTK package name in an isolated active review window."""
        script = self.project / "scripts/install-development.sh"
        script.write_text(script.read_text().replace("VERSION_ID=24.04", "VERSION_ID=22.04"))
        approval = self.project / "home/.config/raven/development-host.json"
        approval.parent.mkdir(parents=True)
        entry = dict(project="raven", family="ubuntu", version="22.04", scope="development",
                     approved_by="fixture", owner="fixture", justification="test",
                     compatibility_obligations="test", validation="test", retirement_condition="test",
                     effective="2020-01-01", review="2099-01-01", host="another machine")
        approval.write_text(json.dumps(entry))
        self.assertEqual(self.run_installer("--development", "--dry-run").returncode, 2)
        entry["host"] = hashlib.sha256(b"raven:" + Path("/etc/machine-id").read_bytes().strip()).hexdigest()
        approval.write_text(json.dumps(entry))
        self.command("dpkg-query", "exit 1")
        result = self.run_installer("--development", "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Pinned local Python QA ready: 1", result.stdout)
        self.assertIn(" libgtk-3-0 ", result.stdout)
        self.assertNotIn("libgtk-3-0t64", result.stdout)
        self.assertFalse((self.project / "forbidden").exists())

    def test_unsupported_os(self) -> None:
        """Reject other Linux distributions before package installation."""
        script = self.project / "scripts/install-development.sh"
        script.write_text(script.read_text().replace("ID=ubuntu;", "ID=fedora;"))
        self.assertEqual(self.run_installer("--development").returncode, 2)
        self.assertFalse((self.project / "forbidden").exists())

    @unittest.skipIf(os.geteuid() == 0, "Installer intentionally rejects root")
    def test_package_failure_stops_setup(self) -> None:
        """Propagate apt privilege failure before downloading local tools."""
        self.command("dpkg-query", "exit 1")
        result = self.run_installer("--development")
        self.assertEqual(result.returncode, 99, result.stderr)
        self.assertEqual((self.project / "forbidden").read_text(), "sudo\n")
        self.assertFalse((self.project / "local").exists())

    @unittest.skipIf(os.geteuid() == 0, "Installer intentionally rejects root")
    def test_repeat_install_reuses_ready_tools(self) -> None:
        """Repeated setup avoids apt and downloads when prerequisites exist."""
        target = self.project / "local/cargo/bin/rustup"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text("#!/bin/bash\nexit 0\n")
        target.chmod(0o755)
        cargo = self.project / "local/cargo/bin/cargo"
        cargo.write_text('#!/bin/bash\nprintf "%s\\n" "$*" >> "' + str(self.project / 'fetches') + '"\n')
        cargo.chmod(0o755)
        for attempt in range(2):
            result = self.run_installer("--development")
            self.assertEqual(result.returncode, 0, (attempt, result.stderr))
        self.assertFalse((self.project / "forbidden").exists())
        self.assertIn('--check-tools', (self.project / 'qa-calls').read_text())
        self.assertNotIn('--setup', (self.project / 'qa-calls').read_text())
        self.assertEqual(list((self.project / "local").glob("development-install.*")), [])
        commands = (self.project / "fetches").read_text().splitlines()
        self.assertEqual(commands, [
            f"fetch --manifest-path {self.project / 'Cargo.toml'} --locked",
            f"fetch --manifest-path {self.project / 'apps/qt/Cargo.toml'} --locked",
            f"fetch --manifest-path {self.project / 'bindings/python/Cargo.toml'} --locked",
        ] * 2)

    @unittest.skipIf(os.geteuid() == 0, "Installer intentionally rejects root")
    def test_locked_fetch_failure_stops_development_setup(self) -> None:
        """Never report setup ready when pinned sources cannot be fetched."""
        tools = self.project / "local/cargo/bin"
        tools.mkdir(parents=True)
        for name, code in (("rustup", 0), ("cargo", 37)):
            command = tools / name
            command.write_text(f"#!/bin/bash\nexit {code}\n")
            command.chmod(0o755)
        result = self.run_installer("--development")
        self.assertEqual(result.returncode, 37, result.stderr)
        self.assertNotIn("locked sources ready", result.stdout)
        self.assertFalse((self.project / "forbidden").exists())


if __name__ == "__main__":
    unittest.main()
