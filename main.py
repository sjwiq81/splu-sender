import asyncio, collections, gc, hashlib, hmac, json, logging, os, random, re, time, urllib.parse, uuid
from aiohttp import web
from splusthon import SoroushClient
from splusthon.sessions import StringSession
from ui import LOGIN_HTML, PANEL_HTML
from deployers import ssh_install, ftp_upload, railway_gql, deploy_full_pipeline

PANEL_PASS = os.getenv("PANEL_PASS", "Mehran god£&£*(@")
AUTH_SECRET = hashlib.sha256(("mp:" + PANEL_PASS).encode("utf-8")).digest()
AUTH_TOKEN = hmac.new(AUTH_SECRET, b"mehran-panel-ok", hashlib.sha256).hexdigest()
CONFIG_FILE = "panel_config.json"
HOST, PORT = "0.0.0.0", int(os.getenv("PORT", 8080))
REQ_TIMEOUT = 30.0
LIVE_LOGS = collections.deque(maxlen=60)
PENDING_LOGINS = {}

DEFAULT_CONFIG = {
    "accounts": [],
    "chats": [
        {"id": "c1", "name": "گروه اول", "target": "-1000022413506"},
        {"id": "c2", "name": "گروه دوم", "target": "-1000020894374"},
    ],
    "tasks": [],
}

class RingHandler(logging.Handler):
    def emit(self, record): LIVE_LOGS.append(self.format(record))

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(message)s", datefmt="%H:%M:%S")
logging.getLogger("aiohttp.access").setLevel(logging.WARNING)
rh = RingHandler(); rh.setFormatter(logging.Formatter("%(asctime)s | %(message)s", datefmt="%H:%M:%S"))
log = logging.getLogger("MehranPanel"); log.addHandler(rh)

def save_config(cfg):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f: json.dump(cfg, f, ensure_ascii=False, indent=2)

def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8") as f: return json.load(f)
    env_cfg = os.getenv("PANEL_CONFIG_JSON", "").strip()
    if env_cfg:
        try: data = json.loads(env_cfg); save_config(data); return data
        except Exception as e: log.warning("PANEL_CONFIG_JSON خطا: %s", e)
    save_config(DEFAULT_CONFIG)
    return json.loads(json.dumps(DEFAULT_CONFIG))

def norm_phone(raw):
    p = str(raw).strip().replace(" ", "").replace("-", "")
    if p.startswith("09") and len(p) == 11: return "+98" + p[1:]
    return "+" + p if p.startswith("98") and not p.startswith("+") else p

def parse_target(t):
    s = str(t).strip()
    return int(s) if re.fullmatch(r"-?\d+", s) else s

def parse_post_link(url):
    u = str(url).strip().split("?")[0].rstrip("/")
    m = re.search(r"(?:splus\.ir|sapp\.ir)/c/(\d+)/(\d+)$", u, re.I)
    if m: return -(1000000000000 + int(m.group(1))), int(m.group(2))
    m = re.search(r"(?:splus\.ir|sapp\.ir)/([A-Za-z0-9_]+)/(\d+)$", u, re.I)
    return (m.group(1), int(m.group(2))) if m else None

def extract_flood_wait(exc):
    sec = getattr(exc, "seconds", None)
    if isinstance(sec, (int, float)) and sec > 0: return int(sec)
    m = re.search(r"FLOOD_WAIT_(\d+)|wait of (\d+) seconds", str(exc), re.I)
    return int(m.group(1) or m.group(2)) if m else None

async def send_channel_post(client, target, src, mid, post_cache):
    try:
        await asyncio.wait_for(client.forward_messages(target, mid, from_peer=src), timeout=REQ_TIMEOUT)
        return
    except Exception as fw_exc:
        if "NOT_SUPPORTED" not in str(fw_exc): raise
    key = (src, mid)
    post = post_cache.get(key)
    if not post:
        msg = await asyncio.wait_for(client.get_messages(src, ids=mid), timeout=REQ_TIMEOUT)
        if isinstance(msg, list): msg = msg[0] if msg else None
        if not msg: raise ValueError("پست چنل پیدا نشد (اکانت باید عضو چنل باشد)")
        txt = getattr(msg, "raw_text", None) or getattr(msg, "text", None) or getattr(msg, "message", None) or ""
        post = {"text": txt, "media": getattr(msg, "media", None)}
        post_cache[key] = post
    try:
        if post["media"]: await asyncio.wait_for(client.send_file(target, post["media"], caption=post["text"]), timeout=REQ_TIMEOUT)
        elif post["text"]: await asyncio.wait_for(client.send_message(target, post["text"]), timeout=REQ_TIMEOUT)
        else: raise ValueError("پست چنل خالی است")
    except Exception:
        post_cache.pop(key, None); raise

class Engine:
    def __init__(self):
        self.cfg = load_config()
        self.workers, self.live_clients, self.total_sent, self.total_errors, self.task_stats = {}, {}, 0, 0, {}

    def sync(self):
        save_config(self.cfg)
        active_accs = {t["account_id"] for t in self.cfg["tasks"] if t.get("enabled")}
        for aid in list(self.workers.keys()):
            if aid not in active_accs: self.workers.pop(aid).cancel()
        for aid in active_accs:
            if aid not in self.workers or self.workers[aid].done():
                self.workers[aid] = asyncio.create_task(self.account_loop(aid))

    async def account_loop(self, acc_id):
        client, next_run, errs, cached_peers, rot, post_cache = None, {}, 0, set(), {}, {}
        async def drop():
            nonlocal client, cached_peers, post_cache
            cached_peers = set(); post_cache = {}
            self.live_clients.pop(acc_id, None)
            if client is not None:
                try: await asyncio.wait_for(client.disconnect(), timeout=8.0)
                except Exception: pass
                client = None; gc.collect()
        try:
            while True:
                acc = next((a for a in self.cfg["accounts"] if a["id"] == acc_id), None)
                tasks = [t for t in self.cfg["tasks"] if t["account_id"] == acc_id and t.get("enabled")]
                if not acc or not tasks: break
                now = time.monotonic()
                due = [t for t in tasks if now >= next_run.get(t["id"], 0)]
                if not due: await asyncio.sleep(0.15); continue
                if client is None or not (callable(getattr(client, "is_connected", None)) and client.is_connected()):
                    await drop()
                    try:
                        log.info("[%s] در حال اتصال به سروش‌پلاس...", acc["name"])
                        client = SoroushClient(StringSession(acc["session"].strip()))
                        await asyncio.wait_for(client.connect(), timeout=REQ_TIMEOUT)
                        if not await asyncio.wait_for(client.is_user_authorized(), timeout=REQ_TIMEOUT):
                            for t in due: self.task_stats.setdefault(t["id"], {})["last_error"] = "سشن نامعتبر!"
                            log.error("[%s] سشن نامعتبر یا منقضی!", acc["name"])
                            await drop(); await asyncio.sleep(20); continue
                        try: await asyncio.wait_for(client.get_dialogs(limit=300), timeout=REQ_TIMEOUT)
                        except Exception: pass
                        self.live_clients[acc_id] = client
                        log.info("[%s] اتصال برقرار شد.", acc["name"])
                    except Exception as e:
                        for t in due: self.task_stats.setdefault(t["id"], {})["last_error"] = str(e)
                        self.total_errors += 1; log.error("[%s] خطا: %s", acc["name"], e)
                        await drop(); await asyncio.sleep(5); continue
                chats = {c["id"]: c["target"] for c in self.cfg["chats"]}
                for t in due:
                    tid = t["id"]; st = self.task_stats.setdefault(tid, {"sent": 0, "last_error": "None"})
                    targets_raw = [c["target"] for c in self.cfg["chats"]] if t["chat_id"] == "ALL" else ([chats[t["chat_id"]]] if t["chat_id"] in chats else [])
                    if not targets_raw: st["last_error"] = "چت یافت نشد"; next_run[tid] = time.monotonic() + 10; continue
                    idx = rot.get(tid, 0); target = parse_target(targets_raw[idx % len(targets_raw)])
                    if target not in cached_peers:
                        try: await asyncio.wait_for(client.get_input_entity(target), timeout=10.0)
                        except Exception: pass
                        cached_peers.add(target)
                    try:
                        if t["mode"] == "forward":
                            links = [ln.strip() for ln in t["content"].splitlines() if ln.strip()]
                            item = (random.choice(links) if t.get("random") else links[idx % len(links)]) if links else t["content"]
                            parsed = parse_post_link(item)
                            if not parsed: st["last_error"] = "لینک نامعتبر"; next_run[tid] = time.monotonic() + 15; continue
                            src, mid = parsed
                            if src not in cached_peers:
                                try: await asyncio.wait_for(client.get_input_entity(src), timeout=10.0)
                                except Exception: pass
                                cached_peers.add(src)
                            await send_channel_post(client, target, src, mid, post_cache)
                        elif t["mode"] == "spam":
                            lines = [ln.strip() for ln in t["content"].splitlines() if ln.strip()]
                            item = (random.choice(lines) if t.get("random") else lines[idx % len(lines)]) if lines else t["content"]
                            parsed = parse_post_link(item)
                            if parsed:
                                src, mid = parsed
                                if src not in cached_peers:
                                    try: await asyncio.wait_for(client.get_input_entity(src), timeout=10.0)
                                    except Exception: pass
                                    cached_peers.add(src)
                                await send_channel_post(client, target, src, mid, post_cache)
                            else: await asyncio.wait_for(client.send_message(target, item), timeout=REQ_TIMEOUT)
                        else: await asyncio.wait_for(client.send_message(target, t["content"]), timeout=REQ_TIMEOUT)
                        rot[tid] = idx + 1; st["sent"] = st.get("sent", 0) + 1; st["last_error"] = "None"
                        self.total_sent += 1; errs = 0; base = max(float(t.get("interval", 3)), 0.2)
                        next_run[tid] = time.monotonic() + (base * random.uniform(0.85, 1.3) if t.get("random") else base)
                        log.info("[%s] ارسال #%d -> %s", acc["name"], self.total_sent, target)
                    except Exception as e:
                        self.total_errors += 1; st["last_error"] = str(e); errs += 1; rot[tid] = idx + 1
                        fw = extract_flood_wait(e)
                        if fw:
                            log.warning("[%s] FloodWait: %ds", acc["name"], fw + 2)
                            for x in tasks: next_run[x["id"]] = time.monotonic() + fw + 2
                            break
                        log.error("[%s] خطا: %s", acc["name"], e); next_run[tid] = time.monotonic() + 5
                        if errs >= 3 or isinstance(e, (asyncio.TimeoutError, ConnectionError, OSError)):
                            await drop(); errs = 0; break
                if self.total_sent % 500 == 0 and self.total_sent > 0: gc.collect()
                await asyncio.sleep(0.15)
        except asyncio.CancelledError: pass
        finally: await drop()

ENGINE = Engine()

def is_authed(req):
    tok = req.cookies.get("mp_auth", "")
    return bool(tok) and hmac.compare_digest(tok.encode("utf-8"), AUTH_TOKEN.encode("utf-8"))

@web.middleware
async def auth_mw(req, handler):
    if req.path in ("/health", "/login", "/manifest.json", "/icon.svg"): return await handler(req)
    if not is_authed(req):
        if req.path.startswith("/api/"): return web.json_response({"error": "unauthorized"}, status=401)
        raise web.HTTPFound("/login")
    return await handler(req)

async def handle_health(_req): return web.json_response({"status": "alive", "sent": ENGINE.total_sent, "errors": ENGINE.total_errors})
async def handle_manifest(_req): return web.json_response({"name": "مهران پنل", "short_name": "مهران پنل", "start_url": "/", "display": "standalone", "background_color": "#090d16", "theme_color": "#090d16", "icons": [{"src": "/icon.svg", "sizes": "any", "type": "image/svg+xml"}]})
async def handle_icon(_req): return web.Response(text='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" rx="22" fill="#0284c7"/><text x="50" y="66" font-size="52" text-anchor="middle" fill="#fff">M</text></svg>', content_type="image/svg+xml")

async def handle_login(req):
    if req.method == "GET": return web.Response(text=LOGIN_HTML.replace("__ERR__", ""), content_type="text/html")
    form = urllib.parse.parse_qs(await req.text(), keep_blank_values=True)
    pwd = (form.get("password") or [""])[0]
    if hmac.compare_digest(pwd.encode("utf-8"), PANEL_PASS.encode("utf-8")):
        r = web.HTTPFound("/")
        r.set_cookie("mp_auth", AUTH_TOKEN, httponly=True, max_age=86400 * 30, samesite="Lax")
        return r
    return web.Response(text=LOGIN_HTML.replace("__ERR__", '<div class="err">رمز اشتباه است!</div>'), content_type="text/html")

async def handle_logout(_req): r = web.HTTPFound("/login"); r.del_cookie("mp_auth"); return r
async def handle_home(_req): return web.Response(text=PANEL_HTML, content_type="text/html")
async def api_state(_req): return web.json_response({"config": ENGINE.cfg, "status": {"total_sent": ENGINE.total_sent, "total_errors": ENGINE.total_errors, "tasks": ENGINE.task_stats, "logs": list(LIVE_LOGS)}})

async def _drop_pending(lid):
    e = PENDING_LOGINS.pop(lid, None)
    if not e: return
    if e.get("task") and not e["task"].done(): e["task"].cancel()
    try: await e["client"].disconnect()
    except Exception: pass

async def api_phone_send(req):
    now = time.time()
    for k in [k for k, v in list(PENDING_LOGINS.items()) if now - v["ts"] > 240]: await _drop_pending(k)
    d = await req.json(); phone = norm_phone(d.get("phone", ""))
    loop = asyncio.get_running_loop(); c = SoroushClient(StringSession()); lid = uuid.uuid4().hex[:10]
    entry = {"client": c, "phone": phone, "name": d.get("name", "").strip(), "stage": "init", "code_fut": None, "pw_fut": None, "ts": now}
    async def code_cb():
        f = loop.create_future(); entry["code_fut"] = f; entry["stage"] = "need_code"
        return await asyncio.wait_for(f, timeout=240)
    async def pw_cb():
        f = loop.create_future(); entry["pw_fut"] = f; entry["stage"] = "need_pw"
        return await asyncio.wait_for(f, timeout=240)
    entry["task"] = asyncio.create_task(c.start(phone=phone, code_callback=code_cb, password=pw_cb))
    PENDING_LOGINS[lid] = entry
    for _ in range(100):
        await asyncio.sleep(0.2)
        if entry["stage"] == "need_code": return web.json_response({"ok": True, "login_id": lid})
        if entry["task"].done():
            err = str(entry["task"].exception() or "ورود ناموفق"); await _drop_pending(lid)
            return web.json_response({"ok": False, "error": err})
    await _drop_pending(lid); return web.json_response({"ok": False, "error": "تایم‌اوت در ارسال کد"})

async def api_phone_verify(req):
    d = await req.json(); lid = d.get("login_id", ""); entry = PENDING_LOGINS.get(lid)
    if not entry: return web.json_response({"ok": False, "error": "نشست منقضی شد؛ دوباره کد بگیرید."})
    c, code, pw = entry["client"], (d.get("code") or "").strip(), d.get("password") or ""
    old_cf, old_pf = entry.get("code_fut"), entry.get("pw_fut")
    if entry["stage"] == "need_code" and old_cf and not old_cf.done():
        if not code: return web.json_response({"ok": False, "error": "کد تایید را وارد کنید."})
        old_cf.set_result(code)
    elif entry["stage"] == "need_pw" and old_pf and not old_pf.done():
        if not pw: return web.json_response({"ok": False, "error": "رمز دو مرحله‌ای را وارد کنید."})
        old_pf.set_result(pw)
    for _ in range(100):
        await asyncio.sleep(0.2)
        if entry["task"].done():
            exc = entry["task"].exception()
            if exc: await _drop_pending(lid); return web.json_response({"ok": False, "error": str(exc)})
            break
        if entry["stage"] == "need_pw" and entry.get("pw_fut") and not entry["pw_fut"].done():
            if pw: entry["pw_fut"].set_result(pw)
            else: return web.json_response({"ok": False, "error": "اکانت رمز دو مرحله‌ای دارد؛ رمز را وارد و دوباره تایید بزنید."})
        if old_cf and entry.get("code_fut") is not old_cf and entry["stage"] == "need_code":
            return web.json_response({"ok": False, "error": "کد اشتباه بود! کد صحیح را دوباره وارد کنید."})
    if not entry["task"].done(): return web.json_response({"ok": False, "error": "تایم‌اوت در تایید"})
    try:
        me = await asyncio.wait_for(c.get_me(), timeout=15)
        sess = StringSession.save(c.session) or c.session.save()
        name = entry["name"] or getattr(me, "first_name", "") or entry["phone"]
        await _drop_pending(lid); await asyncio.sleep(0.5)
        tc = SoroushClient(StringSession(sess.strip()))
        await asyncio.wait_for(tc.connect(), timeout=20)
        ok = await asyncio.wait_for(tc.is_user_authorized(), timeout=20)
        await tc.disconnect()
        if not ok: return web.json_response({"ok": False, "error": "سرور سروش سشن جدید را تایید نکرد (از get_session.py روی گوشی سشن بگیرید و دستی وارد کنید)."})
        ENGINE.cfg["accounts"].append({"id": uuid.uuid4().hex[:8], "name": name, "session": sess.strip()})
        ENGINE.sync(); return web.json_response({"ok": True, "name": name})
    except Exception as e:
        await _drop_pending(lid); return web.json_response({"ok": False, "error": str(e)})

async def api_acc_dialogs(req):
    d = await req.json(); aid = d.get("account_id", "")
    acc = next((a for a in ENGINE.cfg["accounts"] if a["id"] == aid), None)
    if not acc: return web.json_response({"ok": False, "error": "اکانت یافت نشد"})
    live = ENGINE.live_clients.get(aid); temp = None
    try:
        if live and callable(getattr(live, "is_connected", None)) and live.is_connected(): c = live
        else:
            temp = SoroushClient(StringSession(acc["session"].strip()))
            await asyncio.wait_for(temp.connect(), timeout=25)
            if not await asyncio.wait_for(temp.is_user_authorized(), timeout=20): return web.json_response({"ok": False, "error": "سشن نامعتبر است!"})
            c = temp
        dlgs = await asyncio.wait_for(c.get_dialogs(limit=250), timeout=25)
        out = [{"id": str(x.id), "name": (x.name or "بدون نام").replace("\n", " "), "kind": "گروه" if x.is_group else ("کانال" if x.is_channel else "شخصی"), "order": 0 if x.is_group else (1 if x.is_channel else 2)} for x in dlgs]
        out.sort(key=lambda i: i["order"]); return web.json_response({"ok": True, "dialogs": out})
    except Exception as e: return web.json_response({"ok": False, "error": str(e)})
    finally:
        if temp:
            try: await temp.disconnect()
            except Exception: pass

async def api_chats_bulk(req):
    d = await req.json(); existing = {str(c["target"]).strip() for c in ENGINE.cfg["chats"]}; added = 0
    for item in d.get("chats", []):
        tgt = str(item.get("target", "")).strip()
        if tgt and tgt not in existing:
            ENGINE.cfg["chats"].append({"id": uuid.uuid4().hex[:8], "name": item.get("name", tgt), "target": tgt}); existing.add(tgt); added += 1
    ENGINE.sync(); return web.json_response({"ok": True, "added": added})

async def api_acc_add(req): d = await req.json(); ENGINE.cfg["accounts"].append({"id": uuid.uuid4().hex[:8], "name": d["name"], "session": d["session"]}); ENGINE.sync(); return web.json_response({"ok": True})
async def api_acc_del(req):
    d = await req.json(); ENGINE.cfg["accounts"] = [a for a in ENGINE.cfg["accounts"] if a["id"] != d["id"]]
    ENGINE.cfg["tasks"] = [t for t in ENGINE.cfg["tasks"] if t["account_id"] != d["id"]]; ENGINE.sync(); return web.json_response({"ok": True})
async def api_chat_add(req): d = await req.json(); ENGINE.cfg["chats"].append({"id": uuid.uuid4().hex[:8], "name": d["name"], "target": d["target"]}); ENGINE.sync(); return web.json_response({"ok": True})
async def api_chat_del(req):
    d = await req.json(); ENGINE.cfg["chats"] = [c for c in ENGINE.cfg["chats"] if c["id"] != d["id"]]
    ENGINE.cfg["tasks"] = [t for t in ENGINE.cfg["tasks"] if t["chat_id"] != d["id"]]; ENGINE.sync(); return web.json_response({"ok": True})

async def api_task_add(req):
    d = await req.json(); cids = d.get("chat_ids") or ([d["chat_id"]] if d.get("chat_id") else [])
    iv, rnd = float(d.get("interval", 3)), bool(d.get("random", False))
    for cid in cids:
        if d.get("send_text") and d.get("text_content"):
            ENGINE.cfg["tasks"].append({"id": uuid.uuid4().hex[:8], "account_id": d["account_id"], "chat_id": cid, "mode": "spam" if d.get("split_text") else "text", "content": d["text_content"], "interval": iv, "random": rnd, "enabled": True})
        if d.get("send_forward") and d.get("forward_content"):
            ENGINE.cfg["tasks"].append({"id": uuid.uuid4().hex[:8], "account_id": d["account_id"], "chat_id": cid, "mode": "forward", "content": d["forward_content"], "interval": iv, "random": rnd, "enabled": True})
    ENGINE.sync(); return web.json_response({"ok": True})

async def api_task_toggle(req):
    d = await req.json()
    for t in ENGINE.cfg["tasks"]:
        if t["id"] == d["id"]: t["enabled"] = not t.get("enabled", False)
    ENGINE.sync(); return web.json_response({"ok": True})
async def api_task_del(req): d = await req.json(); ENGINE.cfg["tasks"] = [t for t in ENGINE.cfg["tasks"] if t["id"] != d["id"]]; ENGINE.sync(); return web.json_response({"ok": True})
async def api_task_all(req):
    d = await req.json()
    for t in ENGINE.cfg["tasks"]: t["enabled"] = bool(d.get("enabled"))
    ENGINE.sync(); return web.json_response({"ok": True})

def _bundle_files():
    out = {}
    for fn in ("main.py", "ui.py", "deployers.py", "requirements.txt", "Procfile"):
        if os.path.exists(fn):
            with open(fn, "r", encoding="utf-8") as f: out[fn] = f.read()
    out["panel_config.json"] = json.dumps(ENGINE.cfg, ensure_ascii=False, indent=2)
    return out

async def api_ssh(req): d = await req.json(); return web.json_response(await ssh_install(d["host"], d.get("port", 22), d["user"], d["password"], PANEL_PASS, _bundle_files()))
async def api_ftp(req): d = await req.json(); return web.json_response(await ftp_upload(d["host"], d.get("port", 21), d["user"], d["password"], d.get("remote_dir", ""), _bundle_files()))
async def api_pipeline(req): d = await req.json(); return web.json_response(await deploy_full_pipeline(d["gh_token"], d["repo"], d.get("rw_token", ""), d.get("project_id", ""), d.get("cron_key", ""), PANEL_PASS, json.dumps(ENGINE.cfg, ensure_ascii=False), _bundle_files()))

async def api_railway(req):
    d = await req.json(); tok, act = d.get("token", ""), d.get("action")
    if act == "list": return web.json_response(await railway_gql(tok, "query { projects { edges { node { id name environments { edges { node { id name } } } services { edges { node { id name } } } } } } }"))
    if act == "sync": return web.json_response(await railway_gql(tok, "mutation($input: VariableUpsertInput!) { variableUpsert(input: $input) }", {"input": {"projectId": d["projectId"], "environmentId": d["environmentId"], "serviceId": d["serviceId"], "name": "PANEL_CONFIG_JSON", "value": json.dumps(ENGINE.cfg, ensure_ascii=False)}}))
    if act == "redeploy": return web.json_response(await railway_gql(tok, "mutation($environmentId: String!, $serviceId: String!) { serviceInstanceRedeploy(environmentId: $environmentId, serviceId: $serviceId) }", {"environmentId": d["environmentId"], "serviceId": d["serviceId"]}))
    return web.json_response({"ok": False, "error": "نامعتبر"})

async def api_backup(_req): return web.Response(text=json.dumps(ENGINE.cfg, ensure_ascii=False, indent=2), headers={"Content-Disposition": 'attachment; filename="panel_config.json"'}, content_type="application/json")
async def api_import(req):
    d = await req.json()
    if all(k in d for k in ("accounts", "chats", "tasks")): ENGINE.cfg = d; ENGINE.sync(); return web.json_response({"ok": True})
    return web.json_response({"error": "invalid"}, status=400)

async def on_startup(_app): ENGINE.sync()
async def on_cleanup(_app):
    for w in ENGINE.workers.values(): w.cancel()

app = web.Application(middlewares=[auth_mw])
app.on_startup.append(on_startup); app.on_cleanup.append(on_cleanup)
app.router.add_get("/health", handle_health); app.router.add_get("/manifest.json", handle_manifest); app.router.add_get("/icon.svg", handle_icon)
app.router.add_route("*", "/login", handle_login); app.router.add_get("/logout", handle_logout); app.router.add_get("/", handle_home)
app.router.add_get("/api/state", api_state)
app.router.add_post("/api/login_phone/send", api_phone_send); app.router.add_post("/api/login_phone/verify", api_phone_verify)
app.router.add_post("/api/account/dialogs", api_acc_dialogs); app.router.add_post("/api/chats/bulk_add", api_chats_bulk)
app.router.add_post("/api/account/add", api_acc_add); app.router.add_post("/api/account/del", api_acc_del)
app.router.add_post("/api/chat/add", api_chat_add); app.router.add_post("/api/chat/del", api_chat_del)
app.router.add_post("/api/task/add", api_task_add); app.router.add_post("/api/task/toggle", api_task_toggle); app.router.add_post("/api/task/del", api_task_del); app.router.add_post("/api/task/all", api_task_all)
app.router.add_post("/api/ssh/install", api_ssh); app.router.add_post("/api/ftp/upload", api_ftp); app.router.add_post("/api/pipeline", api_pipeline); app.router.add_post("/api/railway", api_railway)
app.router.add_get("/api/backup", api_backup); app.router.add_post("/api/import", api_import)

if __name__ == "__main__":
    web.run_app(app, host=HOST, port=PORT)
