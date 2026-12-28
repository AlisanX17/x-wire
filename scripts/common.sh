die(){ echo -e "\e[31m✗ $*\e[0m" >&2; exit 1; }
ok(){ echo -e "\e[32m✓\e[0m $*"; }
step(){ echo -e "\n\e[1;33m▸ $*\e[0m"; }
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
  install -m644 app/server.py /opt/x-wire/
  install -m644 app/web/* /opt/x-wire/web/
  if [[ -f /root/font.woff2 ]]; then install -m644 /root/font.woff2 /opt/x-wire/web/; fi
}
