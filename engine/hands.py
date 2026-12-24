"""SAME HANDS. 30 YEARS LATER. (One Climbs story, original)"""
import math, os, subprocess, sys, random
import cairocffi as cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stairs

W, H, FPS, DUR = 1080, 1920, 30, 31.0
G = 1380  # ground line
WHITE = (0.95, 0.95, 0.97)
OLD = (0.80, 0.80, 0.83)
# story text, filled from the episode config by setup()
S = dict(title=["SAME HANDS.", "30 YEARS LATER."], y1="1996", y2="2026", mom=False,
         c=["When I couldn't walk...", "...he held my hands.", "Now his steps are slow...", "...so I hold his."],
         end=["Hold their hands", "while you can."], cta="Tag someone you love.")


def setup(cfg):
    S.update(cfg["story"])


def ss(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def mixc(a, b, t):
    return tuple(lerp(x, y, t) for x, y in zip(a, b))


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


# ------------------------------------------------------------------ poses (local coords, feet at 0,0, facing right)
# When LIVE["t"] is set (the long videos set it every frame), every figure breathes, sways and lets its arms
# and head trail a little behind the body, so nobody is ever frozen like a statue.
LIVE = {"t": None}
SHADOW = True


def alive(P, t, seed, talk=0.0):
    """Idle life on top of any pose: breathing with a soft squash/stretch, weight shift, a springy head that
    lags the body, and - while the character talks - hand gestures on the beat. Keeps the stick shape."""
    br = math.sin(t * 2 * math.pi / 3.3 + seed)            # breathing
    sw = math.sin(t * 0.9 + seed * 1.7)                     # slow weight shift
    lag = math.sin(t * 0.9 + seed * 1.7 - 0.7)              # the head follows the shift a moment later
    nod = math.sin(t * 2.6 + seed)
    g = talk * (0.6 + 0.4 * math.sin(t * 7.3 + seed))       # gesture energy while talking
    gx, gy = 26 * g * math.sin(t * 3.1 + seed), -30 * g * abs(math.sin(t * 2.2 + seed))
    up = {"sh": (3.0 * sw, -5.0 * br), "head": (6.0 * lag + 2.5 * math.sin(t * 1.3 + seed), -7.0 * br - 2.0 * nod - 4 * g),
          "elb0": (4.0 * math.sin(t * 1.6 + seed) + gx * 0.5, -3.5 * br + gy * 0.5),
          "elb1": (3.5 * math.sin(t * 1.5 + seed + 1), -3.5 * br),
          "hand0": (6.5 * math.sin(t * 1.6 + seed - 0.6) + gx, -2.5 * br + gy),
          "hand1": (6.0 * math.sin(t * 1.5 + seed + 0.4) - gx * 0.3, -2.5 * br + gy * 0.3),
          "hip": (2.0 * sw, -1.0 * br)}
    return {k: ((v[0] + up[k][0], v[1] + up[k][1]) if k in up else v) for k, v in P.items()}


def walk(ph, amp=1.0, lean=0.0, arms=None, bob=True):
    """Cartoon walk: down on contact / up on passing (squash & stretch), hip sway, shoulders that counter-rotate
    (reads as 3-D), a head that bobs a beat late and feet that lift in an arc."""
    s1, c1 = math.sin(ph), math.cos(ph)
    by = -abs(s1) * 14 * amp if bob else 0                       # up while passing, down on contact
    squash = (1 - abs(s1)) * 6 * amp if bob else 0               # body shortens a little on contact
    hip = (0, -175 + by + squash * 0.4)
    sh = (40 * lean + 3 * c1 * amp, -330 + by + squash)
    head = (60 * lean + 4 - 4 * math.cos(ph - 0.5) * amp, -405 + by * 0.7 + squash * 1.3 - 2 * amp - 3 * abs(math.sin(ph - 0.6)) * amp)
    lift0, lift1 = max(0, c1), max(0, -c1)
    f0 = (36 * s1 * amp, -(lift0 ** 1.5) * 22 * amp)
    f1 = (-36 * s1 * amp, -(lift1 ** 1.5) * 22 * amp)
    P = dict(hip=hip, sh=sh, head=head, foot0=f0, foot1=f1,
             knee0=((hip[0] + f0[0]) / 2 + 14 + 10 * lift0 * amp, (hip[1] + f0[1]) / 2 - 6 * lift0 * amp),
             knee1=((hip[0] + f1[0]) / 2 + 14 + 10 * lift1 * amp, (hip[1] + f1[1]) / 2 - 6 * lift1 * amp))
    if arms is None:
        a = 32 * s1 * amp
        al = 38 * math.sin(ph - 0.5) * amp                  # hands trail the elbows (follow-through)
        twist = 6 * s1 * amp                                 # shoulders counter-rotate against the hips
        P.update(elb0=(sh[0] - a * 0.5 - twist, sh[1] + 85), hand0=(sh[0] - al - twist, sh[1] + 160 - abs(al) * 0.22),
                 elb1=(sh[0] + a * 0.5 + twist, sh[1] + 85), hand1=(sh[0] + al + twist, sh[1] + 160 - abs(al) * 0.22))
    else:
        P.update(arms(sh))
    return P


def reach(dx=120, dy=40):  # both arms forward
    return lambda sh: dict(elb0=(sh[0] + dx * 0.5, sh[1] + dy + 35), hand0=(sh[0] + dx, sh[1] + dy),
                           elb1=(sh[0] + dx * 0.45, sh[1] + dy + 45), hand1=(sh[0] + dx * 0.92, sh[1] + dy + 12))


def kneel(arm_k=1.0):
    hip = (0, -112)
    sh = (18, -268)
    head = (28, -342)
    hand = (lerp(40, 150, arm_k), lerp(-130, -205, arm_k))
    return dict(hip=hip, sh=sh, head=head, knee1=(-30, -8), foot1=(-105, -6), knee0=(58, -92), foot0=(64, 0),
                elb0=((sh[0] + hand[0]) / 2, (sh[1] + hand[1]) / 2 + 25), hand0=hand,
                elb1=((sh[0] + hand[0]) / 2 - 8, (sh[1] + hand[1]) / 2 + 35), hand1=(hand[0] - 12, hand[1] + 14))


def sit_floor():
    return dict(hip=(0, -60), sh=(-8, -215), head=(-4, -290), knee0=(60, -95), foot0=(115, -5),
                knee1=(50, -80), foot1=(105, -4), elb0=(10, -140), hand0=(40, -80), elb1=(-20, -140), hand1=(-30, -70))


def lift(P, dy):
    return {k: (v[0], v[1] - dy) for k, v in P.items()}


def blend(A, B, t):
    return {k: (lerp(A[k][0], B[k][0], t), lerp(A[k][1], B[k][1], t)) for k in A}


def draw(cr, P, x, g, scale=1.0, mirror=False, col=WHITE, face=None, alpha=1.0, hair=False):
    """P in local coords (feet at 0,0, facing right). Returns joints in screen coords."""
    sx = -scale if mirror else scale
    if LIVE["t"] is not None:
        P = alive(P, LIVE["t"], (x * 0.013) % 6.28, talk=min(1.0, (face or {}).get("talk", 0.0) * 1.5))
    cr.save()
    cr.translate(x, g)
    cr.scale(sx, scale)
    if SHADOW and min(P["foot0"][1], P["foot1"][1]) > -60:   # soft contact shadow, smaller when the body is up
        lift = max(0.0, -175 - P["hip"][1]) / 40
        rg = cairo.RadialGradient(0, 4, 0, 0, 4, 80)
        rg.add_color_stop_rgba(0, 0, 0, 0, 0.28 * alpha * (1 - 0.3 * lift)); rg.add_color_stop_rgba(1, 0, 0, 0, 0)
        cr.save(); cr.scale(1.0 - 0.15 * lift, 0.22); cr.set_source(rg); cr.arc(0, 18, 80, 0, 2 * math.pi); cr.fill(); cr.restore()
    if hair:  # ponytail behind the head
        hx, hy = P["head"]
        for w, c in ((9, (0, 0, 0)), (0, col)):
            cr.save()
            cr.translate(hx - 46, hy + 8)
            cr.rotate(0.5)
            cr.scale(1, 1.9)
            cr.arc(0, 0, 17 + w / 2, 0, 2 * math.pi)
            cr.restore()
            cr.set_source_rgba(*c, alpha)
            cr.fill()
    stairs.draw_figure(cr, P, None, col, 0, face or dict(brow=-3, mouth=-6), 0, [], alpha)
    cr.restore()
    return {k: (x + v[0] * sx, g + v[1] * scale) for k, v in P.items()}


# ------------------------------------------------------------------ scenery
def park(cr, t, autumn):
    top = mixc(hexc("#26365a"), hexc("#2e1f3f"), autumn)
    mid = mixc(hexc("#f29e6b"), hexc("#e0734a"), autumn)
    hor = mixc(hexc("#ffd9a0"), hexc("#ffc27a"), autumn)
    lg = cairo.LinearGradient(0, 0, 0, G)
    lg.add_color_stop_rgb(0, *top)
    lg.add_color_stop_rgb(0.62, *mid)
    lg.add_color_stop_rgb(1, *hor)
    cr.set_source(lg)
    cr.paint()
    sy = lerp(1010, 1080, autumn)
    rg = cairo.RadialGradient(720, sy, 0, 720, sy, 420)
    rg.add_color_stop_rgba(0, 1, 0.97, 0.85, 0.95)
    rg.add_color_stop_rgba(0.22, 1, 0.9, 0.65, 0.55)
    rg.add_color_stop_rgba(1, 1, 0.8, 0.5, 0)
    cr.set_source(rg)
    cr.arc(720, sy, 420, 0, 2 * math.pi)
    cr.fill()
    # far hills
    cr.set_source_rgba(*mixc(hexc("#7d4a5a"), hexc("#6a3a3a"), autumn), 0.7)
    cr.move_to(0, G - 120)
    cr.curve_to(250, G - 230, 520, G - 140, 760, G - 200)
    cr.curve_to(900, G - 235, 1000, G - 170, W, G - 190)
    cr.line_to(W, G)
    cr.line_to(0, G)
    cr.close_path()
    cr.fill()
    # tree (left)
    trunk = hexc("#2a1a1e")
    cr.set_source_rgb(*trunk)
    cr.move_to(95, G)
    cr.curve_to(110, G - 200, 100, G - 380, 130, G - 560)
    cr.line_to(165, G - 560)
    cr.curve_to(150, G - 380, 165, G - 200, 175, G)
    cr.close_path()
    cr.fill()
    leaf = mixc(hexc("#2f4a3a"), hexc("#a8462c"), autumn)
    for (lx, ly, r) in [(150, G - 600, 150), (60, G - 520, 110), (250, G - 520, 120), (150, G - 720, 120), (40, G - 650, 90)]:
        cr.set_source_rgb(*leaf)
        cr.arc(lx, ly, r, 0, 2 * math.pi)
        cr.fill()
    if autumn > 0:  # falling leaves
        rnd = random.Random(5)
        for i in range(14):
            x0, sp, ph = rnd.uniform(0, 600), rnd.uniform(60, 120), rnd.uniform(0, 6)
            y = (rnd.uniform(0, 700) + t * sp) % 760 + (G - 800)
            x = x0 + 30 * math.sin(t * 1.5 + ph)
            cr.set_source_rgba(*hexc("#d9733f"), 0.9 * autumn)
            cr.save()
            cr.translate(x, y)
            cr.rotate(t * 2 + ph)
            cr.scale(1.6, 0.8)
            cr.arc(0, 0, 9, 0, 2 * math.pi)
            cr.restore()
            cr.fill()
    # ground
    cr.set_source_rgb(*mixc(hexc("#1b2a22"), hexc("#2a1d18"), autumn))
    cr.rectangle(0, G, W, H - G)
    cr.fill()
    cr.set_source_rgb(*mixc(hexc("#2e4535"), hexc("#4a2e22"), autumn))
    cr.rectangle(0, G, W, 16)
    cr.fill()
    if autumn > 0:  # bench
        cr.set_source_rgba(0.12, 0.08, 0.07, autumn)
        cr.rectangle(780, G - 120, 250, 16); cr.fill()
        cr.rectangle(780, G - 190, 250, 14); cr.fill()
        for bx in (800, 1000):
            cr.rectangle(bx, G - 120, 12, 120); cr.fill()


def caption(cr, lines, a, y=1620, colors=None):
    if a <= 0:
        return
    stairs.FW = W
    stairs.text_block(cr, lines, y, 64, a, colors or [WHITE] * len(lines))


def title(cr, t):
    a = ss(0.2, 1.0, t)
    stairs.label(cr, W / 2, 210, S["title"][0], WHITE, a, 96)
    stairs.label(cr, W / 2, 300, S["title"][1], hexc("#ffcf5a"), ss(0.6, 1.4, t), 60)


def year(cr, txt, a):
    stairs.label(cr, W / 2, 420, txt, (0.85, 0.85, 0.9), a, 46)


def heart(cr, x, y, s, a):
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    cr.move_to(0, 6)
    cr.curve_to(-14, -4, -8, -16, 0, -8)
    cr.curve_to(8, -16, 14, -4, 0, 6)
    cr.restore()
    cr.set_source_rgba(1, 0.42, 0.5, a)
    cr.fill()


# ------------------------------------------------------------------ act 1: first steps (1996)
DAD_X = 330


def act1(cr, t):
    park(cr, t, 0)
    # kid walk path: right -> fall -> up -> reach dad
    if t < 5.0:
        kx, mode = lerp(860, 650, ss(1.2, 5.0, t)), "walk"
    elif t < 6.6:
        kx, mode = 650, "sit"
    elif t < 7.3:
        kx, mode = 650, "rise"
    else:
        kx, mode = lerp(650, DAD_X + 200, ss(7.3, 10.0, t)), "walk"
    arm = ss(1.0, 2.0, t)
    dad = kneel(arm)
    hug = ss(10.0, 11.0, t)
    if hug > 0:  # dad stands and lifts the kid
        dad = blend(dad, walk(0, 0, arms=reach(70, -60)), hug)
    draw(cr, dad, DAD_X, G, 1.0, False, WHITE, dict(brow=-3, mouth=-9 if t > 9.5 else -5), hair=S["mom"])
    wob = math.sin(t * 7) * 0.25
    if mode == "walk":
        P = walk(t * 6, 0.8, lean=0.12 + wob * 0.2, arms=reach(110, 30))
    elif mode == "sit":
        P = sit_floor()
    else:
        P = blend(sit_floor(), walk(0, 0, arms=reach(110, 30)), ss(6.6, 7.3, t))
    ky = G
    if hug > 0:
        kx = lerp(kx, DAD_X + 95, hug)
        ky = G - 230 * hug
    face = dict(brow=4 if mode == "sit" else -2, mouth=6 if mode == "sit" else -7, sweat=0.8 if mode == "sit" else 0)
    draw(cr, P, kx, ky, 0.5, True, WHITE, face)
    if mode == "sit" and 5.0 < t < 6.6:  # little tears
        cr.set_source_rgba(0.6, 0.8, 1, 0.9)
        cr.arc(kx - 10, G - 140 + (t - 5) * 12 % 20, 4, 0, 2 * math.pi)
        cr.fill()
    if hug > 0:
        for i in range(6):
            ph = (t * 0.7 + i / 6) % 1
            heart(cr, DAD_X + 40 + i * 30, G - 520 - ph * 220, 2.0, hug * (1 - ph))
    year(cr, S["y1"], ss(1.0, 1.6, t))
    caption(cr, [S["c"][0]], ss(2.0, 2.6, t) * (1 - ss(9.0, 9.4, t)))
    caption(cr, [S["c"][1]], ss(9.5, 10.0, t), colors=[hexc("#ffcf5a")])


# ------------------------------------------------------------------ act 2: 30 years later (2026)
def act2(cr, t):
    park(cr, t, 1)
    # old dad walks slowly with a cane, stumbles; son runs in and holds his hands
    ox = lerp(220, 430, ss(15.6, 20.0, t))
    stumble = ss(20.0, 20.6, t) * (1 - ss(21.0, 22.0, t) * 0.8)
    ph = (t - 15.6) * 3.2
    P = walk(ph, 0.35 if t < 20 else 0, lean=0.45 + 0.5 * stumble,
             arms=lambda sh: dict(elb0=(sh[0] + 20, sh[1] + 70), hand0=(sh[0] + 35, sh[1] + 140),
                                  elb1=(sh[0] - 10, sh[1] + 80), hand1=(sh[0] - 5, sh[1] + 150)), bob=False)
    held = ss(20.6, 21.4, t)
    if held > 0:
        P = blend(P, walk(0, 0, lean=0.4, arms=reach(110, 40), bob=False), held)
    P = {k: (v[0], v[1] + (20 if k in ("hip", "sh", "head") else 0)) for k, v in P.items()}  # a little shorter, bent
    Q = draw(cr, P, ox, G, 1.0, False, OLD, dict(brow=4 if stumble > 0.3 else -2, mouth=5 if stumble > 0.3 else -6),
             hair=S["mom"])
    # cane
    cane_top = Q["hand0"]
    cane_bot = (cane_top[0] + 25 + 120 * stumble, G)
    if held > 0.5:
        cane_bot = (ox - 80, G)
        cane_top = (ox - 60, G - 150)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgb(0.1, 0.06, 0.05)
    cr.set_line_width(14)
    cr.move_to(*cane_top); cr.line_to(*cane_bot); cr.stroke()
    cr.set_source_rgb(0.45, 0.28, 0.18)
    cr.set_line_width(8)
    cr.move_to(*cane_top); cr.line_to(*cane_bot); cr.stroke()
    # son
    if t > 18.0:
        sx = lerp(1180, ox + 210, ss(18.0, 20.7, t))
        running = t < 20.7
        SP = walk(t * 9, 1.0 if running else 0, lean=0.3 if running else 0.1,
                  arms=None if running else reach(115, 40))
        draw(cr, SP, sx, G, 1.08, True, WHITE, dict(brow=-3, mouth=-9 if held > 0.5 else -3))
    if held > 0:
        for i in range(6):
            p = (t * 0.6 + i / 6) % 1
            heart(cr, ox + 60 + i * 28, G - 560 - p * 220, 2.0, held * (1 - p) * (1 - ss(26.5, 27.5, t)))
    year(cr, S["y2"], ss(15.4, 16.0, t))
    caption(cr, [S["c"][2]], ss(16.2, 16.8, t) * (1 - ss(20.4, 20.8, t)))
    caption(cr, [S["c"][3]], ss(21.2, 21.8, t) * (1 - ss(26.0, 26.4, t)), colors=[hexc("#ffcf5a")])


def frame(cr, t):
    if t < 13.0:
        act1(cr, t)
    else:
        act2(cr, max(t, 15.4))
    # time-skip card
    k = ss(12.0, 13.0, t) * (1 - ss(15.0, 15.8, t))
    if k > 0:
        cr.set_source_rgba(0, 0, 0, k)
        cr.paint()
        stairs.label(cr, W / 2, 980, "30 years later...", WHITE, ss(12.6, 13.2, t) * (1 - ss(14.6, 15.0, t)), 72)
    title(cr, t)
    e = ss(26.6, 27.4, t)
    if e > 0:
        cr.set_source_rgba(0, 0, 0, 0.35 * e)
        cr.rectangle(0, 1500, W, 420)
        cr.fill()
        caption(cr, S["end"], e, y=1600, colors=[WHITE, hexc("#ffcf5a")])
        stairs.label(cr, W / 2, 1830, S["cta"], (0.85, 0.85, 0.9), ss(28.0, 28.6, t), 44)
    fo = ss(DUR - 0.6, DUR, t) + (1 - ss(0, 0.5, t))
    if fo > 0:
        cr.set_source_rgba(0, 0, 0, min(1, fo))
        cr.paint()


def main():
    import json
    if os.path.exists(sys.argv[1]):
        setup(json.load(open(sys.argv[1])))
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


# ------------------------------------------------------------------ emotions (faces for every story scene)
EMO = {
    "calm": dict(brow=3, mouth=1),
    "smile": dict(brow=2, smile=0.9),
    "joy": dict(brow=0, smile=1.0, open=1, happy=1, sym="joy"),
    "proud": dict(brow=4, smile=0.7, sym="joy"),
    "frustrated": dict(brow=10, smile=-0.8, sym="anger"),
    "angry": dict(brow=12, smile=-1.0, sym="anger"),
    "sad": dict(brow=-8, smile=-0.8),
    "crying": dict(brow=-8, smile=-1.0, tears=1, sym="despair"),
    "envy": dict(brow=6, smile=-0.4, side=1, sym="envy"),
    "anxious": dict(brow=-6, smile=-0.5, wide=1, sym="anxiety", sweat=1),
    "despair": dict(brow=-9, smile=-1.0, open=1, tears=0.6, sym="despair"),
    "tired": dict(brow=-3, smile=-0.4, sweat=1),
    "smug": dict(brow=-2, smile=0.6, side=0.6),
    "surprised": dict(brow=-8, wide=1, smile=-0.2, open=1, sym="alert"),
    "doubt": dict(brow=-5, mouth=-3, sym="question"),
    "love": dict(brow=0, smile=0.8, happy=1, sym="love"),
}


def emo(name, t=0.0, a=1.0):
    f = dict(EMO.get(name, EMO["calm"]))
    f["t"] = t
    f["sym_a"] = a
    return f
