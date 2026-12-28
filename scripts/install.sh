#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/.."
. scripts/common.sh
[[ $EUID -eq 0 ]] || die "Run as root (sudo -i)"
command -v apt-get >/dev/null || die "Ubuntu or Debian is required"
# ask VAR "Question" REGEX [default]: repeats until the answer is valid
ask(){ local v; while true; do read -rp "  $2${4:+ [$4]}: " v || die "No input"; v=${v:-${4:-}}; [[ $v =~ $3 ]] && break; echo "  Invalid value, try again."; done; printf -v "$1" %s "$v"; }
port(){ while true; do ask "$1" "$2" '^[1-9][0-9]{0,4}$' "$3"; ((${!1}<65536)) && [[ ! ${!1} =~ ^(80|443|8088)$ ]] && break; echo "  Use 1-65535, except 80, 443 and 8088."; done; }
free(){ [[ -z $(ss -Hln$1 "sport = :$2") ]] || die "Port $2 ($1) is already in use"; }

echo -e "\n\e[1;34m  X-Wire \e[33m0.0.4 beta\e[0m"
migrate
step "Which server is this?"
echo "  1) Iran (install this first)   2) Kharej (panel)   3) Node (extra location)   4) Add a node tunnel (on Iran)"
ask ROLE "Server" '^[1-4]$'
if [[ $ROLE -ge 3 ]]; then
  ask KEY "Install key from the panel (Nodes page)" '^XWN2:[A-Za-z0-9+/=]+$'
  read -r SLOT DOMAIN T TT AT <<<"$(base64 -d <<<"${KEY#XWN2:}")"
  [[ $SLOT =~ ^[0-9]{1,3}$ && -n $AT ]] || die "Invalid key"
  TPORT=$((3100+SLOT)); WPORT=$((51900+SLOT))
elif [[ $ROLE == 1 ]]; then
  step "Tunnel"
  L=(tcp tcpmux stealth pck kcp quic ws wsmux wss wssmux xdi)
  echo "  TCP: 1) tcp 2) tcpmux 3) stealth 4) pck   UDP: 5) kcp 6) quic"
  echo "  WebSocket: 7) ws 8) wsmux 9) wss 10) wssmux   ICMP: 11) xdi"
  echo "  Gaming: 5) kcp or 6) quic usually give lower ping if your network allows UDP."
  ask N "Transport" '^([1-9]|1[01])$' 1; T=${L[$((N-1))]}
  port TPORT "Tunnel port" 3080
  while true; do port WPORT "WireGuard port" 51820; [[ $WPORT != "$TPORT" ]] && break; echo "  Ports must differ."; done
else
  step "Connection"
  ask CODE "Code from the Iran server" '^XW1:[a-z]+:[0-9]+:[0-9]+:[0-9a-f]{64}$'
  IFS=: read -r _ T TPORT WPORT TOKEN <<<"$CODE"
  ask IRAN "Iran server IP" '^[A-Za-z0-9.-]+$'
  ask DOMAIN "Panel domain (A record to the Iran IP)" '^[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'
fi
tune
step "Installing requirements"
apt-get update -qq
apt-get install -y -qq curl openssl iproute2 >/dev/null
if ! command -v backpack >/dev/null; then
  A=$(uname -m); case $A in x86_64) A=amd64;; aarch64) A=arm64;; *) die "unsupported architecture";; esac
  F=backpack_linux_$A.tar.gz; U=https://github.com/AminMGMT/BackPack/releases/download/v2.2.0
  [[ -f $F && -f SHA256SUMS ]] || { curl -fsSLO $U/$F && curl -fsSLO $U/SHA256SUMS; } || die "download failed; put $F and SHA256SUMS next to this script"
  grep -q " [*]\?$F\$" SHA256SUMS && sha256sum -c --ignore-missing SHA256SUMS || die "checksum mismatch"
  X=$(mktemp -d); tar xzf $F -C "$X"; install -m755 "$X/backpack" /usr/local/bin/backpack; rm -rf "$X"
fi
mkdir -p /etc/x-wire; chmod 700 /etc/x-wire
unit(){ printf '[Unit]\nAfter=network-online.target %s\nWants=network-online.target\n[Service]\nExecStart=%s\nRestart=always\nRestartSec=3\nLimitNOFILE=1048576\n[Install]\nWantedBy=multi-user.target\n' "${3:-}" "$2" >/etc/systemd/system/$1.service; systemctl daemon-reload; systemctl enable -q $1; systemctl restart $1; }
allow(){ if command -v ufw >/dev/null && ufw status | grep -q "Status: active"; then for r in "$@"; do ufw allow "$r" >/dev/null; done; fi; }
if [[ $ROLE == 4 ]]; then
  CONF=/etc/x-wire/node$SLOT.toml; TLS=""
  [[ $T == wss* ]] && TLS=$'tls_cert = "/etc/x-wire/cert.pem"\ntls_key = "/etc/x-wire/key.pem"'
  printf '[server]\nbind_addr = "0.0.0.0:%s"\ntransport = "%s"\ntoken = "%s"\naccept_udp = true\nports = ["%s"]\n%s\n' $TPORT $T $TT $WPORT "$TLS" >$CONF; chmod 600 $CONF
  unit x-wire-node$SLOT "/usr/local/bin/backpack -c $CONF"; allow $TPORT $WPORT/udp
  ok "Node tunnel ready (TCP/UDP $TPORT, UDP $WPORT). Now run option 3 on the node with the same key."; exit 0
fi
if [[ $ROLE == 3 ]]; then
  apt-get install -y -qq wireguard-tools iptables python3 >/dev/null
  WAN=$(ip -4 route show default | awk '{print $5; exit}'); umask 077; mkdir -p /etc/wireguard /opt/x-wire
  printf '[client]\nremote_addr = "%s:%s"\ntransport = "%s"\ntoken = "%s"\n' $DOMAIN $TPORT $T $TT >/etc/x-wire/tunnel.toml
  R="iptables -t nat -A POSTROUTING -s 10.66.0.0/24 -o $WAN -j MASQUERADE; iptables -I FORWARD -i %i -j ACCEPT; iptables -I FORWARD -o %i -j ACCEPT"
  D=${R// -A / -D }; D=${D// -I / -D }
  systemctl stop wg-quick@xwnode 2>/dev/null || true
  printf '[Interface]\nPrivateKey = %s\nAddress = 10.66.0.1/24\nMTU = 1280\nPostUp = sysctl -qw net.ipv4.ip_forward=1; %s\nPostDown = %s\n' "$(wg genkey)" "$R" "$D" >/etc/wireguard/xwnode.conf
  printf '{"domain":"%s","token":"%s","port":%d}' $DOMAIN $AT $WPORT >/etc/x-wire/node.json
  install -m644 app/node.py /opt/x-wire/
  systemctl enable -q wg-quick@xwnode; systemctl restart wg-quick@xwnode
  unit x-wire-tunnel "/usr/local/bin/backpack -c /etc/x-wire/tunnel.toml"
  unit x-wire-node "/usr/bin/python3 /opt/x-wire/node.py" wg-quick@xwnode.service
  ok "Node is ready. The panel shows Connected within a minute."; exit 0
fi
systemctl stop x-wire-tunnel 2>/dev/null || true
CONF=/etc/x-wire/tunnel.toml

if [[ $ROLE == 1 ]]; then
  free t "$TPORT"; free u "$TPORT"; free t 80; free t 443; free u "$WPORT"
  TOKEN=$(openssl rand -hex 32); TLS=""
  if [[ $T == wss* ]]; then
    openssl req -x509 -newkey rsa:2048 -nodes -days 3650 -subj /CN=localhost -keyout /etc/x-wire/key.pem -out /etc/x-wire/cert.pem 2>/dev/null
    TLS=$'tls_cert = "/etc/x-wire/cert.pem"\ntls_key = "/etc/x-wire/key.pem"'
  fi
  printf '[server]\nbind_addr = "0.0.0.0:%s"\ntransport = "%s"\ntoken = "%s"\naccept_udp = true\nports = ["80", "443", "%s"]\n%s\n' "$TPORT" "$T" "$TOKEN" "$WPORT" "$TLS" >$CONF
else
  printf '[client]\nremote_addr = "%s:%s"\ntransport = "%s"\ntoken = "%s"\n' "$IRAN" "$TPORT" "$T" "$TOKEN" >$CONF
fi
chmod 600 $CONF
backpack check -c $CONF || die "tunnel config was rejected"
unit(){ printf '[Unit]\nAfter=network-online.target %s\nWants=network-online.target\n[Service]\nExecStart=%s\nRestart=always\nRestartSec=3\nLimitNOFILE=1048576\n[Install]\nWantedBy=multi-user.target\n' "${3:-}" "$2" >/etc/systemd/system/$1.service; systemctl daemon-reload; systemctl enable -q $1; systemctl restart $1; }
unit x-wire-tunnel "/usr/local/bin/backpack -c $CONF"
allow(){ if command -v ufw >/dev/null && ufw status | grep -q "Status: active"; then for r in "$@"; do ufw allow "$r" >/dev/null; done; fi; }

if [[ $ROLE == 1 ]]; then
  allow "$TPORT" 80/tcp 443/tcp "$WPORT/udp"
  [[ $T == xdi ]] && echo "Note: ICMP must be allowed in the datacenter firewall."
  echo; ok "Iran server is ready. Now run the installer on the Kharej server and paste this code:"
  echo -e "\n  \e[1;36mXW1:$T:$TPORT:$WPORT:$TOKEN\e[0m\n"
  exit 0
fi

apt-get install -y -qq wireguard-tools iptables qrencode caddy python3 >/dev/null
WAN=$(ip -4 route show default | awk '{print $5; exit}'); [[ -n $WAN ]] || die "default network interface not found"
PASS=$(openssl rand -base64 15 | tr '+/' 'xy'); SALT=$(openssl rand -hex 16)
HASH=$(python3 -c 'import hashlib,sys;print(hashlib.pbkdf2_hmac("sha256",sys.argv[1].encode(),bytes.fromhex(sys.argv[2]),200000).hex())' "$PASS" "$SALT")
printf '{"wg_port":%d,"wan":"%s","endpoint":"%s:%d","salt":"%s","hash":"%s"}\n' "$WPORT" "$WAN" "$DOMAIN" "$WPORT" "$SALT" "$HASH" >/etc/x-wire/config.json
chmod 600 /etc/x-wire/config.json
deploy
mkdir -p /etc/wireguard
echo "net.ipv4.ip_forward=1" >/etc/sysctl.d/99-x-wire.conf; sysctl -q -p /etc/sysctl.d/99-x-wire.conf
systemctl stop wg-quick@wg0 2>/dev/null || true
[[ -f /etc/wireguard/wg0.conf && ! -f /etc/x-wire/db.json ]] && die "another wg0 already exists; left untouched"
XW_INIT=1 python3 /opt/x-wire/server.py
systemctl enable -q wg-quick@wg0; systemctl restart wg-quick@wg0
unit x-wire-panel "/usr/bin/python3 /opt/x-wire/server.py" wg-quick@wg0.service
[[ -f /etc/caddy/Caddyfile.bak-x-wire ]] || cp /etc/caddy/Caddyfile /etc/caddy/Caddyfile.bak-x-wire
printf '%s {\n\treverse_proxy 127.0.0.1:8088\n}\n' "$DOMAIN" >/etc/caddy/Caddyfile
systemctl enable -q caddy; systemctl restart caddy
allow 80/tcp 443/tcp
echo; ok "X-Wire is ready"
echo "  Panel:    https://$DOMAIN"; echo "  Password: $PASS   (shown only once)"
