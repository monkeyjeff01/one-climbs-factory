"""One Climbs NARRATED short: first-person story, the stick figure talks (mouth follows the voice),
blinks, shows emotions, and every line of the script is its own scene. Word-by-word subtitles.
Usage: narrated.py script.json narration_dir out.mp4 [music.mp3] [--stills t1,t2]"""
import json, math, os, random, subprocess, sys, wave
import numpy as np
import cairocffi as cairo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stairs, backdrops, grade, cast
from hands import walk, sit_floor, draw, blend, ss, lerp, hexc, mixc, emo, reach

W, H, FPS = 1080, 1920, 30
G = 1500
WHITE = (0.95, 0.95, 0.97)
GOLD = hexc("#ffcf5a")
PAD = 0.28      # silence after every line


# ------------------------------------------------------------------ audio
def read_wav(p):
    with wave.open(p) as w:
        sr, n, ch, sw = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(n)
    if sw == 2:
        a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    elif sw == 4:
        a = np.frombuffer(raw, np.int32).astype(np.float32) / 2 ** 31
    else:
        a = np.frombuffer(raw, np.uint8).astype(np.float32) / 128 - 1
    if ch > 1:
        a = a.reshape(-1, ch).mean(1)
    return a, sr


def build_timeline(script, ndir):
    segs, t = [], 0.4
    env = []
    for i, ln in enumerate(script["lines"]):
        p = os.path.join(ndir, f"{i:02d}.wav")
        a, sr = read_wav(p)
        d = len(a) / sr
        hop = sr // FPS
        frames = [float(np.sqrt(np.mean(a[k:k + hop] ** 2))) for k in range(0, len(a), hop)]
        segs.append(dict(ln, i=i, t0=t, t1=t + d, dur=d, wav=p))
        env.append((t, frames))
        t += d + PAD
    return segs, env, t + 2.6          # room for the call to action at the end


def mouth_at(env, t):
    for t0, fr in env:
        k = int((t - t0) * FPS)
        if 0 <= k < len(fr):
            peak = max(fr) or 1
            return min(1.0, (fr[k] / peak) * 1.4)
    return 0.0


# ------------------------------------------------------------------ props
def clock(cr, x, y, txt, ring, t, s=1.0):
    sh = math.sin(t * 60) * 6 * ring
    if ring > 0:
        g = cairo.RadialGradient(x, y, 0, x, y, 220 * s); g.add_color_stop_rgba(0, 1, 0.3, 0.3, 0.45 * ring); g.add_color_stop_rgba(1, 1, 0.3, 0.3, 0)
        cr.set_source(g); cr.arc(x, y, 220 * s, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*hexc("#0f1124")); cr.rectangle(x - 150 * s + sh, y - 70 * s, 300 * s, 140 * s); cr.fill()
    cr.set_source_rgba(0.6, 0.65, 0.85, 1); cr.set_line_width(7 * s); cr.rectangle(x - 150 * s + sh, y - 70 * s, 300 * s, 140 * s); cr.stroke()
    cr.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(96 * s)
    e = cr.text_extents(txt); cr.move_to(x - e[2] / 2 - e[0] + sh, y + 34 * s)
    cr.set_source_rgb(1, 0.3 if ring > 0.2 and (t % 0.5) < 0.25 else 0.85, 0.3 if ring > 0.2 else 0.5); cr.show_text(txt); cr.new_path()


def bed(cr, x=40, top=G - 250):
    cr.set_source_rgb(*hexc("#5b4636")); cr.rectangle(x, top + 70, 600, 180); cr.fill()
    cr.set_source_rgb(*hexc("#4a382b")); cr.rectangle(x, top - 170, 36, 420); cr.fill()
    cr.set_source_rgb(*hexc("#c9c7f0")); cr.rectangle(x + 36, top, 564, 80); cr.fill()
    cr.set_source_rgb(*hexc("#eeedff")); cr.rectangle(x + 48, top - 48, 150, 52); cr.fill()


def sunrise(cr, a):
    if a <= 0: return
    g = cairo.RadialGradient(W * 0.7, G - 380, 0, W * 0.7, G - 380, 700)
    g.add_color_stop_rgba(0, 1, 0.85, 0.5, 0.75 * a); g.add_color_stop_rgba(1, 1, 0.6, 0.3, 0)
    cr.set_source(g); cr.paint()


def lying(cr, x, y, sc, face):
    cr.save(); cr.translate(x, y); cr.rotate(-math.pi / 2)
    j = draw(cr, walk(0, amp=0), 0, 0, scale=sc, col=WHITE, face=face)
    cr.restore()
    return j


# ------------------------------------------------------------------ scenes
def scene(cr, seg, t, talk, blink, bg=True):
    lt = t - seg["t0"]; u = min(1.0, max(0.0, lt / max(0.1, seg["dur"])))
    sc_name = seg["scene"]
    if seg.get("with") and sc_name in ("talk", "friends"):
        sc_name = "meet"                 # a named character is in the scene: face to face
    face = emo(seg.get("emo", "calm"), t)
    face["talk"] = talk
    face["blink"] = blink
    face["head_scale"] = 1.55
    if talk > 0.06:
        face.pop("smile", None)
    if bg:
        backdrops.draw(cr, seg.get("setting", "bedroom"), t, G)
        grade.apply(cr)
    head = None
    ck = seg.get("clock")
    if sc_name == "hook":
        if ck:
            clock(cr, W / 2, 760, ck, 1.0, t, 1.3)
        head = draw(cr, walk(0, amp=0), 480, G, scale=1.25, col=WHITE, face=face)["head"]
    elif sc_name == "talk":
        head = draw(cr, walk(0, amp=0, lean=0.05 * math.sin(t * 2)), 470, G, scale=1.25, col=WHITE, face=face)["head"]
    elif sc_name == "walk":
        head = draw(cr, walk(t * 6, amp=1, lean=0.1), lerp(180, 880, u), G, scale=1.15, col=WHITE, face=face)["head"]
    elif sc_name == "sad":
        P = sit_floor(); P = {k: (v[0], v[1] + (20 if k in ("head", "sh") else 0)) for k, v in P.items()}
        head = draw(cr, P, 450, G, scale=1.2, col=(0.85, 0.85, 0.9), face=face)["head"]
    elif sc_name == "phone":
        arms = lambda sh: dict(elb0=(sh[0] + 40, sh[1] + 70), hand0=(sh[0] + 80, sh[1] - 10), elb1=(sh[0] - 10, sh[1] + 85), hand1=(sh[0], sh[1] + 165))
        j = draw(cr, walk(0, amp=0, arms=arms), 470, G, scale=1.2, col=WHITE, face=face)
        hx, hy = j["hand0"]
        g = cairo.RadialGradient(hx, hy, 0, hx, hy, 140); g.add_color_stop_rgba(0, .45, .75, 1, .55); g.add_color_stop_rgba(1, .45, .75, 1, 0)
        cr.set_source(g); cr.arc(hx, hy, 140, 0, 2 * math.pi); cr.fill()
        cr.set_source_rgb(0, 0, 0); cr.rectangle(hx - 18, hy - 32, 36, 62); cr.fill()
        cr.set_source_rgb(.55, .82, 1); cr.rectangle(hx - 14, hy - 28, 28, 52); cr.fill()
        head = j["head"]
    elif sc_name == "read":
        arms = lambda sh: dict(elb0=(sh[0] + 50, sh[1] + 75), hand0=(sh[0] + 95, sh[1] + 20), elb1=(sh[0] + 40, sh[1] + 85), hand1=(sh[0] + 90, sh[1] + 30))
        j = draw(cr, walk(0, amp=0, arms=arms), 470, G, scale=1.2, col=WHITE, face=face)
        hx, hy = j["hand0"]
        cr.set_source_rgb(*hexc("#7a3b2e")); cr.rectangle(hx - 10, hy - 50, 90, 70); cr.fill()
        cr.set_source_rgb(*hexc("#f4ecd8")); cr.rectangle(hx - 2, hy - 44, 74, 58); cr.fill()
        head = j["head"]
    elif sc_name == "lift":
        up = 0.72 + 0.28 * math.sin(t * 3)
        arms = lambda sh: dict(elb0=(sh[0] + 60, sh[1] + 20 - 80 * up), hand0=(sh[0] + 40, sh[1] - 60 - 140 * up),
                               elb1=(sh[0] - 50, sh[1] + 20 - 80 * up), hand1=(sh[0] - 30, sh[1] - 60 - 140 * up))
        j = draw(cr, walk(0, amp=0, arms=arms), 500, G, scale=1.2, col=WHITE, face=face)
        (ax, ay), (bx, by) = j["hand0"], j["hand1"]
        cr.set_source_rgb(.8, .8, .85); cr.set_line_width(12); cr.move_to(ax + 120, ay); cr.line_to(bx - 120, by); cr.stroke()
        for xx in (ax + 120, bx - 120):
            cr.set_source_rgb(.1, .1, .12); cr.rectangle(xx - 18, ay - 60, 36, 120); cr.fill()
        head = j["head"]
    elif sc_name == "crowd":
        for k, fx in enumerate((760, 900, 1030)):
            arms = lambda sh: dict(elb0=(sh[0] + 50, sh[1] + 40), hand0=(sh[0] + 110, sh[1] + 20), elb1=(sh[0] - 10, sh[1] + 85), hand1=(sh[0], sh[1] + 165))
            draw(cr, walk(0, amp=0, arms=arms), fx, G, scale=0.9, mirror=True, col=(0.7, 0.72, 0.78), face=dict(emo("smug", t), talk=seg.get("otalk", 0.0) * (1.0 if k == 1 else 0.0)))
        head = draw(cr, walk(0, amp=0), 380, G, scale=1.15, col=WHITE, face=face)["head"]
    elif sc_name == "alarm":
        bed(cr); clock(cr, 800, 900, ck or "5:00", 1.0, t)
        head = lying(cr, 560, G - 245, 0.9, face)["head"]
        cr.set_source_rgba(*hexc("#9f9de0"), 1); cr.rectangle(280, G - 290, 360, 120); cr.fill()
        head = (560 - 405 * 0.9 + 40, G - 250)
    elif sc_name == "sit_up":
        bed(cr); clock(cr, 800, 900, ck or "5:01", 0.0, t)
        P = blend(sit_floor(), walk(0, amp=0), ss(0.6, 0.95, u))
        head = draw(cr, P, lerp(470, 640, ss(0.6, 0.95, u)), lerp(G - 190, G, ss(0.6, 0.95, u)), scale=1.1, col=WHITE, face=face)["head"]
    elif sc_name == "desk":
        cr.set_source_rgba(0, 0, 0, 0.15); cr.paint()
        P = walk(0, amp=0, lean=0.25 + 0.1 * math.sin(t * 2))
        head = draw(cr, P, 520, G, scale=1.2, col=WHITE, face=face)["head"]
        stairs.label(cr, head[0] + 120, head[1] - 60, "Z z z", (0.8, 0.85, 1), 0.5 + 0.5 * math.sin(t * 3), 44)
    elif sc_name == "wake_early":
        bed(cr); clock(cr, 800, 900, ck or "4:58", 0.0, t)
        P = sit_floor()
        head = draw(cr, P, 470, G - 190, scale=1.1, col=WHITE, face=face)["head"]
        if seg.get("note"): stairs.label(cr, 800, 1040, seg["note"], GOLD, 1, 40)
    elif sc_name == "run":
        x = lerp(160, 900, u)
        P = walk(t * 9, amp=1.5, lean=0.3)
        s = math.sin(t * 9)
        P.update(elb0=(P["sh"][0] - 40 * s, P["sh"][1] + 80), hand0=(P["sh"][0] - 40 * s + 45, P["sh"][1] + 40),
                 elb1=(P["sh"][0] + 40 * s, P["sh"][1] + 80), hand1=(P["sh"][0] + 40 * s + 45, P["sh"][1] + 40))
        head = draw(cr, P, x, G, scale=1.05, col=WHITE, face=face)["head"]
    elif sc_name == "friends":
        for k, fx in enumerate((790, 960)):
            draw(cr, walk(0, amp=0), fx, G, scale=0.95, mirror=True, col=(0.72, 0.74, 0.8), face=dict(emo("surprised" if lt > 0.8 else "doubt", t), talk=seg.get("otalk", 0.0) * (1.0 if k == 0 else 0.0)))
        head = draw(cr, walk(0, amp=0), 400, G, scale=1.15, col=WHITE, face=face)["head"]
    elif sc_name in ("meet", "hug", "walk_with") or (sc_name in ("talk", "friends") and seg.get("with")):
        who = seg.get("with", "friend")
        ofc = dict(emo(seg.get("oemo", "smile"), t), talk=seg.get("otalk", 0.0), blink=1.0 if ((t + 1.3) % 3.4) < 0.12 else 0.0, head_scale=1.55)
        if sc_name == "hug":            # they walk into each other's arms
            k = ss(0.0, 0.9, lt)
            hug = lambda sh: dict(elb0=(sh[0] + 70, sh[1] + 30), hand0=(sh[0] + 110, sh[1] - 10), elb1=(sh[0] + 60, sh[1] + 40), hand1=(sh[0] + 100, sh[1]))
            P = blend(walk(0, amp=0), walk(0, amp=0, lean=0.12, arms=hug), k)
            cast.person(cr, who, P, lerp(780, 600, k), G, 1.15, ofc, mirror=True)
            head = draw(cr, P, lerp(300, 470, k), G, scale=1.15, col=WHITE, face=face)["head"]
            if k > 0.8:
                hx = (head[0] + 600) / 2
                cr.set_source_rgba(1, 0.4, 0.55, ss(0.8, 1.2, lt))
                cr.save(); cr.translate(hx + 60, head[1] - 120 - 20 * ((t * 0.8) % 1)); cr.scale(3, 3)
                cr.move_to(0, 6); cr.curve_to(-14, -4, -8, -16, 0, -8); cr.curve_to(8, -16, 14, -4, 0, 6); cr.fill(); cr.restore()
        elif sc_name == "walk_with":    # walking side by side
            x = lerp(220, 760, u)
            cast.person(cr, who, walk(t * 6 + 1.0, amp=0.9, lean=0.06), x - 170, G, 1.1, ofc)
            head = draw(cr, walk(t * 6, amp=1, lean=0.1), x, G, scale=1.15, col=WHITE, face=face)["head"]
        else:                           # meet / talk face to face
            cast.person(cr, who, walk(0, amp=0, lean=0.04 * math.sin(t * 1.7)), 720, G, 1.15, ofc, mirror=True)
            head = draw(cr, walk(0, amp=0, lean=0.05 * math.sin(t * 2)), 360, G, scale=1.15, col=WHITE, face=face)["head"]
    elif sc_name == "summit":
        sunrise(cr, ss(0, 1.2, lt))
        up = ss(0.4, 1.2, lt)
        arms = dict(elb0=(-30, -400), hand0=(-60, -480), elb1=(70, -400), hand1=(100, -480))
        P = walk(0, amp=0); P = blend(P, dict(P, **arms), up)
        head = draw(cr, P, W / 2, G, scale=1.25, col=WHITE, face=face)["head"]
    else:   # closing: close-up, the figure talks to the camera
        sunrise(cr, 0.8)
        cr.save(); z = lerp(1.6, 1.8, u); cr.translate(W / 2, G); cr.scale(z, z); cr.translate(-W / 2, -G + 250)
        draw(cr, walk(0, amp=0), W / 2 - 60, G, scale=1.2, col=WHITE, face=face)
        cr.restore()
        head = (W / 2, 600)
    if seg.get("pet") == "dog" and head is not None:
        moving = sc_name in ("walk", "walk_with", "run")
        dx = -150 if moving else -190
        cast.dog(cr, head[0] + dx, G, 1.35, t, moving=moving, happy=seg.get("emo") not in ("sad", "crying", "despair"))
    return head


def subtitles(cr, seg, t):
    words = seg["text"].split()
    lt = t - seg["t0"]
    k = min(len(words) - 1, int(len(words) * max(0.0, lt) / max(0.1, seg["dur"])))
    lines, cur = [], []
    cr.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(62)
    for i, w in enumerate(words):
        test = " ".join(x for _, x in cur + [(i, w)])
        if cur and cr.text_extents(test)[2] > W - 140:
            lines.append(cur); cur = []
        cur.append((i, w))
    lines.append(cur)
    y0 = 1710 - (len(lines) - 1) * 40
    for li, ln in enumerate(lines):
        txt = " ".join(w for _, w in ln)
        x = W / 2 - cr.text_extents(txt)[2] / 2
        for i, w in ln:
            cr.move_to(x, y0 + li * 80); cr.text_path(w)
            cr.set_source_rgba(0, 0, 0, 0.9); cr.set_line_width(10); cr.stroke_preserve()
            cr.set_source_rgb(*(GOLD if i == k else (WHITE if i < k else (0.85, 0.85, 0.88)))); cr.fill()
            x += cr.text_extents(w + " ")[4]


def frame(cr, t, segs, env, total, script):
    seg = segs[0]
    for s_ in segs:
        if t >= s_["t0"] - 0.05: seg = s_
    talk = mouth_at(env, t)
    blink = 1.0 if (t % 3.1) < 0.12 else 0.0
    cr.save()
    z = 1.0 + 0.05 * ss(seg["t0"], seg["t0"] + seg["dur"] + PAD, t)   # slow push-in on every scene
    cr.translate(W / 2, H / 2); cr.scale(z, z); cr.translate(-W / 2, -H / 2)
    scene(cr, seg, t, talk, blink)
    cr.restore()
    stairs.FW = W
    if seg.get("label"):
        stairs.label(cr, W / 2, 300, seg["label"], GOLD, ss(seg["t0"], seg["t0"] + 0.3, t), 76)
    if t < seg["t1"] + 0.2:
        subtitles(cr, seg, t)
    ca = ss(total - 2.4, total - 1.9, t)
    if ca > 0:
        stairs.text_block(cr, [script.get("cta", "")], 1620, 64, ca, [GOLD])
    cut = 1 - ss(seg["t0"] - 0.05, seg["t0"] + 0.12, t)       # quick flash between scenes
    if cut > 0 and seg["i"] > 0:
        cr.set_source_rgba(1, 1, 1, 0.35 * cut); cr.paint()
    fo = ss(total - 0.5, total, t) + (1 - ss(0, 0.3, t))
    if fo > 0:
        cr.set_source_rgba(0, 0, 0, min(1, fo)); cr.paint()


def mix_audio(segs, total, music, out_wav):
    inputs, filt = [], []
    for k, s_ in enumerate(segs):
        inputs += ["-i", s_["wav"]]
        filt.append(f"[{k}:a]aresample=44100,adelay={int(s_['t0'] * 1000)}|{int(s_['t0'] * 1000)},apad[v{k}]")
    n = len(segs)
    vmix = "".join(f"[v{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0,atrim=0:{total:.2f},loudnorm=I=-16:TP=-1.5[voice]"
    filt.append(vmix)
    if music and os.path.exists(music):
        st = random.Random(segs[0]["text"]).choice(range(0, 120, 4))
        inputs += ["-ss", str(st), "-t", f"{total:.2f}", "-i", music]
        filt.append(f"[{n}:a]aresample=44100,volume=0.16,afade=t=in:d=0.8,afade=t=out:st={total - 2:.2f}:d=2[bg]")
        filt.append("[voice][bg]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[out]")
    else:
        filt.append("[voice]anull[out]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", ";".join(filt), "-map", "[out]",
                    "-ac", "2", "-ar", "44100", out_wav], check=True)


def main():
    script = json.load(open(sys.argv[1]))
    ndir = sys.argv[2]
    out = sys.argv[3]
    music = sys.argv[4] if len(sys.argv) > 4 and not sys.argv[4].startswith("--") else ""
    segs, env, total = build_timeline(script, ndir)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    if "--stills" in sys.argv:
        ts = [float(x) for x in sys.argv[sys.argv.index("--stills") + 1].split(",")]
        for t in ts:
            cr.save(); frame(cr, t, segs, env, total, script); cr.restore()
            surf.write_to_png(out.replace(".mp4", f"_{t:05.2f}.png"))
        print("total", round(total, 2)); return
    tmp = out + ".video.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(int(total * FPS)):
        cr.save(); frame(cr, i / FPS, segs, env, total, script); cr.restore()
        surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close()
    if ff.wait() != 0:
        raise SystemExit("ffmpeg failed")
    aw = out + ".audio.wav"
    mix_audio(segs, total, music, aw)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-i", aw, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], check=True)
    os.remove(tmp); os.remove(aw)
    print("listo", out, round(total, 1), "s")


if __name__ == "__main__":
    main()
