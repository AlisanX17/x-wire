die(){ echo -e "\e[31m✗ $*\e[0m" >&2; exit 1; }
ok(){ echo -e "\e[32m✓\e[0m $*"; }
step(){ echo -e "\n\e[1;33m▸ $*\e[0m"; }
# Safe latency tuning; anything the kernel does not support is skipped.
tune(){
  modprobe tcp_bbr 2>/dev/null || true
  printf '%s\n' net.core.default_qdisc=fq net.ipv4.tcp_congestion_control=bbr net.core.rmem_max=8388608 net.core.wmem_max=8388608 net.ipv4.tcp_mtu_probing=1 net.core.netdev_max_backlog=5000 net.core.rmem_default=1048576 net.core.wmem_default=1048576 net.netfilter.nf_conntrack_udp_timeout_stream=180 >/etc/sysctl.d/98-x-wire-net.conf
  sysctl -e -q -p /etc/sysctl.d/98-x-wire-net.conf 2>/dev/null || true
}
# Moves an old "wgpanel" install to the x-wire names; data is kept.
migrate(){
  [[ -d /etc/wgpanel && ! -e /etc/x-wire ]] || return 0
  step "Migrating the old installation"
  cp -a /etc/wgpanel "/root/wgpanel-backup-$(date +%s)"
  mv /etc/wgpanel /etc/x-wire
  [[ -f /etc/x-wire/tunnel.toml ]] && sed -i 's#/etc/wgpanel#/etc/x-wire#g' /etc/x-wire/tunnel.toml
  local n u
  for n in tunnel panel; do
    u=/etc/systemd/system/wgp-$n.service; [[ -f $u ]] || continue
    systemctl disable -q --now wgp-$n
    sed 's#/etc/wgpanel#/etc/x-wire#g;s#/opt/wgpanel/panel.py#/opt/x-wire/server.py#g' "$u" >/etc/systemd/system/x-wire-$n.service
    rm "$u"; systemctl daemon-reload; systemctl enable -q x-wire-$n
    [[ $n == tunnel ]] && systemctl start x-wire-tunnel
  done
  ok "Migration done"
}
deploy(){
  install -d /opt/x-wire/web
  install -m644 app/server.py app/iran.py /opt/x-wire/
  install -m644 app/web/* /opt/x-wire/web/
  rm -f /opt/x-wire/web/font.woff2
}
# Iran agent: node tunnels and server usage for the panel.
iran_agent(){
  apt-get install -y -qq python3 >/dev/null; install -d /opt/x-wire; install -m644 app/iran.py /opt/x-wire/
  printf '{"domain":"%s","token":"%s"}' "$1" "$(printf 'iran%s' "$2" | sha256sum | cut -d' ' -f1)" >/etc/x-wire/iran.json; chmod 600 /etc/x-wire/iran.json
  printf '[Service]\nExecStart=/usr/bin/python3 /opt/x-wire/iran.py\nRestart=always\n[Install]\nWantedBy=multi-user.target\n' >/etc/systemd/system/x-wire-iran.service
  systemctl daemon-reload; systemctl enable -q x-wire-iran; systemctl restart x-wire-iran
}
# Some releases have no caddy package: fall back to the official binary.
install_caddy(){
  command -v caddy >/dev/null && return 0
  DEBIAN_FRONTEND=noninteractive apt-get -o DPkg::Lock::Timeout=300 install -y -qq caddy >/dev/null 2>&1 && return 0
  local a v=2.8.4 f t u; a=$(dpkg --print-architecture); f=caddy_${v}_linux_$a.tar.gz; u=https://github.com/caddyserver/caddy/releases/download/v$v; t=$(mktemp -d)
  curl -fsSL --retry 3 -o "$t/$f" "$u/$f" && curl -fsSL --retry 3 -o "$t/sums" "$u/caddy_${v}_checksums.txt" || die "Could not download Caddy"
  (cd "$t" && grep " $f\$" sums | sha512sum -c --quiet) || die "Caddy checksum mismatch"
  tar xzf "$t/$f" -C "$t"; install -m755 "$t/caddy" /usr/bin/caddy
  printf '[Unit]\nAfter=network-online.target\nWants=network-online.target\n[Service]\nEnvironment=XDG_DATA_HOME=/var/lib XDG_CONFIG_HOME=/etc\nExecStart=/usr/bin/caddy run --config /etc/caddy/Caddyfile\nRestart=always\n[Install]\nWantedBy=multi-user.target\n' >/etc/systemd/system/caddy.service
  systemctl daemon-reload
}
