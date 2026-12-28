const $=i=>document.getElementById(i),all=s=>document.querySelectorAll(s);let me={},peers=[],admins=[],daily={},cur,kind,timer,first=true;
const theme=t=>{document.documentElement.dataset.theme=t;try{localStorage.xwTheme=t}catch{}};try{theme(localStorage.xwTheme||'light')}catch{theme('light')}
$('theme').onclick=()=>theme(document.documentElement.dataset.theme=='dark'?'light':'dark');
const fa=n=>n.toLocaleString('fa-IR',{maximumFractionDigits:2}),size=n=>n>=1e9?fa(n/1e9)+' گیگ':n>=1e6?fa(n/1e6)+' مگ':fa(n/1e3)+' کیلو',days=s=>s>=86400?fa(Math.floor(s/86400))+' روز':fa(Math.ceil(s/3600))+' ساعت';
const online=p=>p.state=='active'&&Date.now()/1000-p.seen<180,S={active:['فعال','--t'],off:['غیرفعال','--mute'],full:['اتمام حجم','--warn'],expired:['منقضی','--bad']};
const show=e=>{$('msg').textContent=e.message;clearTimeout(timer);timer=setTimeout(()=>$('msg').textContent='',4000)};
const login=()=>{$('app').hidden=true;$('login').hidden=false;first=true;all('dialog').forEach(d=>d.close())};
async function api(p,b){const r=await fetch('api/'+p,b&&{method:'POST',headers:{'X-Panel':'1'},body:JSON.stringify(b)});if(r.status==401){login();throw Error(p=='login'?'نام کاربری یا رمز درست نیست':'دوباره وارد شوید')}const j=await r.json();if(!r.ok)throw Error(j.error||'انجام نشد');return j}
async function load(){[me,peers,daily]=await Promise.all(['me','peers','traffic'].map(p=>api(p)));admins=me.owner?await api('admins'):[];$('login').hidden=true;$('app').hidden=false;render()}
const act=(p,b)=>api(p,b).then(load).catch(show),stat=(a,b)=>`<div class="card"><span class="muted">${a}</span><b>${b}</b></div>`;
const meter=(r,c)=>`<div class="meter"><i style="width:${r*100}%;--c:var(${c})"></i></div>`;
function render(){$('hello').textContent=me.owner?'مدیر اصلی':'فروشنده: '+me.name;$('adm').hidden=!me.owner;$('chartbox').hidden=!me.owner;
$('stats').innerHTML=stat('کاربران',fa(peers.length))+stat('آنلاین الان',fa(peers.filter(online).length))+stat('فعال',fa(peers.filter(p=>p.state=='active').length))+(me.owner?stat('مصرف کاربران',size(peers.reduce((t,p)=>t+p.down+p.up,0))):stat('حجم قابل فروش',size(Math.max(0,me.quota-me.spent))));
const v=[...Array(30)].map((_,i)=>daily[new Date(Date.now()-(29-i)*864e5).toISOString().slice(0,10)]||0),max=Math.max(...v,1);
if(!$('chart').children.length)$('chart').innerHTML='<i></i>'.repeat(30);[...$('chart').children].forEach((e,i)=>{e.style.height=v[i]/max*100+'%';e.title=size(v[i])});$('total').textContent='مجموع '+size(v.reduce((a,b)=>a+b));
const q=$('q').value.toLowerCase(),f=$('f').value,now=Date.now()/1000,list=peers.filter(p=>p.name.toLowerCase().includes(q)&&(!f||(f=='online'?online(p):p.state==f)));
$('ulist').innerHTML=list.map((p,i)=>{const u=p.down+p.up,left=p.limit?Math.max(0,1-u/p.limit):1,[n,c]=S[p.state];return`<article class="card ${first?'u':''}" data-id="${p.id}" style="animation-delay:${i*40}ms"><div class="row"><b class="nm"></b><span class="badge" style="--c:var(${c})">${online(p)?'● آنلاین':n}</span></div>
<div class="big"><span>باقی‌مانده: <b>${p.limit?size(Math.max(0,p.limit-u)):'∞'}</b></span><span class="muted">مصرف: ${size(u)}</span></div>${meter(left,left<=.1?'--bad':left<=.3?'--warn':'--t')}<div class="muted">دانلود ${size(p.down)}، آپلود ${size(p.up)}</div>
<div class="muted">${p.exp?(now<p.exp?'زمان مانده: '+days(p.exp-now):'زمان تمام شده')+'، گذشته: '+days(Math.max(0,Math.min(now,p.exp)-p.start)):'بدون انقضا'}</div>
<div class="row acts"><button data-a="toggle">${p.on?'غیرفعال کن':'فعال کن'}</button><button data-a="qr">QR</button><a class="btn" href="api/conf/${p.id}">دانلود</a><button data-a="edit">ویرایش / تمدید</button><button data-a="delete">حذف</button></div></article>`}).join('')||'<p class="muted">کاربری برای نمایش نیست.</p>';
all('#ulist .nm').forEach((e,i)=>e.textContent=list[i].name);
$('alist').innerHTML=admins.map(a=>`<article class="card u" data-id="${a.id}"><div class="row"><b class="nm"></b><span class="badge" style="--c:var(${a.on?'--t':'--mute'})">${a.on?'فعال':'مسدود'}</span></div><div class="big"><span>مانده: <b>${size(Math.max(0,a.quota-a.spent))}</b></span><span class="muted">از ${size(a.quota)}</span></div>${meter(a.quota?Math.max(0,1-a.spent/a.quota):0,'--a')}<div class="muted">${fa(a.users)} کاربر</div><div class="row acts"><button data-a="admin_toggle">${a.on?'مسدود کن':'فعال کن'}</button><button data-a="edit">ویرایش حجم / رمز</button><button data-a="admin_del">حذف</button></div></article>`).join('')||'<p class="muted">هنوز فروشنده‌ای نساخته‌اید.</p>';
all('#alist .nm').forEach((e,i)=>e.textContent=admins[i].name);if(!$('users').hidden)first=false}
function form(k,x){kind=k;cur=x;const u=k=='u';$('ef').reset();$('et').textContent=(x?'ویرایش '+x.name:u?'کاربر جدید':'فروشنده جدید');$('ln').hidden=!!x;$('lp').hidden=u;$('ld').hidden=!u;$('lr').hidden=!u||!x;if(x)$('gb').value=(u?x.limit:x.quota)/1e9;$('days').value=x?'':30;$('days').placeholder=x?'خالی = بدون تغییر':'';$('edit').showModal()}
const clicks=(box,k,arr)=>$(box).onclick=e=>{const t=e.target.closest('[data-a]');if(!t)return;const a=t.dataset.a,id=t.closest('[data-id]').dataset.id,x=arr().find(y=>y.id==id);
if(a=='edit')form(k,x);else if(a=='qr'){$('qn').textContent=x.name;$('qi').src='api/qr/'+id;$('qr').showModal()}else if(!a.endsWith('del')&&a!='delete'||confirm(x.name+' حذف شود؟'))act(a,{id})};
clicks('ulist','u',()=>peers);clicks('alist','a',()=>admins);
all('[data-new]').forEach(b=>b.onclick=()=>form(b.dataset.new));all('[data-close]').forEach(b=>b.onclick=()=>b.closest('dialog').close());
all('[data-v]').forEach(b=>b.onclick=()=>{all('[data-v]').forEach(x=>{x.setAttribute('aria-current',x==b);$(x.dataset.v).hidden=x!=b})});
$('ef').onsubmit=e=>{e.preventDefault();const b={id:cur&&cur.id,name:$('name').value.trim(),gb:$('gb').value};if(kind=='u'){b.days=$('days').value;b.reset=$('zero').checked}else b.password=$('password').value;
api(kind=='u'?(cur?'edit':'add'):(cur?'admin_edit':'admin_add'),b).then(load).catch(show).finally(()=>$('edit').close())};
$('q').oninput=$('f').onchange=render;$('out').onclick=()=>api('logout',{}).then(login).catch(show);
$('login').onsubmit=e=>{e.preventDefault();api('login',{user:$('user').value.trim(),password:$('pass').value}).then(()=>{$('pass').value='';return load()}).catch(show)};
load().catch(()=>{});setInterval(()=>{if(!$('app').hidden)load().catch(show)},5000);
