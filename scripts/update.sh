#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/.."
. scripts/common.sh
[[ $EUID -eq 0 ]] || die "Run as root"
[[ -d /etc/x-wire || -d /etc/wgpanel ]] || die "X-Wire is not installed here"
migrate
tune
[[ -f /etc/x-wire/db.json ]] || { ok "Tunnel server is up to date"; exit 0; }
cp /etc/x-wire/db.json "/etc/x-wire/db.backup-$(date +%s).json"
# Stop WireGuard with the old rules, rewrite its config, then start it again.
systemctl stop x-wire-panel
trap 'systemctl start wg-quick@wg0 x-wire-panel' EXIT
systemctl stop wg-quick@wg0
deploy
XW_INIT=1 python3 /opt/x-wire/server.py
systemctl start wg-quick@wg0 x-wire-panel; trap - EXIT; sleep 2
systemctl is-active --quiet x-wire-panel && ok "X-Wire updated to $(cat VERSION)" || die "Check: journalctl -u x-wire-panel"
