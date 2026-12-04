#!/bin/sh
set -eu

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
skills_dir=$(CDPATH= cd -- "$script_dir/../.." && pwd -P)
superpowers="$skills_dir/zvideo-implementation/scripts/superpowers.py"

for argument do
  case "$argument" in
    -h|--help)
      echo 'Usage: setup-tools.sh [--repo /path/to/ZaloApp] [--cache-dir /absolute/path] [--check]'
      echo 'Prepare and verify both pinned tools after skills add; defaults to the current checkout.'
      exit 0
      ;;
  esac
done

[ -f "$superpowers" ] || {
  echo 'Missing zvideo-implementation. Install all three zvideo skills before running setup-tools.sh.' >&2
  exit 1
}
. "$script_dir/bootstrap.sh"
zchannel_bootstrap "$@" --tools-only

if [ "$zchannel_check" -eq 0 ]; then
  "$ZCHANNEL_PYTHON" -B "$script_dir/git-exclude.py" --repo "$ZVIDEO_REPO_ROOT"
  echo 'Preparing CodeGraph and Superpowers...'
  "$script_dir/codegraph.sh" ensure
  "$ZCHANNEL_PYTHON" -B "$superpowers" ensure
else
  "$ZCHANNEL_PYTHON" -B "$script_dir/git-exclude.py" --repo "$ZVIDEO_REPO_ROOT" --check
fi

"$script_dir/codegraph.sh" check
"$ZCHANNEL_PYTHON" -B "$superpowers" check
echo 'CodeGraph and Superpowers are ready.'
