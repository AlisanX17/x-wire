#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/.."
. scripts/common.sh
[[ $EUID -eq 0 ]] || die "Run as root"
[[ -d /etc/x-wire || -d /etc/wgpanel ]] || die "X-Wire is not installed here"
migrate
tune
if [[ -f /etc/x-wire/node.json ]]; then install -m644 app/node.py /opt/x-wire/; systemctl restart x-wire-node; ok "Node updated"; exit 0; fi
# Iran server: refresh the agent. The panel domain is asked only the first time.
if [[ ! -f /etc/x-wire/db.json ]] && grep -q '^\[server\]' /etc/x-wire/tunnel.toml 2>/dev/null; then
  DOMAIN=$(sed -n 's/.*"domain":"\([^"]*\)".*/\1/p' /etc/x-wire/iran.json 2>/dev/null || true)
  [[ -n $DOMAIN ]] || read -rp "Panel domain (Enter to skip): " DOMAIN || true
  if [[ $DOMAIN =~ ^[A-Za-z0-9.-]+$ ]]; then iran_agent "$DOMAIN" "$(sed -n 's/^token = "\(.*\)"/\1/p' /etc/x-wire/tunnel.toml)"; fi
fi
[[ -f /etc/x-wire/db.json ]] || { ok "Tunnel server is up to date"; exit 0; }
cp /etc/x-wire/db.json "/etc/x-wire/db.backup-$(date +%s).json"
# Stop WireGuard with the old rules, rewrite its config, then start it again.
systemctl stop x-wire-panel
trap 'systemctl start wg-quick@wg0 x-wire-panel' EXIT
systemctl stop wg-quick@wg0
deploy
while ip rule del pref 1066 2>/dev/null; do :; done
for i in /sys/class/net/xwn[0-9]*; do [[ -e $i ]] && ip link del "${i##*/}"; done || true
XW_INIT=1 python3 /opt/x-wire/server.py
systemctl start wg-quick@wg0 x-wire-panel; trap - EXIT; sleep 2
systemctl is-active --quiet x-wire-panel && ok "X-Wire updated to $(cat VERSION)" || die "Check: journalctl -u x-wire-panel"
