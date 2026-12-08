#!/usr/bin/env bash
#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
# Run required local checks without committing, pushing or installing dependencies.
# Any failed or unavailable required check stops the gate with a nonzero status.
set -euo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
exec "${SCRIPT_DIR}/validation-python.sh" "${SCRIPT_DIR}/../tools/validation/check.py" "$@"
