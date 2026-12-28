#!/usr/bin/env python3
import json,subprocess,tempfile,time,urllib.request
C=json.load(open('/etc/x-wire/node.json'))
def sh(*a): return subprocess.run(a,capture_output=True,text=True,check=True).stdout
while True:
    try:
        rows=[l.split('\t') for l in sh('wg','show','xwnode','dump').splitlines()[1:]]
        body=json.dumps({r[0]:[int(r[4]),int(r[5]),int(r[6])] for r in rows}).encode()
        q=urllib.request.Request(f"https://{C['domain']}/node/sync",body,{'Authorization':'Bearer '+C['token']})
        r=json.load(urllib.request.urlopen(q,timeout=15))
        conf=f"[Interface]\nPrivateKey = {r['key']}\nListenPort = {C['port']}\n"+''.join(f"[Peer]\nPublicKey = {a}\nPresharedKey = {b}\nAllowedIPs = {ip}/32\n" for a,b,ip in r['peers'])
        with tempfile.NamedTemporaryFile('w') as f:
            f.write(conf); f.flush(); sh('wg','syncconf','xwnode',f.name)
    except Exception as e: print('sync:',e,flush=True)
    time.sleep(10)
