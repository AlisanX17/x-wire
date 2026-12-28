#!/usr/bin/env python3
import base64,json,os,re,secrets,subprocess,threading,time,tempfile,hmac,hashlib
from urllib.parse import quote,urlencode
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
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
        p.pop('owner',None)
    d.pop('admins',None)
    return d
def pw(password,salt): return hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),200000).hex()
def state(p):
    if not p['on'] : return 'off'
    if p['exp'] and time.time()>=p['exp']: return 'expired'
    if p['limit'] and p['down']+p['up']>=p['limit']: return 'full'
    return 'active'
def amounts(b,p):
    gb=float(b.get('gb') or 0); days=b.get('days')
    if not 0<=gb<=100000: raise ValueError
    p['limit']=int(gb*1e9)
    if days not in (None,''):
        days=int(days)
        if not 0<=days<=3650: raise ValueError
        p['start']=int(time.time()); p['exp']=p['start']+days*86400 if days else 0
def account(d,s):
    for p in d['peers']:
        c=s.get(p['pub'])
        if not c: p['last']=[0,0]; continue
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
                if any((state(p)=='active')!=(p['pub'] in s) for p in d['peers']) and os.path.exists('/sys/class/net/wg0'): save(d)
                else: write(DB,json.dumps(d))
        except Exception as e: print('watch:',e,flush=True)
def write(p,t):
    with open(p+'.tmp','w') as f: f.write(t)
    os.chmod(p+'.tmp',0o600); os.replace(p+'.tmp',p)
def peers_conf(d): return ''.join(f"\n[Peer]\nPublicKey = {p['pub']}\nPresharedKey = {p['psk']}\nAllowedIPs = {p['ip']}/32\n" for p in d['peers'] if state(p)=='active')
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
def stats():
    try: rows=[l.split('\t') for l in run('wg','show','wg0','dump').splitlines()[1:]]
    except Exception: return {}
    return {r[0]:{'seen':int(r[4]),'rx':int(r[5]),'tx':int(r[6])} for r in rows}
def client(d,p):
    n=p['ip'].rsplit('.',1)[1]
    return f"[Interface]\nPrivateKey = {p['key']}\nAddress = {p['ip']}/32, fd66:66::{n}/128\nDNS = 1.1.1.1, 1.0.0.1\nMTU = 1280\n\n[Peer]\nPublicKey = {d['pub']}\nPresharedKey = {p['psk']}\nEndpoint = {C['endpoint']}\nAllowedIPs = 0.0.0.0/0, ::/0\nPersistentKeepalive = 15\n"
def uri(d,p):
    n=p['ip'].rsplit('.',1)[1]
    q=urlencode({'publickey':d['pub'],'presharedkey':p['psk'],'address':f"{p['ip']}/32,fd66:66::{n}/128",'mtu':1280,'keepalive':15},quote_via=quote)
    return f"wireguard://{quote(p['key'],safe='')}@{C['endpoint']}?{q}#{quote('X-Wire '+p['name'])}"
def keys(p):
    k=run('wg','genkey'); p.update(key=k,pub=run('wg','pubkey',i=k),psk=run('wg','genpsk'),last=[0,0],hwids={})
def devices(v):
    n=int(v or 0)
    if not 0<=n<=100: raise ValueError
    return n
WEB=os.path.join(os.path.dirname(os.path.abspath(__file__)),'web')
STATIC={'/':('index.html','text/html; charset=utf-8'),**{'/'+f:(f,t) for f,t in (('style.css','text/css'),('app.js','text/javascript'),('logo.svg','image/svg+xml'),('arabic.woff2','font/woff2'),('latin.woff2','font/woff2'))}}
class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def send(self,code,body=b'',type='application/json',extra=()):
        if not isinstance(body,bytes): body=(body if isinstance(body,str) else json.dumps(body)).encode()
        self.send_response(code)
        for k,v in [('Content-Type',type),('Content-Length',str(len(body))),('Cache-Control','no-store'),('X-Frame-Options','DENY'),('X-Content-Type-Options','nosniff'),*extra]: self.send_header(k,v)
        self.end_headers(); self.wfile.write(body)
    def authed(self):
        m=re.search(r'(?:^|; )s=([\w-]+)',self.headers.get('Cookie',''))
        if not m or S.get(m[1],0)<time.time(): return False
        self.sid=m[1]; return True
    def subscribe(self,token):
        hw=self.headers.get('x-hwid','').strip()[:128]
        with L:
            d=load(); p=next((p for p in d['peers'] if hmac.compare_digest(p['sub'].encode(),token.encode())),None)
            if not p: return self.send(404,{})
            if state(p)!='active': return self.send(403,'inactive','text/plain')
            if p['devices'] and hw not in p['hwids']:
                if not hw: return self.send(403,'this app does not send a device id','text/plain',[('x-hwid-active','true'),('x-hwid-not-supported','true')])
                if len(p['hwids'])>=p['devices']: return self.send(403,'device limit reached','text/plain',[('x-hwid-active','true'),('x-hwid-max-devices-reached','true'),('x-hwid-limit','true')])
            if hw and (hw in p['hwids'] or len(p['hwids'])<100):
                p['hwids'][hw]={'name':(self.headers.get('x-device-model') or self.headers.get('User-Agent') or '')[:40],'seen':int(time.time())}
                write(DB,json.dumps(d))
            info=f"upload={p['up']}; download={p['down']}; total={p['limit']}; expire={p['exp']}"
            self.send(200,base64.b64encode(uri(d,p).encode()),'text/plain',[('subscription-userinfo',info),('profile-title','X-Wire '+p['name']),('profile-update-interval','12')])
    def do_GET(self):
        try:
            if self.path in STATIC:
                name,kind=STATIC[self.path]
                with open(os.path.join(WEB,name),'rb') as f: return self.send(200,f.read(),kind)
            m=re.fullmatch(r'/sub/([\w-]{20,64})',self.path.split('?')[0])
            if m: return self.subscribe(m[1])
            if not self.authed(): return self.send(401,{})
            d=load()
            if self.path=='/api/state':
                s=stats()
                return self.send(200,{'now':int(time.time()),'daily':d.get('daily',{}),'peers':[{**{k:p[k] for k in ('id','name','ip','on','limit','exp','down','up','devices','sub')},'hw':[x['name'] for x in p['hwids'].values()],'state':state(p),'seen':max(p.get('seen',0),s.get(p['pub'],{}).get('seen',0))} for p in d['peers']]})
            m=re.fullmatch(r'/api/(conf|qr)/(\w+)',self.path)
            p=m and next((p for p in d['peers'] if p['id']==m[2]),None)
            if not p: return self.send(404,{})
            if m[1]=='conf': return self.send(200,client(d,p),'text/plain',[('Content-Disposition',f'attachment; filename="{p["name"]}.conf"')])
            self.send(200,run('qrencode','-t','SVG','-o','-',i=client(d,p)),'image/svg+xml')
        except Exception as e:
            print('error:',e,flush=True); self.send(500,{})
    def do_POST(self):
        if self.headers.get('X-Panel')!='1': return self.send(403,{})
        try:
            n=int(self.headers.get('Content-Length',0))
            if not 0<=n<=4096: return self.send(413,{})
            b=json.loads(self.rfile.read(n) or b'{}')
            if self.path=='/api/login':
                if not hmac.compare_digest(pw(str(b.get('password',''))[:200],C['salt']),C['hash']):
                    with SLOW: time.sleep(1)
                    return self.send(401,{})
                t=secrets.token_urlsafe(32); S[t]=time.time()+86400
                return self.send(200,{},extra=[('Set-Cookie',f's={t}; HttpOnly; Secure; SameSite=Strict; Path=/; Max-Age=86400')])
            if not self.authed(): return self.send(401,{})
            if self.path=='/api/logout':
                S.pop(self.sid,None); return self.send(200,{})
            with L:
                d=load(); account(d,stats())
                if self.path=='/api/add':
                    name=str(b.get('name',''))
                    if not re.fullmatch(r'[A-Za-z0-9_-]{1,15}',name) or any(p['name']==name for p in d['peers']): return self.send(400,{'error':'نام باید یکتا و حداکثر ۱۵ حرف انگلیسی یا عدد باشد'})
                    used={p['ip'] for p in d['peers']}
                    ip=next((f'10.66.0.{i}' for i in range(2,255) if f'10.66.0.{i}' not in used),None)
                    if not ip: return self.send(400,{'error':'ظرفیت پر شده است'})
                    p={'id':secrets.token_hex(6),'name':name,'ip':ip,'on':True,'limit':0,'start':0,'exp':0,'down':0,'up':0,'devices':devices(b.get('devices')),'sub':secrets.token_urlsafe(24)}
                    amounts(b,p); keys(p); d['peers'].append(p)
                else:
                    p=next((p for p in d['peers'] if p['id']==b.get('id')),None)
                    if not p: return self.send(404,{})
                    if self.path=='/api/toggle': p['on']=not p['on']
                    elif self.path=='/api/edit':
                        p['devices']=devices(b.get('devices')); amounts(b,p)
                        if b.get('reset'): p['down']=p['up']=0
                    elif self.path=='/api/revoke': keys(p)
                    elif self.path=='/api/delete': d['peers'].remove(p)
                    else: return self.send(404,{})
                save(d)
            self.send(200,{'id':p['id']})
        except ValueError: self.send(400,{'error':'عدد واردشده نامعتبر است'})
        except Exception as e:
            print('error:',e,flush=True); self.send(500,{'error':'خطا در سرور. لاگ x-wire-panel را ببینید'})
if __name__=='__main__':
    os.umask(0o077); save(load())
    if not os.environ.get('XW_INIT'):
        threading.Thread(target=watch,daemon=True).start(); ThreadingHTTPServer(('127.0.0.1',int(os.environ.get('XW_PORT',8088))),H).serve_forever()
