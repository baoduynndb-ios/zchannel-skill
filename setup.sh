#!/bin/sh
set -eu

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
if ! command -v python3 >/dev/null 2>&1; then
  echo 'Python 3.9+ is required. On macOS: brew install python' >&2
  exit 1
fi
exec python3 -B "$script_dir/scripts/setup.py" "$@"
