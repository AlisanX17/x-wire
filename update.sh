#!/usr/bin/env bash
# Run on the Kharej server. Updates the panel only; tunnel, DNS and users stay as they are.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
[[ $EUID -eq 0 && -f /etc/wgpanel/db.json ]] || { echo "Error: run as root on the server where the panel is installed"; exit 1; }
B=/opt/wgpanel/backup-$(date +%s); mkdir -p $B
cp /opt/wgpanel/panel.py /opt/wgpanel/index.html /etc/wgpanel/db.json $B/
install -m644 panel.py index.html logo.svg /opt/wgpanel/
if [[ -f font.woff2 ]]; then install -m644 font.woff2 /opt/wgpanel/; fi
# A private font in /root/font.woff2 takes priority over the bundled one.
if [[ -f /root/font.woff2 ]]; then install -m644 /root/font.woff2 /opt/wgpanel/; fi
systemctl restart wgp-panel; sleep 2
systemctl is-active --quiet wgp-panel && echo "Panel updated. Backup: $B" || { echo "Error: check journalctl -u wgp-panel"; exit 1; }
