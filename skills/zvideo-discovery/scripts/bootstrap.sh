#!/bin/sh

zchannel_usage() {
  cat <<'EOF'
Usage: setup.sh --repo /path/to/ZaloApp [options]
  --agent codex|claude-code|antigravity  Select an agent; repeat as needed (default: all three)
  --project                            Install skills in the checkout instead of globally
  --cache-dir /absolute/path            Select a tool cache outside the checkout
  --check                               Check only; no downloads or installs
  --tools-only                          Prepare/check CodeGraph, Superpowers and Graphify only
  -h, --help                            Show this help

On macOS, missing Python 3.9+, Node 22.20.0+/npm, Git and ripgrep are installed
through Homebrew. Homebrew is installed if needed and may request administrator
authorization. --check never installs Homebrew or other prerequisites.
EOF
}

zchannel_install_graphify_python() {
  [ "$(uname -s)" = Darwin ] || { echo 'Install Python 3.11.5–3.14 or set ZVIDEO_GRAPHIFY_PYTHON.' >&2; return 1; }
  zchannel_brew=$(zchannel_find_tool brew || true)
  if [ -z "$zchannel_brew" ]; then
    zchannel_install_homebrew >&2 || return 1
    zchannel_brew=$(zchannel_find_tool brew || true)
  fi
  [ -n "$zchannel_brew" ] || { echo 'Homebrew is required to install Graphify Python.' >&2; return 1; }
  export HOMEBREW_NO_ANALYTICS=1 HOMEBREW_NO_INSTALL_CLEANUP=1 HOMEBREW_NO_INSTALLED_DEPENDENTS_CHECK=1
  unset HOMEBREW_NO_INSTALL_UPGRADE
  echo '[BOOTSTRAP] Installing Python 3.12 for Graphify.' >&2
  "$zchannel_brew" install python@3.12 >&2 || return 1
  zchannel_python_prefix=$("$zchannel_brew" --prefix python@3.12) || return 1
  printf '%s/bin/python3.12\n' "$zchannel_python_prefix"
}

zchannel_parse_options() {
  zchannel_check=0
  zchannel_tools_only=0
  zchannel_repo=${ZVIDEO_REPO_ROOT:-}
  while [ "$#" -gt 0 ]; do
    case "$1" in
      --check) zchannel_check=1 ;;
      --tools-only) zchannel_tools_only=1 ;;
      --project) ;;
      -h|--help) zchannel_usage; exit 0 ;;
      --repo|--agent|--cache-dir)
        [ "$#" -ge 2 ] && [ -n "$2" ] || { echo "$1 needs a value." >&2; return 1; }
        case "$1" in
          --repo) zchannel_repo=$2 ;;
          --cache-dir)
            case "$2" in /*) ;; *) echo '--cache-dir must be absolute.' >&2; return 1 ;; esac
            ZVIDEO_AGENT_CACHE_DIR=$2
            export ZVIDEO_AGENT_CACHE_DIR
            ;;
          --agent)
            case "$2" in codex|claude-code|antigravity) ;; *) echo "Unsupported agent: $2" >&2; return 1 ;; esac
            ;;
        esac
        shift
        ;;
      --repo=*) zchannel_repo=${1#--repo=} ;;
      --agent=codex|--agent=claude-code|--agent=antigravity) ;;
      --cache-dir=/*)
        ZVIDEO_AGENT_CACHE_DIR=${1#--cache-dir=}
        export ZVIDEO_AGENT_CACHE_DIR
        ;;
      *) echo "Unknown option: $1" >&2; return 1 ;;
    esac
    shift
  done
  if [ -z "$zchannel_repo" ]; then
    zchannel_repo=$(pwd -P)
    while [ ! -f "$zchannel_repo/ZBuck.sh" ] || [ ! -f "$zchannel_repo/modules/ZChannel/ZMODULE" ]; do
      [ "$zchannel_repo" != / ] || { echo 'Pass --repo /path/to/ZaloApp, or run inside that checkout.' >&2; return 1; }
      zchannel_repo=$(dirname -- "$zchannel_repo")
    done
  fi
  zchannel_repo=$(CDPATH= cd -- "$zchannel_repo" 2>/dev/null && pwd -P) || return 1
  if [ ! -f "$zchannel_repo/ZBuck.sh" ] || [ ! -f "$zchannel_repo/modules/ZChannel/ZMODULE" ]; then
    echo 'Target is not a ZaloApp checkout: expected ZBuck.sh and modules/ZChannel/ZMODULE.' >&2
    return 1
  fi
  ZVIDEO_REPO_ROOT=$zchannel_repo
  export ZVIDEO_REPO_ROOT
}

zchannel_tool_works() {
  [ -f "$2" ] && [ -x "$2" ] || return 1
  case "$2" in
    /usr/bin/git|/usr/bin/python3)
      if command -v xcode-select >/dev/null 2>&1; then
        xcode-select -p >/dev/null 2>&1 || return 1
      fi
      ;;
  esac
  case "$1" in
    python3) "$2" -B -c 'import sys; sys.exit(sys.version_info < (3, 9))' >/dev/null 2>&1 ;;
    node)
      zchannel_version=$("$2" --version 2>/dev/null) || return 1
      zchannel_version=${zchannel_version#v}
      zchannel_major=${zchannel_version%%.*}
      zchannel_minor=${zchannel_version#*.}
      zchannel_minor=${zchannel_minor%%.*}
      case "$zchannel_major:$zchannel_minor" in *[!0-9:]*|:|*:) return 1 ;; esac
      [ "$zchannel_major" -gt 22 ] || { [ "$zchannel_major" -eq 22 ] && [ "$zchannel_minor" -ge 20 ]; }
      ;;
    git|rg) "$2" --version >/dev/null 2>&1 ;;
    *) return 0 ;;
  esac
}

zchannel_find_tool() {
  zchannel_candidate=$(command -v "$1" 2>/dev/null || true)
  if zchannel_tool_works "$1" "$zchannel_candidate"; then
    printf '%s\n' "$zchannel_candidate"
    return
  fi
  zchannel_old_ifs=$IFS
  IFS=:
  for zchannel_directory in ${ZCHANNEL_TOOL_PATHS-/opt/homebrew/bin:/usr/local/bin}; do
    [ -n "$zchannel_directory" ] || continue
    if zchannel_tool_works "$1" "$zchannel_directory/$1"; then
      IFS=$zchannel_old_ifs
      printf '%s\n' "$zchannel_directory/$1"
      return
    fi
  done
  IFS=$zchannel_old_ifs
  return 1
}

zchannel_prepend_path() {
  [ -n "$1" ] || return 0
  PATH="$(dirname -- "$1"):$PATH"
  export PATH
}

zchannel_collect_prerequisites() {
  zchannel_missing=''
  ZCHANNEL_PYTHON=$(zchannel_find_tool python3 || true)
  [ -n "$ZCHANNEL_PYTHON" ] || zchannel_missing="$zchannel_missing python"
  zchannel_prepend_path "$ZCHANNEL_PYTHON"
  if [ "$zchannel_tools_only" -eq 0 ]; then
    zchannel_node=$(zchannel_find_tool node || true)
    zchannel_prepend_path "$zchannel_node"
    zchannel_npm=$(zchannel_find_tool npm || true)
    zchannel_npx=$(zchannel_find_tool npx || true)
    if [ -z "$zchannel_node" ] || [ -z "$zchannel_npm" ] || [ -z "$zchannel_npx" ]; then
      zchannel_missing="$zchannel_missing node"
    fi
  fi
  zchannel_git=$(zchannel_find_tool git || true)
  [ -n "$zchannel_git" ] || zchannel_missing="$zchannel_missing git"
  zchannel_prepend_path "$zchannel_git"
  zchannel_rg=$(zchannel_find_tool rg || true)
  [ -n "$zchannel_rg" ] || zchannel_missing="$zchannel_missing ripgrep"
  zchannel_prepend_path "$zchannel_rg"
}

zchannel_install_homebrew() (
  zchannel_installer=$(mktemp "${TMPDIR:-/tmp}/zchannel-homebrew.XXXXXX") || exit 1
  trap 'rm -f "$zchannel_installer"' EXIT
  curl --fail --silent --show-error --location --retry 2 --connect-timeout 15 --max-time 120 \
    https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh -o "$zchannel_installer" || exit 1
  echo '[BOOTSTRAP] Installing Homebrew and its Command Line Tools prerequisites.'
  if ! sudo -n -v 2>/dev/null; then
    echo 'macOS administrator authorization is needed. Enter your password in this terminal.'
    sudo -v </dev/tty || { echo 'Run setup from an interactive terminal with administrator access.' >&2; exit 1; }
  fi
  NONINTERACTIVE=1 /bin/bash "$zchannel_installer"
)

zchannel_bootstrap() {
  zchannel_parse_options "$@" || return 1
  zchannel_collect_prerequisites
  if [ -n "$zchannel_missing" ]; then
    if [ "$zchannel_check" -eq 1 ]; then
      echo "[FAIL] Missing or outdated prerequisites:$zchannel_missing" >&2
      return 1
    fi
    [ "$(uname -s)" = Darwin ] || { echo 'Automatic prerequisite installation is supported on macOS.' >&2; return 1; }
    zchannel_brew=$(zchannel_find_tool brew || true)
    if [ -z "$zchannel_brew" ]; then
      zchannel_install_homebrew || return 1
      zchannel_brew=$(zchannel_find_tool brew || true)
    fi
    [ -n "$zchannel_brew" ] || { echo 'Homebrew installation did not produce a usable brew command.' >&2; return 1; }
    zchannel_prefix=$("$zchannel_brew" --prefix) || return 1
    PATH="$zchannel_prefix/bin:$zchannel_prefix/sbin:$PATH"
    export PATH HOMEBREW_NO_ANALYTICS=1 HOMEBREW_NO_INSTALL_CLEANUP=1 HOMEBREW_NO_INSTALLED_DEPENDENTS_CHECK=1
    unset HOMEBREW_NO_INSTALL_UPGRADE
    echo "[BOOTSTRAP] Installing or upgrading:$zchannel_missing"
    set -- $zchannel_missing
    "$zchannel_brew" install "$@" || return 1
    hash -r
    zchannel_collect_prerequisites
    if [ -n "$zchannel_missing" ]; then
      echo "[BOOTSTRAP] Repairing incomplete packages:$zchannel_missing"
      set -- $zchannel_missing
      "$zchannel_brew" reinstall "$@" || return 1
      hash -r
      zchannel_collect_prerequisites
    fi
    [ -z "$zchannel_missing" ] || { echo "[FAIL] Prerequisites remain unavailable:$zchannel_missing" >&2; return 1; }
  fi
  export ZCHANNEL_PYTHON
  echo "[OK] Bootstrap prerequisites; Python: $ZCHANNEL_PYTHON"
}
