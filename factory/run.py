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


def hashtags(cfg, platform):
    names = [c["name"].lower().replace(" ", "") for c in cfg["characters"]]
    tags = ["#" + names[0], "#" + names[1]] + CFG["hashtags"].get(platform, []) + CFG["hashtags"]["fixed"]
    seen, out = set(), []
    for t in tags:
        if t not in seen: seen.add(t); out.append(t)
    return " ".join(out[: CFG["hashtags"]["max"][platform]])


def texts(cfg):
    hook = " ".join(cfg["hook"])
    q = cfg["ending"][-1]
    title = cfg["title"].replace(" #shorts", "")
    return {
        "youtube": f"{hook}\n\n{q} Comment below 👇\n\n{CFG['channel_line']}\n{hashtags(cfg, 'youtube')}",
        "tiktok": f"{hook} {q} 👇 {hashtags(cfg, 'tiktok')}",
        "facebook": f"{hook}\n{q} Comment below 👇\n{hashtags(cfg, 'facebook')}",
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
    pick = generate.random.Random(f"scene-{seed}").random()
    acc, scene = 0.0, "stairs"
    for name, w in scenes.items():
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
    elif scene == "story":
        cfg = generate.make_story(seed, set(hist[-60:]))
    elif scene == "seeds":
        cfg = generate.make_seeds(seed, set(hist[-60:]))
    else:
        cfg = generate.make(seed, set(hist[-60:]))
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    ep = os.path.join(ROOT, "out", "episode.json")
    json.dump(cfg, open(ep, "w"), indent=1)
    print("Episodio:", cfg["title"], f"({cfg['duration']} s)")

    work = os.path.join(ROOT, "out", "render")
    script = {"bridge": "bridge.py", "ladder": "ladder.py", "boats": "boats.py", "karma": "karma.py", "story": "hands.py", "seeds": "seeds.py"}.get(cfg.get("scene"), "stairs2.py")
    subprocess.run([sys.executable, script, ep, work], cwd=ENGINE, check=True)
    music = os.path.join(ROOT, "out", "music.wav")
    subprocess.run([sys.executable, "music.py", str(cfg["duration"]), music, cfg.get("music", "dark")], cwd=ENGINE, check=True)
    final = os.path.join(ROOT, "out", "one_climbs.mp4")
    afilter = []
    if cfg.get("music_cut"):  # the music really stops at the story's turning point
        c0, c1 = cfg["music_cut"]
        afilter = ["-filter:a", f"volume=0:enable='between(t,{c0},{c1})',volume=0.55:enable='gte(t,{c1})'"]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(work, "video.mp4"), "-i", music,
                    "-map", "0:v", "-map", "1:a"] + afilter + [ "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", final], check=True)
    print("Video listo:", final, os.path.getsize(final) // 1024, "KB")

    hist.append(cfg["key"]); json.dump(hist[-500:], open(HIST, "w"))
    if a.no_publish:
        return

    import buffer
    orgs = buffer.organizations()
    org = orgs[0]["id"]
    chans = [c for c in buffer.channels(org) if c["service"] in CFG["platforms"]]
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
