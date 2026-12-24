"""Scene 'The Mountain': three climbers on one mountain path, a snowstorm halfway up.
Roles: winner (steady, reaches the summit flag), quitter (fast at first, turns back at the storm),
waiter (stays at base camp next to a 'SOMEDAY' sign). The winner wears Sam's orange vest.
Usage: python3 mountain.py episode.json out_dir [--stills t1,t2]
"""
import json, math, os, subprocess, sys
import numpy as np, cv2, cairocffi as cairo
from stairs import label, text_block, hexrgb, clamp, smooth, lerp
import hands
from hands import walk, draw, emo, sit_floor

FW, FH, FPS = 1080, 1920, 30
HERO = (0.95, 0.95, 0.97)
GREY = (0.78, 0.79, 0.82)
# zig-zag path from base camp (bottom left) to the summit (top right)
PATH = [(110, 1700), (620, 1560), (300, 1330), (760, 1150), (420, 930), (820, 740), (640, 560)]
SEG = [math.dist(PATH[k], PATH[k + 1]) for k in range(len(PATH) - 1)]
TOTAL = sum(SEG)


def at(s):
    """Point and direction (+1 right / -1 left) at distance s along the path."""
    s = clamp(s, 0, TOTAL)
    for k, L in enumerate(SEG):
        if s <= L or k == len(SEG) - 1:
            u = s / L
            (x0, y0), (x1, y1) = PATH[k], PATH[k + 1]
            return lerp(x0, x1, u), lerp(y0, y1, u), (1 if x1 > x0 else -1), math.atan2(y1 - y0, abs(x1 - x0))
        s -= L


def progress(role, t, T, storm):
    if t < 0.6: return 0.0, 1
    if role == "winner":
        return TOTAL * smooth(clamp((t - 0.6) / (T - 6.5))) ** 0.9, 1
    if role == "quitter":
        up = min(t, storm + 0.8)
        s = (up - 0.6) * TOTAL / 13.0
        if t > storm + 1.6:
            s = max(0, s - (t - storm - 1.6) * 90); return s, -1
        return s, 1
    return 0.0, 1


def mountain(c, t, storm_a):
    g = cairo.LinearGradient(0, 0, 0, FH)
    g.add_color_stop_rgb(0, .16, .17, .19); g.add_color_stop_rgb(1, .05, .05, .06); c.set_source(g); c.paint()
    # far peaks
    c.move_to(0, 1000); c.line_to(180, 760); c.line_to(330, 900); c.line_to(520, 620); c.line_to(700, 800); c.line_to(900, 600)
    c.line_to(FW, 760); c.line_to(FW, FH); c.line_to(0, FH); c.close_path(); c.set_source_rgb(.22, .23, .25); c.fill()
    # main mountain
    c.move_to(-40, FH); c.line_to(60, 1650); c.line_to(640, 470); c.line_to(1120, 1500); c.line_to(1120, FH); c.close_path()
    mg = cairo.LinearGradient(0, 470, 0, FH); mg.add_color_stop_rgb(0, .55, .56, .58); mg.add_color_stop_rgb(.25, .33, .34, .36)
    mg.add_color_stop_rgb(1, .14, .14, .15); c.set_source(mg); c.fill()
    # snow cap
    c.move_to(640, 470); c.line_to(560, 640); c.line_to(600, 620); c.line_to(640, 660); c.line_to(690, 610); c.line_to(730, 650)
    c.close_path(); c.set_source_rgb(.92, .93, .95); c.fill()
    # the path
    c.move_to(*PATH[0]); [c.line_to(*p) for p in PATH[1:]]
    c.set_source_rgba(.75, .62, .35, .55); c.set_line_width(10); c.set_dash([18, 14]); c.stroke(); c.set_dash([])
    # summit flag with a warm glow
    fx, fy = PATH[-1]
    gg = cairo.RadialGradient(fx, fy - 60, 0, fx, fy - 60, 260)
    gg.add_color_stop_rgba(0, 1, .85, .5, .35); gg.add_color_stop_rgba(1, 1, .85, .5, 0); c.set_source(gg); c.paint()
    c.move_to(fx + 20, fy); c.line_to(fx + 20, fy - 150); c.set_source_rgb(.1, .1, .1); c.set_line_width(6); c.stroke()
    wv = math.sin(t * 6) * 8
    c.move_to(fx + 20, fy - 150); c.curve_to(fx + 60, fy - 150 + wv, fx + 80, fy - 135 - wv, fx + 110, fy - 128)
    c.line_to(fx + 20, fy - 100); c.close_path(); c.set_source_rgb(1, .78, .25); c.fill()
    # base camp tent and SOMEDAY sign
    bx, by = 150, 1700
    c.move_to(bx - 110, by); c.line_to(bx - 40, by - 110); c.line_to(bx + 30, by); c.close_path(); c.set_source_rgb(.35, .36, .38); c.fill()
    bx += 150
    c.move_to(bx + 120, by); c.line_to(bx + 120, by - 120); c.set_source_rgb(.12, .12, .12); c.set_line_width(7); c.stroke()
    c.rectangle(bx + 60, by - 170, 130, 50); c.set_source_rgb(.85, .85, .87); c.fill()
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(26)
    e = c.text_extents("SOMEDAY"); c.move_to(bx + 125 - e[2] / 2 - e[0], by - 136); c.set_source_rgb(.1, .1, .1); c.show_text("SOMEDAY")


def render(cfg, out, stills=None):
    os.makedirs(out, exist_ok=True)
    T = cfg["duration"]; n = int(T * FPS); storm = cfg.get("storm", 8.5)
    chars = cfg["characters"]
    rng = np.random.default_rng(5)
    flakes = rng.uniform(0, 1, (260, 3))
    frames = set(range(n)) if not stills else {int(s * FPS) for s in stills}
    ff = None
    if not stills:
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{FW}x{FH}",
                               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                               "-pix_fmt", "yuv420p", os.path.join(out, "video_tmp.mp4")], stdin=subprocess.PIPE)
    for i in range(n):
        if i not in frames: continue
        t = i / FPS
        sa = smooth((t - storm) / 1.2) * (1 - smooth((t - storm - 7) / 2))
        frame = np.zeros((FH, FW, 4), np.uint8)
        s = cairo.ImageSurface.create_for_data(memoryview(frame.reshape(-1)), cairo.FORMAT_ARGB32, FW, FH, FW * 4)
        c = cairo.Context(s)
        c.save(); c.translate(0, 170)          # keep the summit clear of the text at the top
        mountain(c, t, sa)
        labs = []
        for k, ch in enumerate(chars):
            role = ch["role"]
            hands.LIVE["t"] = t + k * 1.3
            if role == "waiter":
                P = sit_floor(); x, y, d = 230, 1700, 1
                j = draw(c, P, x, y, scale=0.62, col=GREY, face=emo("calm", t))
            else:
                sdist, d0 = progress(role, t, T, storm)
                x, y, d, ang = at(sdist + (0 if role == "winner" else 30))
                d = d * d0
                done = role == "winner" and sdist >= TOTAL - 1
                stopped = role == "quitter" and storm + 0.8 < t < storm + 1.6
                if done:
                    P = walk(0, amp=0, arms=lambda sh: dict(elb0=(sh[0] + 30, sh[1] - 50), hand0=(sh[0] + 40, sh[1] - 130),
                                                            elb1=(sh[0] - 20, sh[1] - 50), hand1=(sh[0] - 30, sh[1] - 130)))
                    face = emo("joy", t)
                elif stopped:
                    P = walk(0, amp=0, lean=0.1); face = emo("anxious", t)
                else:
                    P = walk(t * 5.0, amp=0.9, lean=0.22 if d0 > 0 else 0.05)
                    face = emo("proud" if role == "winner" else ("sad" if d0 < 0 else "smile"), t)
                j = draw(c, P, x, y, scale=0.62, mirror=d < 0, col=HERO if role == "winner" else GREY, face=face)
            labs.append((j["head"][0], j["head"][1] - 40, ch["name"], hexrgb(ch["label"]), 1.0))
            if role == "quitter" and ch.get("bubble") and storm + 0.6 < t < storm + 3.2:
                label(c, j["head"][0], j["head"][1] - 90, ch["bubble"], (1, 1, 1), smooth((t - storm - 0.6) / .3))
        for x, y, txt, col, a in labs: label(c, x, y, txt, col, a, 30)
        c.restore()
        if sa > 0:   # snowstorm
            c.set_source_rgba(.95, .96, 1, .7 * sa)
            for f in flakes:
                x = (f[0] * FW - t * 300 * (0.6 + f[2])) % FW; y = (f[1] * FH + t * 380 * (0.6 + f[2])) % FH
                c.arc(x, y, 2 + 3 * f[2], 0, 6.29); c.fill()
            c.set_source_rgba(.8, .82, .86, .18 * sa); c.paint()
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
