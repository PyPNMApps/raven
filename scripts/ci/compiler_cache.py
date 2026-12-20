#!/usr/bin/env python3
#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Select optional C/C++ caching on hosted Linux and Mac runners."""
import hashlib
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

# Official release archives. Darwin ships a universal Intel and arm64 executable.
VERSION = "4.14.4"
ARCHIVES = {
    ("macOS", "X64"): "darwin",
    ("macOS", "ARM64"): "darwin",
    ("Linux", "X64"): "linux-x86_64-glibc",
}
DIGESTS = {
    "darwin": "de1429cbcd37d761c5b01153aa99f6f7df7b9a6796d0bd6661bea72782954c72",
    "linux-x86_64-glibc": "239cfd2344a3de92629c7a517fea55f6d81f72bfcfae16075e6415628a57202a",
}
OPTIONAL_ERRORS = (OSError, ValueError, subprocess.SubprocessError, tarfile.TarError)


def _prebuilt(directory: Path, platform: str) -> Path:
    """Install only the pinned executable into a private runner directory.

    Fail before extraction on a download error or digest mismatch. Never invoke
    a package resolver or source build, even on a previously unseen runner.
    """
    name = f"ccache-{VERSION}-{platform}"
    archive = directory / "ccache.tar.gz"
    url = f"https://github.com/ccache/ccache/releases/download/v{VERSION}/{name}.tar.gz"
    subprocess.run(["curl", "-fsSL", "--max-time", "30", "--max-filesize", "16777216",
                    "--output", str(archive), url], check=True, timeout=35)
    if hashlib.sha256(archive.read_bytes()).hexdigest() != DIGESTS[platform]:
        raise ValueError("ccache archive checksum mismatch")
    binary = directory / "ccache"
    with tarfile.open(archive, "r:gz") as source:
        member = source.extractfile(f"{name}/ccache")
        if member is None:
            raise ValueError("ccache executable unavailable")
        with member, binary.open("xb") as output:
            shutil.copyfileobj(member, output)
    binary.chmod(0o700)
    return binary


def _probe(binary: Path, directory: Path) -> None:
    """Exercise both wrappers before exporting any compiler overrides.

    Use a temporary cache to isolate discovery from subsequent artifact restore.
    A missing compiler still fails the actual mandatory build.
    """
    env = dict(os.environ, CCACHE_DIR=str(directory / "probe"))
    subprocess.run([binary, "--version"], check=True, timeout=5, env=env)
    for compiler, suffix in (("cc", "c"), ("c++", "cpp")):
        source = directory / f"test.{suffix}"
        source.write_text("int main(void) { return 0; }\n")
        subprocess.run([binary, compiler, "-c", source, "-o", source.with_suffix(".o")],
                       check=True, timeout=15, env=env)


def _append(key: str, value: str) -> None:
    with Path(os.environ[key]).open("a", encoding="utf-8") as stream:
        print(value, file=stream)


def _discover() -> None:
    """Reset stale wrappers and announce a usable executable for later steps.

    Only add a private prebuilt directory to PATH after the native probe passes.
    An unavailable binary leaves the ordinary compiler configuration in force.
    """
    _append("GITHUB_ENV", "CC=cc\nCXX=c++")
    if os.environ.get("DISABLE_CCACHE") == "true":
        print("Compiler cache disabled for qualification. Using cc and c++.")
        return
    directory = Path(tempfile.mkdtemp(prefix="raven-ccache-", dir=os.environ["RUNNER_TEMP"]))
    existing = shutil.which("ccache")
    if existing:
        try:
            _probe(Path(existing), directory)
        except OPTIONAL_ERRORS as error:
            print(f"Existing ccache unusable ({error}). Checking pinned binary.")
        else:
            print(f"Using runner ccache at {existing}")
            _append("GITHUB_OUTPUT", "available=true")
            return
    platform = ARCHIVES.get((os.environ["RUNNER_OS"], os.environ["RUNNER_ARCH"]))
    if not platform:
        raise ValueError("no approved archive for this platform")
    _probe(_prebuilt(directory, platform), directory)
    _append("GITHUB_PATH", str(directory))
    _append("GITHUB_OUTPUT", "available=true")
    print(f"Using verified ccache {VERSION} for {platform}")


def _initialize() -> None:
    """Activate wrappers only after the restored cache accepts initialization.

    Reset counters after restoration so statistics cover only this run.
    """
    root = Path(os.environ["GITHUB_WORKSPACE"])
    settings = {"CCACHE_DIR": str(root / "local/ccache"), "CCACHE_BASEDIR": str(root),
                "CCACHE_COMPILERCHECK": "content", "CCACHE_MAXSIZE": "512M"}
    subprocess.run(["ccache", "--zero-stats"], env={**os.environ, **settings},
                   timeout=15, check=True)
    _append("GITHUB_ENV", "\n".join(f"{k}={v}" for k, v in settings.items()) +
            "\nCC=ccache cc\nCXX=ccache c++")
    _append("GITHUB_OUTPUT", "enabled=true")
    print("Compiler cache enabled for cc and c++.")


def _stats() -> None:
    subprocess.run(["ccache", "--show-stats"], timeout=10, check=True)


def main(action: str) -> None:
    """Run one optional cache operation, diagnosing failures outside the build.

    The mandatory compiler, package and test commands remain separate steps.
    A statistics error cannot change the outcome of an earlier build.
    """
    try:
        {"discover": _discover, "initialize": _initialize, "stats": _stats}[action]()
    except OPTIONAL_ERRORS as error:
        fallback = "Statistics unavailable." if action == "stats" else "Using cc and c++."
        print(f"::warning::Optional ccache {action} failed ({error}). {fallback}")


if __name__ == "__main__":
    main(sys.argv[1])
