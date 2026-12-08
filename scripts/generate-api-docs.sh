#!/usr/bin/env bash
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
# Build the public Python reference with the checkout's development interpreter.
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
case "${OSTYPE:-}" in
  msys*|cygwin*) python="$root/local/python-qa/Scripts/python.exe" ;;
  *) python="$root/local/python-qa/bin/python" ;;
esac
if [[ ! -x "$python" ]]; then
  echo "Prepare the checkout QA environment with tools/validation/python_qa.py --setup." >&2
  exit 1
fi
exec "$python" -I -B "$root/tools/validation/sphinx_docs.py" "$@"
