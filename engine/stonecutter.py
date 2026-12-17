"""THE 101st HIT (One Climbs, original). Two figures hammer the same kind of rock. Nothing visible happens.
One quits at hit 99. The other keeps going and the rock splits at 101. Then we see the quitter's rock
was already cracked inside, one hit away. Lesson: progress is invisible until it isn't.
Usage: stonecutter.py episode.json workdir [stills comma-list]"""
import math, os, random, subprocess, sys
import cairocffi as cairo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stairs
from hands import walk, draw, blend, ss, lerp, hexc, mixc

W, H, FPS, DUR = 1080, 1920, 30, 31.0
WHITE = (0.95, 0.95, 0.97)
GRAY = (0.62, 0.62, 0.66)
GOLD = hexc("#ffcf5a")
LANES = [dict(y0=330, g=1010), dict(y0=1080, g=1760)]  # top = quitter, bottom = keeps going
ROCK_X, ROCK_R = 735, 230
FIG_X = 330
# hit counter keyframes (time, hits)
HK_TOP = [(2.0, 0), (13.0, 60), (17.0, 99), (31.0, 99)]
HK_BOT = [(2.0, 0), (13.0, 60), (17.0, 99), (19.2, 100), (21.4, 101), (31.0, 101)]
QUIT_T, SPLIT_T, XRAY_T = 17.6, 21.4, 23.6
CFG = dict(title=["SAME ROCK.", "DIFFERENT ENDING."], names=["QUITS AT 99", "KEEPS GOING"],
           caps=[(2.4, 7.6, "Hit 1... nothing."), (8.0, 13.0, "Hit 50... still nothing."),
                 (13.4, 16.6, "Hit 90... nothing changes."), (16.9, 19.0, "Hit 99... \"This is useless.\""),
                 (19.2, 21.3, "Hit 100...")],
           xray="His rock was 1 hit away.", end=["It wasn't the last hit.", "It was all of them."],
           q="Which hit are you on right now?", palette=0)
PALETTES = [("#1d2433", "#3a3550", "#6b5a6e"), ("#16242a", "#2d4a4f", "#6d8a7a"), ("#2a1d1d", "#4f3434", "#8a6457")]
rnd = random.Random(11)
CRACKS = []  # hidden crack paths inside the rock (unit coords)
for k in range(7):
    a = rnd.uniform(0, 2 * math.pi)
    pts = [(0, 0)]
    for s in range(1, 6):
        a += rnd.uniform(-0.5, 0.5)
        pts.append((pts[-1][0] + math.cos(a) * 0.19, pts[-1][1] + math.sin(a) * 0.19))
    CRACKS.append(pts)
ROCK_SHAPE = [(math.cos(a) * (1 + 0.12 * math.sin(3 * a + 1) + 0.06 * math.sin(7 * a)),
               math.sin(a) * 0.82 * (1 + 0.1 * math.cos(5 * a))) for a in [i * 2 * math.pi / 40 for i in range(40)]]


def keyval(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return lerp(v0, v1, (t - t0) / (t1 - t0))
    return keys[-1][1]


def background(cr, lane, t):
    top, mid, low = (hexc(c) for c in PALETTES[CFG.get("palette", 0) % len(PALETTES)])
    y0, g = lane["y0"], lane["g"]
    lg = cairo.LinearGradient(0, y0, 0, g)
    lg.add_color_stop_rgb(0, *top)
    lg.add_color_stop_rgb(0.7, *mid)
    lg.add_color_stop_rgb(1, *low)
    cr.set_source(lg)
    cr.rectangle(0, y0, W, g - y0)
    cr.fill()
    cr.set_source_rgb(0.06, 0.06, 0.08)
    cr.rectangle(0, g, W, 50)
    cr.fill()


def rock_path(cr, cx, cy, r, half=None, gap=0.0):
    pts = ROCK_SHAPE
    if half is not None:  # split rock: keep one side of x=0, pushed apart
        pts = [(x, y) for x, y in pts if (x <= 0.02 if half == 0 else x >= -0.02)]
        pts = sorted(pts, key=lambda p: math.atan2(p[1], p[0] if half else -p[0]))
        dx = -gap if half == 0 else gap
        rot = -0.18 * gap / 60 if half == 0 else 0.18 * gap / 60
        cr.save(); cr.translate(cx + dx, cy); cr.rotate(rot)
        cr.move_to(0, -0.85 * r)
        for x, y in pts:
            cr.line_to(x * r, y * r)
        cr.line_to(0, 0.85 * r)
        cr.close_path()
        cr.restore()
        return
    cr.move_to(cx + pts[0][0] * r, cy + pts[0][1] * r)
    for x, y in pts[1:]:
        cr.line_to(cx + x * r, cy + y * r)
    cr.close_path()


def fill_rock(cr, cx, cy, r):
    rg = cairo.RadialGradient(cx - r * 0.35, cy - r * 0.4, r * 0.1, cx, cy, r * 1.2)
    rg.add_color_stop_rgb(0, 0.58, 0.57, 0.6)
    rg.add_color_stop_rgb(1, 0.22, 0.22, 0.25)
    cr.set_source(rg)
    cr.fill_preserve()
    cr.set_source_rgb(0, 0, 0)
    cr.set_line_width(8)
    cr.stroke()


def rock(cr, lane, t, hits, splits, shake):
    cx, cy, r = ROCK_X + shake, lane["g"] - ROCK_R * 0.82 + 4, ROCK_R
    if splits and t >= SPLIT_T:
        k = ss(SPLIT_T, SPLIT_T + 0.8, t)
        # light from inside
        lr = 120 + 520 * k
        rg = cairo.RadialGradient(cx, cy, 0, cx, cy, lr)
        rg.add_color_stop_rgba(0, 1, 0.95, 0.7, 0.95 * k)
        rg.add_color_stop_rgba(1, 1, 0.8, 0.4, 0)
        cr.set_source(rg)
        cr.arc(cx, cy, lr, 0, 2 * math.pi)
        cr.fill()
        gem(cr, cx, cy, k)
        for half in (0, 1):
            rock_path(cr, cx, cy, r, half, 70 * k)
            fill_rock(cr, cx, cy, r)
        return
    rock_path(cr, cx, cy, r)
    fill_rock(cr, cx, cy, r)


def gem(cr, cx, cy, k):
    s = 70 * k
    if s <= 1:
        return
    cr.move_to(cx, cy - s); cr.line_to(cx + s * 0.8, cy); cr.line_to(cx, cy + s * 1.1); cr.line_to(cx - s * 0.8, cy)
    cr.close_path()
    cr.set_source_rgba(*GOLD, k)
    cr.fill_preserve()
    cr.set_source_rgba(1, 1, 1, 0.8 * k)
    cr.set_line_width(4)
    cr.stroke()


def xray(cr, lane, t):
    a = ss(XRAY_T, XRAY_T + 0.8, t)
    if a <= 0:
        return
    cx, cy, r = ROCK_X, lane["g"] - ROCK_R * 0.82 + 4, ROCK_R
    cr.save()
    rock_path(cr, cx, cy, r)
    cr.clip()
    cr.set_source_rgba(0, 0, 0, 0.35 * a)
    cr.paint()
    for pts in CRACKS:
        cr.move_to(cx + pts[0][0] * r, cy + pts[0][1] * r)
        for x, y in pts[1:]:
            cr.line_to(cx + x * r, cy + y * r)
        cr.set_source_rgba(*GOLD, a)
        cr.set_line_width(6)
        cr.stroke()
    cr.restore()


def swing_pose(frac):
    """frac 0..1 inside one hit: raise (0-0.7) then strike (0.7-1)."""
    up = ss(0.0, 0.65, frac) * (1 - ss(0.72, 0.95, frac))
    hx, hy = lerp(150, -40, up), lerp(-200, -470, up)
    P = walk(0, amp=0, lean=lerp(0.25, -0.1, up))
    P.update(elb0=((P["sh"][0] + hx) / 2 + 20, (P["sh"][1] + hy) / 2 + 30), hand0=(hx, hy),
             elb1=((P["sh"][0] + hx) / 2 + 5, (P["sh"][1] + hy) / 2 + 40), hand1=(hx - 15, hy + 18))
    return P, up


def hammer(cr, x, g, s, hand, up, alpha=1.0):
    hx, hy = x + hand[0] * s, g + hand[1] * s
    ang = lerp(0.15, -2.4, up)
    cr.save(); cr.translate(hx, hy); cr.rotate(ang)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgba(0, 0, 0, alpha); cr.set_line_width(16); cr.move_to(0, 0); cr.line_to(150 * s, 0); cr.stroke()
    cr.set_source_rgba(0.55, 0.38, 0.22, alpha); cr.set_line_width(9); cr.move_to(0, 0); cr.line_to(150 * s, 0); cr.stroke()
    cr.rectangle(140 * s, -40 * s, 50 * s, 80 * s)
    cr.set_source_rgba(0.35, 0.35, 0.4, alpha); cr.fill_preserve()
    cr.set_source_rgba(0, 0, 0, alpha); cr.set_line_width(5); cr.stroke()
    cr.restore()


def lane_draw(cr, t, li):
    lane = LANES[li]
    keys = HK_TOP if li == 0 else HK_BOT
    hits = keyval(keys, t)
    quitter = li == 0
    working = t < (QUIT_T if quitter else SPLIT_T)
    frac = hits % 1 if working else 0.0
    shake = 6 * math.sin(t * 90) * (1 - ss(0, 0.12, (1 - frac) if frac > 0.85 else 1)) if working else 0.0
    background(cr, lane, t)
    rock(cr, lane, t, hits, splits=not quitter, shake=shake)
    if quitter:
        xray(cr, lane, t)
    s = 0.78
    g = lane["g"]
    if working:
        P, up = swing_pose(frac)
        draw(cr, P, FIG_X, g, scale=s, col=WHITE, face=dict(brow=-2 if quitter and hits > 80 else 0, mouth=-4 if quitter and hits > 80 else 0))
        hammer(cr, FIG_X, g, s, P["hand0"], up)
    elif quitter:  # drops the hammer and walks away to the left
        k = ss(QUIT_T, QUIT_T + 3.5, t)
        x = lerp(FIG_X, -160, k)
        P = walk(t * 8, amp=1.0 if k < 1 else 0, lean=-0.15)
        cr.save(); cr.translate(2 * x, 0); cr.scale(-1, 1)
        draw(cr, P, x, g, scale=s, col=mixc(WHITE, GRAY, 0.5), face=dict(brow=-6, mouth=-8))
        cr.restore()
        cr.save(); cr.translate(FIG_X + 120, g - 12); cr.rotate(0.05)
        cr.set_source_rgb(0.55, 0.38, 0.22); cr.set_line_width(9); cr.move_to(-60, 0); cr.line_to(60, 0); cr.stroke()
        cr.rectangle(55, -30, 40, 34); cr.set_source_rgb(0.35, 0.35, 0.4); cr.fill()
        cr.restore()
    else:  # celebrates
        P = walk(0, amp=0)
        arms = dict(elb0=(-20, -420), hand0=(-50, -500), elb1=(80, -420), hand1=(110, -500))
        P = blend(P, dict(P, **arms), ss(SPLIT_T + 0.4, SPLIT_T + 1.2, t))
        draw(cr, P, FIG_X, g, scale=s, col=WHITE, face=dict(brow=3, mouth=9))
    # labels
    c = GRAY if quitter else GOLD
    stairs.label(cr, 190, lane["y0"] + 70, CFG["names"][li], c, ss(1.4, 2.2, t), 38)
    shown = int(min(hits, 99 if quitter else 101))
    if t > 2.0:
        stairs.label(cr, ROCK_X, lane["y0"] + 80, f"HIT {max(1, shown)}", WHITE if not (not quitter and shown >= 101) else GOLD,
                     ss(2.0, 2.6, t), 56)


def frame(cr, t):
    cr.set_source_rgb(0.02, 0.02, 0.03)
    cr.paint()
    for li in (0, 1):
        lane = LANES[li]
        cr.save(); cr.rectangle(0, lane["y0"], W, lane["g"] + 50 - lane["y0"]); cr.clip()
        lane_draw(cr, t, li)
        cr.restore()
    stairs.FW = W
    stairs.label(cr, W / 2, 140, CFG["title"][0], WHITE, ss(0.2, 1.0, t), 80)
    stairs.label(cr, W / 2, 230, CFG["title"][1], GOLD, ss(0.6, 1.4, t), 64)
    for a0, a1, txt in CFG["caps"]:
        ca = ss(a0, a0 + 0.4, t) * (1 - ss(a1 - 0.4, a1, t))
        if ca > 0:
            stairs.text_block(cr, [txt], 1080 - 18, 46, ca, [WHITE])
    xa = ss(XRAY_T + 0.3, XRAY_T + 1.0, t) * (1 - ss(DUR - 5.5, DUR - 5.0, t))
    if xa > 0:
        stairs.text_block(cr, [CFG["xray"]], 1080 - 18, 48, xa, [GOLD])
    ea = ss(DUR - 5.0, DUR - 4.3, t)
    if ea > 0:
        stairs.text_block(cr, CFG["end"], 1830, 52, ea, [WHITE, GOLD])
        stairs.label(cr, W / 2, 300, CFG["q"], (0.85, 0.85, 0.9), ss(DUR - 3.6, DUR - 3.0, t), 40)
    fo = ss(DUR - 0.6, DUR, t) + (1 - ss(0, 0.4, t))
    if fo > 0:
        cr.set_source_rgba(0, 0, 0, min(1, fo))
        cr.paint()


def main():
    import json
    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        CFG.update(json.load(open(sys.argv[1])).get("stone", {}))
    work = sys.argv[2] if len(sys.argv) > 2 else "."
    os.makedirs(work, exist_ok=True)
    stills = [float(a) for a in sys.argv[3].split(",")] if len(sys.argv) > 3 else []
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    if stills:
        for t in stills:
            frame(cr, t)
            surf.write_to_png(os.path.join(work, f"still_{t:05.2f}.png"))
        return
    out = os.path.join(work, "video.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        frame(cr, i / FPS)
        surf.flush()
        ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close()
    if ff.wait() != 0:
        raise SystemExit("ffmpeg failed")


if __name__ == "__main__":
    main()
