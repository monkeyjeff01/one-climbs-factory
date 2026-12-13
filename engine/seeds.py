"""SAME PAYCHECK. DIFFERENT SEEDS. (One Climbs original)
Top: the party turns every coin into confetti. Bottom: every coin goes into a pot that becomes a tree.
Twist: the saver tosses one coin up; the partier plants it. It's never too late."""
import math, os, random, subprocess, sys
import cairocffi as cairo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stairs
from hands import walk, sit_floor, draw, blend, ss, lerp, hexc, mixc

W, H, FPS, DUR = 1080, 1920, 30, 31.0
TOP_G, BOT_G = 900, 1640
TOP_Y0, BOT_Y0 = 330, 1020
WHITE = (0.95, 0.95, 0.97)
GRAY = (0.62, 0.62, 0.66)
GOLD = hexc("#ffcf5a")
PARTY_X, SAVER_X, POT_X = 330, 470, 690
SHORT = dict(DUR=31.0, pays=[2.0 + 1.9 * k for k in range(9)], leave=[(9.5, 11.0), (12.5, 14.0), (15.0, 16.5)],
             light=(16.0, 19.0), bottles=(4.0, 18.0), sad=(18.6, 19.8), rain=(18.8, 19.6, 24.4, 25.6),
             pick=(20.4, 21.6), toss=(21.4, 23.0), topot=(23.2, 23.6), pot2=(23.6, 24.2), sprout=(24.4, 25.4),
             rest=25.5, twist=(24.4, 25.0, 27.0, 27.4), end=(27.4, 28.0), q=28.2, age=(2.0, 18.0), stack=(19.0, 26.0),
             bills=[], pays2=[], rise=None, grow2=None, warm=None, age2=None, rest2=None)
LONG = dict(DUR=62.0, pays=[2.0 + 2.4 * k for k in range(14)], leave=[(14.0, 15.5), (21.0, 22.5), (27.0, 28.5)],
            light=(31.0, 34.5), bottles=(4.0, 33.0), sad=(34.5, 35.8), rain=(34.8, 35.6, 40.4, 41.6),
            pick=(36.4, 37.6), toss=(37.4, 39.0), topot=(39.2, 39.6), pot2=(39.6, 40.2), sprout=(40.4, 41.4),
            rest=41.5, twist=(40.6, 41.2, 45.6, 46.0), end=(56.4, 57.0), q=57.4, age=(2.0, 33.0), stack=(35.0, 55.0),
            bills=[24.6, 29.2, 32.6], pays2=[44.0 + 2.2 * k for k in range(5)], rise=(42.0, 43.0), grow2=(44.0, 54.5),
            warm=(41.6, 43.0), age2=(42.0, 54.0), rest2=54.8)
T = SHORT
PAYDAYS = T["pays"]


def use(long):
    global T, PAYDAYS, DUR
    T = LONG if long else SHORT
    PAYDAYS = T["pays"]
    DUR = T["DUR"]
CFG = dict(title=["SAME PAYCHECK.", "DIFFERENT SEEDS."], age0=25, age1=45,
           tags=["SPEND IT", "PLANT IT"], twist=["It's never too late to plant."],
           end=["Same paycheck.", "Different seeds."], q="Which one are you? 1 or 2", long=False, age2=52)


def coin(cr, x, y, r=18, a=1.0, glow=True):
    if glow:
        rg = cairo.RadialGradient(x, y, 0, x, y, r * 3)
        rg.add_color_stop_rgba(0, 1, 0.85, 0.4, 0.45 * a)
        rg.add_color_stop_rgba(1, 1, 0.85, 0.4, 0)
        cr.set_source(rg)
        cr.arc(x, y, r * 3, 0, 2 * math.pi)
        cr.fill()
    cr.arc(x, y, r + 3, 0, 2 * math.pi)
    cr.set_source_rgba(0.35, 0.22, 0.05, a)
    cr.fill()
    cr.arc(x, y, r, 0, 2 * math.pi)
    cr.set_source_rgba(1, 0.84, 0.35, a)
    cr.fill()
    cr.arc(x - r * 0.25, y - r * 0.25, r * 0.45, 0, 2 * math.pi)
    cr.set_source_rgba(1, 0.95, 0.7, 0.7 * a)
    cr.fill()


def panel(cr, y0, g, top_col, bot_col):
    lg = cairo.LinearGradient(0, y0, 0, g)
    lg.add_color_stop_rgb(0, *top_col)
    lg.add_color_stop_rgb(1, *bot_col)
    cr.set_source(lg)
    cr.rectangle(0, y0, W, g - y0)
    cr.fill()
    cr.set_source_rgb(0.12, 0.12, 0.14)
    cr.rectangle(0, g, W, 40)
    cr.fill()
    cr.set_source_rgb(0.2, 0.2, 0.23)
    cr.rectangle(0, g, W, 6)
    cr.fill()


# ------------------------------------------------------------------ top: the party
def party(cr, t):
    light = 1 - 0.85 * ss(*T['light'], t)
    panel(cr, TOP_Y0, TOP_G, mixc(hexc("#140a22"), hexc("#07070a"), 1 - light), hexc("#1a1024"))
    # disco ball + sweeping beams
    bx, by = 560, TOP_Y0 + 60
    cols = [hexc("#ff4fa3"), hexc("#4fd2ff"), hexc("#b07cff"), hexc("#ffd84f")]
    for i, c in enumerate(cols):
        ang = math.pi / 2 + 0.55 * math.sin(t * 1.3 + i * 1.7) * (0.3 + light)
        cr.move_to(bx, by)
        cr.line_to(bx + 900 * math.cos(ang - 0.09), by + 900 * math.sin(ang - 0.09))
        cr.line_to(bx + 900 * math.cos(ang + 0.09), by + 900 * math.sin(ang + 0.09))
        cr.close_path()
        cr.set_source_rgba(*c, 0.16 * light)
        cr.fill()
    cr.set_source_rgb(0.3, 0.3, 0.32)
    cr.set_line_width(3)
    cr.move_to(bx, TOP_Y0); cr.line_to(bx, by - 26); cr.stroke()
    cr.arc(bx, by, 28, 0, 2 * math.pi)
    cr.set_source_rgb(0.75, 0.75, 0.8)
    cr.fill()
    for i in range(-2, 3):
        for j in range(-2, 3):
            if (i + j + int(t * 6)) % 3 == 0 and i * i + j * j < 6:
                cr.rectangle(bx + i * 10 - 4, by + j * 10 - 4, 8, 8)
                cr.set_source_rgba(1, 1, 1, 0.8 * light)
                cr.fill()
    # bottles pile up on the floor
    n_b = int(ss(*T['bottles'], t) * (9 if T is SHORT else 13))
    rnd = random.Random(11)
    for i in range(n_b):
        x = rnd.uniform(60, 900)
        cr.save()
        cr.translate(x, TOP_G - 9)
        cr.rotate(rnd.choice([0, 1.57, -1.57, 1.3]))
        cr.set_source_rgb(0.18, 0.42, 0.3)
        cr.rectangle(-9, -14, 18, 28)
        cr.fill()
        cr.rectangle(-4, -24, 8, 12)
        cr.fill()
        cr.restore()
    # friends dance, then leave one by one
    leave = T['leave']
    for i, (fx0, (la, lb)) in enumerate(zip([150, 560, 700], leave)):
        k = ss(la, lb, t)
        if k >= 1:
            continue
        x = fx0 + (1100 - fx0) * k if i else fx0 - 300 * k
        ph = t * 7 + i * 2
        arms = (lambda s, ph=ph: dict(elb0=(s[0] + 40, s[1] - 60 + 25 * math.sin(ph)), hand0=(s[0] + 55, s[1] - 140 + 40 * math.sin(ph)),
                                       elb1=(s[0] - 40, s[1] - 50 - 25 * math.sin(ph)), hand1=(s[0] - 60, s[1] - 130 - 40 * math.sin(ph))))
        P = walk(ph if k > 0 else ph * 0.5, 0.5 if k > 0 else 0.35, lean=0.05, arms=None if k > 0 else arms)
        draw(cr, P, x, TOP_G, 0.82, i == 0, GRAY, dict(brow=-3, mouth=-9), alpha=1 - 0.6 * k)
    # main partier
    sad = ss(*T['sad'], t)
    catch = ss(T['toss'][1] - 0.6, T['toss'][1], t) * (1 - ss(T['pot2'][0], T['pot2'][0] + 0.4, t))
    ph = t * 7
    arms = lambda s: dict(elb0=(s[0] + 40, s[1] - 60), hand0=(s[0] + 50, s[1] - 150 + 30 * math.sin(ph)),
                          elb1=(s[0] - 40, s[1] - 50), hand1=(s[0] - 55, s[1] - 140 - 30 * math.sin(ph)))
    P = walk(ph * 0.5, 0.3 * (1 - sad), lean=0.05, arms=arms)
    if sad > 0:
        S = sit_floor()
        if catch > 0:
            S = dict(S, elb0=(20, -280), hand0=(40, -360))
        P = blend(P, S, sad)
    col = mixc(WHITE, (0.7, 0.7, 0.74), sad)
    hope = 0.0
    if T['rise']:  # long version: he stands up and starts planting too
        hope = ss(*T['rise'], t)
        if hope > 0:
            arms2, bend2 = planter_arms(t, T['pays2'])
            if T['rest2'] and t > T['rest2']:
                arms2, bend2 = rest_arms, 0
            P = blend(P, walk(0, 0, lean=0.12 + 0.6 * bend2, arms=arms2), hope)
            col = mixc(col, WHITE, ss(T['rise'][0], T['grow2'][1], t))
    draw(cr, P, PARTY_X, TOP_G, 0.82, False, col, dict(brow=4 if sad > 0.5 and hope < 0.5 else -3,
                                                        mouth=6 if sad > 0.5 and hope < 0.5 else -9))
    # long version: bills arrive and the debt bag grows
    n_bills = 0
    for bt in T['bills']:
        d = t - bt
        if d >= 1.0:
            n_bills += 1
        elif d >= 0:
            bill(cr, PARTY_X + 40 - 120 * ss(0.6, 1.0, d), lerp(TOP_Y0 - 30, TOP_G - 300, ss(0, 0.6, d)) + 260 * ss(0.6, 1.0, d))
    if n_bills:
        debt_bag(cr, PARTY_X - 170, TOP_G, 0.6 + 0.25 * n_bills, 1 - ss(T['grow2'][1] - 3, T['grow2'][1], t) if T['grow2'] else 1)
    # each paycheck: caught, thrown up, turned into confetti
    for k, tk in enumerate(PAYDAYS):
        d = t - tk
        hx, hy = PARTY_X + 45, TOP_G - 330
        if 0 <= d < 0.6:
            coin(cr, hx, lerp(TOP_Y0 - 20, hy, ss(0, 0.6, d)))
        elif 0.6 <= d < 1.0:
            coin(cr, hx + 20 * (d - 0.6), lerp(hy, TOP_Y0 + 90, ss(0.6, 1.0, d)))
        elif 1.0 <= d < 2.6:
            rnd = random.Random(k)
            for p in range(46):
                vx, vy = rnd.uniform(-260, 260), rnd.uniform(-320, 60)
                tt = d - 1.0
                x = hx + vx * tt
                y = TOP_Y0 + 90 + vy * tt + 260 * tt * tt
                cr.save()
                cr.translate(x, y)
                cr.rotate(tt * rnd.uniform(-8, 8))
                cr.rectangle(-7, -4, 14, 8)
                cr.restore()
                cr.set_source_rgba(*rnd.choice([(1, .3, .6), (.3, .8, 1), (1, .85, .3), (.6, .5, 1), (.4, 1, .6)]),
                                   1 - ss(1.0, 1.6, tt))
                cr.fill()
    # twist: a coin arrives from below, he plants it
    pot2 = ss(*T['pot2'], t)
    if pot2 > 0:
        px = PARTY_X + 170
        sprout = ss(*T['sprout'], t)
        g2 = 0.04 + 0.08 * sprout
        if T['grow2']:
            n2 = sum(1 for tk in T['pays2'] if t > tk + 1.1)
            g2 += 0.55 * ss(T['grow2'][0], T['grow2'][1], t)
        if sprout > 0:
            plant_draw(cr, px, TOP_G - 70, g2, 0.7, sprout, coins_on=int(6 * ss(0.4, 0.66, g2)))
        pot_draw(cr, px, TOP_G, 0.7, pot2)
        for tk in T['pays2']:
            d = t - tk
            hx, hy = PARTY_X + 50, TOP_G - 330
            if 0 <= d < 0.6:
                coin(cr, hx, lerp(TOP_Y0 - 20, hy, ss(0, 0.6, d)))
            elif 0.6 <= d < 1.1:
                k2 = ss(0.6, 1.1, d)
                coin(cr, lerp(hx, px, k2), lerp(hy, TOP_G - 90, k2) - 70 * math.sin(k2 * math.pi))
            rg = cairo.RadialGradient(px, TOP_G - 90, 0, px, TOP_G - 90, 170)
            fade = 1 - 0.75 * (ss(T['grow2'][0], T['grow2'][0] + 3, t) if T['grow2'] else 0)
            rg.add_color_stop_rgba(0, *GOLD, 0.35 * sprout * fade)
            rg.add_color_stop_rgba(1, *GOLD, 0)
            cr.set_source(rg)
            cr.arc(px, TOP_G - 90, 170, 0, 2 * math.pi)
            cr.fill()
    # rain when the party is over
    r0, r1, r2, r3 = T['rain']
    rain = ss(r0, r1, t) * (1 - ss(r2, r3, t))
    if rain > 0:
        cr.set_source_rgba(0.7, 0.75, 0.9, 0.35 * rain)
        cr.set_line_width(2.5)
        rnd = random.Random(4)
        for i in range(90):
            x0, y0, sp = rnd.uniform(0, W), rnd.uniform(0, 520), rnd.uniform(0.8, 1.3)
            y = TOP_Y0 + (y0 + t * 900 * sp) % 520
            cr.move_to(x0, y); cr.line_to(x0 - 5, y + 30)
        cr.stroke()
    if T['warm']:
        wa = ss(*T['warm'], t)
        if wa > 0:
            lx, ly = 520, TOP_Y0 + 30
            rg = cairo.RadialGradient(lx, ly, 10, lx, ly + 300, 560)
            rg.add_color_stop_rgba(0, 1, 0.9, 0.7, 0.2 * wa)
            rg.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
            cr.set_source(rg)
            cr.move_to(lx - 30, ly); cr.line_to(lx + 30, ly); cr.line_to(lx + 380, TOP_G); cr.line_to(lx - 380, TOP_G)
            cr.close_path(); cr.fill()
    stairs.label(cr, 120, TOP_Y0 + 70, "1", WHITE, ss(0.8, 1.4, t), 56)
    stairs.label(cr, 860, TOP_Y0 + 70, CFG["tags"][0], hexc("#ff5d73"), ss(0.8, 1.4, t), 42)


def rest_arms(s):
    return dict(elb0=(s[0] + 50, s[1] - 50), hand0=(s[0] - 5, s[1] - 95), elb1=(s[0] - 50, s[1] - 50), hand1=(s[0] + 5, s[1] - 95))


def planter_arms(t, pays):
    bend, arms = 0.0, None
    for tk in pays:
        d = t - tk
        if 0 <= d < 0.6:
            arms = lambda s: dict(elb0=(s[0] + 40, s[1] - 70), hand0=(s[0] + 60, s[1] - 150),
                                  elb1=(s[0] - 10, s[1] + 85), hand1=(s[0] - 15, s[1] + 165))
        elif 0.6 <= d < 1.2:
            bend = math.sin((d - 0.6) / 0.6 * math.pi)
            arms = lambda s: dict(elb0=(s[0] + 70, s[1] + 50), hand0=(s[0] + 140, s[1] + 70),
                                  elb1=(s[0] + 30, s[1] + 80), hand1=(s[0] + 60, s[1] + 140))
    return arms, bend


def bill(cr, x, y):
    cr.save()
    cr.translate(x, y)
    cr.rotate(0.15)
    cr.rectangle(-48, -30, 96, 60)
    cr.set_source_rgb(0, 0, 0); cr.set_line_width(6); cr.stroke_preserve()
    cr.set_source_rgb(0.95, 0.93, 0.88); cr.fill()
    cr.rectangle(-48, -30, 96, 20)
    cr.set_source_rgb(0.86, 0.15, 0.17); cr.fill()
    cr.restore()
    stairs.label(cr, x, y + 22, "BILL", (0.86, 0.15, 0.17), 1, 26)


def debt_bag(cr, x, g, s, a):
    if a <= 0:
        return
    r = 58 * s
    cr.arc(x, g - r, r + 5, 0, 2 * math.pi)
    cr.set_source_rgba(0, 0, 0, a); cr.fill()
    cr.arc(x, g - r, r, 0, 2 * math.pi)
    cr.set_source_rgba(0.8, 0.13, 0.15, a); cr.fill()
    cr.rectangle(x - r * 0.35, g - 2 * r - 14, r * 0.7, 18)
    cr.set_source_rgba(0.65, 0.1, 0.12, a); cr.fill()
    stairs.label(cr, x, g - r + 12, "DEBT", (1, 1, 1), a, int(26 * s))


# ------------------------------------------------------------------ bottom: the seed
def pot_draw(cr, x, g, s=1.0, a=1.0):
    cr.move_to(x - 62 * s, g - 95 * s)
    cr.line_to(x + 62 * s, g - 95 * s)
    cr.line_to(x + 46 * s, g)
    cr.line_to(x - 46 * s, g)
    cr.close_path()
    cr.set_source_rgba(0, 0, 0, a)
    cr.set_line_width(8)
    cr.stroke_preserve()
    cr.set_source_rgba(*hexc("#c8693f"), a)
    cr.fill()
    cr.rectangle(x - 70 * s, g - 112 * s, 140 * s, 22 * s)
    cr.set_source_rgba(0, 0, 0, a)
    cr.stroke_preserve()
    cr.set_source_rgba(*hexc("#d9794d"), a)
    cr.fill()


def plant_draw(cr, x, base, gr, s=1.0, a=1.0, coins_on=0):
    """gr in [0,1]: 0 = sprout, 1 = big tree"""
    h = lerp(40, 250, gr) * s
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_source_rgba(*hexc("#5a3a26"), a)
    cr.set_line_width(lerp(6, 26, gr) * s)
    cr.move_to(x, base); cr.line_to(x, base - h); cr.stroke()
    if gr < 0.22:  # little leaves
        for sgn in (-1, 1):
            cr.save()
            cr.translate(x + sgn * 22 * s, base - h + 10 * s)
            cr.rotate(sgn * 0.6)
            cr.scale(1.8, 1)
            cr.arc(0, 0, lerp(10, 22, gr / 0.22) * s, 0, 2 * math.pi)
            cr.restore()
            cr.set_source_rgba(*hexc("#5fbf6a"), a)
            cr.fill()
        return
    r = lerp(50, 145, (gr - 0.22) / 0.78) * s
    cy = base - h - r * 0.45
    for (dx, dy, rr) in [(0, 0, 1.0), (-0.55, 0.25, 0.7), (0.55, 0.25, 0.7), (-0.3, -0.45, 0.65), (0.35, -0.4, 0.62)]:
        cr.arc(x + dx * r, cy + dy * r, rr * r + 5, 0, 2 * math.pi)
        cr.set_source_rgba(0, 0, 0, a)
        cr.fill()
    for (dx, dy, rr) in [(0, 0, 1.0), (-0.55, 0.25, 0.7), (0.55, 0.25, 0.7), (-0.3, -0.45, 0.65), (0.35, -0.4, 0.62)]:
        cr.arc(x + dx * r, cy + dy * r, rr * r, 0, 2 * math.pi)
        cr.set_source_rgba(*hexc("#4f9a5c"), a)
        cr.fill()
    rnd = random.Random(2)
    for i in range(coins_on):
        ang, rad = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.1, 0.8)
        coin(cr, x + math.cos(ang) * rad * r, cy + math.sin(ang) * rad * r * 0.8, 15 * s, a)


def saver(cr, t):
    panel(cr, BOT_Y0, BOT_G, hexc("#141418"), hexc("#23211c"))
    # warm lamp
    lx, ly = 600, BOT_Y0 + 40
    rg = cairo.RadialGradient(lx, ly, 10, lx, ly + 300, 620)
    rg.add_color_stop_rgba(0, 1, 0.9, 0.7, 0.22)
    rg.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
    cr.set_source(rg)
    cr.move_to(lx - 30, ly); cr.line_to(lx + 30, ly); cr.line_to(lx + 420, BOT_G); cr.line_to(lx - 420, BOT_G)
    cr.close_path(); cr.fill()
    cr.set_source_rgb(0.85, 0.85, 0.8)
    cr.arc(lx, ly, 14, 0, math.pi); cr.fill()
    n_paid = sum(1 for tk in PAYDAYS if t > tk + 1.1)
    gr = min(1.0, n_paid / len(PAYDAYS)) if n_paid else 0
    gr_s = gr
    # smooth growth between paydays
    for tk in PAYDAYS:
        if tk + 1.1 < t < tk + 2.0:
            gr_s = (n_paid - 1 + ss(tk + 1.1, tk + 2.0, t)) / len(PAYDAYS)
    if n_paid:
        plant_draw(cr, POT_X, BOT_G - 100, max(0.02, gr_s), 1.0, 1.0, coins_on=int(12 * ss(0.5, 1.0, gr_s)))
    pot_draw(cr, POT_X, BOT_G)
    # gold stack grows next to the pot (the tree pays back)
    stack = int(ss(0.6, 1.0, gr_s) * 10) + int(ss(*T['stack'], t) * 8)
    for i in range(stack):
        cx = 860 + (i % 3) * 62 + (i // 6) * 18
        cy = BOT_G - 12 - (i // 3) * 16
        cr.save()
        cr.translate(cx, cy)
        cr.scale(1, 0.38)
        cr.arc(0, 0, 28, 0, 2 * math.pi)
        cr.restore()
        cr.set_source_rgb(0.35, 0.22, 0.05)
        cr.stroke_preserve() if False else None
        cr.set_source_rgb(1, 0.82, 0.32)
        cr.fill()
    # the saver: catches each coin, plants it
    arms, bend = planter_arms(t, PAYDAYS)
    # twist: picks a coin from the tree and tosses it up
    if T['pick'][0] <= t < T['pick'][1]:
        arms = lambda s: dict(elb0=(s[0] + 60, s[1] - 80), hand0=(s[0] + 110, s[1] - 170),
                              elb1=(s[0] - 10, s[1] + 85), hand1=(s[0] - 15, s[1] + 165))
    P = walk(0, 0, lean=0.12 + 0.6 * bend, arms=arms)
    if t > T['rest']:  # rests, arms behind head
        P = walk(0, 0, lean=-0.05, arms=rest_arms)
    draw(cr, P, SAVER_X, BOT_G, 0.82, False, WHITE, dict(brow=-3, mouth=-9 if gr > 0.5 else -5))
    for k, tk in enumerate(PAYDAYS):
        d = t - tk
        hx, hy = SAVER_X + 50, BOT_G - 330
        if 0 <= d < 0.6:
            coin(cr, hx, lerp(BOT_Y0 - 20, hy, ss(0, 0.6, d)))
        elif 0.6 <= d < 1.1:
            k2 = ss(0.6, 1.1, d)
            coin(cr, lerp(hx, POT_X, k2), lerp(hy, BOT_G - 120, k2) - 80 * math.sin(k2 * math.pi))
        elif 1.1 <= d < 1.5:  # sparkle when planted
            a = 1 - ss(1.1, 1.5, d)
            rg = cairo.RadialGradient(POT_X, BOT_G - 115, 0, POT_X, BOT_G - 115, 90)
            rg.add_color_stop_rgba(0, *GOLD, 0.7 * a)
            rg.add_color_stop_rgba(1, *GOLD, 0)
            cr.set_source(rg)
            cr.arc(POT_X, BOT_G - 115, 90, 0, 2 * math.pi)
            cr.fill()
    stairs.label(cr, 120, BOT_Y0 + 70, "2", WHITE, ss(0.8, 1.4, t), 56)
    stairs.label(cr, 860, BOT_Y0 + 70, CFG["tags"][1], GOLD, ss(0.8, 1.4, t), 42)


def flying_coin(cr, t):
    """the gift: from the bottom lane up through the divider to the partier"""
    a0, a1 = T['toss']
    if not (a0 <= t < T['topot'][1]):
        return
    k = ss(a0, a1, t)
    x0, y0 = SAVER_X + 90, BOT_G - 540
    x1, y1 = PARTY_X + 40, TOP_G - 300
    if t >= a1:  # in his hand, then into the new pot
        k2 = ss(*T['topot'], t)
        coin(cr, lerp(x1, PARTY_X + 170, k2), lerp(y1, TOP_G - 80, k2), 20)
        return
    x = lerp(x0, x1, k)
    y = lerp(y0, y1, k) - 260 * math.sin(k * math.pi)
    coin(cr, x, y, 20)


def divider(cr, t):
    cr.set_source_rgb(0.02, 0.02, 0.03)
    cr.rectangle(0, TOP_G + 40, W, BOT_Y0 - TOP_G - 40)
    cr.fill()
    age = CFG["age0"] + int(round((CFG["age1"] - CFG["age0"]) * ss(*T['age'], t)))
    if T['age2']:
        age += int(round((CFG["age2"] - CFG["age1"]) * ss(*T['age2'], t)))
    stairs.label(cr, W / 2, (TOP_G + 40 + BOT_Y0) / 2 + 26, f"AGE {age}", (0.9, 0.9, 0.95), ss(1.0, 1.6, t), 64)


def frame(cr, t):
    cr.set_source_rgb(0.02, 0.02, 0.03)
    cr.paint()
    cr.save(); cr.rectangle(0, TOP_Y0, W, TOP_G + 40 - TOP_Y0); cr.clip(); party(cr, t); cr.restore()
    cr.save(); cr.rectangle(0, BOT_Y0, W, BOT_G + 40 - BOT_Y0); cr.clip(); saver(cr, t); cr.restore()
    divider(cr, t)
    flying_coin(cr, t)
    a = ss(0.2, 1.0, t)
    stairs.label(cr, W / 2, 140, CFG["title"][0], WHITE, a, 80)
    stairs.label(cr, W / 2, 228, CFG["title"][1], GOLD, ss(0.6, 1.4, t), 64)
    stairs.FW = W
    a, b, c, d = T['twist']
    tw = ss(a, b, t) * (1 - ss(c, d, t))
    if tw > 0:
        stairs.text_block(cr, CFG["twist"], 1790, 52, tw, [GOLD] * len(CFG["twist"]))
    e = ss(*T['end'], t)
    if e > 0:
        stairs.text_block(cr, CFG["end"], 1765, 58, e, [WHITE, GOLD])
        stairs.label(cr, W / 2, 295, CFG["q"], (0.85, 0.85, 0.9), ss(T['q'], T['q'] + 0.6, t), 40)
    fo = ss(DUR - 0.6, DUR, t) + (1 - ss(0, 0.4, t))
    if fo > 0:
        cr.set_source_rgba(0, 0, 0, min(1, fo))
        cr.paint()


def main():
    import json
    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        CFG.update(json.load(open(sys.argv[1])).get("seeds", {}))
    use(CFG.get("long", False))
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
