#!/bin/sh
set -eu

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
. "$script_dir/repo-root.sh"
repo_root=$(zvideo_repo_root)

if [ "$#" -lt 2 ] || [ -z "$1" ]; then
  echo 'usage: zrg.sh <pattern> <modules/<ZChannel-family-module>[/path]...>' >&2
  exit 2
fi

pattern=$1
shift
allowed_modules='|ZChannel|ZChannelCommon|ZChannelDomain|ZChannelFeatures|ZChannelVideoPlayer|ZChannelDesignSystem|ZChannelExternal|ZChannelExternalApi|ZChannelObjC|'

for candidate do
  case "$candidate" in
    modules/*) ;;
    *)
      echo "source search path must be inside a ZChannel family module: $candidate" >&2
      exit 2
      ;;
  esac

  relative=${candidate#modules/}
  module=${relative%%/*}
  case "$allowed_modules" in
    *"|$module|"*) ;;
    *)
      echo "unsupported ZChannel family module in search path: $candidate" >&2
      exit 2
      ;;
  esac

  module_root="$repo_root/modules/$module"
  candidate_path="$repo_root/$candidate"
  if [ ! -d "$module_root" ] || [ ! -e "$candidate_path" ] || [ -L "$candidate_path" ]; then
    echo "search path must be an existing non-symlink path inside a family module: $candidate" >&2
    exit 2
  fi

  module_root=$(CDPATH= cd -- "$module_root" && pwd -P)
  if [ -d "$candidate_path" ]; then
    resolved=$(CDPATH= cd -- "$candidate_path" && pwd -P)
  elif [ -f "$candidate_path" ]; then
    resolved_parent=$(CDPATH= cd -- "$(dirname "$candidate_path")" && pwd -P)
    resolved="$resolved_parent/$(basename "$candidate_path")"
  else
    echo "search path must name a file or directory: $candidate" >&2
    exit 2
  fi

  case "$resolved" in
    "$module_root"|"$module_root"/*) ;;
    *)
      echo "search path resolves outside its ZChannel family module: $candidate" >&2
      exit 2
      ;;
  esac
done

cd "$repo_root"
exec rg -n -- "$pattern" "$@"
