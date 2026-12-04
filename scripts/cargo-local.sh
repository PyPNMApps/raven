#!/usr/bin/env bash
#
# Copyright 2026 PNM Viewer contributors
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
exec "${CARGO_HOME}/bin/cargo" "$@"
