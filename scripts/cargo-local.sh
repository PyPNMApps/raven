#!/usr/bin/env bash
#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
#
# Run Cargo with the ignored project-local toolchain.
# Forward all arguments and the Cargo exit status; do not install tools.
set -euo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd -- "${SCRIPT_DIR}/.." && pwd)"
export RUSTUP_HOME="${PROJECT_DIR}/local/rustup"
export CARGO_HOME="${PROJECT_DIR}/local/cargo"
export PATH="${CARGO_HOME}/bin:${PATH}"
# Match native validation defaults while preserving explicit caller overrides.
export CARGO_PROFILE_DEV_DEBUG="${CARGO_PROFILE_DEV_DEBUG-0}"
export CARGO_PROFILE_TEST_DEBUG="${CARGO_PROFILE_TEST_DEBUG-0}"
export CARGO_INCREMENTAL="${CARGO_INCREMENTAL-0}"
cd "${PROJECT_DIR}"
case "${1:-}" in
  build|test|check|clippy|run)
    python3 "${PROJECT_DIR}/tools/maintenance/rust_clean.py" --if-disk-full
    ;;
esac
# qt-build-utils probes for lld by name and otherwise selects deprecated
# gold. Native x86_64 GNU Rust already ships LLD in its linker search path.
# Restrict the fallback to Qt and leave caller-supplied flags/linkers alone.
if [[ "${OSTYPE}" == linux* && "${MACHTYPE}" == x86_64-* &&
      -z "${RUSTFLAGS+x}${CARGO_ENCODED_RUSTFLAGS+x}${CARGO_BUILD_RUSTFLAGS+x}" &&
      -z "${CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_RUSTFLAGS+x}${CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_LINKER+x}" ]] &&
   ! command -v lld >/dev/null; then
  previous=""
  for arg in "$@"; do
    [[ "${arg}" == -- ]] && break
    if [[ "${previous}" == --manifest-path || "${arg}" == --manifest-path=* ]] &&
       [[ "${arg#--manifest-path=}" -ef apps/qt/Cargo.toml ]]; then
      export CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_RUSTFLAGS="-C link-arg=-fuse-ld=lld"
      break
    fi
    previous="${arg}"
  done
fi
exec "${CARGO_HOME}/bin/cargo" "$@"
