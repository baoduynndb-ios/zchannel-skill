#!/bin/sh
set -eu

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
. "$script_dir/skills/zvideo-discovery/scripts/bootstrap.sh"
zchannel_bootstrap "$@"
exec "$ZCHANNEL_PYTHON" -B "$script_dir/scripts/setup.py" "$@"
