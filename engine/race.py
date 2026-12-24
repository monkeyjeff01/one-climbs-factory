"""Scene 'The Race': 4 runners in stacked lanes of a dark arena race to a lit finish line.
Roles: winner (steady pace, finishes), sprinter (fast start, burns out, hands on knees, sits),
distracted (stops to look at the phone, wanders), comfort (stops at the comfort-zone stand and sits).
The winner is drawn in the hero colour, so he wears Sam's orange vest.
Usage: python3 race.py episode.json out_dir [--stills t1,t2]
"""
import json, math, os, subprocess, sys
import numpy as np, cv2, cairocffi as cairo
from stairs import label, text_block, hexrgb, clamp, smooth, lerp
import hands
from hands import walk, draw, blend, emo, sit_floor

FW, FH, FPS = 1080, 1920, 30
SC = 0.56
LANES = [650, 985, 1320, 1655]          # ground line of each lane (top to bottom)
X0, XEND = 110, 930
HERO = (0.95, 0.95, 0.97)
GREY = (0.78, 0.79, 0.82)


def track(role, T, stop):
    xs, x, n = [], X0, int(T * FPS)
    for i in range(n):
        t = i / FPS
        if t < 0.6: v = 0
        elif role == "winner": v = (XEND - X0) / (T - 6.0)
        elif role == "sprinter": v = 95 * clamp(1 - (t - stop) / 1.2) if t > stop else 95
        elif role == "distracted": v = (60 if t < stop else 10 * (1 - smooth((t - stop - 2) / 2)))
        elif role == "comfort": v = 58 if t < stop else 0
        else: v = 50
        x += v / FPS; xs.append(x)
    return xs


def phone(sh):
    return dict(elb0=(sh[0] + 30, sh[1] + 80), hand0=(sh[0] + 58, sh[1] + 30), elb1=(sh[0] + 22, sh[1] + 85), hand1=(sh[0] + 50, sh[1] + 36))


def knees(sh):   # hands on knees, out of breath
    return dict(elb0=(sh[0] + 40, sh[1] + 70), hand0=(sh[0] + 70, sh[1] + 140), elb1=(sh[0] + 30, sh[1] + 75), hand1=(sh[0] + 60, sh[1] + 145))


def runner(c, x, g, t, role, state, col, k):
    """Draws one runner; returns head position (screen)."""
    hands.LIVE["t"] = t + k * 1.7
    face = None
    if state == "run":
        speed = 2.0 if role != "sprinter" else 2.9
        P = walk(t * 2 * math.pi * speed / 2.2, amp=1.55, lean=0.28)
        face = emo("proud" if role == "winner" else "smile", t)
    elif state == "tired":
        P = walk(0, amp=0, lean=0.55, arms=knees); face = emo("tired", t)
    elif state == "sit":
        P = sit_floor(); face = emo("sad" if role == "sprinter" else "smile", t)
    elif state == "phone":
        P = walk(t * 1.2, amp=0.25, lean=0.12, arms=phone); face = emo("smile", t)
    else:
        P = walk(0, amp=0); face = emo("calm", t)
    j = draw(c, P, x, g, scale=SC, col=col, face=face)
    if state == "phone":   # glowing phone
        hx, hy = j["hand0"]
        gg = cairo.RadialGradient(hx + 6, hy - 10, 0, hx + 6, hy - 10, 60)
        gg.add_color_stop_rgba(0, .7, .85, 1, .5); gg.add_color_stop_rgba(1, .7, .85, 1, 0)
        c.set_source(gg); c.arc(hx + 6, hy - 10, 60, 0, 6.29); c.fill()
        c.rectangle(hx - 2, hy - 26, 16, 26); c.set_source_rgb(.75, .9, 1); c.fill()
    return j["head"]


def comfort_stand(c, x, g, a=1.0):
    """A small 'comfort zone' kiosk with a lit awning and a chair."""
    c.save(); c.translate(x, g)
    c.rectangle(-70, -150, 140, 150); c.set_source_rgba(.22, .22, .24, a); c.fill()
    for i in range(7):
        c.rectangle(-80 + i * 23, -185, 23, 35); c.set_source_rgba(*((.85, .85, .88) if i % 2 else (.35, .35, .38)), a); c.fill()
    gg = cairo.RadialGradient(0, -120, 0, 0, -120, 180)
    gg.add_color_stop_rgba(0, 1, .85, .55, .35 * a); gg.add_color_stop_rgba(1, 1, .85, .55, 0)
    c.set_source(gg); c.arc(0, -120, 180, 0, 6.29); c.fill()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(20)
    e = c.text_extents("COMFORT ZONE"); c.move_to(-e[2] / 2 - e[0], -195); c.set_source_rgba(1, .86, .55, a); c.show_text("COMFORT ZONE")
    c.restore()


def render(cfg, out, stills=None):
    os.makedirs(out, exist_ok=True)
    T = cfg["duration"]; n = int(T * FPS)
    chars = cfg["characters"]
    stops = {ch["role"]: ch.get("stop", 6.0) for ch in chars}
    tracks = [track(ch["role"], T, stops[ch["role"]]) for ch in chars]
    frames = set(range(n)) if not stills else {int(s * FPS) for s in stills}
    ff = None
    if not stills:
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{FW}x{FH}",
                               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                               "-pix_fmt", "yuv420p", os.path.join(out, "video_tmp.mp4")], stdin=subprocess.PIPE)
    for i in range(n):
        if i not in frames: continue
        t = i / FPS
        frame = np.zeros((FH, FW, 4), np.uint8)
        s = cairo.ImageSurface.create_for_data(memoryview(frame.reshape(-1)), cairo.FORMAT_ARGB32, FW, FH, FW * 4)
        c = cairo.Context(s)
        g = cairo.LinearGradient(0, 0, 0, FH)
        g.add_color_stop_rgb(0, .07, .07, .08); g.add_color_stop_rgb(1, .02, .02, .025); c.set_source(g); c.paint()
        # stadium lights
        for lx in (180, 540, 900):
            lg = cairo.RadialGradient(lx, 520, 0, lx, 520, 420)
            lg.add_color_stop_rgba(0, 1, 1, 1, .10); lg.add_color_stop_rgba(1, 1, 1, 1, 0)
            c.set_source(lg); c.paint()
        # finish line glow
        fg = cairo.LinearGradient(XEND - 120, 0, XEND + 60, 0)
        fg.add_color_stop_rgba(0, 1, .9, .6, 0); fg.add_color_stop_rgba(1, 1, .9, .6, .18)
        c.set_source(fg); c.rectangle(XEND - 120, 560, 200, 1200); c.fill()
        labs = []
        for li, (ch, xs) in enumerate(zip(chars, tracks)):
            gy = LANES[li]
            # lane: dark track with a gold line and the finish checker
            c.rectangle(0, gy, FW, 46); c.set_source_rgb(.13, .13, .14); c.fill()
            c.move_to(0, gy + 1); c.line_to(FW, gy + 1); c.set_source_rgb(.78, .62, .3); c.set_line_width(4); c.stroke()
            for k in range(6):
                c.rectangle(XEND + 20, gy + k * 8 - 4, 8, 8); c.set_source_rgb(*((1, 1, 1) if k % 2 else (.1, .1, .1))); c.fill()
                c.rectangle(XEND + 28, gy + k * 8 - 4, 8, 8); c.set_source_rgb(*((.1, .1, .1) if k % 2 else (1, 1, 1))); c.fill()
            role = ch["role"]; x = xs[i]; stop = stops[role]
            if role == "comfort":
                comfort_stand(c, X0 + 58 * (stop - 0.6) + 190, gy)
            state = "run"
            if role == "sprinter" and t > stop + 0.8: state = "tired" if t < stop + 4 else "sit"
            if role == "distracted" and t > stop: state = "phone"
            if role == "comfort" and t > stop + 0.3: state = "sit"
            if role == "winner" and x >= XEND - 5: state = "stand"
            col = HERO if role == "winner" else GREY
            hd = runner(c, min(x, XEND), gy, t, role, state, col, li)
            labs.append((hd[0], hd[1] - 36, f"{li + 1}. {ch['name']}", hexrgb(ch["label"]), 1.0))
            if role == "winner" and x >= XEND - 5:   # confetti of light at the finish
                ft = t - (T - 6.0)
                for k in range(14):
                    a_ = k * 0.45 + ft * 2
                    c.arc(XEND + math.cos(a_) * (40 + ft * 40), gy - 140 + math.sin(a_) * (30 + ft * 30), 4, 0, 6.29)
                    c.set_source_rgba(1, .85, .4, max(0, 1 - ft / 3)); c.fill()
        for x, y, txt, col, a in labs: label(c, x, y, txt, col, a, 30)
        ha = smooth(t / .4) * (1 - smooth((t - 2.6) / .3))
        if ha > 0: text_block(c, cfg["hook"], 230, 68, ha, [hexrgb(x) for x in cfg["hook_colors"]])
        for m in cfg.get("mid", []):
            ma = smooth((t - m["t"]) / .3) * (1 - smooth((t - m["t"] - m.get("dur", 3.0)) / .4))
            if ma > 0: text_block(c, m["lines"], 230, 62, ma, [hexrgb(x) for x in m["colors"]])
        ea = smooth((t - (T - 3.8)) / .6)
        if ea > 0: text_block(c, cfg["ending"], 200, 56, ea, [hexrgb(x) for x in cfg["ending_colors"]])
        s.flush()
        if stills: cv2.imwrite(os.path.join(out, f"still_{t:05.2f}.jpg"), frame[:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 88])
        else: ff.stdin.write(frame.tobytes())
    if ff:
        ff.stdin.close(); ff.wait(); os.replace(os.path.join(out, "video_tmp.mp4"), os.path.join(out, "video.mp4"))


if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1]))
    st = [float(v) for v in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
    render(cfg, sys.argv[2], st)
