const $=i=>document.getElementById(i);
const D={ // key: [Persian, English]
home:['پیشخوان','Dashboard'],users:['کاربران','Users'],nodes:['نودها','Nodes'],api:['API','API'],settings:['تنظیمات','Settings'],
password:['رمز عبور','Password'],login:['ورود','Sign in'],badpass:['رمز درست نیست','Wrong password'],newUser:['کاربر جدید','New user'],
month:['مصرف ۳۰ روز','Last 30 days'],today:['امروز','Today'],online:['آنلاین','Online'],active:['فعال','Active'],off:['خاموش','Off'],full:['اتمام حجم','Out of data'],expired:['منقضی','Expired'],all:['همه','All'],
alerts:['نیاز به رسیدگی','Needs attention'],tops:['پرمصرف‌ها','Top users'],calm:['همه چیز مرتب است.','Everything is fine.'],noUse:['هنوز مصرفی ثبت نشده.','No traffic yet.'],
search:['جستجوی نام یا IP','Search name or IP'],sNew:['جدیدترین','Newest'],sUse:['بیشترین مصرف','Most used'],sExp:['نزدیک‌ترین انقضا','Expiring first'],empty:['موردی نیست.','Nothing here yet.'],
noExp:['بدون انقضا','No expiry'],day:['روز مانده','days left'],hour:['ساعت مانده','hours left'],rest:['مانده','left'],noCap:['حجم نامحدود','Unlimited data'],unl:['نامحدود','unlimited'],
devices:['دستگاه‌ها','Devices'],noDev:['هنوز دستگاهی ثبت نشده.','No devices yet.'],copySub:['کپی لینک اشتراک','Copy subscription link'],openSub:['صفحه اشتراک','Subscription page'],
subOnly:['برای حفظ محدودیت دستگاه فقط لینک اشتراک را بدهید.','To keep the device limit, share only the subscription link.'],
qr:['QR','QR'],conf:['دانلود conf','Download conf'],edit:['ویرایش و تمدید','Edit and renew'],toggle:['روشن / خاموش','Turn on / off'],revoke:['آزاد کردن دستگاه‌ها','Reset devices'],del:['حذف','Delete'],close:['بستن','Close'],
sure:['مطمئن هستید؟','Are you sure?'],copied:['کپی شد','Copied'],
name:['نام (انگلیسی)','Name (Latin)'],gb:['حجم گیگابایت (۰ نامحدود)','Data in GB (0 unlimited)'],days:['مدت از امروز، روز (۰ نامحدود)','Days from today (0 unlimited)'],keep:['خالی یعنی بدون تغییر','Empty keeps it'],devs:['تعداد دستگاه (۰ نامحدود)','Device limit (0 unlimited)'],loc:['لوکیشن','Location'],main:['سرور اصلی','Main server'],zero:['صفر کردن مصرف','Reset usage'],save:['ذخیره','Save'],
addNode:['افزودن نود','Add node'],nodeName:['نام نود','Node name'],nodeIp:['IP سرور نود','Node server IP'],up:['وصل','Connected'],down:['قطع','Not connected'],refresh:['بروزرسانی','Refresh'],copyKey:['کپی کلید نصب','Copy install key'],
makeKey:['ساخت کلید','Create key'],keyName:['نام کلید','Key name'],once:['این کلید فقط همین یک بار نمایش داده می‌شود.','This key is shown only once.'],copyK:['کپی کلید','Copy key'],
look:['ظاهر','Appearance'],lang:['زبان','Language'],logout:['خروج','Sign out'],
e_name:['نام تکراری یا نامعتبر است','Name is taken or invalid'],e_full:['ظرفیت پر است','No free addresses'],e_number:['عدد نامعتبر است','Invalid number'],e_ip:['نام یا IP نامعتبر یا تکراری است','Name or IP is invalid or in use'],e_node_used:['اول کاربران این نود را منتقل کنید','Move this node’s users first'],e_server:['خطای سرور','Server error']};
Object.assign(D,{backup:['پشتیبان‌گیری','Backup'],bkHelp:['کاربران، آمار ترافیک، نودها و کلیدها در یک فایل. این فایل محرمانه است.','Users, traffic, nodes and keys in one file. Keep it private.'],
dl:['دانلود بکاپ','Download backup'],imp:['بازیابی از فایل','Restore from file'],impSure:['اطلاعات فعلی جایگزین می‌شود. ادامه می‌دهید؟','This replaces all current data. Continue?'],done:['بازیابی شد','Restored'],e_backup:['فایل بکاپ معتبر نیست','Not a valid backup file'],
s1:['نام نود را بنویسید و «افزودن نود» را بزنید؛ کلید نصب کپی می‌شود.','Name the node and add it. The install key is copied.'],
s2:['روی سرور ایران نصب‌کننده را اجرا کنید، گزینه‌ی ۴ و کلید.','On the Iran server run the installer: option 4, paste the key.'],
s3:['روی سرور نود همان دستور، گزینه‌ی ۳ و همان کلید.','On the node server: option 3, same key.'],
s4:['بعد از «وصل»، در فرم کاربر این لوکیشن را انتخاب کنید و اشتراک را بروزرسانی کنید.','Once connected, pick this location for a user, then refresh their subscription.'],
quick:['دسترسی سریع','Quick actions'],try:['نمونه درخواست','Example request'],copyEx:['کپی نمونه','Copy example'],
copyCmd:['کپی دستور نصب','Copy install command']});
Object.assign(D,{s2:['روی سرور نود دستور زیر را اجرا کنید.','Run the command below on the node server.'],s3:['گزینه‌ی ۳ را بزنید و کلید را بچسبانید.','Pick option 3 and paste the key.'],
res:['منابع سرور','Server resources'],srvMain:['سرور اصلی','Main server'],srvIran:['سرور ایران','Iran server'],noIran:['گزارشی نرسیده؛ سرور ایران را آپدیت کنید.','No report yet; update the Iran server.'],
oldp:['رمز فعلی','Current password'],newp:['رمز جدید (حداقل ۸ نویسه)','New password (8+ characters)'],conn:['تنظیمات اتصال','Connection settings'],connHelp:['بعد از تغییر، کاربران اشتراک را بروزرسانی کنند.','Users must refresh their subscription afterwards.'],
docs:['مستندات کامل API','Full API documentation'],e_old_pass:['رمز فعلی درست نیست','Current password is wrong'],e_short_pass:['رمز کوتاه است','Password is too short'],e_net:['مقدار اتصال نامعتبر است','Invalid connection value'],ok:['ذخیره شد','Saved']});
const gauge=(n,u)=>`<div class="card"><h2>${t(n)}</h2>${u?['cpu','ram','disk'].map(k=>`<div class="res" dir="ltr"><span>${k.toUpperCase()}</span><span class="meter"><i style="width:${Number(u[k])}%;--c:var(${u[k]>85?'--red':u[k]>65?'--warn':'--ok'})"></i></span><b>${Number(u[k])}%</b></div>`).join('')+`<p class="muted">${u.memt?`<bdi>RAM ${fa(u.mem)} / ${fa(u.memt)} GB</bdi> · ↓ ${size(u.rx)}/s · ↑ ${size(u.tx)}/s · ${t('upt')} ${fa(Math.floor(u.up/86400))} ${lang=='fa'?'روز':'days'}`:''}</p>`:`<p class="muted">${t('noIran')}</p>`}</div>`;
const inp=(n,k,v,type='text')=>`<label>${t(k)}<input name="${n}" type="${type}" value="${esc(v)}" required></label>`;
Object.assign(D,{conn:['اتصال','Connection'],v6:['عبور IPv6 از تانل','Route IPv6'],lan:['دسترسی به شبکه‌ی محلی','Keep LAN access'],yes:['روشن','On'],no:['خاموش','Off'],preset:['تنظیم پیشنهادی بازی','Recommended for gaming'],
connHelp:['روی همه‌ی کاربران اعمال می‌شود. بعد از ذخیره، اشتراک یا فایل conf را دوباره بگیرند. خاموش کردن IPv6 یعنی ترافیک IPv6 بیرون از تانل می‌رود.','Applies to all users. They must re-import afterwards. With IPv6 off, IPv6 traffic bypasses the tunnel.'],
note:['یادداشت','Note'],cycle:['ریست خودکار حجم، هر چند روز (۰ خاموش)','Auto-reset data every N days (0 off)'],first:['شروع مدت از اولین اتصال','Start on first connection'],renew:['تمدید ۳۰ روز','Add 30 days'],wait:['منتظر اولین اتصال','Waiting for first connection'],upt:['روشن از','Uptime'],e_note:['یادداشت نامعتبر است','Invalid note']});
const sel01=(n,k,v)=>`<label>${t(k)}<select name="${n}"><option value="1" ${v?'selected':''}>${t('yes')}</option><option value="0" ${v?'':'selected'}>${t('no')}</option></select></label>`;
const CMD='bash <(curl -fsSL https://raw.githubusercontent.com/AlisanX17/X-WireGuard/main/install.sh)';
const example=()=>`curl -H "Authorization: Bearer KEY" ${location.origin}/v1/users`;
const ICON={conn:'M5 12a10 10 0 0114 0M8 15a6 6 0 018 0M12 19h.1M2 9a15 15 0 0120 0',home:'M3 11l9-8 9 8v10h-6v-6H9v6H3z',users:'M9 11a4 4 0 100-8 4 4 0 000 8zM2 21c0-4 3-7 7-7s7 3 7 7M17 4a4 4 0 010 7M18 14c2 1 4 3 4 7',nodes:'M3 4h18v6H3zM3 14h18v6H3zM7 7h.1M7 17h.1',api:'M8 6l-6 6 6 6M16 6l6 6-6 6',settings:'M4 6h10M18 6h2M4 12h4M12 12h8M4 18h10M18 18h2M16 4v4M10 10v4M16 16v4',sun:'M12 8a4 4 0 100 8 4 4 0 000-8zM12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5L19 19M19 5l-1.5 1.5M6.5 17.5L5 19',moon:'M20 14A8 8 0 1110 4a7 7 0 0010 10z'};
const icon=n=>`<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${ICON[n]}"/></svg>`;
const get=(k,v)=>{try{return localStorage[k]||v}catch{return v}},set=(k,v)=>{try{localStorage[k]=v}catch{}};
let lang=get('xwLang','fa'),S=null,page='home',filter='',q='',sort='new',sel=null,qr=false,token='',last='',timer;
const t=k=>D[k][lang=='fa'?0:1];
const esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const fa=n=>n.toLocaleString(lang=='fa'?'fa-IR':'en-US',{maximumFractionDigits:1});
const size=n=>{const [d,u]=n>=1e9?[1e9,['گیگ','GB']]:n>=1e6?[1e6,['مگ','MB']]:[1e3,['کیلو','KB']];return fa(n/d)+' '+u[lang=='fa'?0:1]};
const used=p=>p.down+p.up,online=p=>p.state=='active'&&S.now-p.seen<180,is=(p,f)=>!f||(f=='online'?online(p):p.state==f);
const left=p=>p.wait?t('wait'):!p.exp?t('noExp'):p.exp<=S.now?t('expired'):p.exp-S.now>=86400?fa(Math.floor((p.exp-S.now)/86400))+' '+t('day'):fa(Math.ceil((p.exp-S.now)/3600))+' '+t('hour');
const remain=p=>p.limit?size(Math.max(0,p.limit-used(p)))+' '+t('rest'):t('noCap');
const color=p=>online(p)?'--gold':{active:'--green',off:'--mute',full:'--warn',expired:'--red'}[p.state];
const dot=c=>`<i class="dot" style="--c:var(${c})"></i>`;
const meter=p=>{const r=p.limit?Math.max(0,1-used(p)/p.limit):1;return`<span class="meter"><i style="width:${r*100}%;--c:var(${r<=.1?'--red':r<=.3?'--warn':'--ok'})"></i></span>`};
const btn=(a,label,cls='',id='')=>`<button type="button" class="${cls}" data-a="${a}" data-id="${id}">${label}</button>`;
const say=m=>{$('msg').textContent=m;clearTimeout(timer);timer=setTimeout(()=>$('msg').textContent='',3500)};
const fail=e=>say(D['e_'+e.message]?t('e_'+e.message):D[e.message]?t(e.message):e.message);
const copy=v=>navigator.clipboard.writeText(v).then(()=>say(t('copied')),()=>prompt('',v));
function logout(){$('app').hidden=true;$('login').hidden=false;S=null;sel=null;token='';document.querySelectorAll('dialog').forEach(d=>d.close())}
async function api(p,b){const r=await fetch('/api/'+p,b&&{method:'POST',headers:{'X-Panel':'1'},body:JSON.stringify(b)});
if(r.status==401){logout();throw Error(p=='login'?'badpass':'login')}const j=await r.json();if(!r.ok)throw Error(j.error);return j}
async function load(){S=await api('state');$('login').hidden=true;$('app').hidden=false;render()}
function chrome(){const h=document.documentElement;h.lang=lang;h.dir=lang=='fa'?'rtl':'ltr';
document.querySelectorAll('[data-t]').forEach(e=>e.textContent=t(e.dataset.t));document.querySelectorAll('[data-p]').forEach(e=>e.placeholder=t(e.dataset.p))}
function theme(v){document.documentElement.dataset.theme=v;set('xwTheme',v)}
const line=(p,x)=>`<button class="line" data-a="open" data-id="${p.id}"><span>${dot(color(p))}${esc(p.name)}</span><span class="muted">${x}</span></button>`;
const empty=(x='empty')=>`<p class="muted">${t(x)}</p>`;
const views={
home(){const v=[...Array(30)].map((_,i)=>S.daily[new Date((S.now-(29-i)*86400)*1000).toISOString().slice(0,10)]||0),max=Math.max(...v,1),P=S.peers;
const warn=P.filter(p=>p.state=='full'||p.state=='expired'||(p.state=='active'&&((p.exp&&p.exp-S.now<3*86400)||(p.limit&&used(p)>p.limit*.9))));
return`<div class="card quick"><h2>${t('quick')}</h2><div class="row">${['users','nodes','api','settings'].map(k=>btn('page',icon(k)+' '+t(k),'',k)).join('')}</div>${S.nodes.map(n=>`<span class="pill">${dot(n.up?'--green':'--red')}${esc(n.name)}</span>`).join('')}</div>
<div class="card hero">${[['month',size(v.reduce((a,b)=>a+b))],['today',size(v[29])],['online',fa(P.filter(online).length)]].map(([k,x])=>`<div><span>${t(k)}</span><strong>${x}</strong></div>`).join('')}<div class="chart">${v.map(x=>`<i style="height:${x/max*100}%" title="${size(x)}"></i>`).join('')}</div></div>
<div class="two">${gauge('srvMain',S.sys.main)}${gauge('srvIran',S.sys.iran)}</div>
<div class="counts">${['active','off','full','expired'].map(k=>btn('filter',`<span>${t(k)}</span><b>${fa(P.filter(p=>p.state==k).length)}</b>`,'',k)).join('')}</div>
<div class="two"><div class="card"><h2>${t('alerts')}</h2>${warn.slice(0,6).map(p=>line(p,p.state=='full'?t('full'):p.limit&&used(p)>p.limit*.9?remain(p):left(p))).join('')||empty('calm')}</div>
<div class="card"><h2>${t('tops')}</h2>${P.filter(used).sort((a,b)=>used(b)-used(a)).slice(0,5).map(p=>line(p,size(used(p)))).join('')||empty('noUse')}</div></div>`},
users(){return`<div class="bar"><input id="q" placeholder="${t('search')}" value="${esc(q)}"><select id="sort">${[['new','sNew'],['use','sUse'],['exp','sExp']].map(([v,k])=>`<option value="${v}" ${v==sort?'selected':''}>${t(k)}</option>`).join('')}</select></div>
<div class="chips">${['','online','active','off','full','expired'].map(k=>`<button data-a="filter" data-id="${k}" aria-pressed="${k==filter}">${t(k||'all')} ${fa(S.peers.filter(p=>is(p,k)).length)}</button>`).join('')}</div><div id="list" class="card list">${rows()}</div>`},
nodes(){return`<form class="card bar" data-f="node_add"><input name="name" placeholder="${t('nodeName')}" maxlength="24" required><button class="main">${t('addNode')}</button></form>
<div class="card"><ol class="steps">${['s1','s2','s3','s4'].map(k=>`<li>${t(k)}</li>`).join('')}</ol><code>${CMD}</code><div class="row">${btn('copycmd',t('copyCmd'))}</div></div><div class="row">${btn('refresh',t('refresh'))}</div>
<div class="two">${S.nodes.map(n=>`<div class="card"><h2>${dot(n.up?'--green':'--red')}${esc(n.name)}</h2><p>${t(n.up?'up':'down')} <span class="muted">${fa(S.peers.filter(p=>p.node==n.id).length)} ${t('users')}</span></p><div class="row">${btn('nodekey',t('copyKey'),'main',n.id)}${btn('node_del',t('del'),'danger',n.id)}</div></div>`).join('')||empty()}</div>`},
api(){const u=location.origin+'/v1';return`<form class="card bar" data-f="key_add"><input name="name" placeholder="${t('keyName')}" maxlength="24"><button class="main">${t('makeKey')}</button></form>
${token?`<div class="card secret"><p>${t('once')}</p><code>${esc(token)}</code><div class="row">${btn('copytoken',t('copyK'),'main')}</div></div>`:''}
<div class="card">${S.api.map(k=>`<div class="line"><span>${esc(k.name)}</span>${btn('key_del',t('del'),'danger',k.id)}</div>`).join('')||empty()}</div>
<div class="card"><h2>${t('try')}</h2><code>${esc(example())}</code><div class="row">${btn('copyex',t('copyEx'),'main')}</div></div>
<a class="btn main" href="https://github.com/AlisanX17/X-WireGuard/blob/main/docs/API.md" target="_blank" rel="noopener">${t('docs')}</a>
<pre class="card" dir="ltr">Authorization: Bearer &lt;key&gt;

GET    ${u}/info
GET    ${u}/users
GET    ${u}/users/{id}
POST   ${u}/users        {"name","gb","days","devices","node"}
PATCH  ${u}/users/{id}   {"gb"} {"days"} {"devices"}
DELETE ${u}/users/{id}</pre>`},
conn(){const n=S.net;return`<form class="card setting" data-f="net"><p class="muted">${t('connHelp')}</p><label>DNS<input name="dns" dir="ltr" list="dns" value="${esc(n.dns)}" required></label><datalist id="dns"><option value="1.1.1.1, 1.0.0.1"><option value="8.8.8.8, 8.8.4.4"><option value="9.9.9.9, 149.112.112.112"></datalist><label>MTU<input name="mtu" type="number" min="1200" max="1420" value="${n.mtu}" required></label><label>Keepalive<input name="keepalive" type="number" min="0" max="60" value="${n.keepalive}" required></label>${sel01('ipv6','v6',n.ipv6)}${sel01('lan','lan',n.lan)}<div class="row"><button class="main">${t('save')}</button>${btn('preset',t('preset'))}</div></form>`},
settings(){const dark=document.documentElement.dataset.theme=='dark';return`<div class="card setting"><h2>${t('look')}</h2><div class="row"><button data-a="theme" data-id="light" aria-label="light" aria-pressed="${!dark}">${icon('sun')}</button><button data-a="theme" data-id="dark" aria-label="dark" aria-pressed="${dark}">${icon('moon')}</button></div>
<h2>${t('lang')}</h2><div class="row"><button data-a="lang" data-id="fa" aria-pressed="${lang=='fa'}">فارسی</button><button data-a="lang" data-id="en" aria-pressed="${lang=='en'}">English</button></div><div class="row">${btn('logout',t('logout'),'danger')}</div></div>
<form class="card setting" data-f="password"><h2>${t('password')}</h2>${inp('old','oldp','','password')}${inp('new','newp','','password')}<button class="main">${t('save')}</button></form>
<div class="card setting"><h2>${t('backup')}</h2><p class="muted">${t('bkHelp')}</p><div class="row"><a class="btn main" href="/api/backup" download>${t('dl')}</a>${btn('pick',t('imp'))}</div><input type="file" id="file" accept=".json" hidden></div>`}};
const nodeName=id=>esc(S.nodes.find(n=>n.id==id)?.name||t('main'));
function rows(){const l=S.peers.filter(p=>((p.name+' '+p.note).toLowerCase().includes(q.toLowerCase())||p.ip.includes(q))&&is(p,filter));
if(sort=='new')l.reverse();else l.sort(sort=='use'?(a,b)=>used(b)-used(a):(a,b)=>(a.exp||Infinity)-(b.exp||Infinity));
return l.map(p=>`<button class="line user" data-a="open" data-id="${p.id}"><span>${dot(color(p))}<b>${esc(p.name)}</b><br><small class="muted">${nodeName(p.node)}</small></span><span>${meter(p)}<span class="muted">${remain(p)}</span></span><span class="muted">${left(p)}</span></button>`).join('')||empty()}
function render(force){chrome();
document.querySelector('nav').innerHTML=['home','users','nodes','conn','api','settings'].map(k=>`<button data-a="page" data-id="${k}" aria-current="${k==page}">${icon(k)}<span>${t(k)}</span></button>`).join('');
$('title').textContent=t(page);$('new').hidden=page!='home'&&page!='users';
const html=views[page](),typing=$('page').contains(document.activeElement)&&/INPUT|SELECT/.test(document.activeElement.tagName);
if(force||(!typing&&html!=last))$('page').innerHTML=last=html;
if(force){$('page').classList.remove('enter');void $('page').offsetWidth;$('page').classList.add('enter')}
if(sel)sheet()}
let shown='';
function sheet(){const p=S.peers.find(x=>x.id==sel);if(!p){$('sheet').close();return}
const html=`<div class="row head"><h2>${dot(color(p))}${esc(p.name)}</h2>${btn('close',t('close'))}</div>
${p.note?`<p class="muted">${esc(p.note)}</p>`:''}<p>${t(online(p)?'online':p.state)}، ${left(p)}، ${nodeName(p.node)}</p>${meter(p)}<p class="muted">${remain(p)} · ↓ ${size(p.down)} · ↑ ${size(p.up)} · <bdi>${p.ip}</bdi></p>
<p><b>${t('devices')}: ${fa(p.hw.length)} / ${p.devices?fa(p.devices):t('unl')}</b><br><span class="muted">${p.hw.map(n=>`<bdi>${esc(n||'?')}</bdi>`).join('<br>')||t('noDev')}</span></p>
<div class="row">${btn('sub',t('copySub'),'main')}<a class="btn" href="/sub/${p.sub}" target="_blank" rel="noopener">${t('openSub')}</a></div>
${p.devices?`<p class="muted">${t('subOnly')}</p>`:''}
<div class="row">${btn('qr',t('qr'))}<a class="btn" href="/api/conf/${p.id}">${t('conf')}</a></div>${qr?`<img src="/api/qr/${p.id}" alt="QR">`:''}
<div class="row">${btn('edit',t('edit'))}${btn('renew',t('renew'))}${btn('toggle',t('toggle'))}</div><div class="row">${btn('revoke',t('revoke'))}${btn('delete',t('del'),'danger')}</div>`;
if(html!=shown||!$('sheet').open)$('sheet').innerHTML=shown=html;if(!$('sheet').open)$('sheet').showModal()}
function open_(id){sel=id;qr=false;shown='';sheet()}
function form(p){const f=(n,k,v,x='')=>`<label>${t(k)}<input name="${n}" value="${v}" ${x}></label>`;
$('edit').innerHTML=`<form data-f="${p?'edit':'add'}" data-id="${p?p.id:''}"><h2>${p?esc(p.name):t('newUser')}</h2>
${f('name','name',p?p.name:'','dir="ltr" maxlength="15" pattern="[A-Za-z0-9_\\-]+" required')}
${f('note','note',p?esc(p.note):'','maxlength="100"')}${f('cycle','cycle',p?p.cycle:0,'type="number" min="0" max="365"')}<label><input type="checkbox" name="first" ${p&&p.wait?'checked':''}> ${t('first')}</label>
${f('gb','gb',p?p.limit/1e9:30,'type="number" min="0" step="any" required')}${f('days','days',p?'':30,`type="number" min="0" max="3650" placeholder="${p?t('keep'):''}"`)}${f('devices','devs',p?p.devices:0,'type="number" min="0" max="100" required')}
<label>${t('loc')}<select name="node">${[{id:'',name:t('main')},...S.nodes].map(n=>`<option value="${n.id}" ${p&&p.node==n.id?'selected':''}>${esc(n.name)}</option>`).join('')}</select></label>
${p?`<label><input type="checkbox" name="zero"> ${t('zero')}</label>`:''}<div class="row"><button class="main">${t('save')}</button>${btn('cancel',t('close'))}</div></form>`;$('edit').showModal()}
document.addEventListener('click',e=>{const b=e.target.closest('[data-a]');if(!b)return;const a=b.dataset.a,id=b.dataset.id,p=S&&S.peers.find(x=>x.id==sel),send=(op,i)=>api(op,{id:i}).then(load).catch(fail);
if(a=='page'){page=id;token='';render(1)}else if(a=='filter'){filter=id;page='users';render(1)}else if(a=='open')open_(id);
else if(a=='close')$('sheet').close();else if(a=='cancel')$('edit').close();else if(a=='qr'){qr=!qr;sheet()}else if(a=='edit')form(p);
else if(a=='sub')copy(location.origin+'/sub/'+p.sub);else if(a=='copytoken')copy(token);else if(a=='nodekey')copy(S.nodes.find(n=>n.id==id).key);
else if(a=='preset'){const f=document.querySelector('[data-f=net]');f.dns.value='1.1.1.1, 1.0.0.1';f.mtu.value=1280;f.keepalive.value=15}else if(a=='renew')send(a,p.id);else if(a=='copyex')copy(example());else if(a=='copycmd')copy(CMD);else if(a=='pick')$('file').click();else if(a=='refresh')load().catch(fail);else if(a=='theme'){theme(id);render(1)}else if(a=='lang'){lang=id;set('xwLang',id);render(1)}
else if(a=='logout')api('logout',{}).then(logout).catch(fail);
else if(a=='toggle')send(a,p.id);else if(confirm(t('sure')))send(a,a=='node_del'||a=='key_del'?id:p.id)});
document.addEventListener('submit',e=>{e.preventDefault();const f=e.target;
if(f.id=='login')return api('login',{password:$('pass').value}).then(()=>{$('pass').value='';return load()}).catch(fail);
const op=f.dataset.f,b=Object.fromEntries(new FormData(f));b.id=f.dataset.id;b.reset=!!b.zero;
api(op,b).then(async j=>{$('edit').close();document.activeElement.blur();if(j.token)token=j.token;f.reset();await load();render(1);if(op=='add'||op=='edit')open_(j.id);if(j.key)copy(j.key);if(op=='net'||op=='password')say(t('ok'))}).catch(fail)});
document.addEventListener('input',e=>{if(e.target.id=='q'){q=e.target.value;$('list').innerHTML=rows()}if(e.target.id=='sort'){sort=e.target.value;$('list').innerHTML=rows()}});
document.addEventListener('change',async e=>{const f=e.target;if(f.id!='file'||!f.files[0])return;
try{if(confirm(t('impSure'))){let d;try{d=JSON.parse(await f.files[0].text())}catch{throw Error('backup')}await api('restore',d);await load();say(t('done'))}}catch(x){fail(x)}f.value=''});
$('new').onclick=()=>form(null);$('sheet').onclose=()=>sel=null;
theme(get('xwTheme','light'));chrome();load().catch(()=>{});setInterval(()=>{if(S)load().catch(fail)},5000);
