#!/bin/sh
set -eu

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
script_path="$script_dir/$(basename -- "$0")"
. "$script_dir/repo-root.sh"
repo_root=$(zvideo_repo_root)
if [ -n "${ZVIDEO_AGENT_CACHE_DIR:-}" ]; then
  cache_root=$ZVIDEO_AGENT_CACHE_DIR
elif [ -n "${XDG_CACHE_HOME:-}" ]; then
  cache_root="$XDG_CACHE_HOME/zvideo-agent-tools"
elif [ "$(uname -s)" = Darwin ]; then
  cache_root="$HOME/Library/Caches/ZVideoAgentTools"
else
  cache_root="$HOME/.cache/zvideo-agent-tools"
fi
case "$cache_root" in
  /*) ;;
  *) echo 'ZVideo agent cache path must be absolute.' >&2; exit 1 ;;
esac
if ! command -v python3 >/dev/null 2>&1; then
  echo 'CodeGraph helper requires python3 to validate the cache path before creating it.' >&2
  exit 1
fi
cache_root=$(python3 -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "$cache_root")
case "$cache_root" in
  "$repo_root"|"$repo_root"/*)
    echo 'ZVideo agent cache must be outside the repository so ZBuck cannot scan installed tools.' >&2
    exit 1
    ;;
esac
install_root="$cache_root/codegraph"
cli="$install_root/bin/codegraph"
expected_version=1.6.2

case "${1:-}" in
  check|ensure|prepare|prepare-all|explore|_install-cli|_prepare-locked|_explore-locked)
    action=$1
    shift
    ;;
  *)
    echo 'usage: codegraph.sh check | ensure | prepare <module> | prepare-all | explore <module> <query>' >&2
    exit 2
    ;;
esac

module_path() {
  case "$1" in
    ZChannel|ZChannelCommon|ZChannelDomain|ZChannelFeatures|ZChannelVideoPlayer|ZChannelDesignSystem|ZChannelExternal|ZChannelExternalApi|ZChannelObjC)
      printf '%s/modules/%s\n' "$repo_root" "$1"
      ;;
    *)
      echo "unsupported Vertical/ZVideo module: $1" >&2
      exit 2
      ;;
  esac
}

export TMPDIR="$install_root/tmp"
export CODEGRAPH_TELEMETRY=0 DO_NOT_TRACK=1 CODEGRAPH_NO_UPDATE_CHECK=1
export CODEGRAPH_DIR=.codegraph

install_cli() {
  installed_version=''
  if [ -x "$cli" ]; then
    installed_version=$("$cli" version 2>/dev/null || true)
  fi
  [ "$installed_version" = "$expected_version" ] && return 0

  installer="$install_root/install-v$expected_version.sh"
  installer_tmp="$install_root/tmp/install-v$expected_version.$$"
  curl -fsSL --retry 2 --max-time 60 \
    "https://raw.githubusercontent.com/colbymchenry/codegraph/v$expected_version/install.sh" \
    -o "$installer_tmp"
  mv -f "$installer_tmp" "$installer"

  CODEGRAPH_VERSION="v$expected_version" \
  CODEGRAPH_INSTALL_DIR="$install_root/bundle" \
  CODEGRAPH_BIN_DIR="$install_root/bin" \
    sh "$installer"

  installed_version=$("$cli" version 2>/dev/null || true)
  if [ "$installed_version" != "$expected_version" ]; then
    echo "CodeGraph install did not produce pinned version $expected_version (found '${installed_version:-unavailable}')" >&2
    exit 1
  fi
}

check_cli_version() {
  installed_version=$("$cli" version 2>/dev/null || true)
  if [ "$installed_version" != "$expected_version" ]; then
    echo "CodeGraph version check failed: expected $expected_version, found '${installed_version:-unavailable}'" >&2
    exit 1
  fi
}

ensure_cli() {
  if ! command -v lockf >/dev/null 2>&1; then
    echo 'CodeGraph helper requires lockf to serialize installation and index updates.' >&2
    exit 1
  fi
  lockf -t 300 "$install_root/locks/install.lock" env ZVIDEO_CODEGRAPH_LOCK=install "$script_path" _install-cli
  check_cli_version
}

is_wsl_windows_drive() {
  module_dir=$1
  case "$module_dir" in
    /mnt/[A-Za-z]|/mnt/[A-Za-z]/*) ;;
    *) return 1 ;;
  esac
  [ -r /proc/version ] && grep -Eiq 'microsoft|wsl' /proc/version 2>/dev/null
}

guard_new_index_scope() {
  module_dir=$1

  if [ "${CODEGRAPH_NO_WATCH:-}" = 1 ]; then
    echo 'CodeGraph init is disabled because CODEGRAPH_NO_WATCH=1 can trigger a Git-hook fallback outside Vertical/ZVideo. Existing indexes may still be synced and queried.' >&2
    exit 1
  fi

  if [ "${CODEGRAPH_FORCE_WATCH:-}" != 1 ] && is_wsl_windows_drive "$module_dir"; then
    echo 'CodeGraph init is disabled for WSL Windows-drive paths because the disabled watcher can trigger a Git-hook fallback outside Vertical/ZVideo. Existing indexes may still be synced and queried.' >&2
    exit 1
  fi
}

prepare_locked() {
  module_dir=$(module_path "$1")
  if [ -f "$module_dir/.codegraph/codegraph.db" ]; then
    "$cli" sync "$module_dir"
  else
    guard_new_index_scope "$module_dir"
    "$cli" init --yes "$module_dir"
  fi
}

with_module_lock() {
  module=$1
  shift
  lockf -t 300 "$install_root/locks/$module.lock" env "ZVIDEO_CODEGRAPH_LOCK=$module" "$@"
}

prepare_module() {
  module=$1
  module_path "$module" >/dev/null
  with_module_lock "$module" "$script_path" _prepare-locked "$module"
}

case "$action" in
  _install-cli)
    [ "$#" -eq 0 ] || { echo 'internal install action takes no arguments' >&2; exit 2; }
    [ "${ZVIDEO_CODEGRAPH_LOCK:-}" = install ] || { echo 'internal install action must run under its lock' >&2; exit 2; }
    install_cli
    exit
    ;;
  _prepare-locked)
    [ "$#" -eq 1 ] || { echo 'internal prepare action needs one module' >&2; exit 2; }
    [ "${ZVIDEO_CODEGRAPH_LOCK:-}" = "$1" ] || { echo 'internal prepare action must run under its module lock' >&2; exit 2; }
    prepare_locked "$1"
    exit
    ;;
  _explore-locked)
    [ "$#" -ge 2 ] || { echo 'internal explore action needs a module and query' >&2; exit 2; }
    module=$1
    [ "${ZVIDEO_CODEGRAPH_LOCK:-}" = "$module" ] || { echo 'internal explore action must run under its module lock' >&2; exit 2; }
    module_dir=$(module_path "$module")
    shift
    prepare_locked "$module"
    "$cli" explore --path "$module_dir" -- "$@"
    exit
    ;;
esac

case "$action" in
  check)
    [ "$#" -eq 0 ] || { echo 'check takes no arguments' >&2; exit 2; }
    check_cli_version
    printf '%s\n' "$expected_version"
    exit
    ;;
  ensure)
    [ "$#" -eq 0 ] || { echo 'ensure takes no arguments' >&2; exit 2; }
    ;;
  prepare)
    [ "$#" -eq 1 ] || { echo 'prepare needs one module' >&2; exit 2; }
    module_path "$1" >/dev/null
    ;;
  prepare-all)
    [ "$#" -eq 0 ] || { echo 'prepare-all takes no arguments' >&2; exit 2; }
    ;;
  explore)
    [ "$#" -ge 2 ] || { echo 'explore needs a module and query' >&2; exit 2; }
    module_path "$1" >/dev/null
    ;;
esac

mkdir -p "$cache_root"
created_cache_root=$(CDPATH= cd -- "$cache_root" && pwd -P)
case "$created_cache_root" in
  "$repo_root"|"$repo_root"/*)
    echo 'ZVideo agent cache must be outside the repository so ZBuck cannot scan installed tools.' >&2
    exit 1
    ;;
esac
mkdir -p "$install_root/bin" "$install_root/locks" "$install_root/tmp"
ensure_cli

case "$action" in
  ensure)
    check_cli_version
    printf '%s\n' "$expected_version"
    ;;
  prepare)
    prepare_module "$1"
    ;;
  prepare-all)
    for module in ZChannel ZChannelCommon ZChannelDomain ZChannelFeatures ZChannelVideoPlayer ZChannelDesignSystem ZChannelExternal ZChannelExternalApi ZChannelObjC; do
      prepare_module "$module"
    done
    ;;
  explore)
    module=$1
    shift
    with_module_lock "$module" "$script_path" _explore-locked "$module" "$@"
    ;;
esac
