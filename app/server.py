#!/usr/bin/env python3
import base64,ipaddress,json,os,re,secrets,subprocess,threading,time,tempfile,hmac,hashlib
from urllib.parse import quote,urlencode
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
from iran import usage
D=os.environ.get('XW_DIR','/etc/x-wire'); WG=os.environ.get('XW_WG','/etc/wireguard/wg0.conf')
DB=D+'/db.json'; L=threading.Lock(); SLOW=threading.Lock(); S={}
C=json.load(open(D+'/config.json'))
def run(*a,i=None): return subprocess.run(a,input=i,capture_output=True,text=True,check=True).stdout.strip()
def load():
    if os.path.exists(DB): d=json.load(open(DB))
    else:
        k=run('wg','genkey'); d={'key':k,'pub':run('wg','pubkey',i=k),'peers':[]}
    for p in d['peers']:
        for f,v in (('limit',0),('start',0),('exp',0),('down',0),('up',0),('last',[0,0])): p.setdefault(f,v)
        p.setdefault('devices',0); p.setdefault('hwids',{}); p.setdefault('sub',secrets.token_urlsafe(24))
        if p.pop('hold',False): p['on']=False
        p.pop('owner',None); p.setdefault('node','')
    d.pop('admins',None); d.setdefault('nodes',[]); d.setdefault('api',[])
    for n in d['nodes']: n.setdefault('ttok',secrets.token_hex(32)); n.setdefault('atok',secrets.token_hex(32))
    return d
def pw(password,salt): return hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),200000).hex()
def state(p):
    if not p['on'] : return 'off'
    if p['exp'] and time.time()>=p['exp']: return 'expired'
    if p['limit'] and p['down']+p['up']>=p['limit']: return 'full'
    return 'active'
def amounts(b,p):
    if b.get('gb') not in (None,''):
        gb=float(b['gb'])
        if not 0<=gb<=100000: raise ValueError
        p['limit']=int(gb*1e9)
    if b.get('days') not in (None,''):
        days=int(b['days'])
        if not 0<=days<=3650: raise ValueError
        p['start']=int(time.time()); p['exp']=p['start']+days*86400 if days else 0
def account(d,s):
    now=int(time.time())
    for p in d['peers']:
        if p.get('cycle') and now-p.get('reset_at',now)>=p['cycle']*86400: p['down']=p['up']=0; p['reset_at']=now
        c=s.get(p['pub'])
        if c and p.get('wait') and c['seen']>=p['start']: p['exp']=now+p['wait']; p['wait']=0
        if not c:
            if not p['node'] or state(p)!='active': p['last']=[0,0]
            continue
        p['seen']=max(p.get('seen',0),c['seen'])
        day=d.setdefault('daily',{}); today=time.strftime('%Y-%m-%d'); before=p['down']+p['up']
        for i,(k,f) in enumerate((('rx','up'),('tx','down'))):
            p[f]+=c[k]-p['last'][i] if c[k]>=p['last'][i] else c[k]
        p['last']=[c['rx'],c['tx']]
        day[today]=day.get(today,0)+p['down']+p['up']-before
        for old in sorted(day)[:-30]: del day[old]
def watch():
    while True:
        time.sleep(10)
        try:
            with L:
                d=load(); s=stats(); account(d,s)
                if any((state(p)=='active')!=(p['pub'] in s) for p in d['peers'] if not p['node']) and os.path.exists('/sys/class/net/wg0'): save(d)
                else:
                    write(DB,json.dumps(d))
        except Exception as e: print('watch:',e,flush=True)
def write(p,t):
    with open(p+'.tmp','w') as f: f.write(t)
    os.chmod(p+'.tmp',0o600); os.replace(p+'.tmp',p)
def peers_conf(d): return ''.join(f"\n[Peer]\nPublicKey = {p['pub']}\nPresharedKey = {p['psk']}\nAllowedIPs = {p['ip']}/32\n" for p in d['peers'] if state(p)=='active' and not p['node'])
def save(d):
    head=f"[Interface]\nPrivateKey = {d['key']}\nListenPort = {C['wg_port']}\n"
    nat=f"-s 10.66.0.0/24 -o {C['wan']} -j MASQUERADE"
    up=f"iptables -t mangle -A FORWARD -p tcp --tcp-flags SYN,RST SYN -j TCPMSS --clamp-mss-to-pmtu; iptables -t nat -A POSTROUTING {nat}; iptables -I FORWARD -i %i -j ACCEPT; iptables -I FORWARD -o %i -j ACCEPT"
    down=up.replace(' -A ',' -D ').replace(' -I ',' -D ')
    write(DB,json.dumps(d))
    write(WG,head+f"Address = 10.66.0.1/24\nMTU = 1280\nPostUp = {up}\nPostDown = {down}\n"+peers_conf(d))
    if os.path.exists('/sys/class/net/wg0'):
        with tempfile.NamedTemporaryFile('w') as f:
            f.write(head+peers_conf(d)); f.flush(); run('wg','syncconf','wg0',f.name)
NS={}
def stats():
    try: rows=[l.split('\t') for l in run('wg','show','wg0','dump').splitlines()[1:]]
    except Exception: rows=[]
    out={r[0]:{'seen':int(r[4]),'rx':int(r[5]),'tx':int(r[6])} for r in rows}
    d=json.load(open(DB)) if os.path.exists(DB) else {'peers':[]}
    for p in d['peers']:
        t,rep=NS.get(p.get('node'),(0,{}))
        if time.time()-t<60 and p['pub'] in rep: out[p['pub']]=dict(zip(('seen','rx','tx'),rep[p['pub']]))
    return out
VERSION='1.0.0'
def domain(): return C['endpoint'].rsplit(':',1)[0]
def node_up(n): return time.time()-NS.get(n['id'],(0,))[0]<60
IRAN=[0,None]
def tun(k,v=''):
    try: m=re.search(k+r' = "(\w+)"',open(D+'/tunnel.toml').read())
    except OSError: m=None
    return m[1] if m else v
def net(d): return {'dns':'1.1.1.1, 1.0.0.1','mtu':1280,'keepalive':15,'ipv6':1,'lan':0,**d.get('net',{})}
def node_key(n):
    return 'XWN2:'+base64.b64encode(f"{n['slot']} {domain()} {tun('transport','tcp')} {n['ttok']} {n['atok']}".encode()).decode()
def edge(d,p):
    n=next((n for n in d['nodes'] if n['id']==p['node']),None)
    return (n['pub'],f"{domain()}:{51900+n['slot']}") if n else (d['pub'],C['endpoint'])
PUBLIC='0.0.0.0/5, 8.0.0.0/7, 11.0.0.0/8, 12.0.0.0/6, 16.0.0.0/4, 32.0.0.0/3, 64.0.0.0/2, 128.0.0.0/3, 160.0.0.0/5, 168.0.0.0/6, 172.0.0.0/12, 172.32.0.0/11, 172.64.0.0/10, 172.128.0.0/9, 173.0.0.0/8, 174.0.0.0/7, 176.0.0.0/4, 192.0.0.0/9, 192.128.0.0/11, 192.160.0.0/13, 192.169.0.0/16, 192.170.0.0/15, 192.172.0.0/14, 192.176.0.0/12, 192.192.0.0/10, 193.0.0.0/8, 194.0.0.0/7, 196.0.0.0/6, 200.0.0.0/5, 208.0.0.0/4'
def allowed(n): return (PUBLIC if n['lan'] else '0.0.0.0/0')+(', ::/0' if n['ipv6'] else '')
def extras(d,p,b):
    if 'name' in b and b['name']!=p.get('name'):
        name=str(b['name'])
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,15}',name) or any(x['name']==name for x in d['peers']): raise Bad('name')
        p['name']=name
    if 'note' in b:
        note=str(b['note']).strip()[:100]
        if not note.replace('\u200c','').isprintable(): raise Bad('note')
        p['note']=note
    if 'cycle' in b:
        c=int(b['cycle'] or 0)
        if not 0<=c<=365: raise ValueError
        if c!=p.get('cycle',0): p['cycle']=c; p['reset_at']=int(time.time())
def amounts_first(b,p):
    if b.get('days') not in (None,''):
        p['wait']=0
        if b.get('first') and p['exp']: p['wait']=p['exp']-p['start']; p['exp']=0
def client(d,p):
    n=p['ip'].rsplit('.',1)[1]
    return f"[Interface]\nPrivateKey = {p['key']}\nAddress = {p['ip']}/32, fd66:66::{n}/128\nDNS = {net(d)['dns']}\nMTU = {net(d)['mtu']}\n\n[Peer]\nPublicKey = {edge(d,p)[0]}\nPresharedKey = {p['psk']}\nEndpoint = {edge(d,p)[1]}\nAllowedIPs = {allowed(net(d))}\nPersistentKeepalive = {net(d)['keepalive']}\n"
def uri(d,p):
    n=p['ip'].rsplit('.',1)[1]
    q=urlencode({'publickey':edge(d,p)[0],'presharedkey':p['psk'],'address':f"{p['ip']}/32,fd66:66::{n}/128",'mtu':net(d)['mtu'],'keepalive':net(d)['keepalive']},quote_via=quote)
    return f"wireguard://{quote(p['key'],safe='')}@{edge(d,p)[1]}?{q}#{quote('X-Wire '+p['name'])}"
def keys(p):
    k=run('wg','genkey'); p.update(key=k,pub=run('wg','pubkey',i=k),psk=run('wg','genpsk'),last=[0,0],hwids={})
def devices(v):
    n=int(v or 0)
    if not 0<=n<=100: raise ValueError
    return n
class Bad(Exception): pass
def find(rows,i):
    x=next((x for x in rows if x['id']==i),None)
    if not x: raise KeyError
    return x
def operate(d,op,b):
    if b.get('node') and b['node'] not in [n['id'] for n in d['nodes']]: raise Bad('node')
    if op=='add':
        name=str(b.get('name',''))
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,15}',name) or any(p['name']==name for p in d['peers']): raise Bad('name')
        used={p['ip'] for p in d['peers']}
        ip=next((f'10.66.0.{i}' for i in range(2,255) if f'10.66.0.{i}' not in used),None)
        if not ip: raise Bad('full')
        p={'id':secrets.token_hex(6),'name':name,'ip':ip,'on':True,'limit':0,'start':0,'exp':0,'down':0,'up':0,'devices':devices(b.get('devices')),'node':b.get('node') or '','sub':secrets.token_urlsafe(24)}
        amounts(b,p); amounts_first(b,p); extras(d,p,{k:b[k] for k in ('note','cycle') if k in b}); keys(p); d['peers'].append(p); return p
    p=find(d['peers'],b.get('id'))
    if op=='edit':
        if 'devices' in b: p['devices']=devices(b['devices'])
        if 'node' in b and (b['node'] or '')!=p['node']: p['node']=b['node'] or ''; p['last']=[0,0]
        extras(d,p,b); amounts(b,p); amounts_first(b,p)
        if b.get('reset'): p['down']=p['up']=0
    elif op=='renew':
        if p.get('wait'): p['wait']+=30*86400
        else: p['exp']=max(p['exp'],int(time.time()))+30*86400
    elif op=='toggle': p['on']=not p['on']
    elif op=='revoke': keys(p)
    elif op=='delete': d['peers'].remove(p)
    else: raise KeyError
    return p
def admin(d,op,b):
    if op=='node_add':
        name=str(b.get('name','')).strip()[:24]
        if not name: raise Bad('name')
        slot=next(i for i in range(1,200) if i not in {n['slot'] for n in d['nodes']})
        k,m=run('wg','genkey'),run('wg','genkey')
        n={'id':secrets.token_hex(6),'name':name,'slot':slot,'ttok':secrets.token_hex(32),'atok':secrets.token_hex(32),'key':k,'pub':run('wg','pubkey',i=k),'mkey':m,'mpub':run('wg','pubkey',i=m),'psk':run('wg','genpsk')}
        d['nodes'].append(n); return {'id':n['id'],'key':node_key(n)}
    if op=='node_del':
        if any(p['node']==b.get('id') for p in d['peers']): raise Bad('node_used')
        d['nodes'].remove(find(d['nodes'],b.get('id'))); return {}
    if op=='key_add':
        t='xw_'+secrets.token_urlsafe(32)
        d['api'].append({'id':secrets.token_hex(6),'name':str(b.get('name','')).strip()[:24] or 'API','hash':hashlib.sha256(t.encode()).hexdigest(),'created':int(time.time())}); return {'token':t}
    if op=='key_del': d['api'].remove(find(d['api'],b.get('id'))); return {}
    raise KeyError
def set_net(d,b):
    x={**net(d),**{k:b[k] for k in ('dns','mtu','keepalive','ipv6','lan') if k in b}}
    try: dns=', '.join(str(ipaddress.ip_address(i.strip())) for i in str(x['dns']).split(',')); m,k=int(x['mtu']),int(x['keepalive'])
    except ValueError: raise Bad('net')
    if not (1200<=m<=1420 and 0<=k<=60): raise Bad('net')
    d['net']={'dns':dns,'mtu':m,'keepalive':k,'ipv6':int(str(x['ipv6'])=='1'),'lan':int(str(x['lan'])=='1')}
def check(d):
    def walk(v):
        if isinstance(v,str): assert v.replace('\u200c','').isprintable()
        elif isinstance(v,dict): [walk(x) for kv in v.items() for x in kv]
        elif isinstance(v,list): [walk(x) for x in v]
    try:
        walk(d); assert d['key'] and d['pub']; set_net({},d.get('net',{}) or net({}))
        for x in d['peers']+d.get('nodes',[])+d.get('api',[]): assert re.fullmatch(r'[\w-]+',x['id'])
        for p in d['peers']:
            assert re.fullmatch(r'[\w-]{1,15}',p['name']) and all(k in p for k in ('key','pub','psk','on'))
            ipaddress.IPv4Address(p['ip'])
        for n in d.get('nodes',[]): assert type(n['slot']) is int and 0<n['slot']<200
    except Exception: raise Bad('backup')
def view(d,p,s):
    return {**{k:p[k] for k in ('id','name','ip','on','limit','exp','down','up','devices','node','sub')},'hw':[x['name'] for x in p['hwids'].values()],'state':state(p),'note':p.get('note',''),'cycle':p.get('cycle',0),'wait':p.get('wait',0),'seen':max(p.get('seen',0),s.get(p['pub'],{}).get('seen',0))}
WEB=os.path.join(os.path.dirname(os.path.abspath(__file__)),'web')
STATIC={'/':'index.html',**{'/'+f:f for f in ('style.css','app.js','logo.svg','arabic.woff2','latin.woff2')}}
TYPES={'html':'text/html; charset=utf-8','css':'text/css','js':'text/javascript','svg':'image/svg+xml','woff2':'font/woff2'}
class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def send(self,code,body=b'',type='application/json',extra=()):
        if not isinstance(body,bytes): body=(body if isinstance(body,str) else json.dumps(body)).encode()
        self.send_response(code)
        for k,v in [('Content-Type',type),('Content-Length',str(len(body))),('Cache-Control','no-store'),('X-Frame-Options','DENY'),('X-Content-Type-Options','nosniff'),('Referrer-Policy','no-referrer'),('Strict-Transport-Security','max-age=31536000'),('Content-Security-Policy',"default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'"),*extra]: self.send_header(k,v)
        self.end_headers(); self.wfile.write(body)
    def file(self,name):
        with open(os.path.join(WEB,name),'rb') as f: self.send(200,f.read(),TYPES[name.rsplit('.',1)[1]])
    def body(self,cap=4096):
        n=int(self.headers.get('Content-Length',0))
        if not 0<=n<=cap: raise ValueError
        b=json.loads(self.rfile.read(n) or b'{}')
        if not isinstance(b,dict): raise ValueError
        return b
    def authed(self):
        m=re.search(r'(?:^|; )s=([\w-]+)',self.headers.get('Cookie',''))
        if not m or S.get(m[1],0)<time.time(): return False
        self.sid=m[1]; return True
    def subscribe(self,token,info):
        hw=self.headers.get('x-hwid','').strip()[:128]
        with L:
            d=load(); p=next((p for p in d['peers'] if hmac.compare_digest(p['sub'].encode(),token.encode())),None)
            if not p: return self.send(404,{})
            if info:
                node=next((n['name'] for n in d['nodes'] if n['id']==p['node']),'')
                return self.send(200,{**{k:p[k] for k in ('name','limit','exp','down','up','devices')},'count':len(p['hwids']),'open':not p['devices'],'wait':p.get('wait',0),'state':state(p),'node':node,'now':int(time.time())})
            if info is None:
                if p['devices'] or state(p)!='active': return self.send(403,{})
                if self.path.endswith('?qr=1'): return self.send(200,run('qrencode','-t','SVG','-o','-',i=client(d,p)),'image/svg+xml')
                return self.send(200,client(d,p),'text/plain',[('Content-Disposition',f'attachment; filename="{p["name"]}.conf"')])
            if not hw and 'text/html' in self.headers.get('Accept',''): return self.file('sub.html')
            if state(p)!='active': return self.send(403,'inactive','text/plain')
            if p['devices'] and hw not in p['hwids']:
                if not hw: return self.send(403,'this app does not send a device id','text/plain',[('x-hwid-active','true'),('x-hwid-not-supported','true')])
                if len(p['hwids'])>=p['devices']: return self.send(403,'device limit reached','text/plain',[('x-hwid-active','true'),('x-hwid-max-devices-reached','true'),('x-hwid-limit','true')])
            if hw and (hw in p['hwids'] or len(p['hwids'])<100):
                p['hwids'][hw]={'name':(self.headers.get('x-device-model') or self.headers.get('User-Agent') or '')[:40],'seen':int(time.time())}
                write(DB,json.dumps(d))
            self.send(200,base64.b64encode(uri(d,p).encode()),'text/plain',[('subscription-userinfo',f"upload={p['up']}; download={p['down']}; total={p['limit']}; expire={p['exp']}"),('profile-title','X-Wire '+p['name']),('profile-update-interval','12')])
    # Public API: https://<panel domain>/v1/...  with  Authorization: Bearer <key>
    def v1(self):
        t=self.headers.get('Authorization','')[7:]
        parts=self.path.split('?')[0].strip('/').split('/')[1:]
        with L:
            d=load()
            if not any(hmac.compare_digest(k['hash'],hashlib.sha256(t.encode()).hexdigest()) for k in d['api']):
                return self.send(401,{'error':'unauthorized'})
            account(d,stats()); s=stats(); m=self.command
            full=lambda p:{**view(d,p,s),'sub_url':f"https://{self.headers.get('Host','')}/sub/{p['sub']}",'config':client(d,p)}
            if parts==['info'] and m=='GET':
                return self.send(200,{'version':VERSION,'users':len(d['peers']),'active':sum(state(p)=='active' for p in d['peers']),'traffic':sum(p['down']+p['up'] for p in d['peers']),'nodes':[{'id':n['id'],'name':n['name'],'connected':node_up(n)} for n in d['nodes']]})
            if parts==['users'] and m=='GET': return self.send(200,[view(d,p,s) for p in d['peers']])
            if parts==['users'] and m=='POST': p=operate(d,'add',self.body()); save(d); return self.send(201,full(p))
            if len(parts)==2 and parts[0]=='users':
                if m=='GET': return self.send(200,full(find(d['peers'],parts[1])))
                if m=='PATCH': p=operate(d,'edit',{**self.body(),'id':parts[1]}); save(d); return self.send(200,full(p))
                if m=='DELETE': operate(d,'delete',{'id':parts[1]}); save(d); return self.send(200,{})
            if parts==['server'] and m=='GET': return self.send(200,{'main':usage(),'iran':IRAN[1] if time.time()-IRAN[0]<60 else None})
            if parts==['nodes'] and m=='GET': return self.send(200,[{'id':n['id'],'name':n['name'],'connected':node_up(n)} for n in d['nodes']])
            if len(parts)==3 and parts[0]=='users' and m=='POST' and parts[2] in ('toggle','revoke','reset','renew'):
                op,b=('edit',{'reset':True}) if parts[2]=='reset' else (parts[2],{})
                p=operate(d,op,{**b,'id':parts[1]}); save(d); return self.send(200,full(p))
            self.send(404,{'error':'not_found'})
    def route(self):
        try:
            if self.path.startswith('/v1/'): return self.v1()
            if self.command=='GET': return self.get()
            if self.command=='POST': return self.post()
            self.send(404,{})
        except Bad as e: self.send(400,{'error':str(e)})
        except KeyError: self.send(404,{'error':'not_found'})
        except (ValueError,TypeError): self.send(400,{'error':'number'})
        except Exception as e:
            print('error:',e,flush=True); self.send(500,{'error':'server'})
    do_GET=do_POST=do_PATCH=do_DELETE=route
    def get(self):
        path,_,query=self.path.partition('?')
        if path in STATIC: return self.file(STATIC[path])
        m=re.fullmatch(r'/sub/([\w-]{20,64})',path)
        if m: return self.subscribe(m[1],None if query in ('qr=1','conf=1') else query=='info=1')
        if not self.authed(): return self.send(401,{})
        d=load()
        if path=='/api/state':
            s=stats()
            return self.send(200,{'now':int(time.time()),'net':net(d),'sys':{'main':usage(),'iran':IRAN[1] if time.time()-IRAN[0]<60 else None},'daily':d.get('daily',{}),'peers':[view(d,p,s) for p in d['peers']],
              'nodes':[{'id':n['id'],'name':n['name'],'up':node_up(n),'key':node_key(n)} for n in d['nodes']],
              'api':[{k:x[k] for k in ('id','name','created')} for x in d['api']]})
        if path=='/api/backup':
            return self.send(200,d,extra=[('Content-Disposition',f'attachment; filename="x-wire-backup-{time.strftime("%Y%m%d")}.json"')])
        m=re.fullmatch(r'/api/(conf|qr)/(\w+)',path)
        if not m: return self.send(404,{})
        p=find(d['peers'],m[2])
        if m[1]=='conf': return self.send(200,client(d,p),'text/plain',[('Content-Disposition',f'attachment; filename="{p["name"]}.conf"')])
        self.send(200,run('qrencode','-t','SVG','-o','-',i=client(d,p)),'image/svg+xml')
    def post(self):
        if self.path in ('/node/sync','/iran/sync'):
            h=self.headers.get('Authorization','')[7:].encode()
            with L:
                d=load()
                if self.path=='/iran/sync':
                    t=tun('token')
                    if not t or not hmac.compare_digest(hashlib.sha256(('iran'+t).encode()).hexdigest().encode(),h): return self.send(401,{})
                    IRAN[:]=[time.time(),self.body()]
                    return self.send(200,{'nodes':[[n['slot'],tun('transport','tcp'),n['ttok']] for n in d['nodes']]})
                n=next((n for n in d['nodes'] if hmac.compare_digest(n['atok'].encode(),h)),None)
                if not n: return self.send(401,{})
                NS[n['id']]=(time.time(),self.body(1<<20))
                return self.send(200,{'key':n['key'],'peers':[[p['pub'],p['psk'],p['ip']] for p in d['peers'] if p['node']==n['id'] and state(p)=='active']})
        if self.headers.get('X-Panel')!='1': return self.send(403,{})
        op=self.path[5:]
        if op=='restore':
            if not self.authed(): return self.send(401,{})
            n=self.body(8<<20); check(n)
            with L:
                write(D+'/db.before-restore.json',json.dumps(load())); write(DB,json.dumps(n)); save(load())
            return self.send(200,{})
        b=self.body()
        if op=='login':
            if not hmac.compare_digest(pw(str(b.get('password',''))[:200],C['salt']),C['hash']):
                with SLOW: time.sleep(1)
                return self.send(401,{})
            t=secrets.token_urlsafe(32); S[t]=time.time()+86400
            return self.send(200,{},extra=[('Set-Cookie',f's={t}; HttpOnly; Secure; SameSite=Strict; Path=/; Max-Age=86400')])
        if not self.authed(): return self.send(401,{})
        if op=='logout': S.pop(self.sid,None); return self.send(200,{})
        if op=='password':
            if not hmac.compare_digest(pw(str(b.get('old',''))[:200],C['salt']),C['hash']):
                time.sleep(1); raise Bad('old_pass')
            new=str(b.get('new',''))
            if not 8<=len(new)<=200: raise Bad('short_pass')
            with L:
                salt=secrets.token_hex(16); C.update(salt=salt,hash=pw(new,salt)); write(D+'/config.json',json.dumps(C))
                for t in [t for t in S if t!=self.sid]: del S[t]
            return self.send(200,{})
        with L:
            d=load(); account(d,stats())
            if op=='net': set_net(d,b); save(d); return self.send(200,{})
            out=admin(d,op,b) if op.startswith(('node_','key_')) else {'id':operate(d,op,b)['id']}
            save(d)
        self.send(200,out)
if __name__=='__main__':
    os.umask(0o077); save(load())
    if not os.environ.get('XW_INIT'):
        threading.Thread(target=watch,daemon=True).start(); ThreadingHTTPServer(('127.0.0.1',int(os.environ.get('XW_PORT',8088))),H).serve_forever()
