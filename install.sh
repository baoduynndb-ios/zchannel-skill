#!/bin/sh
set -eu

for argument do
  case "$argument" in
    -h|--help)
      echo 'Usage: install.sh --repo /path/to/ZaloApp [--agent <agent>] [--project] [--cache-dir <path>] [--tools-only]'
      exit 0
      ;;
    --check)
      echo 'For a download-free check, run setup.sh --check from a local copy of this repository.' >&2
      exit 1
      ;;
  esac
done
umask 077
staging=$(mktemp -d "${TMPDIR:-/tmp}/zchannel-skills.XXXXXX")
trap 'rm -rf "$staging"' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
curl --fail --silent --show-error --location --retry 2 --connect-timeout 15 --max-time 120 \
  https://codeload.github.com/baoduynndb-ios/zchannel-skill/tar.gz/refs/heads/main \
  -o "$staging/bundle.tar.gz"
tar -xzf "$staging/bundle.tar.gz" -C "$staging"
bundle="$staging/zchannel-skill-main"
[ -f "$bundle/setup.sh" ] && [ -f "$bundle/skills/zvideo-discovery/scripts/bootstrap.sh" ] || {
  echo 'Downloaded archive is not a complete ZChannel skill bundle.' >&2
  exit 1
}
export ZCHANNEL_SKILLS_SOURCE=baoduynndb-ios/zchannel-skill
"$bundle/setup.sh" "$@"
