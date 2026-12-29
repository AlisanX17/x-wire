#!/usr/bin/env bash
# Usage: install.sh [update|uninstall|purge]
set -euo pipefail
export XW_CWD=$PWD
S=scripts/install.sh; [[ ${1:-} == update ]] && S=scripts/update.sh
[[ ${1:-} == uninstall || ${1:-} == purge ]] && S=scripts/uninstall.sh
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
if [[ ! -f $H/$S ]]; then
  H=$(mktemp -d); trap 'rm -rf "$H"' EXIT
  curl -fsSL https://github.com/AlisanX17/X-WireGuard/archive/refs/heads/main.tar.gz | tar xz -C "$H" --strip-components=1
fi
bash "$H/$S" "${1:-}"
