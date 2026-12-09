import asyncio, base64, ftplib, io, json
import aiohttp
try:
    import paramiko
except ImportError:
    paramiko = None

RAILWAY_GQL = "https://backboard.railway.com/graphql/v2"

def _ssh_install_sync(host, port, user, password, panel_pass, files_dict):
    if paramiko is None:
        return {"ok": False, "log": "کتابخانه paramiko نصب نیست! به requirements.txt اضافه کنید."}
    logs, ssh = [], paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        ssh.connect(host, port=int(port), username=user, password=password, timeout=15)
        logs.append("✅ اتصال SSH برقرار شد.")
        pre = "" if user.strip() == "root" else f"echo {json.dumps(password)} | sudo -S "
        setup_cmd = (
            f"{pre}mkdir -p /opt/mehran_panel && {pre}chown -R {user}:{user} /opt/mehran_panel && "
            f"(python3 -m venv /opt/mehran_panel/venv || ({pre}apt-get update -y && {pre}apt-get install -y python3 python3-pip python3-venv && python3 -m venv /opt/mehran_panel/venv))"
        )
        _, out, err = ssh.exec_command(setup_cmd, timeout=180)
        if out.channel.recv_exit_status() != 0:
            return {"ok": False, "log": "خطا در آماده‌سازی پایتون:\n" + err.read().decode(errors="ignore")}
        sftp = ssh.open_sftp()
        for fname, content in files_dict.items():
            with sftp.open(f"/opt/mehran_panel/{fname}", "w") as f: f.write(content)
        sftp.close()
        logs.append("✅ فایل‌های مهران پنل آپلود شدند.")
        _, out2, err2 = ssh.exec_command("/opt/mehran_panel/venv/bin/pip install -q splusthon aiohttp paramiko", timeout=180)
        if out2.channel.recv_exit_status() != 0:
            return {"ok": False, "log": "خطا در نصب پکیج‌ها:\n" + err2.read().decode(errors="ignore")}
        svc = (
            "[Unit]\nDescription=Mehran Panel\nAfter=network.target\n[Service]\nWorkingDirectory=/opt/mehran_panel\n"
            f"Environment=PANEL_PASS={panel_pass}\nEnvironment=PORT=8080\nExecStart=/opt/mehran_panel/venv/bin/python /opt/mehran_panel/main.py\n"
            "Restart=always\nRestartSec=5\n[Install]\nWantedBy=multi-user.target\n"
        )
        sftp = ssh.open_sftp()
        with sftp.open("/tmp/mehran-panel.service", "w") as f: f.write(svc)
        sftp.close()
        _, out3, err3 = ssh.exec_command(f"{pre}mv /tmp/mehran-panel.service /etc/systemd/system/mehran-panel.service && {pre}systemctl daemon-reload && {pre}systemctl enable --now mehran-panel && {pre}systemctl restart mehran-panel", timeout=30)
        if out3.channel.recv_exit_status() != 0:
            return {"ok": False, "log": "خطا در سرویس:\n" + err3.read().decode(errors="ignore")}
        logs.append(f"🚀 نصب کامل شد! آدرس پنل جدید: http://{host}:8080")
        return {"ok": True, "log": "\n".join(logs)}
    except Exception as e:
        return {"ok": False, "log": f"❌ خطای SSH: {e}"}
    finally:
        ssh.close()

async def ssh_install(host, port, user, password, panel_pass, files_dict):
    return await asyncio.to_thread(_ssh_install_sync, host, port, user, password, panel_pass, files_dict)

def _ftp_upload_sync(host, port, user, password, remote_dir, files_dict):
    try:
        ftp = ftplib.FTP()
        ftp.connect(host, int(port), timeout=15)
        ftp.login(user, password)
        if remote_dir and remote_dir.strip(): ftp.cwd(remote_dir.strip())
        for fname, content in files_dict.items():
            ftp.storbinary(f"STOR {fname}", io.BytesIO(content.encode("utf-8")))
        ftp.quit()
        return {"ok": True, "log": "✅ تمام فایل‌ها روی هاست نیترو/سی‌پنل آپلود شدند!\nدر Terminal یا Setup Python App دستور زیر را بزنید:\npip install -r requirements.txt && nohup python3 main.py &"}
    except Exception as e:
        return {"ok": False, "log": f"❌ خطای FTP: {e}"}

async def ftp_upload(host, port, user, password, remote_dir, files_dict):
    return await asyncio.to_thread(_ftp_upload_sync, host, port, user, password, remote_dir, files_dict)

async def github_create_and_push(token, repo_name, private, files_dict):
    headers = {"Authorization": f"Bearer {token.strip()}", "Accept": "application/vnd.github+json", "User-Agent": "MehranPanel"}
    async with aiohttp.ClientSession() as s:
        async with s.get("https://api.github.com/user", headers=headers, timeout=20) as r:
            u = await r.json()
            if r.status != 200: return {"ok": False, "error": u.get("message", "توکن گیت‌هاب نامعتبر است")}
            owner = u["login"]
        async with s.post("https://api.github.com/user/repos", headers=headers, json={"name": repo_name.strip(), "private": bool(private)}, timeout=20) as r:
            res = await r.json()
            if r.status not in (201, 422): return {"ok": False, "error": res.get("message", "خطا در ساخت مخزن")}
        for fname, content in files_dict.items():
            url = f"https://api.github.com/repos/{owner}/{repo_name.strip()}/contents/{fname}"
            sha = None
            async with s.get(url, headers=headers, timeout=15) as gr:
                if gr.status == 200: sha = (await gr.json()).get("sha")
            payload = {"message": f"add {fname}", "content": base64.b64encode(content.encode("utf-8")).decode("ascii")}
            if sha: payload["sha"] = sha
            async with s.put(url, headers=headers, json=payload, timeout=20) as pr:
                if pr.status not in (200, 201): return {"ok": False, "error": f"خطا در {fname}: {(await pr.json()).get('message')}"}
        return {"ok": True, "repo": f"{owner}/{repo_name.strip()}", "url": f"https://github.com/{owner}/{repo_name.strip()}"}

async def railway_gql(token, query, variables=None):
    headers = {"Authorization": f"Bearer {token.strip()}", "Content-Type": "application/json"}
    async with aiohttp.ClientSession() as s:
        async with s.post(RAILWAY_GQL, headers=headers, json={"query": query, "variables": variables or {}}, timeout=20) as r:
            data = await r.json()
            if data.get("errors"): return {"ok": False, "error": data["errors"][0].get("message", "خطای Railway")}
            return {"ok": True, "data": data.get("data")}

async def deploy_full_pipeline(gh_token, repo_name, rw_token, project_id, cron_key, panel_pass, cfg_json, files_dict):
    steps = []
    gh = await github_create_and_push(gh_token, repo_name, True, files_dict)
    if not gh["ok"]: return {"ok": False, "log": "❌ گیت‌هاب: " + gh["error"]}
    steps.append(f"✅ ۱. مخزن گیت‌هاب ساخته و آپلود شد: {gh['repo']}")
    if not rw_token.strip():
        return {"ok": True, "log": "\n".join(steps)}
    pid = project_id.strip()
    if not pid:
        pr = await railway_gql(rw_token, "mutation($input: ProjectCreateInput!){ projectCreate(input:$input){ id environments{ edges{ node{ id name } } } } }", {"input": {"name": repo_name.strip()}})
        if not pr["ok"]: return {"ok": False, "log": "\n".join(steps) + "\n❌ ریل‌وی (ساخت پروژه): " + pr["error"]}
        proj = pr["data"]["projectCreate"]
        pid = proj["id"]
        env_id = proj["environments"]["edges"][0]["node"]["id"]
        steps.append(f"✅ ۲. پروژه جدید در Railway ساخته شد: {pid}")
    else:
        qr = await railway_gql(rw_token, "query($id:String!){ project(id:$id){ environments{ edges{ node{ id name } } } } }", {"id": pid})
        if not qr["ok"]: return {"ok": False, "log": "\n".join(steps) + "\n❌ خواندن پروژه ریل‌وی: " + qr["error"]}
        env_id = qr["data"]["project"]["environments"]["edges"][0]["node"]["id"]
    sr = await railway_gql(rw_token, "mutation($input:ServiceCreateInput!){ serviceCreate(input:$input){ id } }", {"input": {"projectId": pid, "name": repo_name.strip(), "source": {"repo": gh["repo"]}}})
    if not sr["ok"]: return {"ok": False, "log": "\n".join(steps) + "\n❌ ساخت سرویس ریل‌وی: " + sr["error"]}
    sid = sr["data"]["serviceCreate"]["id"]
    steps.append(f"✅ ۳. سرویس ریل‌وی به گیت‌هاب وصل شد: {sid}")
    for k, val in (("PANEL_PASS", panel_pass), ("PANEL_CONFIG_JSON", cfg_json)):
        await railway_gql(rw_token, "mutation($input:VariableUpsertInput!){ variableUpsert(input:$input) }", {"input": {"projectId": pid, "environmentId": env_id, "serviceId": sid, "name": k, "value": val}})
    steps.append("✅ ۴. رمز پنل و تنظیمات اکانت‌ها روی ریل‌وی ذخیره شدند.")
    dr = await railway_gql(rw_token, "mutation($input:ServiceDomainCreateInput!){ serviceDomainCreate(input:$input){ domain } }", {"input": {"serviceId": sid, "environmentId": env_id}})
    if dr["ok"] and dr["data"].get("serviceDomainCreate"):
        dom = dr["data"]["serviceDomainCreate"]["domain"]
        steps.append(f"🌐 ۵. دامنه آماده شد: https://{dom}")
        if cron_key.strip():
            job = {"job": {"title": repo_name.strip(), "url": f"https://{dom}/health", "enabled": True, "saveResponses": False, "schedule": {"timezone": "UTC", "expiresAt": 0, "hours": [-1], "minutes": [0,5,10,15,20,25,30,35,40,45,50,55], "mdays": [-1], "months": [-1], "wdays": [-1]}}}
            async with aiohttp.ClientSession() as s:
                async with s.put("https://api.cron-job.org/jobs", headers={"Authorization": f"Bearer {cron_key.strip()}", "Content-Type": "application/json"}, json=job, timeout=20) as cr:
                    steps.append("✅ ۶. کرون‌جاب ۵ دقیقه‌ای خودکار ثبت شد!" if cr.status in (200, 201) else f"⚠️ کرون‌جاب خطا داد ({cr.status})")
    return {"ok": True, "log": "\n".join(steps)}
