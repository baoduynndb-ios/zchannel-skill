#!/bin/sh
set -eu

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
skills_dir=$(CDPATH= cd -- "$script_dir/../.." && pwd -P)
superpowers="$skills_dir/zvideo-implementation/scripts/superpowers.py"
graphify="$skills_dir/zvideo-graphify/scripts/graphify.py"

for argument do
  case "$argument" in
    -h|--help)
      echo 'Usage: setup-tools.sh [--repo /path/to/ZaloApp] [--cache-dir /absolute/path] [--check]'
      echo 'Prepare and verify all three pinned tools after skills add; defaults to the current checkout.'
      exit 0
      ;;
  esac
done

[ -f "$superpowers" ] || {
  echo 'Missing zvideo-implementation. Install the complete zvideo bundle before running setup-tools.sh.' >&2
  exit 1
}
[ -f "$graphify" ] || {
  echo 'Missing zvideo-graphify. Install the complete zvideo bundle before running setup-tools.sh.' >&2
  exit 1
}
. "$script_dir/bootstrap.sh"
zchannel_bootstrap "$@" --tools-only

if [ "$zchannel_check" -eq 0 ]; then
  "$ZCHANNEL_PYTHON" -B "$script_dir/git-exclude.py" --repo "$ZVIDEO_REPO_ROOT"
  echo 'Preparing CodeGraph, Superpowers and Graphify...'
  "$script_dir/codegraph.sh" ensure
  "$ZCHANNEL_PYTHON" -B "$superpowers" ensure
  "$ZCHANNEL_PYTHON" -B "$graphify" ensure
else
  "$ZCHANNEL_PYTHON" -B "$script_dir/git-exclude.py" --repo "$ZVIDEO_REPO_ROOT" --check
fi

"$script_dir/codegraph.sh" check
"$ZCHANNEL_PYTHON" -B "$superpowers" check
"$ZCHANNEL_PYTHON" -B "$graphify" check
echo 'CodeGraph, Superpowers and Graphify are ready.'
