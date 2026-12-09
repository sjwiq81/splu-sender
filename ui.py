LOGIN_HTML = r"""<!DOCTYPE html>
<html lang="fa" dir="rtl"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#090d16"><link rel="manifest" href="/manifest.json">
<title>ورود | مهران پنل</title>
<style>
*{box-sizing:border-box;font-family:tahoma,sans-serif}
@keyframes bg{0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}
@keyframes pop{from{opacity:0;transform:translateY(22px) scale(.97)}to{opacity:1;transform:none}}
@keyframes glow{0%,100%{box-shadow:0 0 18px rgba(56,189,248,.25)}50%{box-shadow:0 0 34px rgba(168,85,247,.5)}}
body{margin:0;min-height:100vh;background:linear-gradient(-45deg,#090d16,#111827,#0f172a,#1e1b4b);background-size:300% 300%;animation:bg 10s ease infinite;color:#f8fafc;display:flex;align-items:center;justify-content:center;padding:16px}
.card{width:100%;max-width:380px;background:rgba(15,23,42,.82);backdrop-filter:blur(14px);border:1px solid rgba(56,189,248,.4);border-radius:22px;padding:28px 22px;text-align:center;animation:pop .5s ease,glow 4s infinite}
h2{margin:0 0 8px;background:linear-gradient(90deg,#38bdf8,#c084fc);-webkit-background-clip:text;-webkit-text-fill-color:transparent;font-size:24px}
p{margin:0 0 20px;color:#94a3b8;font-size:13px}
input{width:100%;padding:13px;border-radius:12px;border:1px solid #334155;background:#090d16;color:#fff;font-size:15px;margin-bottom:14px;text-align:left;direction:ltr;outline:none}
button{width:100%;padding:13px;border:0;border-radius:12px;background:linear-gradient(90deg,#0284c7,#7c3aed);color:#fff;font-size:15px;font-weight:bold;cursor:pointer}
.err{color:#fb7185;font-size:13px;margin-top:12px}
</style></head><body>
<div class="card">
<h2>⚡ مهران پنل</h2><p>کنترل‌سنتر هوشمند ربات، فوروارد اسپم، سی‌پنل و ریل‌وی</p>
<form method="post" action="/login">
<input type="password" name="password" placeholder="رمز عبور..." required autofocus>
<button type="submit">ورود به سیستم</button>
</form>__ERR__</div></body></html>"""

PANEL_HTML = r"""<!DOCTYPE html>
<html lang="fa" dir="rtl"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#090d16"><link rel="manifest" href="/manifest.json">
<title>مهران پنل</title>
<style>
*{box-sizing:border-box;font-family:tahoma,sans-serif}
@keyframes bg{0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}
@keyframes fadeUp{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@keyframes pulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.4;transform:scale(1.3)}}
body{margin:0;min-height:100vh;background:linear-gradient(-45deg,#090d16,#0f172a,#17153b,#0b132b);background-size:300% 300%;animation:bg 14s ease infinite;color:#e2e8f0;padding-bottom:65px}
header{background:rgba(15,23,42,.88);backdrop-filter:blur(12px);padding:12px 16px;display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid rgba(56,189,248,.25);position:sticky;top:0;z-index:20}
.brand{font-size:18px;font-weight:bold;background:linear-gradient(90deg,#38bdf8,#c084fc);-webkit-background-clip:text;-webkit-text-fill-color:transparent;display:flex;align-items:center;gap:7px}
.dot{width:9px;height:9px;border-radius:50%;background:#4ade80;box-shadow:0 0 12px #4ade80;animation:pulse 1.6s infinite}
.stats{font-size:11px;color:#94a3b8;margin-top:3px}
.btn{border:0;border-radius:10px;padding:9px 13px;color:#fff;cursor:pointer;font-size:12px;font-weight:bold;text-decoration:none;display:inline-block}
.b-blue{background:linear-gradient(90deg,#0284c7,#2563eb)}.b-purp{background:linear-gradient(90deg,#7c3aed,#db2777)}
.b-green{background:#16a34a}.b-red{background:#dc2626}.b-amber{background:#d97706}.b-gray{background:#334155}
.tabs{display:flex;gap:6px;padding:12px;overflow-x:auto}
.tab{flex:1;min-width:82px;padding:10px 8px;border-radius:12px;background:rgba(30,41,59,.7);color:#94a3b8;border:1px solid rgba(148,163,184,.18);text-align:center;font-size:12px;cursor:pointer;white-space:nowrap}
.tab.active{background:linear-gradient(90deg,#0284c7,#7c3aed);color:#fff;border-color:transparent;box-shadow:0 4px 16px rgba(56,189,248,.3)}
.wrap{padding:0 12px;max-width:740px;margin:auto}
.sec{display:none}.sec.active{display:block;animation:fadeUp .3s ease}
.card{background:rgba(15,23,42,.8);backdrop-filter:blur(12px);border:1px solid rgba(148,163,184,.2);border-radius:16px;padding:14px;margin-bottom:12px}
h3{margin:0 0 10px;font-size:14px;color:#38bdf8}
label{display:block;font-size:12px;color:#94a3b8;margin:8px 0 4px}
input,select,textarea{width:100%;padding:10px;border-radius:10px;border:1px solid #334155;background:#090d16;color:#fff;font-size:13px;outline:none}
input[type=checkbox]{width:18px;height:18px;accent-color:#38bdf8;margin:0}
textarea{min-height:70px;resize:vertical}
.row{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.chk{display:flex;align-items:center;gap:8px;background:#090d16;border:1px solid #1e293b;padding:9px 10px;border-radius:10px;margin-top:6px;cursor:pointer;font-size:12px}
.item{background:rgba(9,13,22,.88);border:1px solid #1e293b;border-radius:12px;padding:10px;margin-top:8px}
.badge{display:inline-block;padding:2px 8px;border-radius:99px;font-size:11px}
.on{background:#14532d;color:#4ade80}.off{background:#450a0a;color:#f87171}
.mono{font-family:monospace;direction:ltr;text-align:left;word-break:break-all;font-size:11px;color:#cbd5e1}
.logbox{background:#020617;border:1px solid #1e293b;border-radius:10px;padding:10px;font-size:11px;white-space:pre-wrap;direction:ltr;text-align:left;color:#38bdf8;margin-top:10px;max-height:210px;overflow:auto}
.toast{position:fixed;bottom:16px;left:50%;transform:translateX(-50%);background:linear-gradient(90deg,#0284c7,#7c3aed);color:#fff;padding:10px 18px;border-radius:12px;font-size:13px;display:none;z-index:99}
</style></head><body>
<header>
  <div><div class="brand"><span class="dot"></span> مهران پنل</div><div class="stats" id="gstats">در حال اتصال...</div></div>
  <a href="/logout"><button class="btn b-gray">خروج</button></a>
</header>
<div class="tabs">
  <div class="tab active" onclick="showTab(0)">🎯 ارسال و فوروارد</div>
  <div class="tab" onclick="showTab(1)">👤 اکانت‌ها</div>
  <div class="tab" onclick="showTab(2)">💬 چت‌ها</div>
  <div class="tab" onclick="showTab(3)">🖥️ نیترو / لینوکس</div>
  <div class="tab" onclick="showTab(4)">⚡ دیپلوی ۱-کلیک</div>
</div>
<div class="wrap">
  <div class="sec active" id="s0">
    <div class="card">
      <h3>➕ ساخت ارسال همزمان متن / فوروارد (تکی یا چندگروهی)</h3>
      <label>۱. اکانت را انتخاب کنید:</label><select id="t_acc"></select>
      <div class="row" style="justify-content:space-between;margin-top:10px">
        <label style="margin:0">۲. چت‌های مقصد را تیک بزنید:</label>
        <div class="row">
          <button class="btn b-gray" style="padding:4px 8px;font-size:11px" onclick="selChats(true)">همه</button>
          <button class="btn b-gray" style="padding:4px 8px;font-size:11px" onclick="selChats(false)">هیچ‌کدام</button>
          <button class="btn b-purp" style="padding:4px 8px;font-size:11px" onclick="showTab(2)">🔄 استخراج چت</button>
        </div>
      </div>
      <div id="t_chats_box" style="max-height:175px;overflow:auto;margin-top:4px"></div>
      <label style="margin-top:10px">۳. نوع عملیات (می‌توانید همزمان هر دو را تیک بزنید):</label>
      <label class="chk"><input type="checkbox" id="chk_txt" checked onchange="box_txt.style.display=this.checked?'block':'none'"> ✉️ ارسال پیام متنی</label>
      <div id="box_txt">
        <textarea id="t_text" placeholder="متن پیام دلخواه..."></textarea>
        <label class="chk"><input type="checkbox" id="chk_split"> 🔥 هر خط را به عنوان یک پیام جدا بفرست (اسپم چندمتنه)</label>
      </div>
      <label class="chk"><input type="checkbox" id="chk_fwd" onchange="box_fwd.style.display=this.checked?'block':'none'"> 🔁 فوروارد از لینک چنل (همزمان با متن یا جدا)</label>
      <div id="box_fwd" style="display:none">
        <textarea id="t_fwd" class="mono" placeholder="هر خط یک لینک پست چنل، مثلاً:&#10;https://splus.ir/c/123456/10"></textarea>
      </div>
      <div class="row">
        <div style="flex:1"><label>سرعت (ثانیه):</label><input id="t_int" type="number" step="0.1" min="0.2" value="3"></div>
        <div style="flex:1"><label>ضدبن (تصادفی):</label><select id="t_rnd"><option value="1">🎲 فعال</option><option value="0">ثابت</option></select></div>
      </div>
      <div style="margin-top:10px"><button class="btn b-blue" style="width:100%" onclick="addTask()">🚀 ساخت و شروع ارسال</button></div>
    </div>
    <div class="card">
      <div class="row" style="justify-content:space-between">
        <h3 style="margin:0">📋 تسک‌ها</h3>
        <div class="row"><button class="btn b-green" onclick="toggleAll(true)">شروع همه</button><button class="btn b-red" onclick="toggleAll(false)">توقف همه</button></div>
      </div>
      <div id="task_list"></div>
    </div>
    <div class="card"><h3>📟 کنسول لاگ زنده</h3><div class="logbox" id="live_logs" style="max-height:170px;color:#4ade80">در انتظار لاگ...</div></div>
  </div>

  <div class="sec" id="s1">
    <div class="card">
      <h3>📱 ورود آسان با شماره و کد تایید (بدون نیاز به سشن!)</h3>
      <label>نام دلخواه برای اکانت (اختیاری):</label><input id="p_name" placeholder="مثلاً: اکانت فایت ۱">
      <label>شماره موبایل:</label><input id="p_phone" class="mono" placeholder="09123456789">
      <div style="margin-top:10px"><button class="btn b-purp" style="width:100%" onclick="sendCode()">📩 ارسال کد تایید</button></div>
      <div id="p_step2" style="display:none;margin-top:12px;border-top:1px solid #334155;padding-top:10px">
        <label>کد تایید ارسال‌شده به سروش‌پلاس/پیامک:</label><input id="p_code" class="mono" placeholder="12345">
        <label>رمز دو مرحله‌ای (فقط اگر اکانت رمز دارد):</label><input id="p_2fa" type="password" class="mono" placeholder="اختیاری">
        <div style="margin-top:10px"><button class="btn b-green" style="width:100%" onclick="verifyCode()">✅ تایید و ذخیره اکانت</button></div>
      </div>
    </div>
    <details class="card">
      <summary style="cursor:pointer;font-size:13px;color:#94a3b8">🔑 یا افزودن دستی رشته سشن (اختیاری)</summary>
      <label>نام اکانت:</label><input id="a_name" placeholder="اکانت">
      <label>رشته سشن:</label><textarea id="a_sess" class="mono" placeholder="1AwA..."></textarea>
      <div style="margin-top:10px"><button class="btn b-blue" style="width:100%" onclick="addAcc()">ذخیره سشن</button></div>
    </details>
    <div class="card"><h3>👤 اکانت‌های متصل</h3><div id="acc_list"></div></div>
  </div>

  <div class="sec" id="s2">
    <div class="card">
      <h3>🔍 استخراج خودکار گروه‌ها و چت‌های اکانت</h3>
      <label>اکانت را انتخاب کنید:</label><select id="d_acc"></select>
      <div style="margin-top:10px"><button class="btn b-purp" style="width:100%" onclick="fetchDialogs()">📥 دریافت لیست گروه‌ها و چت‌ها</button></div>
      <div id="d_wrap" style="display:none;margin-top:10px">
        <input id="d_flt" placeholder="جستجو در نام گروه..." oninput="renderDialogs()">
        <div id="d_list" style="max-height:240px;overflow:auto;margin-top:6px"></div>
        <div style="margin-top:10px"><button class="btn b-green" style="width:100%" onclick="saveSelectedDialogs()">➕ افزودن تیک‌خورده‌ها به چت‌ها</button></div>
      </div>
    </div>
    <details class="card">
      <summary style="cursor:pointer;font-size:13px;color:#94a3b8">✍️ یا افزودن دستی آیدی چت</summary>
      <label>نام چت:</label><input id="c_name" placeholder="گپ اول">
      <label>آیدی عددی یا یوزرنیم:</label><input id="c_target" class="mono" placeholder="-1000022413506">
      <div style="margin-top:10px"><button class="btn b-blue" style="width:100%" onclick="addChat()">ذخیره چت</button></div>
    </details>
    <div class="card"><h3>💬 چت‌های ذخیره‌شده</h3><div id="chat_list"></div></div>
  </div>

  <div class="sec" id="s3">
    <div class="card">
      <h3>🐧 نصب خودکار روی سرور لینوکس (SSH / VPS)</h3>
      <label>IP سرور:</label><input id="sh_host" class="mono" placeholder="185.x.x.x">
      <div class="row"><div style="flex:1"><label>پورت SSH:</label><input id="sh_port" class="mono" value="22"></div><div style="flex:1"><label>یوزرنیم:</label><input id="sh_user" class="mono" value="root"></div></div>
      <label>رمز سرور:</label><input id="sh_pass" type="password" class="mono">
      <div style="margin-top:10px"><button class="btn b-purp" style="width:100%" onclick="runSSH()">🚀 نصب ۲۴ ساعته خودکار</button></div>
      <div class="logbox" id="sh_log" style="display:none"></div>
    </div>
    <div class="card">
      <h3>🌐 هاست نیترو / سی‌پنل / پایتون (FTP)</h3>
      <label>آدرس FTP:</label><input id="ft_host" class="mono" placeholder="ftp.yourdomain.com">
      <div class="row"><div style="flex:1"><label>پورت:</label><input id="ft_port" class="mono" value="21"></div><div style="flex:1"><label>پوشه:</label><input id="ft_dir" class="mono" placeholder="/bot"></div></div>
      <div class="row"><div style="flex:1"><label>یوزر:</label><input id="ft_user" class="mono"></div><div style="flex:1"><label>رمز:</label><input id="ft_pass" type="password" class="mono"></div></div>
      <div style="margin-top:10px"><button class="btn b-blue" style="width:100%" onclick="runFTP()">📤 آپلود در نیترو / سی‌پنل</button></div>
      <div class="logbox" id="ft_log" style="display:none"></div>
    </div>
    <div class="card">
      <h3>💾 بکاپ و بازگردانی</h3>
      <div class="row"><button class="btn b-blue" onclick="copyEnv()">کپی PANEL_CONFIG_JSON</button><a href="/api/backup" class="btn b-amber">دانلود بکاپ</a></div>
      <label style="margin-top:10px">بازگردانی JSON:</label><textarea id="imp_json" class="mono"></textarea>
      <div style="margin-top:8px"><button class="btn b-gray" style="width:100%" onclick="impCfg()">♻️ بازگردانی</button></div>
    </div>
  </div>

  <div class="sec" id="s4">
    <div class="card">
      <h3>⚡ پایپ‌لاین خودکار (ساخت مخزن + ریل‌وی + دامنه + کرون‌جاب)</h3>
      <div class="row" style="margin-bottom:8px">
        <a href="https://github.com/settings/tokens/new?scopes=repo&description=MehranPanel" target="_blank" class="btn b-blue">🔑 توکن گیت‌هاب</a>
        <a href="https://railway.com/account/tokens" target="_blank" class="btn b-purp">🔑 توکن Railway</a>
        <a href="https://console.cron-job.org/settings" target="_blank" class="btn b-amber">🔑 کلید Cron-Job</a>
      </div>
      <label>GitHub Token:</label><input id="pl_gh" type="password" class="mono" placeholder="ghp_...">
      <label>نام مخزن/پروژه جدید:</label><input id="pl_repo" class="mono" placeholder="mehran-bot-2">
      <label>Railway Token (اختیاری):</label><input id="pl_rw" type="password" class="mono">
      <label>Project ID (خالی = پروژه جدید):</label><input id="pl_pid" class="mono">
      <label>Cron-Job API Key (اختیاری):</label><input id="pl_cron" type="password" class="mono">
      <div style="margin-top:10px"><button class="btn b-green" style="width:100%" onclick="runPipeline()">🚀 اجرای خودکار کامل</button></div>
      <div class="logbox" id="pl_log" style="display:none"></div>
    </div>
    <div class="card">
      <h3>🚄 مدیریت سرویس‌های Railway</h3>
      <div class="row"><button class="btn b-purp" onclick="rwLoad()">🔍 نمایش پروژه‌های Railway</button></div>
      <div id="rw_list" style="margin-top:10px"></div>
    </div>
  </div>
</div>
<div class="toast" id="toast"></div>
<script>
let CFG={accounts:[],chats:[],tasks:[]}, ST={}, DLGS=[], LOGIN_ID='';
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function msg(t){toast.innerText=t;toast.style.display='block';setTimeout(()=>toast.style.display='none',2800)}
function showTab(i){document.querySelectorAll('.tab').forEach((t,k)=>t.classList.toggle('active',k==i));document.querySelectorAll('.sec').forEach((s,k)=>s.classList.toggle('active',k==i))}
async function api(u,b){const r=await fetch(u,b?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}:{});if(r.status==401){location='/login';return null}return r.json()}
async function load(){const d=await api('/api/state');if(!d)return;CFG=d.config;ST=d.status;render()}
function render(){
  gstats.innerText=`ارسال موفق: ${ST.total_sent||0} | خطا: ${ST.total_errors||0}`;
  live_logs.innerText=(ST.logs||[]).join('\n')||'هنوز لاگی ثبت نشده.';live_logs.scrollTop=live_logs.scrollHeight;
  const accOpts=CFG.accounts.length?CFG.accounts.map(a=>`<option value="${esc(a.id)}">${esc(a.name)}</option>`).join(''):'<option value="">اول از تب اکانت‌ها وارد شوید</option>';
  const prevA=t_acc.value, prevD=d_acc.value;
  t_acc.innerHTML=accOpts; d_acc.innerHTML=accOpts;
  if(prevA&&CFG.accounts.some(a=>a.id==prevA))t_acc.value=prevA;
  if(prevD&&CFG.accounts.some(a=>a.id==prevD))d_acc.value=prevD;
  const checkedIds=new Set([...document.querySelectorAll('.t_chat_chk:checked')].map(x=>x.value));
  t_chats_box.innerHTML=CFG.chats.map(c=>`<label class="chk"><input type="checkbox" class="t_chat_chk" value="${esc(c.id)}" ${checkedIds.has(c.id)?'checked':''}> <span><b>${esc(c.name)}</b> <span class="mono">${esc(c.target)}</span></span></label>`).join('')||'<p style="color:#64748b;font-size:12px">چتی نیست؛ از تب چت‌ها استخراج کنید.</p>';
  const am=Object.fromEntries(CFG.accounts.map(a=>[a.id,a.name])), cm=Object.fromEntries(CFG.chats.map(c=>[c.id,c.name+' ('+c.target+')']));
  acc_list.innerHTML=CFG.accounts.map(a=>`<div class="item"><div class="row" style="justify-content:space-between"><b>${esc(a.name)}</b><button class="btn b-red" onclick="delAcc('${esc(a.id)}')">حذف</button></div><div class="mono" style="margin-top:4px">${esc(a.session.slice(0,26))}...</div></div>`).join('')||'<p style="color:#64748b;font-size:12px">هنوز اکانتی نیست.</p>';
  chat_list.innerHTML=CFG.chats.map(c=>`<div class="item row" style="justify-content:space-between"><div><b>${esc(c.name)}</b> <span class="mono">${esc(c.target)}</span></div><button class="btn b-red" onclick="delChat('${esc(c.id)}')">حذف</button></div>`).join('')||'<p style="color:#64748b;font-size:12px">هنوز چتی نیست.</p>';
  const ts=ST.tasks||{};
  task_list.innerHTML=CFG.tasks.map(t=>{const st=ts[t.id]||{};const md=t.mode=='forward'?'🔁 فوروارد':(t.mode=='spam'?'🔥 اسپم چندخطی':'✉️ متن');return `<div class="item"><div class="row" style="justify-content:space-between"><div><span class="badge ${t.enabled?'on':'off'}">${t.enabled?'فعال':'متوقف'}</span> <b>${esc(am[t.account_id]||'؟')}</b> ← <b>${esc(cm[t.chat_id]||'؟')}</b></div><div class="row"><button class="btn ${t.enabled?'b-amber':'b-green'}" onclick="togTask('${esc(t.id)}')">${t.enabled?'توقف':'شروع'}</button><button class="btn b-red" onclick="delTask('${esc(t.id)}')">حذف</button></div></div><div style="font-size:12px;color:#cbd5e1;margin-top:6px">${md} | هر ${t.interval} ثانیه ${t.random?'🎲':''} | ارسال: ${st.sent||0}</div><div class="mono" style="margin-top:4px;color:#94a3b8">${esc((t.content||'').slice(0,90))}</div>${st.last_error&&st.last_error!='None'?`<div style="font-size:11px;color:#fb7185;margin-top:4px">${esc(st.last_error)}</div>`:''}</div>`}).join('')||'<p style="color:#64748b;font-size:12px">هنوز تسکی ساخته نشده.</p>';
}
function selChats(on){document.querySelectorAll('.t_chat_chk').forEach(x=>x.checked=on)}
async function sendCode(){const phone=p_phone.value.trim();if(!phone)return msg('شماره را وارد کنید');msg('در حال ارسال کد...');const r=await api('/api/login_phone/send',{name:p_name.value.trim(),phone});if(r&&r.ok){LOGIN_ID=r.login_id;p_step2.style.display='block';msg('کد ارسال شد! وارد کنید')}else msg(r?.error||'خطا در ارسال کد')}
async function verifyCode(){const code=p_code.value.trim(),password=p_2fa.value;if(!LOGIN_ID||(!code&&!password))return msg('کد را وارد کنید');const r=await api('/api/login_phone/verify',{login_id:LOGIN_ID,code,password});if(r&&r.ok){p_step2.style.display='none';p_phone.value='';p_code.value='';p_2fa.value='';p_name.value='';LOGIN_ID='';msg('اکانت '+r.name+' ذخیره شد!');load()}else msg(r?.error||'خطا در تایید')}
async function fetchDialogs(){if(!d_acc.value)return msg('اول اکانت اضافه کنید');msg('در حال دریافت چت‌ها...');const r=await api('/api/account/dialogs',{account_id:d_acc.value});if(r&&r.ok){DLGS=r.dialogs;d_wrap.style.display='block';renderDialogs();msg(DLGS.length+' چت پیدا شد')}else msg(r?.error||'خطا')}
function renderDialogs(){const q=(d_flt.value||'').toLowerCase();d_list.innerHTML=DLGS.filter(d=>d.name.toLowerCase().includes(q)||d.id.includes(q)).map(d=>`<label class="chk"><input type="checkbox" class="d_chk" data-name="${esc(d.name)}" value="${esc(d.id)}"> <span>[${esc(d.kind)}] <b>${esc(d.name)}</b> <span class="mono">${esc(d.id)}</span></span></label>`).join('')}
async function saveSelectedDialogs(){const items=[...document.querySelectorAll('.d_chk:checked')].map(x=>({name:x.dataset.name,target:x.value}));if(!items.length)return msg('حداقل یک مورد را تیک بزنید');const r=await api('/api/chats/bulk_add',{chats:items});if(r&&r.ok){msg(r.added+' چت جدید اضافه شد!');load();showTab(0)}}
async function addAcc(){const name=a_name.value.trim(),session=a_sess.value.trim();if(!name||!session)return msg('نام و سشن را وارد کنید');await api('/api/account/add',{name,session});a_name.value='';a_sess.value='';msg('اکانت ذخیره شد');load()}
async function delAcc(id){if(confirm('حذف شود؟')){await api('/api/account/del',{id});load()}}
async function addChat(){const name=c_name.value.trim(),target=c_target.value.trim();if(!name||!target)return msg('نام و آیدی را وارد کنید');await api('/api/chat/add',{name,target});c_name.value='';c_target.value='';msg('چت ذخیره شد');load()}
async function delChat(id){if(confirm('حذف شود؟')){await api('/api/chat/del',{id});load()}}
async function addTask(){const chat_ids=[...document.querySelectorAll('.t_chat_chk:checked')].map(x=>x.value);if(!t_acc.value||!chat_ids.length)return msg('اکانت و حداقل یک چت را انتخاب کنید');const st=chk_txt.checked&&t_text.value.trim(),sf=chk_fwd.checked&&t_fwd.value.trim();if(!st&&!sf)return msg('متن پیام یا لینک چنل را وارد کنید');await api('/api/task/add',{account_id:t_acc.value,chat_ids,send_text:!!st,text_content:t_text.value.trim(),split_text:chk_split.checked,send_forward:!!sf,forward_content:t_fwd.value.trim(),interval:parseFloat(t_int.value)||3,random:t_rnd.value=='1'});t_text.value='';t_fwd.value='';msg('تسک(ها) با موفقیت فعال شدند!');load()}
async function togTask(id){await api('/api/task/toggle',{id});load()}
async function delTask(id){if(confirm('حذف شود؟')){await api('/api/task/del',{id});load()}}
async function toggleAll(on){await api('/api/task/all',{enabled:on});load()}
async function copyEnv(){await navigator.clipboard.writeText(JSON.stringify(CFG));msg('JSON کپی شد!')}
async function impCfg(){try{const d=JSON.parse(imp_json.value);const r=await api('/api/import',d);if(r&&r.ok){imp_json.value='';msg('بازگردانی شد');load()}else msg('نامعتبر')}catch{msg('JSON خطا دارد')}}
async function runSSH(){sh_log.style.display='block';sh_log.innerText='⏳ در حال نصب...';const r=await api('/api/ssh/install',{host:sh_host.value,port:sh_port.value,user:sh_user.value,password:sh_pass.value});sh_log.innerText=r?r.log:'خطا'}
async function runFTP(){ft_log.style.display='block';ft_log.innerText='⏳ در حال آپلود...';const r=await api('/api/ftp/upload',{host:ft_host.value,port:ft_port.value,user:ft_user.value,password:ft_pass.value,remote_dir:ft_dir.value});ft_log.innerText=r?r.log:'خطا'}
async function runPipeline(){pl_log.style.display='block';pl_log.innerText='⏳ در حال ساخت خودکار...';const r=await api('/api/pipeline',{gh_token:pl_gh.value,repo:pl_repo.value,rw_token:pl_rw.value,project_id:pl_pid.value,cron_key:pl_cron.value});pl_log.innerText=r?r.log:'خطا'}
async function rwLoad(){const r=await api('/api/railway',{token:pl_rw.value,action:'list'});if(!r||!r.ok)return msg(r?r.error:'توکن Railway را بالا وارد کنید');const ps=r.data.projects.edges||[];rw_list.innerHTML=ps.map(p=>{const n=p.node,env=(n.environments.edges[0]||{}).node||{};return `<div class="item"><b>📁 ${esc(n.name)}</b> <span class="mono">${esc(n.id)}</span>`+n.services.edges.map(s=>`<div class="row" style="justify-content:space-between;margin-top:6px"><span>🔹 ${esc(s.node.name)}</span><div class="row"><button class="btn b-blue" onclick="rwSync('${esc(n.id)}','${esc(env.id||'')}','${esc(s.node.id)}')">همگام‌سازی</button><button class="btn b-amber" onclick="rwRedep('${esc(env.id||'')}','${esc(s.node.id)}')">Redeploy</button></div></div>`).join('')+'</div>'}).join('')||'پروژه‌ای یافت نشد'}
async function rwSync(pid,eid,sid){const r=await api('/api/railway',{token:pl_rw.value,action:'sync',projectId:pid,environmentId:eid,serviceId:sid});msg(r&&r.ok?'تنظیمات ذخیره شد!':(r?.error||'خطا'))}
async function rwRedep(eid,sid){const r=await api('/api/railway',{token:pl_rw.value,action:'redeploy',environmentId:eid,serviceId:sid});msg(r&&r.ok?'در حال Redeploy!':(r?.error||'خطا'))}
load();setInterval(load,4000);
</script></body></html>"""
