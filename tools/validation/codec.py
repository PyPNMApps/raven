#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Focused codec gates within the established validator; no duplicate test implementation."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import TypedDict

from tools.validation.changes import (
    ChangeSelection,
    classify,
    documentation_path,
    snapshot,
)
from tools.validation.execution import install_termination_handler, run_stage
from tools.validation.python_qa import interpreter, run_native

CODEC_BUILD_SETTINGS = (
    "RUSTFLAGS",
    "CARGO_ENCODED_RUSTFLAGS",
    "CARGO_BUILD_TARGET",
    "RUSTC",
    "CARGO_PROFILE_RELEASE_OPT_LEVEL",
    "CARGO_PROFILE_RELEASE_DEBUG",
    "CARGO_PROFILE_RELEASE_LTO",
    "CARGO_PROFILE_RELEASE_CODEGEN_UNITS",
    "CARGO_PROFILE_RELEASE_INCREMENTAL",
    "CARGO_PROFILE_RELEASE_PANIC",
    "MACOSX_DEPLOYMENT_TARGET",
)


class SaveReceipt(TypedDict):
    """Exact staged/working source identity and actual fast correctness outcome."""

    status: str
    source_sha256: str
    codec_selected: bool
    error: str | None


def related(selection: ChangeSelection) -> bool:
    """Conservatively select shared codec owners, defaulting unknown/missing baselines to checks.

    Proven documentation and UI/packaging-only changes preserve existing routing.
    Core, bindings, golden data, shared validation/Git/configuration or unknown
    files require correctness; selection failure can never silently skip it.
    """
    if selection["baseline"] is None:
        return True
    for name in selection["changed"]:
        if documentation_path(name):
            continue
        if name.startswith(("apps/qt/", "apps/viewer/", "packaging/", "docs/images/")):
            continue
        return True
    return False


def correctness(root: Path, environment: dict[str, str]) -> None:
    """Invoke the same authoritative Rust/installed golden suites used by the full push gate.

    No performance or sustained-memory suite runs here. Native tool absence,
    golden errors and parity failures propagate with retained stage diagnostics.
    """
    cargo = (
        str(root / "scripts/cargo-local.sh")
        if (root / "local/cargo/bin/cargo").exists()
        else "cargo"
    )
    run_stage(
        "Codec golden evidence",
        [sys.executable, "-m", "tools.validation.codec_golden"],
        root,
        environment,
    )
    run_stage(
        "Rust codec goldens",
        [cargo, "test", "--manifest-path", "crates/core/Cargo.toml", "--test", "test_pnm_codec", "--locked"],
        root,
        environment,
    )
    run_stage(
        "Rust codec CLI",
        [cargo, "test", "-p", "pnm-decode", "--test", "codec_cli", "--locked"],
        root,
        environment,
    )
    run_native(root, environment, pattern="test_codec.py")


def source_identity(root: Path, environment: dict[str, str]) -> str:
    """Hash compiled codec/binding/methodology inputs and explicit build settings."""
    digest = hashlib.sha256()
    names: set[Path] = set()
    for directory in ("crates/core", "bindings/python", "tests/fixtures/codec"):
        for path in (root / directory).rglob("*"):
            if path.is_file() and not any(
                part in ("target", "__pycache__", ".venv")
                for part in path.relative_to(root).parts
            ):
                names.add(path)
    names.update(
        root / name
        for name in (
            "Cargo.toml",
            "Cargo.lock",
            "rust-toolchain.toml",
            "tools/validation/codec_benchmark.py",
        )
    )
    for path in sorted(names):
        digest.update(path.relative_to(root).as_posix().encode() + b"\0")
        digest.update(path.read_bytes())
    for key in CODEC_BUILD_SETTINGS:
        digest.update(key.encode() + b"=" + environment.get(key, "").encode() + b"\0")
    return digest.hexdigest()


def driver_path(root: Path, environment: dict[str, str]) -> Path:
    """Locate the release parity/benchmark driver, respecting the existing Cargo target override."""
    target = Path(environment.get("CARGO_TARGET_DIR", str(root / "target")))
    if not target.is_absolute():
        target = root / target
    return (
        target
        / "release/examples"
        / ("pnm_codec.exe" if os.name == "nt" else "pnm_codec")
    )


def record_build(root: Path, environment: dict[str, str]) -> None:
    """Bind successfully tested optimized native artifacts to the exact codec source."""
    native = Path(
        subprocess.check_output(
            [
                str(interpreter(root)),
                "-I",
                "-c",
                "import raven_pnm._native; print(raven_pnm._native.__file__)",
            ],
            text=True,
            env=environment,
        ).strip()
    )
    receipt = root / "local/validation/codec-build.json"
    receipt.parent.mkdir(parents=True, exist_ok=True)
    receipt.write_text(
        json.dumps(
            {
                "source_sha256": source_identity(root, environment),
                "driver_sha256": hashlib.sha256(
                    driver_path(root, environment).read_bytes()
                ).hexdigest(),
                "extension_sha256": hashlib.sha256(native.read_bytes()).hexdigest(),
            },
            indent=2,
        )
        + "\n"
    )


def verify_build(root: Path, environment: dict[str, str]) -> None:
    """Reject stale/replaced native benchmark artifacts instead of measuring old implementations."""
    receipt = json.loads((root / "local/validation/codec-build.json").read_text())
    native = Path(
        subprocess.check_output(
            [
                str(interpreter(root)),
                "-I",
                "-c",
                "import raven_pnm._native; print(raven_pnm._native.__file__)",
            ],
            text=True,
            env=environment,
        ).strip()
    )
    if (
        receipt.get("source_sha256") != source_identity(root, environment)
        or receipt.get("driver_sha256")
        != hashlib.sha256(driver_path(root, environment).read_bytes()).hexdigest()
        or receipt.get("extension_sha256")
        != hashlib.sha256(native.read_bytes()).hexdigest()
    ):
        raise RuntimeError(
            "Codec benchmark artifacts are stale; run native QA to rebuild and test them"
        )


def performance(root: Path, environment: dict[str, str]) -> None:
    """Run bounded sequential optimized measurements; detailed history remains ignored/local."""
    run_stage(
        "Codec performance smoke",
        [str(interpreter(root)), "-m", "tools.validation.codec_benchmark"],
        root,
        environment,
    )


def save(root: Path, receipt: Path) -> None:
    """Validate the exact staged/working inputs, retaining an explicit failure/success receipt.

    The helper stages first. This snapshot and a second immediately before Git
    commit reject source/index mutations; no old success receipt authorizes work.
    """
    if receipt.is_symlink():
        raise ValueError("Save receipt must not be a symbolic link")
    receipt = receipt.resolve()
    if (
        not receipt.is_relative_to((root / "local/validation").resolve())
        or receipt.is_symlink()
    ):
        raise ValueError("Save receipt must be an ignored local validation file")
    subprocess.run(
        ["git", "-C", str(root), "check-ignore", "-q", str(receipt)], check=True
    )
    receipt.parent.mkdir(parents=True, exist_ok=True)
    directory = Path(tempfile.mkdtemp(prefix="codec-save-", dir=receipt.parent))
    environment = os.environ.copy()
    environment["RAVEN_VALIDATION_LOG_DIR"] = str(directory)
    original = snapshot(root)
    result = SaveReceipt(
        status="failed", source_sha256=original, codec_selected=True, error=None
    )
    try:
        selected = classify(root, base_ref="HEAD")
        result["codec_selected"] = related(selected)
        run_stage(
            "Original ARC",
            [sys.executable, "tools/development/arc.py", "--check-changes"],
            root,
            environment,
        )
        if result["codec_selected"]:
            correctness(root, environment)
        if snapshot(root) != original:
            raise RuntimeError("Codec save inputs changed; refusing stale validation")
        result["status"] = "passed"
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        result["error"] = str(error)
        raise
    finally:
        receipt.write_text(json.dumps(result, indent=2) + "\n")
        (directory / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    print("Codec save gate passed; selected:", result["codec_selected"])


def verify(root: Path, receipt: Path) -> None:
    """Reject absent, failed or stale receipts immediately before the existing commit operation."""
    if receipt.is_symlink() or not receipt.resolve().is_relative_to(
        (root / "local/validation").resolve()
    ):
        raise ValueError("Invalid local save receipt")
    document = json.loads(receipt.read_text())
    if document.get("status") != "passed" or document.get("source_sha256") != snapshot(
        root
    ):
        raise RuntimeError("Codec save receipt is failed or stale")


def main() -> int:
    """Perform or verify a local save gate; neither mode commits, pushes or publishes."""
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--save", action="store_true")
    mode.add_argument("--verify", action="store_true")
    parser.add_argument("--receipt", required=True, type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    try:
        if args.save:
            save(root, args.receipt)
        else:
            verify(root, args.receipt)
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        print("Codec gate failed:", error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    install_termination_handler()
    raise SystemExit(main())
