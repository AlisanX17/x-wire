const $=i=>document.getElementById(i),all=s=>document.querySelectorAll(s);
let peers=[],daily={},now=0,filter='',sel=null,shown='',qr=false,cur=null,timer;
const theme=t=>{document.documentElement.dataset.theme=t;try{localStorage.xwTheme=t}catch{}};
try{theme(localStorage.xwTheme||'light')}catch{theme('light')}
const esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const fa=n=>n.toLocaleString('fa-IR',{maximumFractionDigits:1});
const size=n=>n>=1e9?fa(n/1e9)+' گیگ':n>=1e6?fa(n/1e6)+' مگ':fa(n/1e3)+' کیلو';
const used=p=>p.down+p.up,online=p=>p.state=='active'&&now-p.seen<180;
const ST={active:['فعال','--ok'],online:['آنلاین','--ok'],off:['خاموش','--mute'],full:['اتمام حجم','--warn'],expired:['منقضی','--bad']};
const is=(p,f)=>!f||(f=='online'?online(p):p.state==f);
const left=p=>!p.exp?'بدون انقضا':p.exp<=now?'منقضی شده':p.exp-now>=86400?fa(Math.floor((p.exp-now)/86400))+' روز مانده':fa(Math.ceil((p.exp-now)/3600))+' ساعت مانده';
const remain=p=>p.limit?size(Math.max(0,p.limit-used(p)))+' مانده':'حجم نامحدود';
const meter=p=>{const r=p.limit?Math.max(0,1-used(p)/p.limit):1;return`<span class="meter"><i style="width:${r*100}%;--c:var(${r<=.1?'--bad':r<=.3?'--warn':'--ok'})"></i></span>`};
const dot=p=>`<i class="dot" style="--c:var(${online(p)?'--gold':ST[p.state][1]})"></i>`;
const say=t=>{$('msg').textContent=t;clearTimeout(timer);timer=setTimeout(()=>$('msg').textContent='',3500)};
const fail=e=>say(e.message);
function logout(){$('app').hidden=true;$('login').hidden=false;sel=null;all('dialog').forEach(d=>d.close())}
async function api(p,b){const r=await fetch('api/'+p,b&&{method:'POST',headers:{'X-Panel':'1'},body:JSON.stringify(b)});
if(r.status==401){logout();throw Error(p=='login'?'رمز درست نیست':'دوباره وارد شوید')}
const j=await r.json();if(!r.ok)throw Error(j.error||'انجام نشد');return j}
async function load(){({peers,daily,now}=await api('state'));$('login').hidden=true;$('app').hidden=false;render()}
const line=(p,t)=>`<button class="line" data-id="${p.id}"><span>${dot(p)}${esc(p.name)}</span><span class="muted">${t}</span></button>`;
function view(v){all('[data-v]').forEach(x=>x.setAttribute('aria-current',x.dataset.v==v));$('home').hidden=v!='home';$('users').hidden=v!='users';$('title').textContent=v=='home'?'پیشخوان':'کاربران'}
function render(){
const v=[...Array(30)].map((_,i)=>daily[new Date((now-(29-i)*86400)*1000).toISOString().slice(0,10)]||0),max=Math.max(...v,1);
if(!$('chart').children.length)$('chart').innerHTML='<i></i>'.repeat(30);
[...$('chart').children].forEach((e,i)=>{e.style.height=v[i]/max*100+'%';e.title=size(v[i])});
$('total').textContent=size(v.reduce((a,b)=>a+b));$('today').textContent=size(v[29]);$('online').textContent=fa(peers.filter(online).length);
$('counts').innerHTML=['active','off','full','expired'].map(k=>`<button data-f="${k}"><span>${ST[k][0]}</span><b>${fa(peers.filter(p=>p.state==k).length)}</b></button>`).join('');
const warn=peers.filter(p=>p.state=='full'||p.state=='expired'||(p.state=='active'&&((p.exp&&p.exp-now<3*86400)||(p.limit&&used(p)>p.limit*.9))));
$('alerts').innerHTML=warn.slice(0,6).map(p=>line(p,p.state=='full'?'حجم تمام شده':p.limit&&used(p)>p.limit*.9?remain(p):left(p))).join('')||'<p class="muted">همه چیز مرتب است.</p>';
$('tops').innerHTML=peers.filter(used).sort((a,b)=>used(b)-used(a)).slice(0,5).map(p=>line(p,size(used(p)))).join('')||'<p class="muted">هنوز مصرفی ثبت نشده.</p>';
$('chips').innerHTML=['','online','active','off','full','expired'].map(k=>`<button data-f="${k}" aria-pressed="${k==filter}">${k?ST[k][0]:'همه'} ${fa(peers.filter(p=>is(p,k)).length)}</button>`).join('');
const q=$('q').value.toLowerCase(),o=$('sort').value,list=peers.filter(p=>(p.name.toLowerCase().includes(q)||p.ip.includes(q))&&is(p,filter));
if(o=='new')list.reverse();else list.sort(o=='use'?(a,b)=>used(b)-used(a):(a,b)=>(a.exp||Infinity)-(b.exp||Infinity));
$('list').innerHTML=list.map(p=>`<button class="line user" data-id="${p.id}"><span>${dot(p)}<b>${esc(p.name)}</b></span><span>${meter(p)}<span class="muted">${remain(p)}</span></span><span class="muted">${left(p)}</span></button>`).join('')||'<p class="muted">کاربری پیدا نشد. با «کاربر جدید» یکی بسازید.</p>';
if(sel)sheet()}
function sheet(){const p=peers.find(x=>x.id==sel);if(!p){$('sheet').close();return}
const key=JSON.stringify([{...p,seen:0},online(p),left(p),qr]);if(key==shown&&$('sheet').open)return;shown=key;
$('sheet').innerHTML=`<div class="row"><h2>${dot(p)}${esc(p.name)}</h2><button data-a="close" style="flex:0">بستن</button></div>
<p>${online(p)?'آنلاین':ST[p.state][0]}، ${left(p)}</p>${meter(p)}<p class="muted">${remain(p)}، دانلود ${size(p.down)}، آپلود ${size(p.up)}<br><bdi>${p.ip}</bdi></p>
<h2>دستگاه‌ها: ${fa(p.hw.length)} از ${p.devices?fa(p.devices):'نامحدود'}</h2><p class="muted">${p.hw.map(n=>`<bdi>${esc(n||'دستگاه ناشناس')}</bdi>`).join('<br>')||'هنوز دستگاهی با لینک اشتراک وصل نشده.'}</p>
<div class="row"><button class="main" data-a="sub">کپی لینک اشتراک</button></div>
${p.devices?'<p class="muted">برای حفظ محدودیت دستگاه فقط لینک اشتراک را بدهید.</p>':''}
<div class="row"><button data-a="qr">${qr?'بستن QR':'نمایش QR'}</button><a class="btn" href="api/conf/${p.id}">دانلود conf</a></div>${qr?`<img src="api/qr/${p.id}" alt="QR">`:''}
<div class="row"><button data-a="edit">ویرایش و تمدید</button><button data-a="toggle">${p.on?'خاموش کردن':'روشن کردن'}</button></div>
<div class="row"><button data-a="revoke">آزاد کردن دستگاه‌ها</button><button class="danger" data-a="delete">حذف</button></div>`;
if(!$('sheet').open)$('sheet').showModal()}
function open_(id){sel=id;qr=false;shown='';sheet()}
function form(p){cur=p;$('ef').reset();$('et').textContent=p?'ویرایش '+p.name:'کاربر جدید';$('ln').hidden=!!p;$('name').required=!p;$('lr').hidden=!p;
$('gb').value=p?p.limit/1e9:30;$('days').value=p?'':30;$('days').placeholder=p?'خالی یعنی بدون تغییر':'';$('devs').value=p?p.devices:0;$('edit').showModal()}
document.addEventListener('click',async e=>{const t=e.target.closest('button');if(!t)return;const d=t.dataset;
if(d.v)view(d.v);else if(d.f!==undefined){filter=d.f;view('users');render()}else if(d.id)open_(d.id);
else if(d.a){const p=peers.find(x=>x.id==sel);if(!p)return;
if(d.a=='close')$('sheet').close();else if(d.a=='edit')form(p);else if(d.a=='qr'){qr=!qr;sheet()}
else if(d.a=='sub'){const u=location.origin+'/sub/'+p.sub;navigator.clipboard.writeText(u).then(()=>say('لینک کپی شد'),()=>prompt('لینک را کپی کنید',u))}
else if(d.a=='toggle'||confirm(d.a=='delete'?p.name+' حذف شود؟':'کلید عوض می‌شود و همه‌ی دستگاه‌ها باید دوباره وصل شوند. ادامه؟'))api(d.a,{id:p.id}).then(load).catch(fail)}});
$('sheet').onclose=()=>sel=null;$('new').onclick=()=>form(null);$('cancel').onclick=()=>$('edit').close();
$('ef').onsubmit=e=>{e.preventDefault();api(cur?'edit':'add',{id:cur&&cur.id,name:$('name').value.trim(),gb:$('gb').value,days:$('days').value,devices:$('devs').value,reset:$('zero').checked}).then(async j=>{$('edit').close();await load();open_(j.id)}).catch(fail)};
$('q').oninput=$('sort').onchange=render;
$('theme').onclick=()=>theme(document.documentElement.dataset.theme=='dark'?'light':'dark');
$('out').onclick=()=>api('logout',{}).then(logout).catch(fail);
$('login').onsubmit=e=>{e.preventDefault();api('login',{password:$('pass').value}).then(()=>{$('pass').value='';return load()}).catch(fail)};
load().catch(()=>{});setInterval(()=>{if(!$('app').hidden)load().catch(fail)},5000);
