#!/usr/bin/env bash
set -euo pipefail
die(){ echo "خطا: $*" >&2; exit 1; }
[[ $EUID -eq 0 ]] || die "با root اجرا کنید"
cd "$(dirname "$(readlink -f "$0")")"
ask(){ local v; read -rp "$1${2:+ [$2]}: " v; echo "${v:-${2:-}}"; }
port(){ [[ $1 =~ ^[0-9]+$ ]] && ((10#$1>0 && 10#$1<65536)) || die "پورت نامعتبر: $1"; }
free(){ [[ -z $(ss -Hln$1 "sport = :$2") ]] || die "پورت $2 ($1) اشغال است"; }

echo "1) سرور ایران   2) سرور خارج (اول ایران را نصب کنید)"; ROLE=$(ask "نقش")
[[ $ROLE == [12] ]] || die "۱ یا ۲"
echo "پروتکل:  1) TCP   2) UDP   3) WebSocket   4) ICMP"; case $(ask "انتخاب" 1) in
 1) L=(tcp tcpmux stealth pck);; 2) L=(kcp quic);; 3) L=(ws wsmux wss wssmux);; 4) L=(xdi);; *) die "انتخاب نامعتبر";; esac
echo "ترنسپورت (در هر دو سرور یکسان):"; for i in "${!L[@]}"; do echo "  $((i+1))) ${L[$i]}"; done
N=$(ask "انتخاب" 1); [[ $N =~ ^[1-9]$ ]] && ((N<=${#L[@]})) || die "انتخاب نامعتبر"; T=${L[$((N-1))]}
TPORT=$(ask "پورت تانل" 3080); port "$TPORT"
WPORT=$(ask "پورت وایرگارد" 51820); port "$WPORT"
[[ $TPORT != "$WPORT" && ! $TPORT =~ ^(80|443|8088)$ && ! $WPORT =~ ^(80|443|8088)$ ]] || die "پورت‌ها باید متفاوت و غیر از 80/443/8088 باشند"

apt-get update -qq
apt-get install -y -qq curl openssl iproute2 >/dev/null
if ! command -v backpack >/dev/null; then
  A=$(uname -m); case $A in x86_64) A=amd64;; aarch64) A=arm64;; *) die "معماری پشتیبانی نمی‌شود";; esac
  F=backpack_linux_$A.tar.gz; U=https://github.com/AminMGMT/BackPack/releases/download/v2.2.0
  [[ -f $F && -f SHA256SUMS ]] || { curl -fsSLO $U/$F && curl -fsSLO $U/SHA256SUMS; } || die "دانلود نشد؛ $F و SHA256SUMS را کنار اسکریپت بگذارید"
  grep -q " [*]\?$F\$" SHA256SUMS && sha256sum -c --ignore-missing SHA256SUMS || die "checksum نادرست"
  X=$(mktemp -d); tar xzf $F -C "$X"; install -m755 "$X/backpack" /usr/local/bin/backpack; rm -rf "$X"
fi
mkdir -p /etc/wgpanel; chmod 700 /etc/wgpanel
systemctl stop wgp-tunnel 2>/dev/null || true
CONF=/etc/wgpanel/tunnel.toml

if [[ $ROLE == 1 ]]; then
  free t "$TPORT"; free u "$TPORT"; free t 80; free t 443; free u "$WPORT"
  TOKEN=$(openssl rand -hex 32); TLS=""
  if [[ $T == wss* ]]; then
    openssl req -x509 -newkey rsa:2048 -nodes -days 3650 -subj /CN=localhost -keyout /etc/wgpanel/key.pem -out /etc/wgpanel/cert.pem 2>/dev/null
    TLS=$'tls_cert = "/etc/wgpanel/cert.pem"\ntls_key = "/etc/wgpanel/key.pem"'
  fi
  printf '[server]\nbind_addr = "0.0.0.0:%s"\ntransport = "%s"\ntoken = "%s"\naccept_udp = true\nports = ["80", "443", "%s"]\n%s\n' "$TPORT" "$T" "$TOKEN" "$WPORT" "$TLS" >$CONF
else
  IRAN=$(ask "IP سرور ایران"); [[ $IRAN =~ ^[A-Za-z0-9.-]+$ ]] || die "آدرس نامعتبر"
  TOKEN=$(ask "توکن (از خروجی سرور ایران)"); [[ $TOKEN =~ ^[0-9a-f]{64}$ ]] || die "توکن باید ۶۴ کاراکتر باشد"
  DOMAIN=$(ask "دامنه پنل (رکورد A روی IP ایران)"); [[ $DOMAIN =~ ^[A-Za-z0-9.-]+\.[A-Za-z]{2,}$ ]] || die "دامنه نامعتبر"
  printf '[client]\nremote_addr = "%s:%s"\ntransport = "%s"\ntoken = "%s"\n' "$IRAN" "$TPORT" "$T" "$TOKEN" >$CONF
fi
chmod 600 $CONF
backpack check -c $CONF || die "کانفیگ تانل رد شد"
unit(){ printf '[Unit]\nAfter=network-online.target %s\nWants=network-online.target\n[Service]\nExecStart=%s\nRestart=always\nRestartSec=3\nLimitNOFILE=1048576\n[Install]\nWantedBy=multi-user.target\n' "${3:-}" "$2" >/etc/systemd/system/$1.service; systemctl daemon-reload; systemctl enable -q $1; systemctl restart $1; }
unit wgp-tunnel "/usr/local/bin/backpack -c $CONF"
allow(){ if command -v ufw >/dev/null && ufw status | grep -q "Status: active"; then for r in "$@"; do ufw allow "$r" >/dev/null; done; fi; }

if [[ $ROLE == 1 ]]; then
  allow "$TPORT" 80/tcp 443/tcp "$WPORT/udp"
  [[ $T == xdi ]] && echo "نکته: ICMP باید در فایروال دیتاسنتر باز باشد."
  echo; echo "سرور ایران آماده است. روی سرور خارج همین‌ها را وارد کنید:"
  echo "ترنسپورت: $T | پورت تانل: $TPORT | پورت وایرگارد: $WPORT"; echo "توکن: $TOKEN"
  exit 0
fi

apt-get install -y -qq wireguard-tools iptables qrencode caddy python3 >/dev/null
WAN=$(ip -4 route show default | awk '{print $5; exit}'); [[ -n $WAN ]] || die "کارت شبکه اصلی پیدا نشد"
PASS=$(openssl rand -base64 15 | tr '+/' 'xy'); SALT=$(openssl rand -hex 16)
HASH=$(python3 -c 'import hashlib,sys;print(hashlib.pbkdf2_hmac("sha256",sys.argv[1].encode(),bytes.fromhex(sys.argv[2]),200000).hex())' "$PASS" "$SALT")
printf '{"wg_port":%d,"wan":"%s","endpoint":"%s:%d","salt":"%s","hash":"%s"}\n' "$WPORT" "$WAN" "$DOMAIN" "$WPORT" "$SALT" "$HASH" >/etc/wgpanel/config.json
chmod 600 /etc/wgpanel/config.json
install -d /opt/wgpanel; install -m644 panel.py index.html /opt/wgpanel/
mkdir -p /etc/wireguard
echo "net.ipv4.ip_forward=1" >/etc/sysctl.d/99-wgp.conf; sysctl -q -p /etc/sysctl.d/99-wgp.conf
systemctl stop wg-quick@wg0 2>/dev/null || true
[[ -f /etc/wireguard/wg0.conf && ! -f /etc/wgpanel/db.json ]] && die "یک wg0 دیگر از قبل وجود دارد؛ دست نزدم"
WGP_INIT=1 python3 /opt/wgpanel/panel.py
systemctl enable -q wg-quick@wg0; systemctl restart wg-quick@wg0
unit wgp-panel "/usr/bin/python3 /opt/wgpanel/panel.py" wg-quick@wg0.service
[[ -f /etc/caddy/Caddyfile.bak-wgp ]] || cp /etc/caddy/Caddyfile /etc/caddy/Caddyfile.bak-wgp
printf '%s {\n\treverse_proxy 127.0.0.1:8088\n}\n' "$DOMAIN" >/etc/caddy/Caddyfile
systemctl enable -q caddy; systemctl restart caddy
allow 80/tcp 443/tcp
echo; echo "پنل: https://$DOMAIN"; echo "رمز (فقط همین‌جا نمایش داده می‌شود): $PASS"
