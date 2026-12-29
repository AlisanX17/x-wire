#!/usr/bin/env python3
# Iran agent: reports server usage and keeps one tunnel per node.
import glob,json,os,re,shutil,subprocess,time,urllib.request
_last={'t':0,'out':None,'cpu':(0,0),'net':(0,0,0)}
def usage():
    now=time.time()
    if _last['out'] and now-_last['t']<3: return _last['out']
    v=[int(x) for x in open('/proc/stat').readline().split()[1:9]]
    total,idle=sum(v),v[3]+v[4]
    dt,di=total-_last['cpu'][0],idle-_last['cpu'][1]
    rows=[l.split() for l in open('/proc/net/route').readlines()[1:]]
    wan=next((r[0] for r in rows if r[1]=='00000000'),'')
    rx=tx=0
    for l in open('/proc/net/dev').readlines()[2:]:
        name,data=l.split(':',1)
        if name.strip()==wan: d=data.split(); rx,tx=int(d[0]),int(d[8])
    t0,r0,x0=_last['net']; span=now-t0
    m={l.split(':')[0]:int(l.split()[1]) for l in open('/proc/meminfo')}
    k=shutil.disk_usage('/'); used=m['MemTotal']-m['MemAvailable']
    out={'cpu':round(100*(dt-di)/dt) if dt>0 else 0,'ram':round(100*used/m['MemTotal']),'disk':round(100*k.used/k.total),
         'mem':round(used/1048576,1),'memt':round(m['MemTotal']/1048576,1),'up':int(float(open('/proc/uptime').read().split()[0])),
         'rx':max(0,int((rx-r0)/span)) if t0 else 0,'tx':max(0,int((tx-x0)/span)) if t0 else 0}
    _last.update(t=now,out=out,cpu=(total,idle),net=(now,rx,tx))
    return out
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
    import socket
    real=socket.getaddrinfo
    socket.getaddrinfo=lambda h,*a,**k: real('127.0.0.1' if h==C['domain'] else h,*a,**k)
    while True:
        try:
            q=urllib.request.Request(f"https://{C['domain']}/iran/sync",json.dumps(usage()).encode(),{'Authorization':'Bearer '+C['token']})
            apply(json.load(urllib.request.urlopen(q,timeout=15))['nodes'])
        except Exception as e: print('sync:',e,flush=True)
        time.sleep(10)
