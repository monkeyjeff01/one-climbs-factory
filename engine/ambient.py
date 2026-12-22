"""Life around the hero for the long 16:9 videos: extra scenery (trees, bushes, flowers, buildings, cars, lamps,
birds, plants, shelves...) and background people (walkers, joggers, people on benches, coworkers, gym-goers,
dancers) spread across the wide world. Everything is drawn behind the hero.
scenery(cr, setting, t, G, WW) then people(cr, setting, t, G, WW, hero_x)"""
import math, random
import cairocffi as cairo
from hands import walk, sit_floor, draw, emo, hexc, lerp

# tints so the extras don't all look the same (all lighter-grey family, the hero stays pure white)
TINTS = [(0.74, 0.79, 0.88), (0.86, 0.76, 0.80), (0.80, 0.84, 0.74), (0.86, 0.82, 0.70), (0.76, 0.74, 0.86),
         (0.72, 0.84, 0.84), (0.84, 0.78, 0.72)]
FACES = ["calm", "smile", "calm", "joy", "smile", "doubt", "calm", "tired"]

OUTDOOR = {"street", "park", "park_night", "rooftop", "beach"}


# ------------------------------------------------------------------ helpers
def col(cr, h, a=1.0):
    cr.set_source_rgba(*hexc(h), a)


def rrect(cr, x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0); cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cr.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    cr.close_path()


def glow(cr, x, y, r, c, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *c, a); g.add_color_stop_rgba(1, *c, 0)
    cr.set_source(g); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()


# ------------------------------------------------------------------ scenery pieces
def tree(cr, x, g, s, night=False, kind=0, sway=0.0):
    col(cr, "#4a3426" if not night else "#2a1f19")
    cr.move_to(x - 18 * s, g); cr.line_to(x - 10 * s, g - 300 * s); cr.line_to(x + 10 * s, g - 300 * s); cr.line_to(x + 18 * s, g); cr.close_path(); cr.fill()
    greens = (["#2f7d46", "#3b9254", "#27693b"] if kind == 0 else ["#4f8f3a", "#64a447", "#3e7a2e"]) if not night else ["#173a26", "#1e4a30", "#12301f"]
    if kind == 2:   # pine
        for k in range(4):
            col(cr, greens[k % 3])
            w = (170 - k * 30) * s; y = g - (180 + k * 95) * s
            cr.move_to(x - w + sway * k, y + 60 * s); cr.line_to(x + sway * (k + 1), y - 120 * s); cr.line_to(x + w + sway * k, y + 60 * s); cr.close_path(); cr.fill()
        return
    for i, (dx, dy, r) in enumerate(((0, -400, 125), (-95, -330, 95), (95, -335, 100), (0, -510, 95), (-60, -460, 85), (70, -455, 88))):
        col(cr, greens[i % 3])
        cr.arc(x + (dx + sway * (1 + dy / -400)) * s, g + dy * s, r * s, 0, 2 * math.pi); cr.fill()


def bush(cr, x, g, s, night=False, flowers=None):
    c = ["#2f7d46", "#3b9254"] if not night else ["#173a26", "#1e4a30"]
    for i, (dx, r) in enumerate(((-50, 45), (0, 60), (50, 48), (-20, 40), (30, 38))):
        col(cr, c[i % 2]); cr.arc(x + dx * s, g - r * s * 0.8 - (i > 2) * 30 * s, r * s, 0, 2 * math.pi); cr.fill()
    if flowers:
        r = random.Random(int(x))
        for _ in range(7):
            col(cr, flowers); cr.arc(x + r.uniform(-80, 80) * s, g - r.uniform(30, 100) * s, 7 * s, 0, 2 * math.pi); cr.fill()


def flower_bed(cr, x, g, w, night=False):
    r = random.Random(int(x) * 7)
    for i in range(int(w / 26)):
        fx = x + i * 26 + r.uniform(-6, 6); h = r.uniform(30, 60)
        col(cr, "#2f7d46" if not night else "#1a4029"); cr.set_line_width(4); cr.move_to(fx, g); cr.line_to(fx, g - h); cr.stroke()
        col(cr, r.choice(["#ff6b8a", "#ffd166", "#f7f7ff", "#c77dff", "#ff9f43"]) if not night else "#6a5a7a")
        cr.arc(fx, g - h, 9, 0, 2 * math.pi); cr.fill()


def lamp(cr, x, g, on=1.0):
    col(cr, "#1d2230"); cr.rectangle(x - 6, g - 470, 12, 470); cr.fill(); cr.rectangle(x - 22, g - 478, 44, 16); cr.fill()
    col(cr, "#fff2c4" if on > 0.5 else "#8c8a7a"); cr.arc(x, g - 455, 16, 0, 2 * math.pi); cr.fill()
    if on > 0.5:
        glow(cr, x, g - 455, 180, (1, 0.88, 0.6), 0.35)


def bench(cr, x, g):
    col(cr, "#7a4f2e"); cr.rectangle(x - 110, g - 70, 220, 14); cr.fill(); cr.rectangle(x - 110, g - 130, 220, 12); cr.fill()
    col(cr, "#2d2f38"); cr.rectangle(x - 100, g - 70, 10, 70); cr.fill(); cr.rectangle(x + 90, g - 70, 10, 70); cr.fill()
    cr.rectangle(x - 100, g - 130, 8, 60); cr.fill(); cr.rectangle(x + 92, g - 130, 8, 60); cr.fill()


def car(cr, x, g, c, s=1.0, flip=False):
    cr.save(); cr.translate(x, g); cr.scale(-s if flip else s, s)
    col(cr, c); rrect(cr, -170, -110, 340, 75, 22); cr.fill()
    cr.move_to(-100, -108); cr.curve_to(-70, -175, 60, -175, 100, -108); cr.close_path(); cr.fill()
    col(cr, "#bfe3ff", 0.85); cr.move_to(-80, -110); cr.curve_to(-60, -160, -5, -160, -5, -110); cr.close_path(); cr.fill()
    cr.move_to(5, -110); cr.curve_to(5, -160, 60, -160, 82, -110); cr.close_path(); cr.fill()
    for wx in (-100, 100):
        col(cr, "#15161c"); cr.arc(wx, -32, 32, 0, 2 * math.pi); cr.fill()
        col(cr, "#9aa0ad"); cr.arc(wx, -32, 13, 0, 2 * math.pi); cr.fill()
    col(cr, "#ffe7a3"); cr.rectangle(158, -95, 12, 16); cr.fill()
    cr.restore()


def hydrant(cr, x, g):
    col(cr, "#d64545"); rrect(cr, x - 18, g - 70, 36, 70, 8); cr.fill(); cr.arc(x, g - 70, 18, math.pi, 0); cr.fill()
    cr.rectangle(x - 28, g - 50, 56, 14); cr.fill()


def trash(cr, x, g):
    col(cr, "#3f4a56"); rrect(cr, x - 28, g - 90, 56, 90, 6); cr.fill(); col(cr, "#2c343d"); cr.rectangle(x - 32, g - 96, 64, 12); cr.fill()


def birds(cr, t, WW, top, n=5, seed=1):
    r = random.Random(seed)
    col(cr, "#20222b", 0.8); cr.set_line_width(4)
    for k in range(n):
        x = (r.uniform(0, WW) + t * r.uniform(40, 90)) % (WW + 400) - 200
        y = top + r.uniform(0, 260) + math.sin(t * 2 + k) * 12
        f = math.sin(t * 9 + k * 2) * 12
        cr.move_to(x - 22, y - f); cr.line_to(x, y); cr.line_to(x + 22, y - f); cr.stroke()


def skyline(cr, WW, g, c, a, seed=3, lit=0.0):
    r = random.Random(seed); x = -500
    while x < WW + 500:
        w = r.uniform(90, 190); h = r.uniform(250, 620)
        col(cr, c, a); cr.rectangle(x, g - 160 - h, w, h + 160); cr.fill()
        if lit:
            for wy in range(int(g - 140 - h), int(g - 200), 46):
                for wx in range(int(x + 14), int(x + w - 20), 34):
                    if r.random() < 0.4:
                        col(cr, "#ffd98a", lit); cr.rectangle(wx, wy, 14, 20); cr.fill()
        x += w + r.uniform(5, 40)


def plant_pot(cr, x, g, s=1.0):
    col(cr, "#b5653a"); cr.move_to(x - 40 * s, g - 90 * s); cr.line_to(x + 40 * s, g - 90 * s); cr.line_to(x + 30 * s, g); cr.line_to(x - 30 * s, g); cr.close_path(); cr.fill()
    for a_, l in ((-0.9, 150), (-0.4, 190), (0.1, 210), (0.5, 180), (0.9, 140)):
        col(cr, "#2f8a4c"); cr.save(); cr.translate(x, g - 90 * s); cr.rotate(a_ * 0.7)
        cr.scale(1, 1); cr.move_to(0, 0); cr.curve_to(-30 * s, -l * 0.5 * s, -10 * s, -l * s, 0, -l * s); cr.curve_to(10 * s, -l * s, 30 * s, -l * 0.5 * s, 0, 0); cr.fill(); cr.restore()


def picture(cr, x, y, w, h, seed):
    r = random.Random(seed)
    col(cr, "#3a2c22"); cr.rectangle(x - 8, y - 8, w + 16, h + 16); cr.fill()
    col(cr, r.choice(["#8ec5ff", "#ffcf8a", "#b7e4c7", "#f4a6b7"])); cr.rectangle(x, y, w, h); cr.fill()
    col(cr, r.choice(["#2f7d46", "#e07a5f", "#3d405b"])); cr.move_to(x, y + h); cr.line_to(x + w * 0.4, y + h * 0.4); cr.line_to(x + w * 0.7, y + h * 0.75); cr.line_to(x + w, y + h * 0.5); cr.line_to(x + w, y + h); cr.close_path(); cr.fill()


def shelf(cr, x, y, w, seed):
    r = random.Random(seed)
    col(cr, "#6b4a32"); cr.rectangle(x, y, w, 12); cr.fill()
    bx = x + 8
    while bx < x + w - 30:
        bw = r.uniform(14, 30); bh = r.uniform(50, 85)
        col(cr, r.choice(["#e07a5f", "#3d405b", "#81b29a", "#f2cc8f", "#6d597a"])); cr.rectangle(bx, y - bh, bw, bh); cr.fill()
        bx += bw + 3


def desk(cr, x, g, screen=True):
    col(cr, "#cfd6de"); cr.rectangle(x - 130, g - 150, 260, 16); cr.fill()
    col(cr, "#9aa3ad"); cr.rectangle(x - 120, g - 134, 10, 134); cr.fill(); cr.rectangle(x + 110, g - 134, 10, 134); cr.fill()
    if screen:
        col(cr, "#2b2f3a"); cr.rectangle(x - 60, g - 255, 120, 82); cr.fill(); cr.rectangle(x - 6, g - 173, 12, 22); cr.fill()
        col(cr, "#5fa8ff", 0.8); cr.rectangle(x - 52, g - 247, 104, 66); cr.fill()


def chair(cr, x, g):
    col(cr, "#30343f"); cr.rectangle(x - 40, g - 95, 80, 14); cr.fill(); cr.rectangle(x + 30, g - 190, 12, 100); cr.fill()
    cr.rectangle(x - 4, g - 85, 8, 70); cr.fill(); cr.rectangle(x - 35, g - 18, 70, 8); cr.fill()


def rack(cr, x, g):
    col(cr, "#2b2e36"); cr.rectangle(x - 150, g - 230, 12, 230); cr.fill(); cr.rectangle(x + 138, g - 230, 12, 230); cr.fill()
    cr.rectangle(x - 150, g - 130, 300, 10); cr.fill(); cr.rectangle(x - 150, g - 230, 300, 10); cr.fill()
    for k in range(6):
        col(cr, ["#d64545", "#3c7dd9", "#f2b134"][k % 3]); cr.arc(x - 120 + k * 48, g - 150, 18, 0, 2 * math.pi); cr.fill()
        cr.arc(x - 120 + k * 48, g - 250, 15, 0, 2 * math.pi); cr.fill()


def treadmill(cr, x, g):
    col(cr, "#2b2e36"); cr.move_to(x - 140, g - 10); cr.line_to(x + 120, g - 30); cr.line_to(x + 120, g - 10); cr.line_to(x - 140, g); cr.close_path(); cr.fill()
    cr.rectangle(x + 110, g - 210, 12, 190); cr.fill(); cr.rectangle(x + 70, g - 220, 70, 30); cr.fill()


def window(cr, x, y, w, h, night):
    col(cr, "#2a2d3a"); cr.rectangle(x - 10, y - 10, w + 20, h + 20); cr.fill()
    g = cairo.LinearGradient(0, y, 0, y + h)
    if night:
        g.add_color_stop_rgb(0, 0.05, 0.07, 0.18); g.add_color_stop_rgb(1, 0.12, 0.12, 0.3)
    else:
        g.add_color_stop_rgb(0, 0.55, 0.78, 1.0); g.add_color_stop_rgb(1, 0.85, 0.93, 1.0)
    cr.set_source(g); cr.rectangle(x, y, w, h); cr.fill()
    r = random.Random(int(x)); bx = x
    while bx < x + w - 10:
        bw = r.uniform(25, 60); bh = r.uniform(h * 0.2, h * 0.7)
        col(cr, "#1a1d2b" if night else "#7d98b8", 0.9); cr.rectangle(bx, y + h - bh, min(bw, x + w - bx), bh); cr.fill()
        bx += bw + 4
    col(cr, "#2a2d3a"); cr.rectangle(x + w / 2 - 5, y, 10, h); cr.fill()


def disco(cr, t, WW):
    r = random.Random(5)
    for k in range(10):
        x = r.uniform(0, WW); c = r.choice([(1, 0.3, 0.6), (0.3, 0.7, 1), (0.7, 0.4, 1), (1, 0.8, 0.2)])
        glow(cr, x + math.sin(t * 1.5 + k) * 200, 500 + math.cos(t * 1.2 + k) * 150, 260, c, 0.18)


# ------------------------------------------------------------------ scenery by setting
def scenery(cr, setting, t, G, WW):
    night = setting in ("park_night",)
    if setting in ("street",):
        skyline(cr, WW, G, "#3a4160", 0.55, seed=11, lit=0.5)
        for x in range(-200, WW + 300, 520):
            tree(cr, x + 90, G, 0.75, night=True, kind=0, sway=math.sin(t + x) * 6)
        for x in (300, 1300, 2300):
            lamp(cr, x, G, on=1.0)
        for x, c, f, s in ((520, "#d64545", False, 0.9), (1720, "#3c7dd9", True, 0.9), (2560, "#f2b134", False, 0.9)):
            car(cr, x, G + 6, c, s, f)
        hydrant(cr, 950, G); trash(cr, 2050, G)
        cx = (t * 260) % (WW + 1200) - 600           # a car passing in the distance
        car(cr, cx, G - 40, "#6d597a", 0.6)
    elif setting in ("park", "park_night"):
        skyline(cr, WW, G - 120, "#2b3350" if night else "#8aa6c8", 0.5 if night else 0.45, seed=4, lit=0.5 if night else 0)
        for x, k in ((-80, 2), (260, 0), (620, 1), (1100, 2), (1500, 0), (1900, 1), (2280, 0), (2650, 2)):
            tree(cr, x, G - 30, 0.95 if k != 2 else 0.8, night, k, math.sin(t * 0.8 + x) * 8)
        for x in (100, 820, 1700, 2450):
            bush(cr, x, G + 4, 1.0, night, "#ff8fab" if not night else None)
        flower_bed(cr, 1200, G + 2, 300, night); flower_bed(cr, 2100, G + 2, 260, night)
        for x in (450, 2000):
            bench(cr, x, G)
        for x in (700, 1800):
            lamp(cr, x, G, on=1.0 if night else 0.0)
        if not night:
            birds(cr, t, WW, 180, 6, seed=2)
    elif setting == "rooftop":
        skyline(cr, WW, G - 60, "#2c3150", 0.7, seed=9, lit=0.6)
        for x in (200, 2450):
            plant_pot(cr, x, G, 1.2)
        col(cr, "#5a6070"); cr.rectangle(-500, G - 120, WW + 1000, 10); cr.fill()
        for x in range(-500, WW + 500, 90):
            cr.rectangle(x, G - 120, 8, 120); cr.fill()
        birds(cr, t, WW, 200, 7, seed=6)
    elif setting == "beach":
        for x in (150, 2500):
            tree(cr, x, G, 0.9, False, 1)
        birds(cr, t, WW, 180, 6, seed=8)
    elif setting == "office":
        for x in (200, 700, 2000, 2500):
            window(cr, x - 160, G - 1050, 320, 380, False)
        for x in (250, 640, 2050, 2450):
            desk(cr, x, G); chair(cr, x - 10, G)
        for x in (60, 1000, 2250, 2680):
            plant_pot(cr, x, G, 1.1)
        shelf(cr, 1950, G - 560, 300, 3); picture(cr, 900, G - 760, 160, 110, 4)
        col(cr, "#cfe8ff"); rrect(cr, 1460, G - 300, 70, 160, 10); cr.fill(); col(cr, "#9fb3c8"); cr.rectangle(1450, G - 140, 90, 140); cr.fill()  # water cooler
    elif setting == "gym":
        for x in (250, 2350):
            rack(cr, x, G)
        for x in (700, 2000):
            treadmill(cr, x, G)
        for x in (520, 1600, 2600):
            plant_pot(cr, x, G, 0.9)
    elif setting == "kitchen":
        shelf(cr, 150, G - 600, 360, 21); shelf(cr, 2250, G - 640, 330, 22)
        picture(cr, 2000, G - 820, 140, 100, 7)
        for x in (60, 2600):
            plant_pot(cr, x, G, 1.0)
        col(cr, "#e6e1d8"); cr.rectangle(1950, G - 230, 380, 230); cr.fill()
        col(cr, "#8f8a80"); cr.rectangle(1950, G - 240, 380, 14); cr.fill()
        col(cr, "#d64545"); cr.arc(2050, G - 270, 30, math.pi, 0); cr.fill()
    elif setting == "bedroom":
        shelf(cr, 1560, G - 660, 300, 31); picture(cr, 1650, G - 930, 170, 120, 9); picture(cr, 520, G - 860, 150, 110, 12)
        shelf(cr, 2350, G - 600, 260, 33)
        plant_pot(cr, 1960, G, 1.1); plant_pot(cr, 700, G, 0.9); plant_pot(cr, 2650, G, 1.0)
        col(cr, "#5b4636"); cr.rectangle(2200, G - 220, 260, 220); cr.fill()   # dresser
        col(cr, "#4a382b"); cr.rectangle(2215, G - 205, 230, 90); cr.fill(); cr.rectangle(2215, G - 105, 230, 90); cr.fill()
    elif setting == "club":
        disco(cr, t, WW)
    elif setting == "school":
        for x in (300, 2300):
            desk(cr, x, G, screen=False); chair(cr, x, G)
        shelf(cr, 1950, G - 620, 300, 41); plant_pot(cr, 2650, G, 1.0)
    elif setting == "hospital":
        plant_pot(cr, 2550, G, 1.0); picture(cr, 2150, G - 820, 160, 110, 14)


# ------------------------------------------------------------------ background people
def person(cr, P, x, g, k, t, scale=0.82, mirror=False, face=None, alpha=0.95):
    f = emo(face or FACES[k % len(FACES)], t + k)
    f["blink"] = 1.0 if ((t + k * 0.7) % 3.7) < 0.12 else 0.0
    draw(cr, P, x, g, scale=scale, mirror=mirror, col=TINTS[k % len(TINTS)], face=f, alpha=alpha, hair=(k % 3 == 1))


def walker(cr, t, k, x0, v, WW, g, hero_x, scale=0.8):
    x = (x0 + v * t) % (WW + 600) - 300
    if abs(x - hero_x) < 150:               # walk behind the hero but fade so the hero stays readable
        a = 0.55
    else:
        a = 0.95
    person(cr, walk(t * 6 * abs(v) / 120 + k), x, g, k, t, scale, mirror=v < 0, alpha=a)


def jogger(cr, t, k, x0, v, WW, g, scale=0.8):
    x = (x0 + v * t) % (WW + 600) - 300
    ph = t * 9 + k
    P = walk(ph, amp=1.4, lean=0.25)
    s = math.sin(ph)
    P.update(elb0=(P["sh"][0] - 35 * s, P["sh"][1] + 75), hand0=(P["sh"][0] - 35 * s + 40, P["sh"][1] + 35),
             elb1=(P["sh"][0] + 35 * s, P["sh"][1] + 75), hand1=(P["sh"][0] + 35 * s + 40, P["sh"][1] + 35))
    person(cr, P, x, g, k, t, scale, mirror=v < 0, face="smile")


def sitter(cr, t, k, x, g, scale=0.8, mirror=False, face=None):
    P = sit_floor()
    P = {kk: (vv[0], vv[1] - 70) for kk, vv in P.items()}
    P["foot0"] = (P["foot0"][0], 0); P["foot1"] = (P["foot1"][0], 0)
    person(cr, P, x, g, k, t, scale, mirror, face)


def stander(cr, t, k, x, g, scale=0.8, mirror=False, face=None, arms=None):
    person(cr, walk(0, amp=0, lean=0.03 * math.sin(t * 1.3 + k), arms=arms), x, g, k, t, scale, mirror, face)


def phone_arms(sh):
    return dict(elb0=(sh[0] + 35, sh[1] + 70), hand0=(sh[0] + 70, sh[1] - 5), elb1=(sh[0] - 10, sh[1] + 85), hand1=(sh[0], sh[1] + 165))


def cup_arms(sh):
    return dict(elb0=(sh[0] + 30, sh[1] + 85), hand0=(sh[0] + 60, sh[1] + 40), elb1=(sh[0] - 10, sh[1] + 85), hand1=(sh[0], sh[1] + 165))


def dance_arms(t, k):
    u = math.sin(t * 6 + k)
    return lambda sh: dict(elb0=(sh[0] + 50, sh[1] - 30 + 30 * u), hand0=(sh[0] + 40, sh[1] - 140 + 40 * u),
                           elb1=(sh[0] - 50, sh[1] - 20 - 30 * u), hand1=(sh[0] - 30, sh[1] - 130 - 40 * u))


def lift_arms(t, k):
    u = 0.5 + 0.5 * math.sin(t * 3 + k)
    return lambda sh: dict(elb0=(sh[0] + 45, sh[1] + 80 - 60 * u), hand0=(sh[0] + 40, sh[1] + 20 - 120 * u),
                           elb1=(sh[0] - 35, sh[1] + 80 - 60 * u), hand1=(sh[0] - 30, sh[1] + 20 - 120 * u))


def people(cr, setting, t, G, WW, hero_x, scene=""):
    g = G - 18                                 # a little further back than the hero
    if setting == "street":
        for k, (x0, v) in enumerate(((0, 95), (900, -80), (1700, 110), (2300, -100), (400, -70))):
            walker(cr, t, k, x0, v, WW, g, hero_x)
        stander(cr, t, 5, 2350, g, mirror=True, face="calm", arms=phone_arms)
        stander(cr, t, 6, 180, g, face="smile", arms=cup_arms)
    elif setting in ("park", "park_night"):
        jogger(cr, t, 1, 300, 210, WW, g)
        jogger(cr, t, 4, 1800, -190, WW, g)
        walker(cr, t, 2, 1200, 70, WW, g, hero_x)
        sitter(cr, t, 3, 430, G, mirror=False, face="smile"); sitter(cr, t, 6, 2010, G, mirror=True, face="calm")
        if setting == "park":
            stander(cr, t, 0, 2550, g, mirror=True, face="joy", arms=phone_arms)
    elif setting == "office":
        for k, x in enumerate((250, 640, 2050, 2450)):
            sitter(cr, t, k, x - 30, G - 10, mirror=k % 2 == 1, face=["calm", "tired", "doubt", "calm"][k])
        stander(cr, t, 5, 1480 + 120, g, mirror=True, arms=cup_arms, face="smile")
        walker(cr, t, 6, 300, 60, WW, g, hero_x)
    elif setting == "gym":
        stander(cr, t, 1, 250, g, face="angry", arms=lift_arms(t, 1))
        stander(cr, t, 2, 2350, g, mirror=True, face="frustrated", arms=lift_arms(t, 3))
        for k, x in ((3, 680), (4, 1980)):
            P = walk(t * 9 + k, amp=1.3, lean=0.2)
            person(cr, P, x, G - 30, k, t, 0.8, face="tired")
    elif setting == "club":
        for k, x in enumerate((150, 420, 650, 1950, 2200, 2480)):
            stander(cr, t, k, x, g + 8 * math.sin(t * 6 + k), mirror=k % 2 == 0, face="joy", arms=dance_arms(t, k))
    elif setting == "kitchen":
        stander(cr, t, 2, 2150, g, mirror=True, face="smile", arms=cup_arms)
    elif setting == "school":
        sitter(cr, t, 1, 280, G - 10, face="doubt"); sitter(cr, t, 4, 2280, G - 10, mirror=True, face="calm")
        walker(cr, t, 3, 800, 55, WW, g, hero_x)
    elif setting == "rooftop":
        stander(cr, t, 3, 2450, g, mirror=True, face="love", scale=0.7)
    elif setting == "beach":
        walker(cr, t, 1, 200, 60, WW, g, hero_x); jogger(cr, t, 2, 1500, -170, WW, g)
    elif setting == "hospital":
        stander(cr, t, 4, 2300, g, mirror=True, face="calm")
