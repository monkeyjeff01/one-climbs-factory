"""Daily run: generate one episode, render it, add music, publish it through Buffer.
Usage: python factory/run.py [--slot N] [--draft] [--no-publish]
"""
import argparse, datetime, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENGINE = os.path.join(ROOT, "engine")
sys.path.insert(0, ENGINE); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate  # noqa: E402

CFG = json.load(open(os.path.join(ROOT, "config.json")))
HIST = os.path.join(ROOT, "state", "history.json")
LOG = os.path.join(ROOT, "state", "published.json")



# The channel's own voice colour on top of the Chatterbox voice (so it doesn't sound like the stock output)
VOICE_FX = ("aresample=24000,asetrate=23280,aresample=24000,atempo=0.9278,"   # 3% lower pitch, same speed as before (0.9)
            "equalizer=f=170:t=q:w=1:g=2.5,equalizer=f=3000:t=q:w=1.3:g=1.5,highshelf=f=9000:g=-2,"
            "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=1.5,aecho=0.8:0.55:28:0.10")  # warm EQ, gentle compression, small room

def hashtags(cfg, platform):
    names = [c["name"].lower().replace(" ", "") for c in cfg["characters"]]
    tags = ["#" + names[0], "#" + names[1]] + CFG["hashtags"].get(platform, []) + CFG["hashtags"]["fixed"]
    seen, out = set(), []
    for t in tags:
        if t not in seen: seen.add(t); out.append(t)
    return " ".join(out[: CFG["hashtags"]["max"][platform]])


REFLECTIONS = {
    "stairs": ["Nobody sees the steps. Everybody sees the top.", "Motivation starts the climb. Discipline finishes it.",
               "The stairs never get shorter. You get stronger.", "Fast starts fade. Steady steps arrive.",
               "Obsession burns bright and burns out. Consistency just keeps going.",
               "The one who rests isn't losing. The one who quits is."],
    "bridge": ["Shortcuts look faster until they break.", "The long way is long because it holds.",
               "Patience isn't waiting. It's building the bridge while you walk.",
               "Every shortcut has a price. You just pay it later."],
    "ladder": ["Motivation is the music. Consistency is what climbs when the music stops.",
               "Feelings get you on the ladder. Habits get you to the top.",
               "If you only climb when you feel like it, you'll stop halfway."],
    "boats": ["Everyone rows in calm water. The storm shows who keeps rowing.",
              "Complaining doesn't move the boat.", "The storm is the same for everyone. The rowing isn't.",
              "You can't control the waves. You can control the oar."],
    "karma": ["Words are boomerangs. Throw kind ones.", "What you say about others says more about you.",
              "Energy you send out always finds its way home.", "Be the voice you'd want to hear back.",
              "A kind word costs nothing and comes back doubled."],
    "story": ["The hands that held you first deserve to be held last.", "One day you'll be the one helping them stand.",
              "They gave you their best years. Give them your time.", "Call them while you still can.",
              "Love is returning the patience they once gave you."],
    "seeds": ["Every paycheck is a seed. Spend it or plant it.", "Small coins become big trees. Give them time.",
              "The party ends. The tree keeps growing.", "Money spent is gone. Money planted keeps paying.",
              "It's never too late to plant your first seed.", "Wealth is mostly patience with a little discipline."],
    "compound": ["1% better every day is 37x better in a year. The math doesn't lie.",
                 "You won't notice the change in a week. You'll notice it in a year.",
                 "Habits are interest. They compound for you or against you.",
                 "The gap starts invisible. Then it becomes impossible to close."],
    "tale_support": ["Love is staying when it's hard.", "Thank the person who never left.", "Some people stay. Keep them close."],
    "tale_ring": ["Getting knocked down is part of it. Staying down is a choice.", "Get up one more time than you fall.", "Life hits hard. Hit back with consistency."],
    "journey": ["It's not about how fast you start.", "Slow progress beats no progress.", "Keep going. Especially when it's boring."],
    "tale_shot": ["The shot you never take is the only one that never goes in.", "Action beats perfection. Every time.", "Overthinking never scored a single point."],
    "tale_crowd": ["The crowd feels safe. That's the trap.", "Take the blindfold off. Look where you're going.", "Your path doesn't need a crowd."],
    "tale_alarm": ["Every morning is a small war. Win it.", "Comfort is a quiet thief.", "The person you want to be gets up at 5."],
    "obsession": ["Obsession gets there bleeding. Discipline gets there whole.", "Falling isn't failing. Staying down is.",
                  "Motivation starts. Obsession pays. Discipline arrives.", "Choose the climb you can repeat tomorrow."],
    "stone": ["Progress is invisible until the day it isn't.", "The rock doesn't split on the last hit. It splits from all of them.",
              "Most people quit at 99. Be the one who swings at 100.", "No results yet doesn't mean no progress."],
    "narrated": ["Small steps, every day. That's the whole secret.", "You don't need a new life. You need a new habit.",
                 "Start before you feel ready.", "Consistency beats intensity."],
    "any": ["Small choices, repeated, become your life.", "Your future self is watching what you do today.",
            "Nobody is behind. Some people just haven't started.", "Progress is quiet. Results are loud.",
            "You don't need a new year. You need a new habit."],
}
CTAS = ["Which one are you right now? Be honest 👇", "What's the one habit you keep putting off? 👇",
        "What would you tell Sam if you were there? 👇", "Save this for the hard days.",
        "What's your 'someday' that should be today? 👇"]   # real questions, no "comment 1 or 2" bait (demoted by Meta)
CHANNEL_LINES = ["New episode every day. Subscribe and keep climbing. 🪜", "One small lesson a day. Follow One Climbs 🪜",
                 "One step at a time. That's the whole secret. 🪜", "Follow for a new climb every day 🪜"]


def texts(cfg):
    import random
    r = random.Random(f"txt-{cfg.get('key', '')}-{datetime.date.today()}")
    hook = " ".join(cfg["hook"]).replace("... ...", " ").replace("......", " ")
    q = cfg["ending"][-1]
    scene = cfg.get("scene", "stairs")
    own = REFLECTIONS.get(scene, [])
    refl = r.choice(own if own and r.random() < 0.75 else REFLECTIONS["any"])
    cta = q + " 👇" if scene == "narrated" or r.random() < 0.4 else r.choice(CTAS)
    line = r.choice(CHANNEL_LINES)
    title = cfg["title"].replace(" #shorts", "")
    yt_parts = [[hook, refl, cta, line], [refl, hook, cta, line], [hook, cta, refl, line]][r.randrange(3)]
    fb_parts = [[hook, refl, cta, line], [refl, cta, line], [hook, cta, refl, line]][r.randrange(3)]
    return {
        "youtube": "\n\n".join(yt_parts) + "\n" + hashtags(cfg, "youtube"),
        "tiktok": f"{refl} {cta} {hashtags(cfg, 'tiktok')}",
        "facebook": "\n".join(fb_parts) + "\n" + hashtags(cfg, "facebook"),
        "title": f"{title} #shorts",
    }


def _main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slot", type=int, default=None)
    ap.add_argument("--draft", action="store_true", help="save as drafts in Buffer instead of publishing")
    ap.add_argument("--no-publish", action="store_true", help="only render the video")
    ap.add_argument("--slot-id", default="", help="scheduled slot (from gate.py), e.g. 2026-12-12-23")
    a = ap.parse_args()
    now = datetime.datetime.now(datetime.timezone.utc)
    slot = a.slot if a.slot is not None else now.hour
    seed = a.slot_id or f"{now:%Y-%m-%d}-{slot}"
    hist = json.load(open(HIST)) if os.path.exists(HIST) else []
    scenes = CFG.get("scenes", {"stairs": 1.0})
    def scene_of(k):
        head = str(k).split("|")[0]
        return head if head in scenes else ("story" if head == "story" else "stairs")
    # Temporary length cap (config short_max: {"seconds": 29, "until": "YYYY-MM-DD"}): keep choosing until it fits
    cap = CFG.get("short_max") or {}
    cap_s = float(cap["seconds"]) if cap.get("seconds") and now.strftime("%Y-%m-%d") <= cap.get("until", "9999") else None
    base_seed = seed
    for attempt in range(25 if cap_s else 1):
        tag = f"-r{attempt}" if attempt else ""
        seed = base_seed + tag
        # no scene type again until 8 other videos have gone out (the length cap favoured short scenes like the boats)
        recent = {scene_of(k) for k in hist[-8:]}
        ready = narrated_ready(hist) if not cap_s else []
        pool = {n: w for n, w in scenes.items() if n not in recent and (n != "narrated" or ready)} or scenes
        pick = generate.random.Random(f"scene-{seed}{tag}").random() * sum(pool.values())
        acc, scene = 0.0, next(iter(pool))
        for name, w in pool.items():
            acc += w
            if pick < acc: scene = name; break
        if scene == "bridge":
            cfg = generate.make_bridge(seed, set(hist[-60:]))
        elif scene == "ladder":
            cfg = generate.make_ladder(seed, set(hist[-60:]))
        elif scene == "boats":
            cfg = generate.make_boats(seed, set(hist[-60:]))
        elif scene == "karma":
            cfg = generate.make_karma(seed, set(hist[-60:]))
        elif scene == "race":
            cfg = generate.make_race(seed, set(hist[-60:]))
        elif scene == "mountain":
            cfg = generate.make_mountain(seed, set(hist[-60:]))
        elif scene == "story":
            cfg = generate.make_story(seed, set(hist[-60:]))
        elif scene == "seeds":
            cfg = generate.make_seeds(seed, set(hist[-60:]))
        elif scene == "compound":
            cfg = generate.make_compound(seed, set(hist[-60:]))
        elif scene == "stone":
            cfg = generate.make_stone(seed, set(hist[-60:]))
        elif scene == "obsession":
            cfg = generate.make_obsession(seed, set(hist[-60:]))
        elif scene == "journey":
            cfg = generate.make_journey(seed, set(hist[-60:]))
        elif scene == "narrated" and ready:
            cfg = make_narrated(generate.random.Random(f"narr-{seed}").choice(ready))
        elif scene.startswith("tale_"):
            cfg = generate.make_tale(scene[5:], seed, set(hist[-60:]))
        else:
            cfg = generate.make(seed, set(hist[-60:]))
        if not cap_s or float(cfg["duration"]) <= cap_s:
            break
        print(f"Descartado ({cfg['duration']} s > {cap_s} s):", cfg["title"])
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    ep = os.path.join(ROOT, "out", "episode.json")
    json.dump(cfg, open(ep, "w"), indent=1)
    print("Episodio:", cfg["title"], f"({cfg['duration']} s)")

    final = os.path.join(ROOT, "out", "one_climbs.mp4")
    if cfg.get("scene") == "narrated":
        render_narrated(cfg, final)
    else:
        render_scene(cfg, seed, final, ep)
    hist.append(cfg["key"]); json.dump(hist[-500:], open(HIST, "w"))
    if a.no_publish:
        return
    publish(cfg, final, a)


def narrated_ready(hist):
    """Narrated stories whose voice is already made (narration/out/<id>/timings.json) and that were never published."""
    used = {k.split("|")[1] for k in hist if str(k).startswith("narrated|")}
    sd = os.path.join(ROOT, "narration", "scripts")
    return sorted(f[:-5] for f in os.listdir(sd) if f.endswith(".json") and f[:-5] not in used
                  and os.path.exists(os.path.join(ROOT, "narration", "out", f[:-5], "timings.json")))


def make_narrated(sid):
    s = json.load(open(os.path.join(ROOT, "narration", "scripts", f"{sid}.json")))
    secs = sum(l["seconds"] for l in json.load(open(os.path.join(ROOT, "narration", "out", sid, "timings.json")))["lines"])
    return {"scene": "narrated", "key": f"narrated|{sid}", "id": sid, "title": s["title"],
            "hook": [s["lines"][0]["text"]], "ending": [s["cta"].replace(" 👇", "").replace(" ❤️", "")],
            "characters": [{"name": "What If"}, {"name": "Motivation"}],
            "duration": round(secs / 0.9 + 0.35 * len(s["lines"]) + 3, 1)}


def render_narrated(cfg, final):
    """Chatterbox WAVs (float) -> 16-bit, a bit slower (the default voice talks fast) -> cartoon with a talking mouth."""
    src = os.path.join(ROOT, "narration", "out", cfg["id"])
    tmp = os.path.join(ROOT, "out", "narr")
    os.makedirs(tmp, exist_ok=True)
    for f in sorted(os.listdir(src)):
        if f.endswith(".wav"):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(src, f), "-af", VOICE_FX,
                            "-ar", "24000", "-ac", "1", "-sample_fmt", "s16", os.path.join(tmp, f)], check=True)
    track = os.path.join(ROOT, CFG["music_track"]) if CFG.get("music_track") else ""
    subprocess.run([sys.executable, "narrated.py", os.path.join(ROOT, "narration", "scripts", f"{cfg['id']}.json"), tmp, final]
                   + ([track] if track and os.path.exists(track) else []), cwd=ENGINE, check=True)
    print("Video listo:", final, os.path.getsize(final) // 1024, "KB")


def render_scene(cfg, seed, final, ep):
    work = os.path.join(ROOT, "out", "render")
    script = {"bridge": "bridge.py", "ladder": "ladder.py", "boats": "boats.py", "karma": "karma.py", "story": "hands.py", "seeds": "seeds.py", "compound": "compound.py", "stone": "stonecutter.py", "tale_shot": "tales.py", "tale_crowd": "tales.py", "tale_alarm": "tales.py", "tale_support": "tales.py", "tale_ring": "tales.py", "journey": "journey.py", "race": "race.py", "mountain": "mountain.py"}.get(cfg.get("scene"), "stairs2.py")
    subprocess.run([sys.executable, script, ep, work], cwd=ENGINE, check=True)
    music = os.path.join(ROOT, "out", "music.wav")
    track = os.path.join(ROOT, CFG["music_track"]) if CFG.get("music_track") else ""
    if track and os.path.exists(track):  # the channel's own song: a different part of it in every episode
        dur = float(cfg["duration"])
        total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", track],
                                     capture_output=True, text=True).stdout.strip() or 0)
        starts = list(range(0, max(1, int(total - dur - 1)), 4)) or [0]
        st = generate.random.Random(f"music-{seed}").choice(starts)
        fade = max(0.5, dur - 2.0)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(st), "-t", str(dur), "-i", track,
                        "-af", f"afade=t=in:d=0.6,afade=t=out:st={fade}:d=2.0,loudnorm=I=-14:TP=-1.5:LRA=11",
                        "-ar", "44100", "-ac", "2", music], check=True)
        print("Música: canción del canal desde", st, "s")
    else:
        subprocess.run([sys.executable, "music.py", str(cfg["duration"]), music, cfg.get("music", "dark")], cwd=ENGINE, check=True)
    afilter = []
    if cfg.get("music_cut"):  # the music really stops at the story's turning point
        c0, c1 = cfg["music_cut"]
        afilter = ["-filter:a", f"volume=0:enable='between(t,{c0},{c1})',volume=0.55:enable='gte(t,{c1})'"]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(work, "video.mp4"), "-i", music,
                    "-map", "0:v", "-map", "1:a"] + afilter +
                   (["-vf", "colorhold=color=0xff7a1a:similarity=0.22:blend=0.12"] if CFG.get("monochrome", True) else []) + [ "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", final], check=True)
    print("Video listo:", final, os.path.getsize(final) // 1024, "KB")


def publish(cfg, final, a):
    import buffer
    now = datetime.datetime.now(datetime.timezone.utc)
    orgs = buffer.organizations()
    org = orgs[0]["id"]
    chans = [c for c in buffer.channels(org) if c["service"] in CFG["platforms"]]
    # Buffer's free plan allows only a few YouTube Shorts per rolling 24 hours: skip YouTube when the quota is used
    caps = CFG.get("daily_max", {"youtube": 2})
    old = json.load(open(LOG)) if os.path.exists(LOG) else []
    since = now - datetime.timedelta(hours=24, minutes=30)
    def recent(service):
        n = 0
        for e in old:
            if e.get("service") == service and not e.get("draft"):
                try:
                    if datetime.datetime.fromisoformat(e["date"]) > since: n += 1
                except Exception:
                    pass
        return n
    skipped = [c["service"] for c in chans if not a.draft and c["service"] in caps and recent(c["service"]) >= caps[c["service"]]]
    if skipped:
        print("Límite diario alcanzado, esta vez no se publica en:", ", ".join(skipped))
    chans = [c for c in chans if c["service"] not in skipped]
    if not chans:
        raise SystemExit("No encontré canales de YouTube, TikTok o Facebook conectados en Buffer.")
    t = texts(cfg)
    asset, _ = buffer.upload_video(final, org)
    log = json.load(open(LOG)) if os.path.exists(LOG) else []
    errors = []
    for ch in chans:
        try:
            pid = buffer.create_post(ch, t[ch["service"]], asset, t["title"], draft=a.draft)
            print(f"✅ {ch['service']} ({ch['name']}): post {pid}")
            log.append({"date": now.isoformat(timespec="minutes"), "service": ch["service"], "post": pid,
                        "title": cfg["title"], "duration": cfg["duration"], "draft": a.draft})
        except Exception as e:  # keep going with the other platforms
            print(f"❌ {ch['service']}: {e}"); errors.append(ch["service"])
    json.dump(log[-2000:], open(LOG, "w"), indent=0)
    if a.slot_id and not a.draft and len(errors) < len(chans):  # remember the slot is done
        sf = os.path.join(ROOT, "state", "slots.json")
        done = json.load(open(sf)) if os.path.exists(sf) else []
        json.dump((done + [a.slot_id])[-300:], open(sf, "w"))
    import notify
    icons = {"youtube": "YouTube", "facebook": "Facebook", "tiktok": "TikTok"}
    status = " · ".join(f"{icons.get(c['service'], c['service'])} {'❌' if c['service'] in errors else '✅'}" for c in chans)
    if skipped:
        status += " · " + " · ".join(f"{icons.get(sv, sv)} ⏸ (límite diario)" for sv in skipped)
    kind = "guardó como borrador" if a.draft else "publicó"
    notify.send(f"{CFG.get('factory_emoji', '🪜')} {CFG.get('factory_name', 'One Climbs')} {kind}:\n"
                f"{cfg['title'].replace(' #shorts', '')}\n{status}", video=final)
    if errors and len(errors) == len(chans):
        raise SystemExit("No se pudo publicar en ninguna plataforma.")


def main():
    import notify
    try:
        _main()
    except SystemExit as e:
        if e.code not in (0, None):
            notify.send(f"❌ {CFG.get('factory_name', 'One Climbs')}: la ejecución falló.\n{e}")
        raise
    except Exception as e:
        notify.send(f"❌ {CFG.get('factory_name', 'One Climbs')}: la ejecución falló.\n{type(e).__name__}: {str(e)[:500]}")
        raise


if __name__ == "__main__":
    main()
