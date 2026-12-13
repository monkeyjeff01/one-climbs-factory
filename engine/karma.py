"""KARMA (One Climbs original): two people, same canyon. One shouts an insult, one says thank you.
The echo comes back bigger to each of them."""
import math, random, subprocess, sys, os
import cairocffi as cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stairs

W, H, FPS, DUR = 1080, 1920, 30, 22.0
WHITE = (0.95, 0.95, 0.97)
RED = (0.93, 0.17, 0.16)
GOLD = (1.0, 0.80, 0.32)
LANES = [  # filled from the episode config in setup()
    dict(g=900, word="YOU'RE NOTHING", col=RED, tag="ANGER", t0=2.6, good=False),
    dict(g=1630, word="THANK YOU", col=GOLD, tag="KINDNESS", t0=9.6, good=True),
]
SUB = ["Same voice. Two different words.", "Which one are you? 1 or 2"]
END = ["What you send out...", "comes back."]


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def setup(cfg):
    global SUB, END
    for L, ch in zip(LANES, cfg["characters"]):
        L.update(word=ch["word"], col=hexc(ch["color"]), tag=ch["name"], good=ch["good"])
    SUB = [cfg["subtitle"], cfg["ending"][-1]]
    END = cfg["ending"][:2]
FIG_X, WALL_X = 330, 930


def ss(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def rot(p, o, ang):
    s, c = math.sin(ang), math.cos(ang)
    x, y = p[0] - o[0], p[1] - o[1]
    return (o[0] + x * c - y * s, o[1] + x * s + y * c)


def pose(x, g, lean=0.0, arms="down", fall=0.0, slide=0.0, bob=0.0):
    hip = (x, g - 175 + bob)
    sh = (x + 40 * lean, g - 330 + bob)
    head = (x + 60 * lean + 4, g - 405 + bob)
    P = dict(hip=hip, sh=sh, head=head,
             knee0=(x + 22, g - 88), foot0=(x + 38, g - 4),
             knee1=(x - 18, g - 88), foot1=(x - 34, g - 4))
    if arms == "back":  # shouting: arms thrown back
        P.update(elb0=(sh[0] - 45, sh[1] + 70), hand0=(sh[0] - 95, sh[1] + 120),
                 elb1=(sh[0] - 55, sh[1] + 60), hand1=(sh[0] - 110, sh[1] + 100))
    elif arms == "open":  # gentle: hands forward, open
        P.update(elb0=(sh[0] + 60, sh[1] + 60), hand0=(sh[0] + 120, sh[1] + 40),
                 elb1=(sh[0] + 45, sh[1] + 75), hand1=(sh[0] + 105, sh[1] + 70))
    elif arms == "up":  # joy
        P.update(elb0=(sh[0] + 40, sh[1] - 70), hand0=(sh[0] + 60, sh[1] - 150),
                 elb1=(sh[0] - 40, sh[1] - 70), hand1=(sh[0] - 60, sh[1] - 150))
    else:
        P.update(elb0=(sh[0] + 12, sh[1] + 85), hand0=(sh[0] + 18, sh[1] + 165),
                 elb1=(sh[0] - 12, sh[1] + 85), hand1=(sh[0] - 18, sh[1] + 165))
    if fall:
        o = ((P['foot0'][0] + P['foot1'][0]) / 2, g)
        P = {k: rot(v, o, -fall * 1.45) for k, v in P.items()}
    if slide:
        P = {k: (v[0] - slide, v[1]) for k, v in P.items()}
    return P


def floor_and_wall(cr, lane, t, glow_col, glow):
    g = lane['g']
    # corridor back panel
    lg = cairo.LinearGradient(0, g - 560, 0, g)
    lg.add_color_stop_rgb(0, 0.05, 0.05, 0.07)
    lg.add_color_stop_rgb(1, 0.11, 0.11, 0.14)
    cr.set_source(lg)
    cr.rectangle(0, g - 560, W, 560)
    cr.fill()
    # spotlight
    rg = cairo.RadialGradient(FIG_X + 120, g - 520, 10, FIG_X + 120, g - 200, 520)
    rg.add_color_stop_rgba(0, 1, 0.95, 0.85, 0.16)
    rg.add_color_stop_rgba(1, 1, 0.95, 0.85, 0)
    cr.set_source(rg)
    cr.move_to(FIG_X + 80, g - 560)
    cr.line_to(FIG_X + 160, g - 560)
    cr.line_to(FIG_X + 420, g)
    cr.line_to(FIG_X - 180, g)
    cr.close_path()
    cr.fill()
    # floor
    cr.set_source_rgb(0.16, 0.16, 0.19)
    cr.rectangle(0, g, W, 34)
    cr.fill()
    cr.set_source_rgb(0.07, 0.07, 0.09)
    cr.rectangle(0, g + 34, W, 16)
    cr.fill()
    # wall: stone slab with mortar lines
    cr.set_source_rgb(0.20, 0.20, 0.24)
    cr.rectangle(WALL_X, g - 520, 150, 520)
    cr.fill()
    cr.set_source_rgba(0, 0, 0, 0.45)
    cr.set_line_width(4)
    for i in range(1, 8):
        y = g - 520 + i * 65
        cr.move_to(WALL_X, y); cr.line_to(WALL_X + 150, y)
        off = 75 if i % 2 else 30
        cr.move_to(WALL_X + off, y - 65); cr.line_to(WALL_X + off, y)
    cr.stroke()
    cr.set_source_rgb(0.30, 0.30, 0.35)
    cr.rectangle(WALL_X, g - 520, 10, 520)
    cr.fill()
    if glow > 0:
        rg = cairo.RadialGradient(WALL_X, g - 250, 0, WALL_X, g - 250, 380)
        rg.add_color_stop_rgba(0, *glow_col, 0.75 * glow)
        rg.add_color_stop_rgba(1, *glow_col, 0)
        cr.set_source(rg)
        cr.rectangle(0, g - 560, W, 560)
        cr.fill()


def word(cr, txt, x, y, size, col, alpha, shake=0.0, glow=False):
    cr.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(size)
    e = cr.text_extents(txt)
    jx = random.uniform(-shake, shake)
    jy = random.uniform(-shake, shake)
    if glow:
        rg = cairo.RadialGradient(x, y, 0, x, y, e[2] * 0.8)
        rg.add_color_stop_rgba(0, *col, 0.45 * alpha)
        rg.add_color_stop_rgba(1, *col, 0)
        cr.set_source(rg)
        cr.arc(x, y, e[2] * 0.8, 0, 2 * math.pi)
        cr.fill()
    cr.move_to(x - e[2] / 2 - e[0] + jx, y + e[3] / 2 + jy)
    cr.text_path(txt)
    cr.set_source_rgba(0, 0, 0, 0.9 * alpha)
    cr.set_line_width(max(6, size * 0.14))
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.stroke_preserve()
    cr.set_source_rgba(*col, alpha)
    cr.fill()


def projectile(cr, lane, t):
    """returns (state, hit_progress) ; draws the word flying out and back"""
    t0, g, col, txt = lane['t0'], lane['g'], lane['col'], lane['word']
    y = g - 330
    good = lane['good']
    out_a, out_b = t0 + 0.4, t0 + 2.4
    back_a, back_b = out_b + 0.15, out_b + 2.3
    if out_a <= t < out_b:
        k = ss(out_a, out_b, t)
        x = lerp(FIG_X + 290, WALL_X - 190, k)
        cr.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        cr.set_font_size(58)
        half = cr.text_extents(txt)[2] / 2
        x = max(x, FIG_X + 110 + half)
        word(cr, txt, x, y, 58, col, 1, shake=0 if good else 2, glow=good)
    elif back_a <= t < back_b:
        k = (t - back_a) / (back_b - back_a)
        k = k * k
        x = lerp(WALL_X - 140, FIG_X + 60, k)
        cr.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        cr.set_font_size(100)
        cap = min(170, 100 * 980 / cr.text_extents(txt)[2])
        size = lerp(70, cap, k)
        for i in range(3, 0, -1):  # echo trail
            xx = x + i * 70 * (1 + k)
            word(cr, txt, xx, y, size * (1 - 0.18 * i), col, 0.22 / i, glow=False)
        word(cr, txt, x, y, size, col, 1, shake=0 if good else 6 * k, glow=good)
    return out_b, back_b


def mouth_o(cr, P, size, alpha):
    hx, hy = P['head']
    cr.set_source_rgba(0.08, 0.08, 0.1, alpha)
    cr.save()
    cr.translate(hx + 22, hy + 20)
    cr.scale(1, 1.3)
    cr.arc(0, 0, size, 0, 2 * math.pi)
    cr.restore()
    cr.fill()


def shout_lines(cr, P, col, a):
    hx, hy = P['head']
    cr.set_source_rgba(*col, a)
    cr.set_line_width(7)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for ang in (-0.45, 0, 0.45):
        cr.move_to(hx + 60 + 10 * math.cos(ang), hy + 20 + 60 * math.sin(ang))
        cr.line_to(hx + 100 + 40 * math.cos(ang), hy + 20 + 90 * math.sin(ang))
    cr.stroke()


def heart(cr, x, y, s, a):
    cr.save()
    cr.translate(x, y)
    cr.scale(s, s)
    cr.move_to(0, 6)
    cr.curve_to(-14, -4, -8, -16, 0, -8)
    cr.curve_to(8, -16, 14, -4, 0, 6)
    cr.restore()
    cr.set_source_rgba(1, 0.45, 0.5, a)
    cr.fill()


def lane_bad(cr, t, L):
    out_b, back_b = L['t0'] + 2.4, L['t0'] + 4.85
    hit = ss(back_b - 0.05, back_b + 0.9, t)
    flash = math.exp(-max(0, t - back_b) * 4) if t >= back_b else 0
    floor_and_wall(cr, L, t, L['col'], 0.6 * math.exp(-abs(t - out_b) * 3))
    shouting = L['t0'] <= t < out_b
    P = pose(FIG_X, L['g'], lean=0.35 if shouting else 0.08 * (1 - hit),
             arms="back" if shouting else "down", fall=hit, slide=-300 * hit)
    face = dict(brow=-7 if t < back_b - 1 else 7, mouth=-6 if not shouting else 0,
                sweat=ss(back_b - 1.2, back_b - 0.3, t) * (1 - hit))
    stairs.draw_figure(cr, P, None, WHITE, 0, face, 0, [], 1)
    if shouting:
        mouth_o(cr, P, 13, 1)
        shout_lines(cr, P, L['col'], 0.9)
    projectile(cr, L, t)
    if flash > 0.01:
        cr.set_source_rgba(*L['col'], 0.45 * flash)
        cr.rectangle(0, L['g'] - 560, W, 560)
        cr.fill()
    stairs.label(cr, FIG_X + 20, L['g'] - 470, L['tag'], L['col'], ss(L['t0'] - 2.0, L['t0'] - 1.4, t))


def lane_good(cr, t, L):
    out_b, back_b = L['t0'] + 2.4, L['t0'] + 4.85
    got = ss(back_b - 0.1, back_b + 0.8, t)
    floor_and_wall(cr, L, t, L['col'], 0.55 * math.exp(-abs(t - out_b) * 3) + 0.25 * got)
    speaking = L['t0'] <= t < out_b
    # warm aura after receiving
    if got > 0:
        rg = cairo.RadialGradient(FIG_X, L['g'] - 220, 0, FIG_X, L['g'] - 220, 330)
        rg.add_color_stop_rgba(0, *L['col'], 0.55 * got)
        rg.add_color_stop_rgba(1, *L['col'], 0)
        cr.set_source(rg)
        cr.arc(FIG_X, L['g'] - 220, 330, 0, 2 * math.pi)
        cr.fill()
    # friend walks in from the left
    fk = ss(back_b + 0.8, back_b + 2.8, t)
    if fk > 0:
        fx = lerp(-120, FIG_X - 200, fk)
        step = math.sin(t * 9) * 6 * (1 - fk)
        Pf = pose(fx, L['g'], arms="up" if fk >= 1 and t > back_b + 3.0 else "down", bob=step)
        stairs.draw_figure(cr, Pf, None, (0.85, 0.88, 0.95), 0, dict(brow=-3, mouth=-8), 0, [], 1)
    joy = t > back_b + 3.0
    P = pose(FIG_X, L['g'], lean=0.18 if speaking else 0,
             arms="up" if joy else ("open" if speaking else "down"),
             bob=-10 * got * abs(math.sin(t * 3)) if joy else 0)
    face = dict(brow=-3, mouth=-10 if got > 0.2 or speaking else -4)
    stairs.draw_figure(cr, P, None, WHITE, 0, face, 0, [], 1)
    projectile(cr, L, t)
    if got > 0:
        for i in range(7):
            ph = (t * 0.6 + i / 7) % 1
            heart(cr, FIG_X - 120 + i * 45, L['g'] - 380 - ph * 260, 2.0, got * (1 - ph))
    stairs.label(cr, FIG_X + 20, L['g'] - 470, L['tag'], L['col'], ss(L['t0'] - 2.0, L['t0'] - 1.4, t))


def title(cr, t):
    a = ss(0.2, 1.2, t)
    cr.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(150)
    txt = "K A R M A"
    e = cr.text_extents(txt)
    x, y = (W - e[2]) / 2 - e[0], 200
    rg = cairo.RadialGradient(W / 2, y - 50, 0, W / 2, y - 50, 420)
    rg.add_color_stop_rgba(0, 1, 1, 1, 0.13 * a)
    rg.add_color_stop_rgba(1, 1, 1, 1, 0)
    cr.set_source(rg)
    cr.paint()
    cr.move_to(x, y)
    cr.set_source_rgba(0.96, 0.96, 0.96, a)
    cr.show_text(txt)
    cr.set_font_size(38)
    sub = SUB[0] if t < 19.0 else SUB[1]
    e = cr.text_extents(sub)
    cr.move_to((W - e[2]) / 2 - e[0], y + 70)
    cr.set_source_rgba(0.75, 0.75, 0.8, ss(1.0, 1.8, t) * (1 - ss(18.6, 19.0, t)) + ss(19.0, 19.5, t))
    cr.show_text(sub)


def ending(cr, t):
    a = ss(17.6, 18.4, t)
    if a <= 0:
        return
    stairs.FW = W
    stairs.text_block(cr, END, 1770, 70, a, [WHITE, (1.0, 0.80, 0.32)])


def frame(cr, t):
    cr.set_source_rgb(0.02, 0.02, 0.03)
    cr.paint()
    title(cr, t)
    for i, L in enumerate(LANES):
        cr.save()
        cr.rectangle(0, L['g'] - 600, W, 660)
        cr.clip()
        (lane_good if L['good'] else lane_bad)(cr, t, L)
        cr.restore()
        stairs.label(cr, 70, L['g'] - 500, str(i + 1), WHITE, ss(L['t0'] - 2.0, L['t0'] - 1.4, t), 60)
    ending(cr, t)
    if t > DUR - 0.5:
        cr.set_source_rgba(0, 0, 0, ss(DUR - 0.5, DUR, t))
        cr.paint()


def main():
    import json
    cfg = json.load(open(sys.argv[1]))
    work = sys.argv[2]
    os.makedirs(work, exist_ok=True)
    setup(cfg)
    stills = [float(a) for a in sys.argv[3].split(",")] if len(sys.argv) > 3 else []
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    random.seed(3)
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
