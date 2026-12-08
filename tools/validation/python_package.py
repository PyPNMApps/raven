#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Standalone native wheel building/content audit shared by QA and build-only OS jobs."""

import argparse
import hashlib
import json
import os
import platform
import zipfile
from pathlib import Path
from typing import TypeAlias

from scripts.platform_support import POLICY, require_ubuntu
from tools.validation.execution import run_stage

PythonWheelPath: TypeAlias = Path

# Project primary-artifact policy, also enforced by scripts/release/common.py.
# Importing that module loads Qt tooling; standalone wheel builds must remain independent.
MAX_WHEEL_BYTES = 75_000_000


def audit_wheel(path: PythonWheelPath) -> None:
    """Require the expected stable ABI and reject desktop/source/path-traversal payloads.

    Only the Python package and its distribution metadata belong in the wheel.
    This archive inspection supplements actual native install/import tests; it
    cannot establish another platform's runtime compatibility.
    """
    minimum = POLICY["cpython"]["minimum"]
    abi_tag = "cp" + minimum.replace(".", "")
    if path.suffix != ".whl" or path.stem.split("-")[-3:-1] != [abi_tag, "abi3"]:
        raise ValueError(f"Expected a CPython {minimum} stable-ABI native wheel")
    if path.stat().st_size > MAX_WHEEL_BYTES:
        raise ValueError("Python wheel exceeds project artifact budget")
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if (
            len(names) != len(set(names))
            or sum(info.file_size for info in archive.infolist()) > 2 * MAX_WHEEL_BYTES
        ):
            raise ValueError("Duplicate or oversized Python wheel entries")
        for name in names:
            parts = Path(name).parts
            if not parts or Path(name).is_absolute() or ".." in parts or "\\" in name:
                raise ValueError("Unsafe Python wheel path")
            if parts[0] != "raven_pnm" and not parts[0].endswith(".dist-info"):
                raise ValueError("Unexpected source/desktop payload in Python wheel")
            if any(
                token in name.lower()
                for token in ("qt6", "qml", "pyside", "raven-desktop")
            ):
                raise ValueError("Desktop dependency leaked into standalone wheel")
        required = {
            "raven_pnm/__init__.py",
            "raven_pnm/codec.py",
            "raven_pnm/py.typed",
            "raven_pnm/_native.pyi",
            "raven_pnm/NOTICE",
            "raven_pnm/THIRD_PARTY_LICENSES.txt",
            "raven_pnm/license-provenance.json",
        }
        if not required.issubset(names) or not any(
            name.startswith("raven_pnm/_native") and name.endswith((".so", ".pyd"))
            for name in names
        ):
            raise ValueError(
                "Standalone wheel lacks required API, notices or native extension"
            )
        provenance = json.loads(archive.read("raven_pnm/license-provenance.json"))
        if (
            provenance.get("bundle_sha256")
            != hashlib.sha256(
                archive.read("raven_pnm/THIRD_PARTY_LICENSES.txt")
            ).hexdigest()
        ):
            raise ValueError(
                "Native dependency license bundle differs from reviewed provenance"
            )


def build_wheel(
    root: Path, python: Path, destination: Path, environment: dict[str, str]
) -> PythonWheelPath:
    """Build one fresh optimized locked native wheel and audit it before returning.

    destination must be empty; never reuse a stale wheel or add Qt prerequisites.
    Existing timed execution owns diagnostics and process cancellation.
    """
    destination.mkdir(parents=True, exist_ok=True)
    if any(destination.iterdir()):
        raise ValueError("Use an empty wheel output directory")
    run_stage(
        "Python native wheel",
        [
            str(python),
            "-m",
            "maturin",
            "build",
            "--release",
            "--manifest-path",
            "bindings/python/Cargo.toml",
            "--locked",
            "--interpreter",
            str(python),
            "--out",
            str(destination),
        ],
        root,
        environment,
    )
    wheels = list(destination.glob("*.whl"))
    if len(wheels) != 1:
        raise RuntimeError("Expected exactly one freshly built native wheel")
    audit_wheel(wheels[0])
    return wheels[0]


def main() -> None:
    """Build a standalone wheel using configured local pinned tools; never publish it."""
    from tools.validation.python_qa import check_tools, interpreter

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", required=True, type=Path, help="New/empty wheel output directory"
    )
    args = parser.parse_args()
    if platform.system() == "Linux":
        distro = platform.freedesktop_os_release()
        require_ubuntu(distro["ID"], distro["VERSION_ID"], platform.machine(), producer=True)
    root = Path(__file__).resolve().parents[2]
    environment = os.environ.copy()
    check_tools(root, environment)
    if (root / "local/cargo/bin/cargo").exists():
        environment.update(
            CARGO_HOME=str(root / "local/cargo"), RUSTUP_HOME=str(root / "local/rustup")
        )
        environment["PATH"] = (
            str(root / "local/cargo/bin") + os.pathsep + environment["PATH"]
        )
    wheel = build_wheel(root, interpreter(root), args.output.resolve(), environment)
    print("Built standalone Python wheel:", wheel.name)


if __name__ == "__main__":
    main()
