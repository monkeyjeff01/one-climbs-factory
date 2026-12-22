"""One Climbs LONG narrated video (16:9, 10-15 min). Same cartoon cast as the narrated Shorts, filmed with a
moving camera: wide / medium / close-up / extreme close-up shots, push-ins, pull-outs, pans, handheld drift,
impact punches and shakes, a cut every few seconds, chapter cards, DAY stamps and word-by-word subtitles.
Usage: narrated_long.py script.json narration_dir out.mp4 [music.mp3] [--stills t1,t2,...] [--jobs N]"""
import json, math, os, random, subprocess, sys
import numpy as np
import cairocffi as cairo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import backdrops, stairs, ambient
import narrated as N
from hands import ss, lerp, hexc, LIVE

OW, OH, FPS = 1920, 1080, 30           # output
WW = 2700                              # world width (the portrait scenes are 1080 wide)
OX = (WW - 1080) / 2                   # where the portrait composition sits in the wide world
G = N.G
GOLD = N.GOLD
WHITE = N.WHITE
PAD = 0.32                             # silence after every line
CH_GAP = 2.4                           # chapter card length
SR = 24000

STRONG = {"crying", "despair", "angry", "surprised", "joy", "anxious", "envy", "love", "frustrated"}
MOVING = {"walk", "run", "crowd", "friends", "summit"}


# ------------------------------------------------------------------ timeline
def wav_path(ndir, i, n):
    for name in (f"{i:03d}.wav", f"{i:02d}.wav"):
        p = os.path.join(ndir, name)
        if os.path.exists(p):
            return p
    raise SystemExit(f"falta el audio de la línea {i}")


def build(script, ndir):
    lines = script["lines"]
    segs, env, chapters, t = [], [], [], 0.6
    voice = []
    for i, ln in enumerate(lines):
        if ln.get("chapter"):
            chapters.append((t, t + CH_GAP, ln["chapter"]))
            t += CH_GAP
        a, sr = N.read_wav(wav_path(ndir, i, len(lines)))
        if sr != SR:
            raise SystemExit("los audios deben estar a 24 kHz")
        d = len(a) / sr
        hop = sr // FPS
        fr = [float(np.sqrt(np.mean(a[k:k + hop] ** 2))) for k in range(0, len(a), hop)]
        segs.append(dict(ln, i=i, t0=t, t1=t + d, dur=d))
        env.append((t, fr))
        voice.append((t, a))
        t += d + PAD
    total = t + 3.0
    plan_shots(segs)
    return segs, env, chapters, voice, total


# ------------------------------------------------------------------ camera plan
def plan_shots(segs):
    rnd = random.Random(7)
    last = None
    for s in segs:
        cuts = [s["t0"]]
        if s["dur"] > 3.4:                      # long line -> cut in the middle too
            cuts.append(s["t0"] + s["dur"] * rnd.uniform(0.45, 0.6))
        s["shots"] = []
        for k, c0 in enumerate(cuts):
            c1 = cuts[k + 1] if k + 1 < len(cuts) else s["t1"] + PAD
            if k == 0 and s.get("shot"):
                kind = s["shot"]
            else:
                if s["scene"] in MOVING:
                    opts = ["wide", "wide", "medium", "over", "low", "close"]
                elif s.get("emo") in STRONG:
                    opts = ["close", "medium", "extreme", "over", "dutch", "wide"]
                elif s["scene"] == "closing":
                    opts = ["close", "medium", "extreme"]
                else:
                    opts = ["medium", "wide", "over", "close", "medium", "wide"]
                opts = [o for o in opts if o != last] or opts
                kind = rnd.choice(opts)
            move = rnd.choice(["push", "push", "pull", "pan_l", "pan_r", "drift"])
            punch = (k == 0 and (s.get("emo") in {"angry", "surprised", "despair"} or kind == "extreme")) or rnd.random() < 0.15
            s["shots"].append(dict(t0=c0, t1=c1, kind=kind, move=move, punch=punch, seed=rnd.random()))
            last = kind


def shot_at(segs, t):
    seg = segs[0]
    for s in segs:
        if t >= s["t0"] - 0.02:
            seg = s
    sh = seg["shots"][0]
    for x in seg["shots"]:
        if t >= x["t0"] - 0.02:
            sh = x
    return seg, sh


def target(seg, sh):
    """Where the hero's head is during this shot (dry run of the scene on a recording surface)."""
    if "head" in sh:
        return sh["head"]
    rs = cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None)
    c = cairo.Context(rs)
    hs = []
    for f in (0.1, 0.9):
        tt = lerp(sh["t0"], sh["t1"], f)
        h = N.scene(c, dict(seg, scene="talk") if seg["scene"] == "closing" else seg, tt, 0.0, 0.0, bg=False) or (540, G - 450)
        hs.append((h[0] + OX, h[1]))
    sh["head"] = hs
    return hs


def camera(seg, sh, t):
    """Returns (cx, cy, view_width, roll) in world coordinates."""
    u = ss(sh["t0"], sh["t1"], t)
    h0, h1 = target(seg, sh)
    hx, hy = lerp(h0[0], h1[0], u), lerp(h0[1], h1[1], u)
    k = sh["kind"]
    if k == "wide":
        vw, cx, cy = 2450, lerp(WW / 2, hx, 0.35), G - 560
    elif k == "medium":
        vw, cx, cy = 1450, hx + 60, lerp(hy, G, 0.3) - 40
    elif k == "close":
        vw, cx, cy = 760, hx + 30, hy + 10
    elif k == "extreme":
        vw, cx, cy = 480, hx + 10, hy - 15
    elif k == "low":                      # low angle, a little below the ground line looking up
        vw, cx, cy = 1250, hx, G - 330
    elif k == "over":                     # off-centre framing, hero on the left third
        vw, cx, cy = 1250, hx + 300, lerp(hy, G, 0.3) - 40
    else:                                 # dutch
        vw, cx, cy = 950, hx + 20, hy + 60
    roll = 0.0
    if k == "dutch" or seg.get("emo") in {"anxious", "despair"}:
        roll = (0.055 if sh["seed"] > 0.5 else -0.055)
    m = sh["move"]
    if m == "push":
        vw *= lerp(1.08, 0.9, u)
    elif m == "pull":
        vw *= lerp(0.9, 1.08, u)
    elif m == "pan_l":
        cx += lerp(0.07, -0.07, u) * vw
    elif m == "pan_r":
        cx += lerp(-0.07, 0.07, u) * vw
    else:
        vw *= lerp(1.0, 0.95, u)
    # handheld drift
    ph = sh["seed"] * 100
    cx += (math.sin(t * 0.9 + ph) * 0.006 + math.sin(t * 2.3 + ph) * 0.003) * vw
    cy += (math.cos(t * 1.1 + ph) * 0.006 + math.sin(t * 2.9 + ph) * 0.003) * vw
    # impact: zoom punch + shake at the start of the shot
    if sh["punch"]:
        p = 1 - ss(sh["t0"], sh["t0"] + 0.35, t)
        vw *= 1 - 0.1 * p
        cx += math.sin(t * 70) * 0.012 * vw * p
        cy += math.cos(t * 83) * 0.012 * vw * p
    vh = vw * OH / OW
    cy = min(cy, 1920 - vh / 2)            # never show below the world
    cx = max(vw / 2, min(WW - vw / 2, cx))
    return cx, cy, vw, roll


# ------------------------------------------------------------------ overlays (screen space)
def speed_lines(cr, t, a):
    r = random.Random(int(t * 12))
    cr.set_line_width(4)
    for _ in range(26):
        y = r.uniform(0, OH); x = r.uniform(-200, OW); L_ = r.uniform(120, 420)
        cr.set_source_rgba(1, 1, 1, 0.13 * a); cr.move_to(x, y); cr.line_to(x + L_, y); cr.stroke()


def vignette(cr):
    g = cairo.RadialGradient(OW / 2, OH / 2, OH * 0.35, OW / 2, OH / 2, OH * 0.95)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    cr.set_source(g); cr.paint()


def bars(cr):
    cr.set_source_rgb(0, 0, 0); cr.rectangle(0, 0, OW, 26); cr.rectangle(0, OH - 26, OW, 26); cr.fill()


def font(cr, size, bold=True):
    cr.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cr.set_font_size(size)


def outlined(cr, x, y, txt, col, size, a=1.0, lw=9):
    font(cr, size); cr.move_to(x, y); cr.text_path(txt)
    cr.set_source_rgba(0, 0, 0, 0.9 * a); cr.set_line_width(lw); cr.stroke_preserve()
    cr.set_source_rgba(*col, a); cr.fill()


def subtitles(cr, seg, t):
    words = seg["text"].split()
    lt = t - seg["t0"]
    k = min(len(words) - 1, int(len(words) * max(0.0, lt) / max(0.1, seg["dur"])))
    font(cr, 54)
    lines, cur = [], []
    for i, w in enumerate(words):
        test = " ".join(x for _, x in cur + [(i, w)])
        if cur and cr.text_extents(test)[2] > 1380:
            lines.append(cur); cur = []
        cur.append((i, w))
    lines.append(cur)
    y0 = 975 - (len(lines) - 1) * 66
    g = cairo.LinearGradient(0, OH - 330, 0, OH)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.55)
    cr.set_source(g); cr.rectangle(0, OH - 330, OW, 330); cr.fill()
    font(cr, 54); sp = cr.text_extents("a b")[4] - cr.text_extents("ab")[4]
    for li, ln in enumerate(lines):
        font(cr, 54)
        adv = [cr.text_extents(w)[4] for _, w in ln]
        x = OW / 2 - (sum(adv) + sp * (len(ln) - 1)) / 2
        for (i, w), a_ in zip(ln, adv):
            col = GOLD if i == k else (WHITE if i < k else (0.86, 0.86, 0.9))
            outlined(cr, x, y0 + li * 66, w, col, 54)
            x += a_ + sp


def stamp(cr, txt, t, t0):
    a = ss(t0, t0 + 0.15, t) * (1 - ss(t0 + 2.6, t0 + 3.0, t))
    if a <= 0: return
    s = 1 + 0.6 * (1 - ss(t0, t0 + 0.18, t))
    cr.save(); cr.translate(150, 120); cr.rotate(-0.06); cr.scale(s, s)
    font(cr, 64); e = cr.text_extents(txt)
    cr.set_source_rgba(*hexc("#e2483d"), 0.92 * a); cr.rectangle(-24, -62, e[4] + 48, 84); cr.fill()
    cr.set_source_rgba(1, 1, 1, a); cr.move_to(0, 0); cr.show_text(txt); cr.new_path()
    cr.restore()


def chapter_card(cr, title, t, c0, c1):
    u = (t - c0) / (c1 - c0)
    cr.set_source_rgb(*hexc("#0d0f1c")); cr.paint()
    for k in range(9):          # moving diagonal stripes
        x = (k * 300 + (t - c0) * 260) % (OW + 600) - 300
        cr.set_source_rgba(1, 1, 1, 0.03); cr.move_to(x, 0); cr.line_to(x + 160, 0); cr.line_to(x - 340, OH); cr.line_to(x - 500, OH); cr.fill()
    a = ss(0, 0.12, u) * (1 - ss(0.85, 1.0, u))
    parts = title.split(" · ")
    top, main = (parts[0], parts[1]) if len(parts) > 1 else ("", parts[0])
    slide = (1 - ss(0.0, 0.25, u)) * 120
    if top:
        font(cr, 46); e = cr.text_extents(top)
        cr.set_source_rgba(*GOLD, a); cr.move_to(OW / 2 - e[2] / 2 - slide, OH / 2 - 70); cr.show_text(top); cr.new_path()
    sz = 120
    font(cr, sz)
    while cr.text_extents(main)[2] > OW - 200:
        sz -= 6; font(cr, sz)
    e = cr.text_extents(main)
    outlined(cr, OW / 2 - e[2] / 2 + slide, OH / 2 + 70, main, WHITE, sz, a, 12)
    w = 420 * ss(0.1, 0.4, u)
    cr.set_source_rgba(*GOLD, a); cr.rectangle(OW / 2 - w / 2, OH / 2 + 110, w, 8); cr.fill()


# ------------------------------------------------------------------ frame
_THUMB = {}


def thumb_card(cr, t):
    """The first half second shows the thumbnail full screen: a hook frame and the frame Buffer can use as thumbnail."""
    p = os.environ.get("LONG_THUMB", "")
    if not p or not os.path.exists(p) or t >= 0.55:
        return False
    if p not in _THUMB:
        _THUMB[p] = cairo.ImageSurface.create_from_png(p)
    img = _THUMB[p]
    cr.save(); cr.scale(OW / img.get_width(), OH / img.get_height()); cr.set_source_surface(img, 0, 0); cr.paint(); cr.restore()
    return True


def frame(cr, t, segs, env, chapters, total, script):
    if thumb_card(cr, t):
        return
    for c0, c1, title in chapters:
        if c0 <= t < c1:
            chapter_card(cr, title, t, c0, c1)
            return
    seg, sh = shot_at(segs, t)
    LIVE["t"] = t
    voice = N.mouth_at(env, t)
    sp = seg.get("speaker")            # the narrator speaks with closed mouths; only dialogue moves a mouth
    talk = voice if sp == "sam" else 0.0
    seg = dict(seg, otalk=voice if sp == "other" else 0.0)
    blink = 1.0 if (t % 3.1) < 0.12 else 0.0
    cx, cy, vw, roll = camera(seg, sh, t)
    s = OW / vw
    cr.save()
    cr.translate(OW / 2, OH / 2); cr.rotate(roll); cr.scale(s, s); cr.translate(-cx, -cy)
    cr.save(); cr.translate(-500, 0)            # backdrop wider than the world, so tilted shots never show its edge
    backdrops.draw(cr, seg.get("setting", "bedroom"), t, G)
    cr.restore()
    h0, h1 = target(seg, sh)
    ambient.scenery(cr, seg.get("setting", "bedroom"), t, G, WW)
    if seg.get("people", True):
        ambient.people(cr, seg.get("setting", "bedroom"), t, G, WW, (h0[0] + h1[0]) / 2, seg["scene"])
    cr.translate(OX, 0)
    sg = seg
    if seg["scene"] == "closing":                  # the Shorts' close-up ending is replaced by the camera's own close-up
        N.sunrise(cr, 0.8); sg = dict(seg, scene="talk")
    N.scene(cr, sg, t, talk, blink, bg=False)
    cr.restore()
    if seg["scene"] == "run":
        speed_lines(cr, t, 1.0)
    vignette(cr)
    bars(cr)
    if seg.get("label"):
        stamp(cr, seg["label"], t, seg["t0"])
    if t < seg["t1"] + 0.15:
        subtitles(cr, seg, t)
    if t > total - 2.6:
        a = ss(total - 2.6, total - 2.1, t)
        font(cr, 72); txt = script.get("cta", ""); e = cr.text_extents(txt)
        outlined(cr, OW / 2 - e[2] / 2, OH / 2, txt, GOLD, 72, a, 12)
    fl = 1 - ss(sh["t0"], sh["t0"] + 0.1, t)      # tiny flash on every cut
    if fl > 0 and sh["t0"] > 1:
        cr.set_source_rgba(1, 1, 1, 0.18 * fl); cr.paint()
    for c0, c1, _ in chapters:                      # white flash out of a chapter card
        f = 1 - ss(c1, c1 + 0.25, t)
        if 0 < f < 1 and t >= c1:
            cr.set_source_rgba(1, 1, 1, 0.8 * f); cr.paint()
    fo = ss(total - 0.6, total, t) + (1 - ss(0.55, 0.8, t))
    if fo > 0:
        cr.set_source_rgba(0, 0, 0, min(1, fo)); cr.paint()


# ------------------------------------------------------------------ audio
def mix_audio(voice, total, music, out_wav, tmp):
    buf = np.zeros(int((total + 1) * SR), np.float32)
    for t0, a in voice:
        k = int(t0 * SR); buf[k:k + len(a)] += a[: len(buf) - k]
    vw = os.path.join(tmp, "voice.wav")
    import wave
    with wave.open(vw, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(buf, -1, 1) * 32767).astype(np.int16).tobytes())
    if music and os.path.exists(music):
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", vw, "-stream_loop", "-1", "-i", music, "-filter_complex",
               f"[0:a]aresample=44100,loudnorm=I=-16:TP=-1.5[v];"
               f"[1:a]atrim=0:{total:.2f},aresample=44100,volume=0.13,afade=t=in:d=1.5,afade=t=out:st={total - 3:.2f}:d=3[m];"
               f"[v][m]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[o]", "-map", "[o]", "-ac", "2", "-t", f"{total:.2f}", out_wav]
    else:
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", vw, "-af", "loudnorm=I=-14:TP=-1.5", "-ac", "2", "-ar", "44100", out_wav]
    subprocess.run(cmd, check=True)


# ------------------------------------------------------------------ render
def render_part(args):
    script_p, ndir, f0, f1, out = args
    script = json.load(open(script_p))
    segs, env, chapters, _, total = build(script, ndir)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, OW, OH)
    cr = cairo.Context(surf)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{OW}x{OH}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                           "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
    for i in range(f0, f1):
        cr.save(); cr.set_source_rgb(0, 0, 0); cr.paint()
        frame(cr, i / FPS, segs, env, chapters, total, script); cr.restore()
        surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close()
    if ff.wait() != 0:
        raise SystemExit("ffmpeg falló")
    os.replace(out + ".tmp.mp4", out)
    return out


# ------------------------------------------------------------------ thumbnail (1280x720): before / after split
def thumbnail(script, out):
    th = dict(left="DAY 1", right="DAY 365", text="ONE PROMISE", left_emo="crying", right_emo="joy",
              left_set="park_night", right_set="rooftop", left_scene="sad", right_scene="summit")
    th.update(script.get("thumb", {}))
    TW, TH = 1280, 720
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, TW, TH); cr = cairo.Context(surf)
    for side in (0, 1):
        cr.save()
        cr.rectangle(side * TW / 2, 0, TW / 2, TH); cr.clip()
        seg = dict(scene=th["right_scene" if side else "left_scene"], setting=th["right_set" if side else "left_set"],
                   emo=th["right_emo" if side else "left_emo"], t0=0, dur=3, text="")
        h = N.scene(cairo.Context(cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None)), seg, 2.0, 0.0, 0.0, bg=False)
        hx, hy = h[0] + OX, h[1]
        vw = 900
        s = TW / 2 / vw * 1.0
        cr.translate(side * TW / 2 + TW / 4, TH * 0.56); cr.scale(s * 1.6, s * 1.6); cr.translate(-hx, -(hy + 30))
        cr.save(); cr.translate(-500, 0); backdrops.draw(cr, seg["setting"], 2.0, G); cr.restore()
        cr.translate(OX, 0)
        if seg["scene"] == "summit": N.sunrise(cr, 1.0)
        N.scene(cr, seg, 2.0, 0.6, 0.0, bg=False)
        cr.restore()
        if side == 0:
            cr.set_source_rgba(0.05, 0.08, 0.25, 0.35); cr.rectangle(0, 0, TW / 2, TH); cr.fill()
    cr.set_source_rgb(1, 1, 1); cr.move_to(TW / 2 - 6, 0); cr.line_to(TW / 2 + 6, 0); cr.line_to(TW / 2 + 6, TH); cr.line_to(TW / 2 - 6, TH); cr.fill()
    # arrow
    cr.save(); cr.translate(TW / 2, TH * 0.46)
    cr.set_source_rgb(*hexc("#e2483d")); cr.move_to(-70, -40); cr.line_to(20, -40); cr.line_to(20, -80); cr.line_to(90, 0)
    cr.line_to(20, 80); cr.line_to(20, 40); cr.line_to(-70, 40); cr.close_path(); cr.fill_preserve()
    cr.set_source_rgb(1, 1, 1); cr.set_line_width(6); cr.stroke(); cr.restore()
    for side, txt in ((0, th["left"]), (1, th["right"])):
        font(cr, 74); e = cr.text_extents(txt)
        x = side * TW / 2 + TW / 4 - e[2] / 2
        cr.set_source_rgb(*hexc("#e2483d") if side == 0 else GOLD); cr.rectangle(x - 22, 40, e[2] + 44, 96); cr.fill()
        cr.set_source_rgb(1, 1, 1) if side == 0 else cr.set_source_rgb(0.08, 0.08, 0.1)
        cr.move_to(x - e[0], 112); cr.show_text(txt); cr.new_path()
    sz = 118; font(cr, sz)
    while cr.text_extents(th["text"])[2] > TW - 120:
        sz -= 6; font(cr, sz)
    e = cr.text_extents(th["text"])
    outlined(cr, TW / 2 - e[2] / 2 - e[0], TH - 52, th["text"], (1, 1, 1), sz, 1.0, 16)
    surf.write_to_png(out)


def main():
    a = sys.argv
    script_p, ndir, out = a[1], a[2], a[3]
    music = a[4] if len(a) > 4 and not a[4].startswith("--") else ""
    script = json.load(open(script_p))
    segs, env, chapters, voice, total = build(script, ndir)
    backdrops.W = WW + 1000
    if "--thumb" in a:
        thumbnail(script, a[a.index("--thumb") + 1]); print("miniatura lista"); return
    if "--stills" in a:
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, OW, OH); cr = cairo.Context(surf)
        for t in [float(x) for x in a[a.index("--stills") + 1].split(",")]:
            cr.save(); cr.set_source_rgb(0, 0, 0); cr.paint(); frame(cr, t, segs, env, chapters, total, script); cr.restore()
            surf.write_to_png(out.replace(".mp4", f"_{t:07.2f}.png"))
        print("total", round(total, 1), "s"); return
    thumb = out.replace(".mp4", "_thumb.png")
    thumbnail(script, thumb)
    os.environ["LONG_THUMB"] = os.path.abspath(thumb)
    jobs = int(a[a.index("--jobs") + 1]) if "--jobs" in a else os.cpu_count() or 2
    nf = int(total * FPS)
    tmp = out + "_parts"; os.makedirs(tmp, exist_ok=True)
    step = math.ceil(nf / jobs)
    parts = [(script_p, ndir, k, min(nf, k + step), os.path.join(tmp, f"p{k // step:02d}.mp4")) for k in range(0, nf, step)]
    from multiprocessing import Pool
    with Pool(jobs) as p:
        files = p.map(render_part, parts)
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in files))
    vid = os.path.join(tmp, "video.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)
    aw = os.path.join(tmp, "audio.wav")
    mix_audio(voice, total, music, aw, tmp)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", aw, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
    # chapters for the YouTube description
    chs = ["0:00 Intro"] + [f"{int(c0 // 60)}:{int(c0 % 60):02d} {title.split(' · ')[-1].title()}" for c0, _, title in chapters]
    open(out.replace(".mp4", "_chapters.txt"), "w").write("\n".join(chs) + "\n")
    print("listo", out, round(total / 60, 1), "min")


if __name__ == "__main__":
    main()
