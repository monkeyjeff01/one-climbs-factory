"""Fábrica Habla Dios: deja programadas en Facebook (planificador nativo) las imágenes y videos
de los próximos días. Facebook publica solo, aunque GitHub falle después.

  python habla/schedule.py --check     -> imprime run=true/false (para el despertador)
  python habla/schedule.py             -> programa lo que falte
  python habla/schedule.py --test      -> solo verifica la conexión con la página

Secretos: FB_USER_TOKEN (token de usuario de larga duración), TELEGRAM_BOT_TOKEN.
"""
import datetime as dt
import json, mimetypes, os, subprocess, sys, uuid, urllib.parse, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "factory"))
CFG = json.load(open(os.path.join(HERE, "config.json"), encoding="utf-8"))
STATE_F = os.path.join(ROOT, "state", "habla.json")
ENC_F = os.path.join(ROOT, "state", "habla_page.enc")
QUEUE_F = os.path.join(HERE, "queue", "images.json")
PREG_F = os.path.join(HERE, "queue", "preguntas.json")  # preguntas bíblicas, turnos propios (slots_rd.pregunta)
GRAPH = "https://graph.facebook.com/" + CFG.get("graph_version", "v27.0")
RD = dt.timezone(dt.timedelta(hours=-4))  # República Dominicana, sin horario de verano


def now():
    return dt.datetime.now(dt.timezone.utc)


def load_state():
    if os.path.exists(STATE_F):
        return json.load(open(STATE_F, encoding="utf-8"))
    return {"scheduled": {}, "images_used": [], "next_video": 0, "last_run": None}


def save_state(s):
    json.dump(s, open(STATE_F, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


# ---------- Facebook ----------
def http(method, url, fields=None, files=None, timeout=600):
    data, headers = None, {}
    if files:
        b = uuid.uuid4().hex
        parts = []
        for k, v in (fields or {}).items():
            parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
        for k, path in files.items():
            ct = mimetypes.guess_type(path)[0] or "application/octet-stream"
            parts.append(f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{os.path.basename(path)}"\r\n'
                         f'Content-Type: {ct}\r\n\r\n'.encode() + open(path, "rb").read() + b"\r\n")
        parts.append(f"--{b}--\r\n".encode())
        data, headers = b"".join(parts), {"Content-Type": f"multipart/form-data; boundary={b}"}
    elif fields is not None:
        data = urllib.parse.urlencode(fields).encode()
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        raise RuntimeError(f"Facebook {e.code}: {body[:400]}") from None


def _openssl(args, data, key):
    env = dict(os.environ, HABLA_K=key)
    r = subprocess.run(["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-iter", "200000", "-a", "-A",
                        *args, "-pass", "env:HABLA_K"], input=data, capture_output=True, env=env)
    if r.returncode:
        raise RuntimeError("openssl falló")
    return r.stdout


def page_token():
    """Token de la página. El que sale de un token de usuario de larga duración no vence; se guarda
    cifrado (con el secreto como llave) para seguir funcionando cuando el token de usuario venza."""
    ut = os.environ.get("FB_USER_TOKEN", "").strip()
    if not ut:
        raise RuntimeError("Falta el secreto FB_USER_TOKEN en GitHub.")
    pid = CFG["page_id"]
    try:
        r = http("GET", f"{GRAPH}/{pid}?fields=access_token,name&access_token={urllib.parse.quote(ut)}")
        pt = r["access_token"]
        enc = _openssl([], pt.encode(), ut).decode()
        if not os.path.exists(ENC_F) or open(ENC_F).read().strip() != enc:
            # cifrado con sal aleatoria: solo se reescribe si no existe o no descifra
            try:
                old = _openssl(["-d"], open(ENC_F).read().strip().encode(), ut).decode() if os.path.exists(ENC_F) else ""
            except RuntimeError:
                old = ""
            if old != pt:
                open(ENC_F, "w").write(enc)
        return pt
    except RuntimeError as e:
        if not os.path.exists(ENC_F):
            raise
        print("Token de usuario no sirvió, uso el guardado:", str(e)[:120])
        return _openssl(["-d"], open(ENC_F).read().strip().encode(), ut).decode()


# ---------- plan ----------
def slots(start, end):
    """Turnos (en hora RD) entre start y end, de los dos tipos."""
    out = []
    d = start.astimezone(RD).date()
    while True:
        for kind in ("image", "video", "pregunta"):
            for hm in CFG["slots_rd"].get(kind, []):
                h, m = map(int, hm.split(":"))
                t = dt.datetime(d.year, d.month, d.day, h, m, tzinfo=RD)
                if start <= t <= end:
                    out.append((t, kind))
        d += dt.timedelta(days=1)
        if dt.datetime(d.year, d.month, d.day, tzinfo=RD) > end:
            break
    return sorted(out)


def key(t, kind):
    return t.astimezone(RD).strftime("%Y-%m-%d %H:%M") + " " + kind


def queue(f=QUEUE_F):
    return json.load(open(f, encoding="utf-8")) if os.path.exists(f) else []


def pending(state):
    start, end = now() + dt.timedelta(minutes=25), now() + dt.timedelta(days=CFG["days_ahead"])
    return [(t, k) for t, k in slots(start, end) if key(t, k) not in state["scheduled"]]


def check():
    s = load_state()
    todo = pending(s)
    free_imgs = [q for q in queue() if q["file"] not in s["images_used"]]
    free_preg = [q for q in queue(PREG_F) if q["file"] not in s["images_used"]]
    need_img = (any(k == "image" for _, k in todo) and free_imgs) or (any(k == "pregunta" for _, k in todo) and free_preg)
    last = dt.datetime.fromisoformat(s["last_run"]) if s.get("last_run") else None
    stale = last is None or now() - last > dt.timedelta(hours=CFG.get("min_hours_between_runs", 20))
    need_vid = any(k == "video" for _, k in todo)
    print("run=" + ("true" if (need_img or (need_vid and stale)) else "false"))


def caption_video(m):
    text = " ".join(l[0] for l in m["lines"]).replace("... ...", " ").replace("...", "…")
    cta = CFG["video_ctas"][hash(text) % len(CFG["video_ctas"])]
    follow = CFG.get("follow_line")
    return f"{text}\n\n{cta}" + (f"\n{follow}" if follow else "") + "\n\n" + " ".join(CFG["hashtags"])


def run(test=False):
    import notify
    pt = page_token()
    pid = CFG["page_id"]
    info = http("GET", f"{GRAPH}/{pid}?fields=name&access_token={urllib.parse.quote(pt)}")
    print("Página:", info.get("name"))
    if test:
        return
    s = load_state()
    todo = pending(s)
    q = [x for x in queue() if x["file"] not in s["images_used"]]
    qp = [x for x in queue(PREG_F) if x["file"] not in s["images_used"]]
    done, errors, vids = [], [], 0
    for t, kind in todo:
        ts = int(t.timestamp())
        try:
            if kind in ("image", "pregunta"):
                src = q if kind == "image" else qp
                if not src:
                    continue
                item = src.pop(0)
                path = os.path.join(HERE, "queue", "images", item["file"])
                r = http("POST", f"{GRAPH}/{pid}/photos",
                         {"caption": item["caption"], "published": "false", "scheduled_publish_time": str(ts),
                          "access_token": pt}, {"source": path})
                s["images_used"].append(item["file"])
                s["scheduled"][key(t, kind)] = {"id": r.get("id") or r.get("post_id"), "file": item["file"]}
                done.append(f"🖼 {t.astimezone(RD):%a %d %I:%M %p} · {item['file']}")
            else:
                if vids >= CFG["max_videos_per_run"]:
                    continue
                import text_reel
                idx = s["next_video"]
                os.makedirs(os.path.join(ROOT, "out", "habla"), exist_ok=True)
                out = os.path.join(ROOT, "out", "habla", f"video_{idx}.mp4")
                text_reel.render(idx, out)
                m = json.load(open(os.path.join(HERE, "mensajes_video.json"), encoding="utf-8"))[idx]
                title = m["lines"][0][0].rstrip(".…")
                r = http("POST", f"{GRAPH}/{pid}/videos",
                         {"title": title[:90], "description": caption_video(m), "published": "false",
                          "scheduled_publish_time": str(ts), "access_token": pt}, {"source": out}, timeout=1800)
                s["next_video"] = idx + 1
                vids += 1
                s["scheduled"][key(t, kind)] = {"id": r.get("id"), "video": idx}
                done.append(f"🎬 {t.astimezone(RD):%a %d %I:%M %p} · {title}")
            save_state(s)
        except Exception as e:  # noqa: BLE001
            errors.append(f"{kind} {t.astimezone(RD):%d %I:%M %p}: {str(e)[:200]}")
            print("ERROR", errors[-1])
    s["last_run"] = now().isoformat()
    save_state(s)
    left = len([x for x in queue() if x["file"] not in s["images_used"]])
    msg = "✝️ Habla Dios — programado en Facebook\n" + ("\n".join(done) if done else "Nada nuevo que programar.")
    msg += f"\n\nImágenes en fila sin usar: {left}"
    if left < 10:
        msg += "\n⚠️ Quedan pocas imágenes: pídele a Claude un lote nuevo de Flow."
    if errors:
        msg += "\n\n❌ Errores:\n" + "\n".join(errors)
    notify.send(msg)
    print(msg)
    if errors and not done:
        sys.exit(1)


if __name__ == "__main__":
    if "--check" in sys.argv:
        check()
    else:
        run(test="--test" in sys.argv)
