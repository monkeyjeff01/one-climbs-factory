"""Jardineria Actual: arma un lote de publicaciones y lo deja programado en Facebook.

  python jardin/lote.py jardin/lotes/lote1.json          -> arma y programa
  NO_POST=1 python jardin/lote.py jardin/lotes/lote1.json -> solo arma (revision)

Cada publicacion del lote: id, when ("AAAA-MM-DD HH:MM" hora RD), kind (info, tips, pregunta,
curiosidad, flyer, poster, reel), img o imgs (enlaces firmados de Flow), textos y caption.
Secretos: FB_USER_TOKEN. Guarda lo programado en state/jardin.json para no repetir."""
import datetime as dt, json, os, sys, urllib.request, urllib.parse, urllib.error, uuid, mimetypes, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import render as R

PAGE_ID = "101321442166472"
GRAPH = "https://graph.facebook.com/v27.0"
RD = dt.timezone(dt.timedelta(hours=-4))
STATE_F = os.path.join(ROOT, "state", "jardin.json")
OUT = os.path.join(ROOT, "out", "jardin")
TAGS = "#JardineríaActual #huerto #huertoencasa #jardinería #hidroponía #plantas"


def http(method, url, fields=None, files=None, timeout=900):
    data, headers = None, {}
    if files:
        b = uuid.uuid4().hex; parts = []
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
        raise RuntimeError(f"Facebook {e.code}: {e.read().decode(errors='replace')[:400]}") from None


def page_token():
    ut = os.environ["FB_USER_TOKEN"].strip()
    r = http("GET", f"{GRAPH}/{PAGE_ID}?fields=access_token,name&access_token={urllib.parse.quote(ut)}")
    print("Pagina:", r.get("name"))
    return r["access_token"]


def get(url, path):
    if os.path.exists(path):
        return path
    for i in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"})
            with urllib.request.urlopen(req, timeout=120) as r:
                data = r.read()
            open(path, "wb").write(data)
            return path
        except Exception as e:
            print("reintento descarga", i, e); time.sleep(3)
    raise RuntimeError("No se pudo descargar " + url[:80])


def build(p, cache):
    pid = p["id"]
    if p["kind"] == "reel":
        imgs = [get(u, os.path.join(cache, f"{pid}_{i}.jpg")) for i, u in enumerate(p["imgs"])]
        out = os.path.join(OUT, f"{pid}.mp4")
        R.reel(imgs, p["lines"], out, cta=p.get("cta", True), hook=p.get("hook"))
        return out
    img = get(p["img"], os.path.join(cache, f"{pid}.jpg"))
    out = os.path.join(OUT, f"{pid}.jpg")
    k = p["kind"]
    if k in ("info", "tips"):
        R.info(img, out, p["title"], p.get("subtitle"), p["tips"])
    elif k == "pregunta":
        R.pregunta(img, out, p["headline"])
    elif k == "curiosidad":
        R.curiosidad(img, out, p["headline"], p["sub"])
    elif k == "poster":
        R.poster(img, out)
    elif k == "flyer":
        R.flyer(img, out, p["t1"], p["t2"], p["sub"])
    else:
        raise ValueError(k)
    return out


def main():
    lote = json.load(open(sys.argv[1], encoding="utf-8"))
    no_post = os.environ.get("NO_POST") == "1"
    os.makedirs(OUT, exist_ok=True)
    cache = os.path.join(OUT, "src"); os.makedirs(cache, exist_ok=True)
    state = json.load(open(STATE_F, encoding="utf-8")) if os.path.exists(STATE_F) else {"scheduled": {}}
    pt = None if no_post else page_token()
    now = dt.datetime.now(dt.timezone.utc)
    ok = fail = 0
    for p in lote["posts"]:
        if p["id"] in state["scheduled"]:
            print("ya programada:", p["id"]); continue
        when = dt.datetime.strptime(p["when"], "%Y-%m-%d %H:%M").replace(tzinfo=RD)
        if not no_post and when < now + dt.timedelta(minutes=15):
            print("hora ya pasada, salto:", p["id"]); continue
        try:
            f = build(p, cache)
            print("armada:", p["id"], os.path.basename(f))
            if no_post:
                continue
            cap = p["caption"].strip()  # cero hashtags en Facebook
            ts = str(int(when.timestamp()))
            if f.endswith(".mp4"):
                r = http("POST", f"https://graph-video.facebook.com/v27.0/{PAGE_ID}/videos",
                         {"description": cap, "published": "false", "scheduled_publish_time": ts, "access_token": pt},
                         {"source": f})
            else:
                r = http("POST", f"{GRAPH}/{PAGE_ID}/photos",
                         {"caption": cap, "published": "false", "scheduled_publish_time": ts, "access_token": pt},
                         {"source": f})
            state["scheduled"][p["id"]] = {"when": p["when"], "fb": r.get("id"), "kind": p["kind"]}
            json.dump(state, open(STATE_F, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            print("programada:", p["id"], p["when"], r.get("id")); ok += 1
        except Exception as e:
            print("ERROR", p["id"], str(e)[:300]); fail += 1
    print(f"Listo: {ok} programadas, {fail} con error")
    if fail and not no_post:
        sys.exit(1)


if __name__ == "__main__":
    main()
