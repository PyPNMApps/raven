#!/usr/bin/env bash
#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
# Route development setup or standalone CLI installation to focused modules.
# Arguments and exit status are forwarded unchanged. No default install action.
set -euo pipefail
PROJECT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

# Explicit environment-only action: no package setup, downloads or builds.
if [[ "${1:-}" == --register-env ]]; then
  shift
  environment_help=false
  for environment_option in "$@"; do
    case "$environment_option" in
      --check|--dry-run|--replace) ;;
      --help|-h) environment_help=true ;;
      *) printf 'Unknown environment option: %s\n' "$environment_option" >&2; exit 2 ;;
    esac
  done
  if [[ "$environment_help" == true ]]; then
    printf '%s\n' 'Usage: ./install.sh --register-env [--check | --dry-run] [--replace]'
    exit 0
  fi
  exec python3 -B "${PROJECT_DIR}/tools/development/project_environment.py" \
    --project-id raven --variable RAVEN_PROJECT_ROOT --root "${PROJECT_DIR}" "$@"
fi
if [[ "${1:-}" == "--cli" ]]; then
  shift
  exec bash "${PROJECT_DIR}/scripts/install-cli.sh" "$@"
fi
if [[ "${1:-}" == "--help" || "${1:-}" == "-h" ]]; then
  echo "CLI-only installation: ./install.sh --cli --prefix DIRECTORY"
  echo "Full toolkit/UI installation is not implemented yet."
fi
exec bash "${PROJECT_DIR}/scripts/install-development.sh" "$@"
