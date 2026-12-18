#!/usr/bin/env bash
#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
# Install Ubuntu native dependencies and isolated Rust development tools.
# --check and --dry-run never download, elevate privileges or change files.
set -euo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd -- "${SCRIPT_DIR}/.." && pwd)"
DEVELOPMENT=0
MODE=install

# Describe supported modes, system changes and project-local destinations.
# Return success without checking or changing the host.
usage() {
  cat <<'HELP'
Usage: ./install.sh --development [--check | --dry-run]
       ./install.sh --register-env [--check | --dry-run] [--replace]

  -d, --development  Install development tools (supported Ubuntu LTS)
      --check        Report missing prerequisites; exit 1 if incomplete
      --dry-run      Print setup plan without changing anything
  -h, --help         Show this help

Supports Linux x86_64 and ARM64. Install mode uses sudo apt-get for missing
system packages. Run as your normal user; Rust stays under local/.
Successful setup registers the checkout-root export in managed user Bash blocks,
with backups. No application services are changed.
HELP
}
for argument in "$@"; do
  case "$argument" in
    -d|--development) DEVELOPMENT=1 ;;
    --check|--dry-run)
      if [[ "$MODE" != install ]]; then
        printf 'Choose only one of --check or --dry-run.\n' >&2
        exit 2
      fi
      MODE="${argument#--}"
      ;;
    -h|--help) usage; exit 0 ;;
    *) printf 'Unknown option: %s\n' "$argument" >&2; usage >&2; exit 2 ;;
  esac
done
if [[ "$DEVELOPMENT" != 1 ]]; then
  usage >&2
  exit 2
fi
if [[ "$(uname -s)" != Linux || ! -r /etc/os-release ]]; then
  printf 'Supported hosts: supported Ubuntu LTS Linux.\n' >&2
  exit 2
fi
# shellcheck source=/dev/null
source /etc/os-release
# Prefer an existing supported interpreter when Jammy supplies Python 3.10.
if [[ "${ID:-}" == ubuntu && "${VERSION_ID:-}" == 22.04 ]]; then
  if [[ -x "${PROJECT_DIR}/local/python-qa/bin/python3" ]]; then
    export PATH="${PROJECT_DIR}/local/python-qa/bin:${PATH}"
  fi
fi
HOST_ARCH="$(uname -m)"
if ! command -v python3 >/dev/null; then
  echo 'Install the Ubuntu python3 package before running the RAVEN installer.' >&2
  exit 2
fi
python3 -B "${SCRIPT_DIR}/platform_support.py" ubuntu --development "${ID:-}" "${VERSION_ID:-}" "$HOST_ARCH"
python3 -B "${SCRIPT_DIR}/platform_support.py" python
RUST_VERSION="$(python3 -B "${PROJECT_DIR}/tools/validation/toolchain.py" rust-channel)"
if [[ -n "${RUSTUP_TOOLCHAIN:-}" && "${RUSTUP_TOOLCHAIN}" != "${RUST_VERSION}" &&
      "${RUSTUP_TOOLCHAIN}" != "${RUST_VERSION}-${HOST_ARCH}-unknown-linux-gnu" ]]; then
  printf 'RUSTUP_TOOLCHAIN conflicts with rust-toolchain.toml (%s). Unset it before setup.\n' "${RUST_VERSION}" >&2
  exit 2
fi
# Use the checked-in profile and components even for a matching shell override.
unset RUSTUP_TOOLCHAIN
export CARGO_HOME="${PROJECT_DIR}/local/cargo"
export RUSTUP_HOME="${PROJECT_DIR}/local/rustup"
export PATH="${CARGO_HOME}/bin:${PATH}"
GTK_RUNTIME=libgtk-3-0t64
if [[ "$VERSION_ID" == 22.04 ]]; then
  GTK_RUNTIME=libgtk-3-0
fi
PACKAGES=(
  ca-certificates curl git build-essential pkg-config libdbus-1-dev libssl-dev lld ccache patchelf
  cmake libgl-dev libegl1 libopengl0 libxkbcommon-x11-0
  libxcb-cursor0 libxcb-icccm4 libxcb-image0 libxcb-keysyms1
  libxcb-render-util0 libxcb-shape0 libxcb-randr0 libxcb-xfixes0
  libxcb-sync1 "$GTK_RUNTIME" libb2-1
  wget file xz-utils unzip python3 python3-dev python3-venv python3-pil shellcheck xvfb xauth
)
MISSING_PACKAGES=()
for package in "${PACKAGES[@]}"; do
  if [[ "$(dpkg-query -W -f='${Status}' "$package" 2>/dev/null || true)" != 'install ok installed' ]]; then
    MISSING_PACKAGES+=("$package")
  fi
done
RUST_READY=0
if [[ -x "${CARGO_HOME}/bin/rustup" ]] &&
   "${CARGO_HOME}/bin/rustup" run "$RUST_VERSION" rustc --version >/dev/null 2>&1 &&
   "${CARGO_HOME}/bin/rustup" run "$RUST_VERSION" cargo fmt --version >/dev/null 2>&1 &&
   "${CARGO_HOME}/bin/rustup" run "$RUST_VERSION" cargo clippy --version >/dev/null 2>&1; then
  RUST_READY=1
fi
printf 'Host: %s (%s)\n' "$PRETTY_NAME" "$HOST_ARCH"
printf 'Missing apt packages: %s\n' "${MISSING_PACKAGES[*]:-none}"
printf 'Local Rust %s ready: %s\n' "$RUST_VERSION" "$RUST_READY"
PYTHON_QA_READY=0
if PYTHONDONTWRITEBYTECODE=1 python3 -B "${PROJECT_DIR}/tools/validation/python_qa.py" --check-tools >/dev/null 2>&1; then
  PYTHON_QA_READY=1
fi
printf 'Pinned local Python QA ready: %s\n' "$PYTHON_QA_READY"
if [[ "$MODE" == check ]]; then
  [[ ${#MISSING_PACKAGES[@]} == 0 && "$RUST_READY" == 1 && "$PYTHON_QA_READY" == 1 ]]
  exit $?
fi
if [[ "$MODE" == dry-run ]]; then
  printf 'Would prepare pinned Ruff, mypy, maturin and Sphinx documentation tools in local/python-qa.\n'
  printf 'Would register the project-root export in managed Bash startup blocks.\n'
  bash "${SCRIPT_DIR}/fetch-development-dependencies.sh" --dry-run
  printf 'Would install missing Qt/build packages and Rust with rustfmt/Clippy.\nLocal tools: %s/local/; run scripts/setup-qt.sh separately for the Qt SDK.\n' "$PROJECT_DIR"
  exit 0
fi
if [[ "$EUID" == 0 ]]; then
  printf 'Run as your normal user, without sudo; apt alone uses sudo.\n' >&2
  exit 2
fi
if [[ ${#MISSING_PACKAGES[@]} -gt 0 ]]; then
  sudo apt-get update
  sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends "${MISSING_PACKAGES[@]}"
fi
mkdir -p "${PROJECT_DIR}/local"
TEMP_DIR="$(mktemp -d "${PROJECT_DIR}/local/development-install.XXXXXX")"
trap 'rm -rf -- "$TEMP_DIR"' EXIT
if [[ "$RUST_READY" != 1 ]]; then
  if [[ ! -x "${CARGO_HOME}/bin/rustup" ]]; then
    curl --proto '=https' --tlsv1.2 -fsSL https://sh.rustup.rs -o "${TEMP_DIR}/rustup-init.sh"
    bash "${TEMP_DIR}/rustup-init.sh" -y --no-modify-path --profile minimal --default-toolchain none
  fi
  (cd "${PROJECT_DIR}" && "${CARGO_HOME}/bin/rustup" toolchain install --no-self-update)
fi
bash "${SCRIPT_DIR}/fetch-development-dependencies.sh"
if [[ "$PYTHON_QA_READY" != 1 ]]; then
  python3 -B "${PROJECT_DIR}/tools/validation/python_qa.py" --setup
fi
bash "${PROJECT_DIR}/install.sh" --development --check
bash "${PROJECT_DIR}/install.sh" --register-env
printf 'Development tools and locked sources ready. Run scripts/cargo-local.sh test --workspace --features viewer/merlin-fec --locked.\n'
