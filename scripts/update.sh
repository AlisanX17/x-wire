#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/.."
. scripts/common.sh
[[ $EUID -eq 0 ]] || die "Run as root"
[[ -d /etc/x-wire || -d /etc/wgpanel ]] || die "X-Wire is not installed here"
migrate
[[ -f /etc/x-wire/db.json ]] || { ok "Tunnel server is up to date"; exit 0; }
cp /etc/x-wire/db.json "/etc/x-wire/db.backup-$(date +%s).json"
deploy
systemctl restart x-wire-panel; sleep 2
systemctl is-active --quiet x-wire-panel && ok "X-Wire updated to $(cat VERSION)" || die "Check: journalctl -u x-wire-panel"
