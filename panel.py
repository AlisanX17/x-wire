#!/usr/bin/env python3
import json,os,re,secrets,subprocess,threading,time,tempfile,hmac,hashlib
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
D=os.environ.get('WGP_DIR','/etc/wgpanel'); WG=os.environ.get('WGP_WG','/etc/wireguard/wg0.conf')
DB=D+'/db.json'; L=threading.Lock(); SLOW=threading.Lock(); S={}
C=json.load(open(D+'/config.json'))
def run(*a,i=None): return subprocess.run(a,input=i,capture_output=True,text=True,check=True).stdout.strip()
def load():
    if os.path.exists(DB): return json.load(open(DB))
    k=run('wg','genkey'); return {'key':k,'pub':run('wg','pubkey',i=k),'peers':[]}
def write(p,t):
    with open(p+'.tmp','w') as f: f.write(t)
    os.chmod(p+'.tmp',0o600); os.replace(p+'.tmp',p)
def peers_conf(d): return ''.join(f"\n[Peer]\nPublicKey = {p['pub']}\nPresharedKey = {p['psk']}\nAllowedIPs = {p['ip']}/32\n" for p in d['peers'] if p['on'])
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
        return bool(m) and S.get(m[1],0)>time.time()
    def do_GET(self):
        if self.path=='/': return self.send(200,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'index.html'),'rb').read(),'text/html; charset=utf-8')
        if not self.authed(): return self.send(401,{})
        d=load()
        if self.path=='/api/peers':
            s=stats(); return self.send(200,[{'id':p['id'],'name':p['name'],'ip':p['ip'],'on':p['on'],**s.get(p['pub'],{'seen':0,'rx':0,'tx':0})} for p in d['peers']])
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
                h=hashlib.pbkdf2_hmac('sha256',str(b.get('password','')).encode(),bytes.fromhex(C['salt']),200000).hex()
                if not hmac.compare_digest(h,C['hash']):
                    with SLOW: time.sleep(1)
                    return self.send(401,{})
                t=secrets.token_urlsafe(32); S[t]=time.time()+86400
                return self.send(200,{},extra=[('Set-Cookie',f's={t}; HttpOnly; Secure; SameSite=Strict; Path=/; Max-Age=86400')])
            if not self.authed(): return self.send(401,{})
            with L:
                d=load()
                if self.path=='/api/add':
                    name=str(b.get('name',''))
                    if not re.fullmatch(r'[A-Za-z0-9_-]{1,15}',name) or any(p['name']==name for p in d['peers']): return self.send(400,{'error':'نام باید یکتا و حداکثر ۱۵ حرف انگلیسی یا عدد باشد'})
                    used={p['ip'] for p in d['peers']}
                    ip=next((f'10.66.0.{i}' for i in range(2,255) if f'10.66.0.{i}' not in used),None)
                    if not ip: return self.send(400,{'error':'ظرفیت پر شده است'})
                    k=run('wg','genkey')
                    d['peers'].append({'id':secrets.token_hex(6),'name':name,'ip':ip,'key':k,'pub':run('wg','pubkey',i=k),'psk':run('wg','genpsk'),'on':True})
                else:
                    p=next((p for p in d['peers'] if p['id']==b.get('id')),None)
                    if not p: return self.send(404,{})
                    if self.path=='/api/toggle': p['on']=not p['on']
                    elif self.path=='/api/delete': d['peers'].remove(p)
                    else: return self.send(404,{})
                save(d)
            self.send(200,{})
        except Exception as e:
            print('error:',e,flush=True); self.send(500,{'error':'خطا در سرور. لاگ wgp-panel را ببینید'})
if __name__=='__main__':
    os.umask(0o077); save(load())
    if not os.environ.get('WGP_INIT'): ThreadingHTTPServer(('127.0.0.1',int(os.environ.get('WGP_PORT',8088))),H).serve_forever()
