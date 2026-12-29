#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/.."
. scripts/common.sh
[[ $EUID -eq 0 ]] || die "Run as root"
PURGE=${1:-}
if [[ $PURGE == purge ]]; then
  read -rp "Delete X-Wire AND all data and backups. This cannot be undone. Type DELETE: " A; [[ $A == DELETE ]] || die "Cancelled"
else
  [[ -d /etc/x-wire ]] || die "X-Wire is not installed here"
  read -rp "Remove X-Wire from this server? Type yes: " A; [[ $A == yes ]] || die "Cancelled"
  B=/root/x-wire-backup-$(date +%s); cp -a /etc/x-wire "$B"; chmod 700 "$B"
fi
for f in /etc/systemd/system/x-wire-*.service; do [[ -e $f ]] || continue; systemctl disable -q --now "$(basename "$f")" || true; rm -f "$f"; done
if [[ -f /etc/x-wire/db.json ]]; then
  systemctl disable -q --now wg-quick@wg0 || true; rm -f /etc/wireguard/wg0.conf /etc/sysctl.d/99-x-wire.conf
  if [[ -f /etc/caddy/Caddyfile.bak-x-wire ]]; then mv /etc/caddy/Caddyfile.bak-x-wire /etc/caddy/Caddyfile; systemctl restart caddy || true; fi
fi
if [[ -f /etc/x-wire/node.json ]]; then systemctl disable -q --now wg-quick@xwnode || true; rm -f /etc/wireguard/xwnode.conf; fi
systemctl daemon-reload
rm -rf /opt/x-wire /etc/x-wire /usr/local/bin/backpack /etc/sysctl.d/98-x-wire-net.conf
if [[ $PURGE == purge ]]; then
  rm -rf /root/x-wire-backup-* /root/wgpanel-backup-* /etc/wgpanel
  ok "Removed, including all data and backups on this server"
else ok "Removed. A copy of the data is in $B"; fi
