#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/.."
. scripts/common.sh
[[ $EUID -eq 0 ]] || die "Run as root (sudo -i)"
command -v apt-get >/dev/null || die "Ubuntu or Debian is required"
command -v systemctl >/dev/null || die "systemd is required"
trap 'echo -e "\n\e[31m✗ Install stopped at line $LINENO: $BASH_COMMAND\e[0m" >&2' ERR
ask(){ local v; while true; do read -rp "  $2${4:+ [$4]}: " v || die "No input"; v=${v:-${4:-}}; v=${v//[[:space:]]/}; [[ $v =~ $3 ]] && break; echo "  Invalid value, try again."; done; printf -v "$1" %s "$v"; }
port(){ while true; do ask "$1" "$2" '^[1-9][0-9]{0,4}$' "$3"; ((${!1}<65536)) && [[ ! ${!1} =~ ^(80|443|8088)$ ]] && break; echo "  Use 1-65535, except 80, 443 and 8088."; done; }
free(){ [[ -z $(ss -Hln$1 "sport = :$2") ]] || die "Port $2 is already used by another program. See: ss -lnp | grep :$2"; }
pkg(){ DEBIAN_FRONTEND=noninteractive apt-get -o DPkg::Lock::Timeout=300 install -y -qq "$@" >/dev/null; }
unit(){
  printf '[Unit]\nAfter=network-online.target %s\nWants=network-online.target\n[Service]\nExecStart=%s\nRestart=always\nRestartSec=3\nLimitNOFILE=1048576\n[Install]\nWantedBy=multi-user.target\n' "${3:-}" "$2" >/etc/systemd/system/$1.service
  systemctl daemon-reload; systemctl enable -q $1; systemctl restart $1; running $1
}
running(){ sleep 2; systemctl is-active --quiet "$1" || die "$1 did not start. See: journalctl -u $1 -n 30"; }
allow(){ if command -v ufw >/dev/null && ufw status | grep -q "Status: active"; then for r in "$@"; do ufw allow "$r" >/dev/null; done; fi; }
# GitHub downloads can fail from some networks: a file placed in the current folder or /root is used instead.
fetch(){ local f=$1 u=$2 d; for d in "${XW_CWD:-.}" /root .; do [[ -f $d/$f ]] && { cp "$d/$f" "$TMP/$f"; return 0; }; done
  curl -fL --retry 3 --connect-timeout 20 -sS -o "$TMP/$f" "$u/$f" || die "Download failed. Get $u/$f on another machine, copy it to /root and run again."; }

echo -e "\n\e[1;34m  X-Wire \e[33m$(cat VERSION)\e[0m"
migrate
step "Which server is this?"
echo "  1) Iran (install this first)   2) Kharej (panel)   3) Node (extra location)"
ask ROLE "Server" '^[1-3]$'
if [[ $ROLE == 1 ]]; then
  step "Tunnel"
  ask DOMAIN "Panel domain (A record to this server, no CDN proxy)" '^[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'
  L=(tcp tcpmux stealth pck kcp quic ws wsmux wss wssmux xdi)
  echo "  1) tcp 2) tcpmux 3) stealth 4) pck 5) kcp 6) quic 7) ws 8) wsmux 9) wss 10) wssmux 11) xdi"
  ask N "Transport" '^([1-9]|1[01])$' 1; T=${L[$((N-1))]}
  port TPORT "Tunnel port" 3080
  while true; do port WPORT "WireGuard port" 51820; [[ $WPORT != "$TPORT" ]] && break; echo "  Ports must differ."; done
elif [[ $ROLE == 2 ]]; then
  step "Connection"
  ask CODE "Code from the Iran server (starts with XW2:)" '^XW2:[a-z]+:[0-9]+:[0-9]+:[0-9a-f]{64}:[A-Za-z0-9.-]+$'
  IFS=: read -r _ T TPORT WPORT TOKEN DOMAIN <<<"$CODE"
else
  ask KEY "Install key from the panel (Nodes page)" '^XWN2:[A-Za-z0-9+/=]+$'
  read -r SLOT DOMAIN T TT AT <<<"$(base64 -d <<<"${KEY#XWN2:}")"
  [[ $SLOT =~ ^[0-9]{1,3}$ && -n $AT ]] || die "Invalid key"
  TPORT=$((3100+SLOT)); WPORT=$((51900+SLOT))
fi

step "Installing requirements"
apt-get -o DPkg::Lock::Timeout=300 update -qq || echo "  Warning: apt update had errors, continuing."
pkg curl ca-certificates openssl iproute2 python3
tune
TMP=$(mktemp -d)
if ! command -v backpack >/dev/null; then
  A=$(uname -m); case $A in x86_64) A=amd64;; aarch64) A=arm64;; *) die "Unsupported architecture: $A";; esac
  F=backpack_linux_$A.tar.gz; U=https://github.com/AminMGMT/BackPack/releases/download/v2.2.0
  fetch $F $U; fetch SHA256SUMS $U
  (cd "$TMP" && grep " [*]\?$F\$" SHA256SUMS | sha256sum -c --quiet) || die "BackPack checksum mismatch"
  tar xzf "$TMP/$F" -C "$TMP"; install -m755 "$TMP/backpack" /usr/local/bin/backpack
fi
mkdir -p /etc/x-wire; chmod 700 /etc/x-wire

if [[ $ROLE == 3 ]]; then
  pkg wireguard-tools iptables
  WAN=$(ip -4 route show default | awk '{print $5; exit}'); [[ -n $WAN ]] || die "Default network interface not found"
  umask 077; mkdir -p /etc/wireguard /opt/x-wire
  printf '[client]\nremote_addr = "%s:%s"\ntransport = "%s"\ntoken = "%s"\n' "$DOMAIN" "$TPORT" "$T" "$TT" >/etc/x-wire/tunnel.toml
  R="iptables -t nat -A POSTROUTING -s 10.66.0.0/24 -o $WAN -j MASQUERADE; iptables -I FORWARD -i %i -j ACCEPT; iptables -I FORWARD -o %i -j ACCEPT; iptables -t mangle -A FORWARD -p tcp --tcp-flags SYN,RST SYN -j TCPMSS --clamp-mss-to-pmtu"
  DN=${R// -A / -D }; DN=${DN// -I / -D }
  systemctl stop wg-quick@xwnode 2>/dev/null || true
  printf '[Interface]\nPrivateKey = %s\nAddress = 10.66.0.1/24\nMTU = 1280\nPostUp = sysctl -qw net.ipv4.ip_forward=1; %s\nPostDown = %s\n' "$(wg genkey)" "$R" "$DN" >/etc/wireguard/xwnode.conf
  printf '{"domain":"%s","token":"%s","port":%d}' "$DOMAIN" "$AT" "$WPORT" >/etc/x-wire/node.json
  install -m644 app/node.py /opt/x-wire/
  systemctl enable -q wg-quick@xwnode; systemctl restart wg-quick@xwnode
  unit x-wire-tunnel "/usr/local/bin/backpack -c /etc/x-wire/tunnel.toml"
  unit x-wire-node "/usr/bin/python3 /opt/x-wire/node.py" wg-quick@xwnode.service
  ok "Node is ready. The panel shows Connected within a minute."; exit 0
fi

CONF=/etc/x-wire/tunnel.toml
systemctl stop x-wire-tunnel 2>/dev/null || true
if [[ $ROLE == 1 ]]; then
  free t "$TPORT"; free u "$TPORT"; free t 80; free t 443; free u "$WPORT"
  getent ahostsv4 "$DOMAIN" >/dev/null || echo "  Warning: $DOMAIN does not resolve yet. Set its A record to this server."
  TOKEN=$(openssl rand -hex 32); TLS=""
  # The certificate is also used by node tunnels when the transport is wss.
  if [[ $T == wss* ]]; then
    openssl req -x509 -newkey rsa:2048 -nodes -days 3650 -subj /CN=localhost -keyout /etc/x-wire/key.pem -out /etc/x-wire/cert.pem 2>/dev/null
    TLS=$'tls_cert = "/etc/x-wire/cert.pem"\ntls_key = "/etc/x-wire/key.pem"'
  fi
  printf '[server]\nbind_addr = "0.0.0.0:%s"\ntransport = "%s"\ntoken = "%s"\naccept_udp = true\nports = ["80", "443", "%s"]\n%s\n' "$TPORT" "$T" "$TOKEN" "$WPORT" "$TLS" >$CONF
else
  printf '[client]\nremote_addr = "%s:%s"\ntransport = "%s"\ntoken = "%s"\n' "$DOMAIN" "$TPORT" "$T" "$TOKEN" >$CONF
fi
chmod 600 $CONF
backpack check -c $CONF || die "Tunnel config was rejected"

if [[ $ROLE == 1 ]]; then
  unit x-wire-tunnel "/usr/local/bin/backpack -c $CONF"
  allow "$TPORT" 80/tcp 443/tcp "$WPORT/udp"
  iran_agent "$DOMAIN" "$TOKEN"; running x-wire-iran
  [[ $T == xdi ]] && echo "  Note: ICMP must be allowed in the datacenter firewall."
  echo; ok "Iran server is ready. Now install the Kharej server and paste this code:"
  echo -e "\n  \e[1;36mXW2:$T:$TPORT:$WPORT:$TOKEN:$DOMAIN\e[0m\n"
  echo "  Open in the datacenter firewall: TCP+UDP $TPORT, TCP 80 and 443, UDP $WPORT"
  exit 0
fi

pkg wireguard-tools iptables qrencode
install_caddy
[[ -f /etc/wireguard/wg0.conf && ! -f /etc/x-wire/db.json ]] && die "Another wg0 config exists; left untouched"
systemctl stop caddy 2>/dev/null || true
free t 80; free t 443
WAN=$(ip -4 route show default | awk '{print $5; exit}'); [[ -n $WAN ]] || die "Default network interface not found"
PASS=$(openssl rand -base64 15 | tr '+/' 'xy'); SALT=$(openssl rand -hex 16)
HASH=$(python3 -c 'import hashlib,sys;print(hashlib.pbkdf2_hmac("sha256",sys.argv[1].encode(),bytes.fromhex(sys.argv[2]),200000).hex())' "$PASS" "$SALT")
printf '{"wg_port":%d,"wan":"%s","endpoint":"%s:%d","salt":"%s","hash":"%s"}\n' "$WPORT" "$WAN" "$DOMAIN" "$WPORT" "$SALT" "$HASH" >/etc/x-wire/config.json
chmod 600 /etc/x-wire/config.json
unit x-wire-tunnel "/usr/local/bin/backpack -c $CONF"
deploy
mkdir -p /etc/wireguard
echo "net.ipv4.ip_forward=1" >/etc/sysctl.d/99-x-wire.conf; sysctl -q -p /etc/sysctl.d/99-x-wire.conf
systemctl stop wg-quick@wg0 2>/dev/null || true
XW_INIT=1 python3 /opt/x-wire/server.py
systemctl enable -q wg-quick@wg0; systemctl restart wg-quick@wg0
unit x-wire-panel "/usr/bin/python3 /opt/x-wire/server.py" wg-quick@wg0.service
mkdir -p /etc/caddy
[[ ! -f /etc/caddy/Caddyfile || -f /etc/caddy/Caddyfile.bak-x-wire ]] || cp /etc/caddy/Caddyfile /etc/caddy/Caddyfile.bak-x-wire
printf '%s {\n\treverse_proxy 127.0.0.1:8088\n}\n' "$DOMAIN" >/etc/caddy/Caddyfile
systemctl enable -q caddy; systemctl restart caddy; running caddy
allow 80/tcp 443/tcp
step "Testing https://$DOMAIN through the Iran server"
UP=0; for _ in {1..18}; do curl -fsS -m 8 -o /dev/null "https://$DOMAIN/" 2>/dev/null && { UP=1; break; }; sleep 5; done
echo; ok "X-Wire is installed"
echo "  Panel:    https://$DOMAIN"; echo "  Password: $PASS   (shown only once)"
if [[ $UP == 0 ]]; then
  echo -e "\n  \e[33mThe panel is not reachable yet. Check:\e[0m"
  echo "  1. The A record of $DOMAIN points to the Iran server (no CDN proxy)."
  echo "  2. Iran datacenter firewall allows TCP $TPORT, 80, 443."
  echo "  3. journalctl -u x-wire-tunnel -n 20   and   journalctl -u caddy -n 20"
fi
