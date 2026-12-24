"""One Climbs daily LONG video (16:9, ~10 min).
  python factory/long_run.py pick            -> writes out/long_script.json (new story from Gemini, else the bank queue)
  python factory/long_run.py render [--no-publish]
                                             -> narration/out/<id>/*.wav -> video + thumbnail -> Buffer (YouTube + Facebook)
Nothing heavy is kept in the repo: voices and video live only inside the run (and as 3-day artifacts)."""
import datetime, json, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "factory"))
CFG = json.load(open(os.path.join(ROOT, "config.json")))
QUEUE = os.path.join(ROOT, "narration", "long", "queue")
DONE = os.path.join(ROOT, "narration", "long", "done")
USED = os.path.join(ROOT, "state", "long_used.json")
LOG = os.path.join(ROOT, "state", "published.json")
OUT = os.path.join(ROOT, "out")
SCRIPT = os.path.join(OUT, "long_script.json")



# The channel's own voice colour on top of the Chatterbox voice (so it doesn't sound like the stock output)
VOICE_FX = ("aresample=24000,asetrate=23280,aresample=24000,atempo=0.9278,"   # 3% lower pitch, same speed as before (0.9)
            "equalizer=f=170:t=q:w=1:g=2.5,equalizer=f=3000:t=q:w=1.3:g=1.5,highshelf=f=9000:g=-2,"
            "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.5,aecho=0.8:0.55:28:0.10")  # warm EQ, gentle compression, small room

def used():
    return json.load(open(USED)) if os.path.exists(USED) else []


def pick():
    os.makedirs(OUT, exist_ok=True)
    path = None
    story = os.environ.get("STORY", "").strip()      # rehacer una historia concreta (cola o hechas)
    if story:
        for d in (QUEUE, os.path.join(ROOT, "narration", "long", "done")):
            if os.path.exists(os.path.join(d, story + ".json")):
                path = os.path.join(d, story + ".json")
        if not path:
            raise SystemExit(f"No encuentro la historia {story}.")
    if not path and os.environ.get("GEMINI_API_KEY", "").strip():
        try:
            import gen_long
            path = gen_long.main()
        except BaseException as e:  # noqa: BLE001  (Gemini down -> use the bank)
            print("Gemini no pudo escribir la historia:", e)
    if not path:
        ids = {u["id"] for u in used()}
        q = sorted(f for f in os.listdir(QUEUE) if f.endswith(".json") and f[:-5] not in ids) if os.path.isdir(QUEUE) else []
        if not q:
            raise SystemExit("No hay historias largas en la cola y Gemini no está disponible.")
        path = os.path.join(QUEUE, q[0])
    shutil.copy(path, SCRIPT)
    d = json.load(open(SCRIPT))
    print("Historia:", d["id"], "-", d["title"], "-", len(d["lines"]), "líneas")


def description(d, chapters):
    base = d.get("description") or (f"{d['title'].rstrip('.!?')}. An animated story about small habits and big changes.\n"
                                    f"{d.get('cta', 'Tell me in the comments 👇')} #motivation #selfimprovement #oneclimbs")
    return base.strip() + "\n\n" + chapters.strip() + "\n\n" + CFG.get("channel_line", "")


def render(publish=True):
    d = json.load(open(SCRIPT))
    sid = d["id"]
    src = os.path.join(ROOT, "narration", "out", sid)
    tmp = os.path.join(OUT, "narr_long")
    shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    n = 0
    for f in sorted(os.listdir(src)):
        if f.endswith(".wav"):   # Chatterbox float WAV -> 16-bit, 10% slower (the voice is fast)
            subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-i", os.path.join(src, f), "-af", VOICE_FX,
                            "-ar", "24000", "-ac", "1", "-sample_fmt", "s16", os.path.join(tmp, f)], check=True); n += 1
    if n < len(d["lines"]):
        raise SystemExit(f"Faltan audios: {n} de {len(d['lines'])}.")
    final = os.path.join(OUT, f"{sid}.mp4")
    track = os.path.join(ROOT, CFG["music_track"]) if CFG.get("music_track") else ""
    subprocess.run([sys.executable, "narrated_long.py", SCRIPT, tmp, final] + ([track] if track and os.path.exists(track) else []),
                   cwd=os.path.join(ROOT, "engine"), check=True)
    chapters = open(final.replace(".mp4", "_chapters.txt")).read()
    thumb = final.replace(".mp4", "_thumb.png")
    desc = description(d, chapters)
    json.dump({"id": sid, "title": d["title"], "description": desc, "tags": d.get("tags", [])},
              open(os.path.join(OUT, "long_meta.json"), "w"), indent=1, ensure_ascii=False)
    print("Video:", final, os.path.getsize(final) // (1024 * 1024), "MB")
    if not publish:
        return
    import buffer, notify
    now = datetime.datetime.now(datetime.timezone.utc)
    org = buffer.organizations()[0]["id"]
    chans = [c for c in buffer.channels(org) if c["service"] in CFG.get("long_platforms", ["youtube"])]
    asset, _ = buffer.upload_video(final, org)
    log = json.load(open(LOG)) if os.path.exists(LOG) else []
    status, errors = [], []
    for ch in chans:
        try:
            pid = buffer.create_post(ch, desc if ch["service"] == "youtube" else f"{d['title']}\n\n{desc.split(chr(10) + chr(10))[0]}",
                                     asset, d["title"], long=True, thumb_ms=300)
            print(f"✅ {ch['service']}: post {pid}"); status.append(f"{ch['service']} ✅")
            log.append({"date": now.isoformat(timespec="minutes"), "service": ch["service"], "post": pid, "title": d["title"], "long": True})
        except Exception as e:  # noqa: BLE001
            print(f"❌ {ch['service']}: {e}"); status.append(f"{ch['service']} ❌"); errors.append(f"{ch['service']}: {e}")
    json.dump(log[-2000:], open(LOG, "w"), indent=0)
    u = used(); u.append({"id": sid, "title": d["title"], "style": d.get("title_style"), "topic": d.get("topic"), "date": now.isoformat(timespec="minutes")})
    json.dump(u, open(USED, "w"), indent=1, ensure_ascii=False)
    os.makedirs(DONE, exist_ok=True)
    qp = os.path.join(QUEUE, sid + ".json")
    if os.path.exists(qp):
        shutil.move(qp, os.path.join(DONE, sid + ".json"))
    else:
        shutil.copy(SCRIPT, os.path.join(DONE, sid + ".json"))
    notify.send_photo(thumb, f"🎬 One Climbs - video largo publicado:\n{d['title']}\n" + " · ".join(status))
    if errors and len(errors) == len(chans):
        raise SystemExit("No se pudo publicar el video largo:\n" + "\n".join(errors))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        if cmd == "pick":
            pick()
        elif cmd == "render":
            render(publish="--no-publish" not in sys.argv)
        else:
            raise SystemExit(__doc__)
    except SystemExit as e:
        if e.code not in (0, None):
            import notify
            notify.send(f"❌ One Climbs (video largo): {e}")
        raise
