#!/usr/bin/env python3
import json,os,re,secrets,subprocess,threading,time,tempfile,hmac,hashlib
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
D=os.environ.get('WGP_DIR','/etc/wgpanel'); WG=os.environ.get('WGP_WG','/etc/wireguard/wg0.conf')
DB=D+'/db.json'; L=threading.Lock(); SLOW=threading.Lock(); S={}
C=json.load(open(D+'/config.json'))
def run(*a,i=None): return subprocess.run(a,input=i,capture_output=True,text=True,check=True).stdout.strip()
def load():
    if os.path.exists(DB): d=json.load(open(DB))
    else:
        k=run('wg','genkey'); d={'key':k,'pub':run('wg','pubkey',i=k),'peers':[]}
    for p in d['peers']:
        for f,v in (('limit',0),('start',0),('exp',0),('down',0),('up',0),('last',[0,0])): p.setdefault(f,v)
        p.setdefault('owner','')
    d.setdefault('admins',[])
    return d
def pw(password,salt): return hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),200000).hex()
def rem(p): return max(0,p['limit']-p['down']-p['up'])
def charge(a,delta):
    if a:
        if delta>0 and a['spent']+delta>a['quota']: raise PermissionError('حجم شما کافی نیست')
        a['spent']=max(0,a['spent']+delta)
def state(p):
    if not p['on'] or p.get('hold'): return 'off'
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
    up=f"iptables -t nat -A POSTROUTING {nat}; iptables -I FORWARD -i %i -j ACCEPT; iptables -I FORWARD -o %i -j ACCEPT"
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
    return f"[Interface]\nPrivateKey = {p['key']}\nAddress = {p['ip']}/32\nDNS = 1.1.1.1\nMTU = 1280\n\n[Peer]\nPublicKey = {d['pub']}\nPresharedKey = {p['psk']}\nEndpoint = {C['endpoint']}\nAllowedIPs = 0.0.0.0/0\nPersistentKeepalive = 25\n"
class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def send(self,code,body=b'',type='application/json',extra=()):
        if not isinstance(body,bytes): body=(body if isinstance(body,str) else json.dumps(body)).encode()
        self.send_response(code)
        for k,v in [('Content-Type',type),('Content-Length',str(len(body))),('Cache-Control','no-store'),('X-Frame-Options','DENY'),('X-Content-Type-Options','nosniff'),*extra]: self.send_header(k,v)
        self.end_headers(); self.wfile.write(body)
    def authed(self):
        m=re.search(r'(?:^|; )s=([\w-]+)',self.headers.get('Cookie',''))
        t=S.get(m[1]) if m else None
        if not t or t[0]<time.time(): return False
        self.sid,self.who=m[1],t[1]
        return not self.who or any(a['id']==self.who and a['on'] for a in load()['admins'])
    def do_GET(self):
        if self.path=='/': return self.send(200,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'index.html'),'rb').read(),'text/html; charset=utf-8')
        if self.path=='/logo.svg':
            return self.send(200,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'logo.svg'),'rb').read(),'image/svg+xml')
        if self.path=='/font.woff2':
            f=os.path.join(os.path.dirname(os.path.abspath(__file__)),'font.woff2')
            return self.send(200,open(f,'rb').read(),'font/woff2') if os.path.exists(f) else self.send(404,{})
        if not self.authed(): return self.send(401,{})
        d=load()
        a=next((a for a in d['admins'] if a['id']==self.who),None)
        if self.who: d['peers']=[p for p in d['peers'] if p['owner']==self.who]
        if self.path=='/api/me': return self.send(200,{'owner':not a,'name':a['name'] if a else 'admin','quota':a['quota'] if a else 0,'spent':a['spent'] if a else 0})
        if self.path=='/api/admins' and not a: return self.send(200,[{**{k:x[k] for k in ('id','name','quota','spent','on')},'users':sum(p['owner']==x['id'] for p in d['peers'])} for x in d['admins']])
        if self.path=='/api/peers':
            s=stats()
            return self.send(200,[{**{k:p[k] for k in ('id','name','ip','on','limit','start','exp','down','up')},'state':state(p),'seen':max(p.get('seen',0),s.get(p['pub'],{}).get('seen',0))} for p in d['peers']])
        if self.path=='/api/traffic': return self.send(200,{} if a else d.get('daily',{}))
        m=re.fullmatch(r'/api/(conf|qr)/(\w+)',self.path)
        p=m and next((p for p in d['peers'] if p['id']==m[2]),None)
        if not p: return self.send(404,{})
        if m[1]=='conf': return self.send(200,client(d,p),'text/plain',[('Content-Disposition',f'attachment; filename="{p["name"]}.conf"')])
        self.send(200,run('qrencode','-t','SVG','-o','-',i=client(d,p)),'image/svg+xml')
    def do_POST(self):
        if self.headers.get('X-Panel')!='1': return self.send(403,{})
        try:
            n=int(self.headers.get('Content-Length',0))
            if not 0<=n<=4096: return self.send(413,{})
            b=json.loads(self.rfile.read(n) or b'{}')
            if self.path=='/api/login':
                user=str(b.get('user') or 'admin'); secret=str(b.get('password',''))[:200]
                x=next((x for x in load()['admins'] if x['name']==user and x['on']),None)
                salt,good,who=(C['salt'],C['hash'],'') if user=='admin' else (x['salt'],x['hash'],x['id']) if x else (C['salt'],'',None)
                if not hmac.compare_digest(pw(secret,salt),good):
                    with SLOW: time.sleep(1)
                    return self.send(401,{})
                t=secrets.token_urlsafe(32); S[t]=(time.time()+86400,who)
                return self.send(200,{},extra=[('Set-Cookie',f's={t}; HttpOnly; Secure; SameSite=Strict; Path=/; Max-Age=86400')])
            if not self.authed(): return self.send(401,{})
            if self.path=='/api/logout':
                S.pop(self.sid,None); return self.send(200,{})
            with L:
                d=load(); account(d,stats())
                me=next((x for x in d['admins'] if x['id']==self.who),None)
                if self.path.startswith('/api/admin_'):
                    if me: return self.send(403,{})
                    x=next((x for x in d['admins'] if x['id']==b.get('id')),None)
                    op=self.path[11:]; secret=str(b.get('password',''))
                    if op in ('add','edit'):
                        gb=float(b.get('gb') or 0)
                        if not 0<=gb<=1000000: raise ValueError
                        if (op=='add' or secret) and len(secret)<8: raise PermissionError('رمز حداقل ۸ کاراکتر باشد')
                    if op=='add':
                        name=str(b.get('name',''))
                        if not re.fullmatch(r'[A-Za-z0-9_-]{3,15}',name) or name=='admin' or any(y['name']==name for y in d['admins']): raise PermissionError('نام فروشنده تکراری یا نامعتبر است')
                        x={'id':secrets.token_hex(6),'name':name,'spent':0,'on':True}; d['admins'].append(x)
                    elif not x: return self.send(404,{})
                    if op in ('add','edit'):
                        x['quota']=int(gb*1e9)
                        if secret: x['salt']=secrets.token_hex(16); x['hash']=pw(secret,x['salt'])
                    elif op=='toggle':
                        x['on']=not x['on']
                        for p in d['peers']:
                            if p['owner']==x['id']: p['hold']=not x['on']
                    elif op=='del':
                        if any(p['owner']==x['id'] for p in d['peers']): raise PermissionError('اول کاربران این فروشنده را حذف کنید')
                        d['admins'].remove(x)
                    else: return self.send(404,{})
                    save(d); return self.send(200,{})
                if self.path=='/api/add':
                    name=str(b.get('name',''))
                    if not re.fullmatch(r'[A-Za-z0-9_-]{1,15}',name) or any(p['name']==name for p in d['peers']): return self.send(400,{'error':'نام باید یکتا و حداکثر ۱۵ حرف انگلیسی یا عدد باشد'})
                    used={p['ip'] for p in d['peers']}
                    ip=next((f'10.66.0.{i}' for i in range(2,255) if f'10.66.0.{i}' not in used),None)
                    if not ip: return self.send(400,{'error':'ظرفیت پر شده است'})
                    k=run('wg','genkey')
                    d['peers'].append({'id':secrets.token_hex(6),'name':name,'ip':ip,'key':k,'pub':run('wg','pubkey',i=k),'psk':run('wg','genpsk'),'on':True,'limit':0,'start':0,'exp':0,'down':0,'up':0,'last':[0,0]})
                    new=d['peers'][-1]; amounts(b,new); new['owner']=self.who
                    if me and not new['limit']: raise PermissionError('حجم باید بیشتر از صفر باشد')
                    charge(me,new['limit'])
                else:
                    p=next((p for p in d['peers'] if p['id']==b.get('id') and (not me or p['owner']==me['id'])),None)
                    if not p: return self.send(404,{})
                    if self.path=='/api/toggle': p['on']=not p['on']
                    elif self.path=='/api/edit':
                        old=rem(p); amounts(b,p)
                        if b.get('reset'): p['down']=p['up']=0
                        if me and not p['limit']: raise PermissionError('حجم باید بیشتر از صفر باشد')
                        charge(me,rem(p)-old)
                    elif self.path=='/api/delete': charge(me,-rem(p)); d['peers'].remove(p)
                    else: return self.send(404,{})
                save(d)
            self.send(200,{})
        except PermissionError as e: self.send(400,{'error':str(e)})
        except ValueError: self.send(400,{'error':'عدد حجم یا روز نامعتبر است'})
        except Exception as e:
            print('error:',e,flush=True); self.send(500,{'error':'خطا در سرور. لاگ wgp-panel را ببینید'})
if __name__=='__main__':
    os.umask(0o077); save(load())
    if not os.environ.get('WGP_INIT'):
        threading.Thread(target=watch,daemon=True).start(); ThreadingHTTPServer(('127.0.0.1',int(os.environ.get('WGP_PORT',8088))),H).serve_forever()
