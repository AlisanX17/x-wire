#!/usr/bin/env python3
# Iran agent: reports server usage and keeps one tunnel per node.
import glob,json,os,re,shutil,subprocess,time,urllib.request
def usage():
    m={l.split(':')[0]:int(l.split()[1]) for l in open('/proc/meminfo')}
    k=shutil.disk_usage('/')
    return {'cpu':min(100,round(os.getloadavg()[0]*100/os.cpu_count())),'ram':round(100-m['MemAvailable']*100/m['MemTotal']),'disk':round(k.used*100/k.total)}
def ctl(*a): subprocess.run(['systemctl',*a],check=False)
def apply(nodes):
    keep=set()
    for slot,t,tok in nodes:
        if not (type(slot) is int and 0<slot<200 and re.fullmatch('[a-z]+',t) and re.fullmatch('[0-9a-f]{64}',tok)): continue
        name=f'x-wire-node{slot}'; path=f'/etc/x-wire/node{slot}.toml'; keep.add(path)
        tls='tls_cert = "/etc/x-wire/cert.pem"\ntls_key = "/etc/x-wire/key.pem"\n' if t.startswith('wss') else ''
        conf=f'[server]\nbind_addr = "0.0.0.0:{3100+slot}"\ntransport = "{t}"\ntoken = "{tok}"\naccept_udp = true\nports = ["{51900+slot}"]\n{tls}'
        if os.path.exists(path) and open(path).read()==conf: continue
        with open(path,'w') as f: f.write(conf)
        os.chmod(path,0o600)
        with open(f'/etc/systemd/system/{name}.service','w') as f: f.write(f'[Service]\nExecStart=/usr/local/bin/backpack -c {path}\nRestart=always\n[Install]\nWantedBy=multi-user.target\n')
        ctl('daemon-reload'); ctl('enable',name); ctl('restart',name)
        if shutil.which('ufw'):
            for r in (str(3100+slot),f'{51900+slot}/udp'): subprocess.run(['ufw','allow',r],check=False)
    for path in glob.glob('/etc/x-wire/node[0-9]*.toml'):
        if path not in keep:
            ctl('disable','--now','x-wire-'+os.path.basename(path)[:-5]); os.remove(path)
if __name__=='__main__':
    C=json.load(open('/etc/x-wire/iran.json'))
    while True:
        try:
            q=urllib.request.Request(f"https://{C['domain']}/iran/sync",json.dumps(usage()).encode(),{'Authorization':'Bearer '+C['token']})
            apply(json.load(urllib.request.urlopen(q,timeout=15))['nodes'])
        except Exception as e: print('sync:',e,flush=True)
        time.sleep(10)
