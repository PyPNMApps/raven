#!/usr/bin/env bash
#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
# Run Git validation with the interpreter selected for this checkout.
set -euo pipefail

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
qa_env="${script_dir}/../local/python-qa"
python=python3
if [[ -e "$qa_env" || -L "$qa_env" ]]; then
  case "$OSTYPE" in
    msys*|cygwin*) python="$qa_env/Scripts/python.exe" ;;
    *) python="$qa_env/bin/python" ;;
  esac
  if [[ ! -x "$python" ]]; then
    echo "RAVEN QA interpreter missing at $python. Recreate local/python-qa with a supported CPython." >&2
    exit 1
  fi
  export PATH="${python%/*}:$PATH"
fi
"$python" "$script_dir/platform_support.py" python
exec "$python" "$@"
