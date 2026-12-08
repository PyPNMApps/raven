#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Read native build contracts and verify effective Rust tools without provisioning."""

import argparse
import os
import re
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def rust_channel(root: Path) -> str:
    """Return the exact stable release selected for development and packaging."""
    channel = tomllib.loads((root / "rust-toolchain.toml").read_text())["toolchain"]["channel"]
    if not isinstance(channel, str) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", channel):
        raise ValueError("rust-toolchain.toml must select an exact stable Rust release (x.y.z)")
    return channel


def verify_declarations(root: Path) -> None:
    """Check each owned crate's compiler floor and both consumers of the wheel builder."""
    selected = tuple(map(int, rust_channel(root).split(".")))
    workspace = tomllib.loads((root / "Cargo.toml").read_text())["workspace"]
    workspace_minimum = workspace["package"]["rust-version"]
    for member in [*workspace["members"], "apps/qt", "bindings/python"]:
        manifest = root / member / "Cargo.toml"
        minimum = tomllib.loads(manifest.read_text())["package"]["rust-version"]
        if minimum == {"workspace": True} and member in workspace["members"]:
            minimum = workspace_minimum
        if minimum != workspace_minimum:
            raise ValueError(f"{manifest}: rust-version must match the workspace minimum {workspace_minimum}")
        if not re.fullmatch(r"[0-9]+\.[0-9]+(?:\.[0-9]+)?", minimum):
            raise ValueError(f"{manifest}: expected numeric rust-version")
        if tuple(map(int, minimum.split("."))) > selected:
            raise ValueError(f"{manifest}: rust-version {minimum} exceeds the selected compiler")
    wheel = tomllib.loads((root / "bindings/python/pyproject.toml").read_text())
    requirements = (root / "tools/validation/python-requirements.txt").read_text().splitlines()
    pins = [line for line in requirements if line.startswith("maturin==")]
    builders = [spec for spec in wheel["build-system"]["requires"] if re.match(r"^maturin\b", spec)]
    if len(pins) != 1 or builders != pins:
        raise ValueError("Project QA must use the maturin pin from bindings/python/pyproject.toml")


def verify_rust(root: Path, environment: dict[str, str] | None = None) -> dict[str, str]:
    """Return the checked build environment for Cargo, maturin and native packaging."""
    expected = rust_channel(root)
    env = dict(os.environ if environment is None else environment, RUSTUP_AUTO_INSTALL="0")
    cargo_home = root / "local/cargo"
    binary = "cargo.exe" if os.name == "nt" else "cargo"
    use_local = (cargo_home / "bin" / binary).is_file()
    if use_local:
        env.update(CARGO_HOME=str(cargo_home), RUSTUP_HOME=str(root / "local/rustup"))
        env["PATH"] = str(cargo_home / "bin") + os.pathsep + env.get("PATH", "")
    for tool in ("rustc", "cargo"):
        executable = str(cargo_home / "bin" / tool) if use_local else tool
        if tool == "rustc":
            executable = env.get("RUSTC") or env.get("CARGO_BUILD_RUSTC") or executable
        version = subprocess.check_output([executable, "--version"], cwd=root, env=env, text=True).strip()
        if version.split()[:2] != [tool, expected]:
            raise ValueError(f"Expected {tool} {expected} from rust-toolchain.toml, got {version}")
        print(version)
    return env


def main() -> int:
    """Expose the pin to setup, and verify native declarations/tools in full builds."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("rust-channel", "check"))
    action = parser.parse_args().action
    try:
        if action == "rust-channel":
            print(rust_channel(ROOT))
        else:
            verify_declarations(ROOT)
            verify_rust(ROOT)
    except (KeyError, OSError, TypeError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Toolchain check failed: {error}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
