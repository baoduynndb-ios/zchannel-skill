#!/bin/sh

zvideo_repo_root() {
  if [ -n "${ZVIDEO_REPO_ROOT:-}" ]; then
    root=$ZVIDEO_REPO_ROOT
    case "$root" in
      /*) ;;
      *) echo 'ZVIDEO_REPO_ROOT must be an absolute checkout path.' >&2; return 1 ;;
    esac
  else
    root=$(git rev-parse --show-toplevel 2>/dev/null) || {
      echo 'Run this helper inside a ZaloApp checkout, or set ZVIDEO_REPO_ROOT.' >&2
      return 1
    }
  fi
  root=$(CDPATH= cd -- "$root" 2>/dev/null && pwd -P) || {
    echo 'ZVIDEO_REPO_ROOT must name an existing checkout.' >&2
    return 1
  }
  if [ ! -f "$root/ZBuck.sh" ] || [ ! -f "$root/modules/ZChannel/ZMODULE" ]; then
    echo 'Target is not a ZaloApp checkout: expected ZBuck.sh and modules/ZChannel/ZMODULE.' >&2
    return 1
  fi
  printf '%s\n' "$root"
}
