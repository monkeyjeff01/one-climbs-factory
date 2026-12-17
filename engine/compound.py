"""1% A DAY (One Climbs, original). Two figures start equal. One gets 1% better every day and climbs a
staircase that follows 1.01^day; the other gets 1% worse and sinks down 0.99^day. Real math:
1.01^100 = 2.70, 0.99^100 = 0.37, 1.01^365 = 37.8, 0.99^365 = 0.03.
Usage: compound.py episode.json workdir [stills comma-list]"""
import math, os, subprocess, sys
import cairocffi as cairo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stairs
from hands import walk, sit_floor, draw, blend, ss, lerp, hexc, mixc

W, H, FPS, DUR = 1080, 1920, 30, 31.0
WHITE = (0.95, 0.95, 0.97)
GRAY = (0.60, 0.60, 0.64)
GOLD = hexc("#ffcf5a")
RED = hexc("#ff6b5a")
X0, X1 = 110, 990          # day 0 .. day 365
BASE = 1180                # good lane, value 1.0
BASE_D = 1420              # bad lane, value 1.0                # value 1.0
UP_K = (BASE - 640) / 36.8  # px per unit above 1  (37.8 reaches y=640)
DN_K = 230                 # px per unit below 1
DAY_T = (3.2, 23.0)        # seconds in which the days run 1 -> 365
KEYS = [(3.2, 0), (8.0, 100), (11.5, 100), (23.0, 365)]  # slow to day 100, pause, then run
CFG = dict(title=["SAME START.", "1% A DAY."], good="READS 10 PAGES", bad="SCROLLS 1 MORE HOUR",
           caps=[(3.4, 7.0, "At first, you can't see the difference."),
                 (8.0, 11.8, "Day 100: 2.7x better... or 0.37x."),
                 (12.4, 22.6, "Nobody notices. Until it's too late.")],
           end=["Small choices.", "Every day."], q="Which 1% are you choosing today?")


def day_at(t):
    if t <= KEYS[0][0]:
        return 0.0
    for (t0, d0), (t1, d1) in zip(KEYS, KEYS[1:]):
        if t <= t1:
            return lerp(d0, d1, (t - t0) / (t1 - t0))
    return 365.0


def up_v(d): return 1.01 ** d
def dn_v(d): return 0.99 ** d
def px(d): return lerp(X0, X1, d / 365)
def up_y(d): return BASE - (up_v(d) - 1) * UP_K
def dn_y(d): return BASE_D + (1 - dn_v(d)) * DN_K


def background(cr, t):
    g = ss(18, 28, t)
    lg = cairo.LinearGradient(0, 0, 0, H)
    lg.add_color_stop_rgb(0, *mixc(hexc("#0c1220"), hexc("#141b33"), g))
    lg.add_color_stop_rgb(0.6, *mixc(hexc("#1b2540"), hexc("#2a2350"), g))
    lg.add_color_stop_rgb(1, hexc("#05060a")[0], hexc("#05060a")[1], hexc("#05060a")[2])
    cr.set_source(lg)
    cr.paint()
    # faint grid
    cr.set_line_width(1.5)
    cr.set_source_rgba(1, 1, 1, 0.05)
    for k in range(0, 366, 73):
        cr.move_to(px(k), 420); cr.line_to(px(k), 1640)
    for v in (10, 20, 30):
        cr.move_to(X0, BASE - (v - 1) * UP_K); cr.line_to(X1, BASE - (v - 1) * UP_K)
    cr.stroke()
    # baseline "value 1"
    cr.set_source_rgba(1, 1, 1, 0.22)
    cr.set_dash([10, 10])
    for b in (BASE, BASE_D):
        cr.move_to(X0 - 40, b); cr.line_to(X1 + 40, b)
    cr.stroke()
    cr.set_dash([])


def steps(cr, upto, fn, col, alpha, n=60, thick=16):
    """Staircase that follows a curve from day 0 to `upto`."""
    if upto <= 0:
        return
    k_end = max(1, int(n * upto / 365))
    cr.set_line_width(thick)
    cr.set_line_join(cairo.LINE_JOIN_MITER)
    cr.move_to(px(0), fn(0))
    for k in range(1, k_end + 1):
        d0, d1 = 365 * (k - 1) / n, min(upto, 365 * k / n)
        cr.line_to(px(d1), fn(d0))
        cr.line_to(px(d1), fn(d1))
    cr.set_source_rgba(*col, alpha)
    cr.stroke()


def tag(cr, x, y, txt, col, a, size=44):
    stairs.label(cr, x, y, txt, col, a, size)


def figure(cr, t, d, fn, good):
    x, y = px(d), fn(d)
    moving = DAY_T[0] < t < DAY_T[1]
    ph = t * 9
    s = 0.6
    if good:
        P = walk(ph if moving else 0, amp=1.0 if moving else 0.0, lean=0.25 if moving else 0.0)
        if t > DAY_T[1] + 0.3:  # arms up at the top
            arms_up = dict(elb0=(-30, -400), hand0=(-60, -470), elb1=(70, -400), hand1=(100, -470))
            P = blend(P, dict(P, **arms_up), ss(DAY_T[1] + 0.3, DAY_T[1] + 1.2, t))
        draw(cr, P, x, y - 8, scale=s, col=WHITE, face=dict(brow=2, mouth=8))
    else:
        tired = ss(10, 22, t)
        P = walk(ph if moving else 0, amp=(1.0 - 0.6 * tired) if moving else 0.0, lean=-0.1 - 0.3 * tired)
        if t > DAY_T[1]:
            P = blend(P, sit_floor(), ss(DAY_T[1], DAY_T[1] + 1.0, t))
        col = mixc(WHITE, GRAY, tired)
        draw(cr, P, x, y - 8, scale=s, col=col, face=dict(brow=-6, mouth=-8))


def counter(cr, t, d):
    a = ss(1.2, 2.0, t)
    tag(cr, W / 2, 380, f"DAY {max(1, int(round(d)))}", (0.9, 0.9, 0.95), a, 60)


def values(cr, t, d):
    a = ss(2.4, 3.2, t)
    if a <= 0:
        return
    u, v = up_v(d), dn_v(d)
    xu = min(px(d) + 40, X1 - 70)
    tag(cr, xu, up_y(d) - 300, f"x{u:.1f}" if u < 10 else f"x{u:.0f}" if u < 37.5 else "x37.8", GOLD, a, 54)
    tag(cr, min(px(d) + 90, X1 - 70), dn_y(d) + 70, f"x{v:.2f}", RED, a, 48)
    # habit labels under the title, at the start
    la = ss(1.6, 2.4, t) * (1 - ss(8.0, 9.0, t))
    if la > 0:
        tag(cr, W / 2 + 80, BASE + 60, CFG["good"], GOLD, la, 40)
        tag(cr, W / 2 + 80, BASE_D + 60, CFG["bad"], RED, la, 40)


def frame(cr, t):
    background(cr, t)
    d = day_at(t)
    steps(cr, d, up_y, GOLD, 0.9)
    steps(cr, d, dn_y, RED, 0.75)
    figure(cr, t, d, dn_y, False)
    figure(cr, t, d, up_y, True)
    counter(cr, t, d)
    values(cr, t, d)
    stairs.FW = W
    stairs.label(cr, W / 2, 150, CFG["title"][0], WHITE, ss(0.2, 1.0, t), 80)
    stairs.label(cr, W / 2, 240, CFG["title"][1], GOLD, ss(0.6, 1.4, t), 70)
    for a0, a1, txt in CFG["caps"]:
        ca = ss(a0, a0 + 0.4, t) * (1 - ss(a1 - 0.4, a1, t))
        if ca > 0:
            stairs.text_block(cr, [txt], 1760, 50, ca, [WHITE])
    if t > DAY_T[1]:
        ea = ss(DAY_T[1] + 1.5, DAY_T[1] + 2.3, t)
        stairs.text_block(cr, ["Same person. Same start."] if t < DAY_T[1] + 3.5 else CFG["end"], 1760, 58,
                          ea, [WHITE, GOLD])
        stairs.label(cr, W / 2, 1880, CFG["q"], (0.85, 0.85, 0.9), ss(DUR - 4.5, DUR - 3.8, t), 40)
    fo = ss(DUR - 0.6, DUR, t) + (1 - ss(0, 0.4, t))
    if fo > 0:
        cr.set_source_rgba(0, 0, 0, min(1, fo))
        cr.paint()


def main():
    import json
    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        CFG.update(json.load(open(sys.argv[1])).get("compound", {}))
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
