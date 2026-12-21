"""One Climbs story scenes (original). Three short stories, told with stick figures:
  shot  - OVERTHINKS vs ACTS: one never shoots, the other misses a lot... and scores.
  crowd - a blindfolded crowd walks into the fog; one takes the blindfold off and turns around.
  alarm - 5 AM: COMFORT pulls you back to bed, DISCIPLINE waits at the door. Day 1, 7, 21, 90.
Usage: tales.py episode.json workdir [stills comma-list]"""
import math, os, random, subprocess, sys
import cairocffi as cairo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stairs
from hands import walk, sit_floor, kneel, reach, draw, blend, ss, lerp, hexc, mixc, emo
import backdrops

W, H, FPS = 1080, 1920, 30
WHITE = (0.95, 0.95, 0.97)
GOLD = hexc("#ffcf5a")
GRAY = (0.62, 0.63, 0.67)
S = {}  # episode story config


def lab(cr, x, y, txt, col, a, size=44):
    stairs.label(cr, x, y, txt, col, a, size)


def cap(cr, lines, a, y=1640, colors=None, size=60):
    if a > 0:
        stairs.FW = W
        stairs.text_block(cr, lines, y, size, a, colors or [WHITE] * len(lines))


def beat(t, a, b, fade=0.35):
    return ss(a, a + fade, t) * (1 - ss(b - fade, b, t))


def hook_and_end(cr, t, dur):
    cap(cr, S["hook"], beat(t, 0.2, 3.4), y=250, colors=[WHITE, hexc(S.get("accent", "#ffcf5a"))], size=66)
    ea = ss(dur - 5.2, dur - 4.6, t)
    cap(cr, S["end"], ea, y=250, colors=[WHITE, hexc(S.get("accent", "#ffcf5a"))], size=64)
    q = "".join(ch for ch in S["q"] if ord(ch) < 0x2000).strip()
    lab(cr, W / 2, 1860, q, (0.88, 0.88, 0.92), ss(dur - 3.6, dur - 3.0, t), 42)


def vignette(cr, k=0.75):
    rg = cairo.RadialGradient(W / 2, H * 0.48, H * 0.2, W / 2, H * 0.48, H * 0.75)
    rg.add_color_stop_rgba(0, 0, 0, 0, 0)
    rg.add_color_stop_rgba(1, 0, 0, 0, k)
    cr.set_source(rg)
    cr.paint()


def spot(cr, x, y, r, a, col=(1, 0.95, 0.85)):
    rg = cairo.RadialGradient(x, y, 0, x, y, r)
    rg.add_color_stop_rgba(0, *col, a)
    rg.add_color_stop_rgba(1, *col, 0)
    cr.set_source(rg)
    cr.arc(x, y, r, 0, 2 * math.pi)
    cr.fill()


# ====================================================================== THE SHOT
G1 = 1480                     # floor
HOOPS = [(330, 760), (760, 760)]  # rim centres: overthinker (left), doer (right)
P_L, P_R = 170, 930           # player x


def ball(cr, x, y, r=34, a=1.0, rot=0.0):
    cr.save(); cr.translate(x, y); cr.rotate(rot)
    spot(cr, 0, 0, r * 2.2, 0.25 * a, (1, 0.6, 0.2))
    g = cairo.RadialGradient(-r * 0.35, -r * 0.4, r * 0.1, 0, 0, r)
    g.add_color_stop_rgba(0, 1, 0.72, 0.38, a); g.add_color_stop_rgba(1, 0.86, 0.38, 0.08, a)
    cr.arc(0, 0, r, 0, 2 * math.pi); cr.set_source(g); cr.fill_preserve()
    cr.set_source_rgba(0.25, 0.1, 0.02, a); cr.set_line_width(3.5); cr.stroke()
    cr.move_to(-r, 0); cr.line_to(r, 0); cr.move_to(0, -r); cr.line_to(0, r)
    cr.stroke()
    cr.arc(-r * 1.25, 0, r * 0.85, -0.9, 0.9); cr.stroke()
    cr.arc(r * 1.25, 0, r * 0.85, math.pi - 0.9, math.pi + 0.9); cr.stroke()
    cr.restore()


def hoop(cr, x, y, glow):
    bw, bh = 330, 240
    bx, by = x - bw / 2, y - bh + 30
    cr.set_source_rgba(0.05, 0.05, 0.06, 0.92); cr.rectangle(bx, by, bw, bh); cr.fill()
    for lw, a in ((14, 0.12 + 0.25 * glow), (5, 0.95)):
        cr.set_source_rgba(1, 1, 1, a); cr.set_line_width(lw)
        cr.rectangle(bx, by, bw, bh); cr.stroke()
        cr.rectangle(x - 62, y - 100, 124, 95); cr.stroke()
    # net
    cr.set_source_rgba(1, 1, 1, 0.9); cr.set_line_width(2.5)
    for i in range(7):
        u = i / 6
        x0 = lerp(x - 64, x + 64, u); x1 = lerp(x - 40, x + 40, u)
        cr.move_to(x0, y); cr.line_to(x1 + (8 if i % 2 else -8), y + 115); cr.stroke()
    for j in range(1, 4):
        k = j / 4; cr.move_to(x - 64 + 24 * k, y + 115 * k); cr.line_to(x + 64 - 24 * k, y + 115 * k); cr.stroke()
    cr.set_source_rgb(*hexc("#ff5a36")); cr.set_line_width(8)
    cr.save(); cr.translate(x, y); cr.scale(1, 0.22); cr.arc(0, 0, 66, 0, 2 * math.pi); cr.restore(); cr.stroke()


def shot_plan():
    """List of shots for the doer: (t_release, made?)."""
    r = random.Random(S.get("seed", 1))
    t, out = 3.6, []
    dur = S["dur"]
    while t < dur - 6.5:
        p_make = lerp(0.12, 0.62, (t - 3.6) / (dur - 10))
        out.append((t, r.random() < p_make))
        t += r.uniform(0.75, 1.05)
    if sum(m for _, m in out) < 5:  # make sure the story pays off
        for i in range(len(out) - 1, 0, -3):
            out[i] = (out[i][0], True)
    return out


def ball_path(t, t0, made, k):
    """Ball position for a shot released at t0 (None before release)."""
    sx, sy = P_R - 75, G1 - 520
    hx, hy = HOOPS[1]
    tf = 0.85
    if t < t0:
        return None
    u = (t - t0) / tf
    if u <= 1:
        tx = hx if made else hx + (48 if k % 2 else -52)
        x = lerp(sx, tx, u)
        y = lerp(sy, hy - 20, u) - 520 * 4 * u * (1 - u)
        return x, y, u * 9
    tt = t - t0 - tf
    if made:  # drop through the net, then roll to the pile
        y = min(G1 - 34, hy - 20 + 0.5 * 2600 * tt * tt)
        if y < G1 - 34:
            return hx, y, 9
        tr = tt - math.sqrt(2 * (G1 - 34 - hy + 20) / 2600)
    else:     # bounce off the rim and fall
        vx = 260 if k % 2 else -300
        x = hx + (48 if k % 2 else -52) + vx * tt
        y = hy - 20 - 380 * tt + 0.5 * 2600 * tt * tt
        if y < G1 - 34:
            return x, y, 9 + tt * 8
        tr = tt - 0.5
    return None if tr > 0 else (hx, G1 - 34, 9)


def scene_shot(cr, t):
    dur = S["dur"]
    setting = S.get("setting", "court")
    if setting == "court":
        lg = cairo.LinearGradient(0, 0, 0, H)
        lg.add_color_stop_rgb(0, 0.10, 0.10, 0.11); lg.add_color_stop_rgb(0.75, 0.16, 0.16, 0.17); lg.add_color_stop_rgb(1, 0.06, 0.06, 0.07)
        cr.set_source(lg); cr.paint()
        for x in (330, 760):  # ceiling lamps + light cones
            cr.set_source_rgba(1, 0.97, 0.9, 0.05)
            cr.move_to(x - 40, 150); cr.line_to(x + 40, 150); cr.line_to(x + 330, G1); cr.line_to(x - 330, G1); cr.close_path(); cr.fill()
            cr.set_source_rgba(0.85, 0.85, 0.88, 1); cr.move_to(x - 80, 150); cr.line_to(x + 80, 150); cr.line_to(x + 30, 110); cr.line_to(x - 30, 110); cr.close_path(); cr.fill()
            spot(cr, x, 155, 120, 0.5)
        cr.set_source_rgb(0.12, 0.12, 0.13); cr.rectangle(0, G1, W, H - G1); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.15); cr.set_line_width(3); cr.move_to(0, G1); cr.line_to(W, G1); cr.stroke()
    else:
        backdrops.draw(cr, setting, t, G1)
        cr.set_source_rgba(0, 0, 0, 0.25); cr.paint()   # darken a little so the white hoops pop
    shots = shot_plan()
    made = [s for s in shots if s[1] and t > s[0] + 0.85]
    released = [s for s in shots if t > s[0]]
    score_r = len(made)
    missed_r = len(released) - len(made) - sum(1 for s in released if s[1] and t <= s[0] + 0.85)
    swish = max([ss(s[0] + 0.85, s[0] + 0.95, t) * (1 - ss(s[0] + 1.1, s[0] + 1.6, t)) for s in shots if s[1]] or [0])
    hoop(cr, *HOOPS[0], 0)
    hoop(cr, *HOOPS[1], swish)
    la = ss(0.3, 1.0, t)
    lab(cr, HOOPS[0][0], 470, S["names"][0], WHITE, la, 46)
    lab(cr, HOOPS[1][0], 470, S["names"][1], WHITE, la, 46)
    lab(cr, HOOPS[0][0], 915, "#0", WHITE, la, 52)
    lab(cr, HOOPS[1][0], 915, f"#{score_r}", GOLD if swish > 0 else WHITE, la, 52 + 10 * swish)
    # pile of balls on the floor (every shot ends there)
    n_pile = sum(1 for k, s in enumerate(shots) if t > s[0] + 0.85 and ball_path(t, s[0], s[1], k) is None)
    for i in range(min(n_pile, 13)):
        row, col = divmod(i, 7)
        ball(cr, 440 + col * 62 + (31 if row % 2 else 0), G1 - 31 - row * 52, 31)
    # cart of balls next to the doer
    cr.set_source_rgba(1, 1, 1, 0.9); cr.set_line_width(4)
    cr.rectangle(1000, G1 - 330, 160, 200); cr.stroke()
    for i in range(max(0, 9 - len(released) // 3)):
        ball(cr, 1020 + (i % 3) * 48, G1 - 300 + (i // 3) * 50, 24)
    cr.move_to(1010, G1 - 130); cr.line_to(1010, G1 - 12); cr.move_to(1150, G1 - 130); cr.line_to(1150, G1 - 12); cr.stroke()
    # balls in flight
    for k, (t0, m) in enumerate(shots):
        p = ball_path(t, t0, m, k)
        if p and t >= t0:
            ball(cr, p[0], p[1], 34, 1, p[2])
    # the doer: shooting motion every release
    last = max([s[0] for s in released] or [-9])
    nxt = min([s[0] for s in shots if s[0] >= t] or [99])
    up = max(ss(nxt - 0.35, nxt, t), 1 - ss(last, last + 0.3, t)) if t > 3 else 0
    arms = lambda sh: dict(elb0=(sh[0] + 40, sh[1] + lerp(60, -60, up)), hand0=(sh[0] + 70, sh[1] + lerp(110, -150, up)),
                           elb1=(sh[0] + 30, sh[1] + lerp(70, -50, up)), hand1=(sh[0] + 60, sh[1] + lerp(120, -140, up)))
    P = walk(0, amp=0, arms=arms)
    P = {k: (v[0], v[1] - 18 * up) for k, v in P.items()}
    mood = "calm"
    for k2, (t0, m) in enumerate(shots):
        if t0 + 0.9 < t < t0 + 2.0:
            mood = "joy" if m else ("frustrated" if k2 < len(shots) * 0.6 else "tired")
    jr = draw(cr, P, P_R, G1, scale=0.95, mirror=True, col=WHITE, face=emo(mood, t))
    if not (t > 3.0 and t - last < 0.85) and nxt < 90:  # holding the next ball
        ball(cr, jr["hand0"][0] - 10, jr["hand0"][1] - 10, 34)
    # the overthinker: holds the ball forever, thinks, finally sits down
    sit = ss(dur - 7.5, dur - 6.3, t)
    thoughts = S["thoughts"]
    hold = lambda sh: dict(elb0=(sh[0] + 50, sh[1] + 70), hand0=(sh[0] + 105, sh[1] + 60),
                           elb1=(sh[0] + 40, sh[1] + 80), hand1=(sh[0] + 95, sh[1] + 75))
    PL = blend(walk(0, amp=0, arms=hold), sit_floor(), sit)
    m_l = "anxious" if any(beat(t, 4.2 + i * ((dur - 12) / len(thoughts)), 6.8 + i * ((dur - 12) / len(thoughts))) > 0.2 for i in range(len(thoughts))) else "doubt"
    if swish > 0.2 and t > 8: m_l = "envy"
    if sit > 0.3: m_l = "crying"
    jl = draw(cr, PL, P_L, G1, scale=0.95, col=mixc(WHITE, GRAY, ss(10, dur - 6, t)), face=emo(m_l, t))
    hb = jl["hand0"]
    ball(cr, lerp(hb[0] + 10, P_L + 190, sit), lerp(hb[1] - 5, G1 - 34, sit), 34)
    # thought dots + bubbles
    for i, th in enumerate(thoughts):
        t0 = 4.2 + i * ((dur - 12) / len(thoughts))
        a = beat(t, t0, t0 + 2.6)
        if a > 0:
            for j in range(4):
                cr.set_source_rgba(1, 0.35, 0.3, a); cr.arc(P_L + 70 + j * 26, G1 - 440 - j * 26, 5 + j * 2, 0, 2 * math.pi); cr.fill()
            lab(cr, 360, 1030, th, (1, 0.55, 0.5), a, 46)
    # day counter
    day = int(lerp(1, S["days"], ss(3.5, dur - 6.5, t)))
    lab(cr, W / 2, 380, f"DAY {day}", (0.85, 0.85, 0.9), beat(t, 3.4, dur - 5.3), 48)
    # final stats
    fa = ss(dur - 6.2, dur - 5.6, t)
    if fa > 0:
        lab(cr, 270, 1640, "MISSED: 0", (0.75, 0.75, 0.8), fa, 56)
        lab(cr, 270, 1720, "SCORED: 0", (1, 0.45, 0.4), fa, 56)
        lab(cr, 810, 1640, f"MISSED: {missed_r}", (0.75, 0.75, 0.8), fa, 56)
        lab(cr, 810, 1720, f"SCORED: {score_r}", GOLD, fa, 56)
    for (a0, a1, lines) in S["caps"]:
        cap(cr, lines, beat(t, a0, a1), y=1650)
    vignette(cr, 0.6)
    hook_and_end(cr, t, dur)


# ====================================================================== THE CROWD
G2 = 1260
EDGE = 1010


def blindfold(cr, j, s, a, off=0.0):
    hx, hy = j["head"]
    cr.save(); cr.translate(hx, hy)
    cr.set_source_rgba(0.9, 0.12, 0.18, a)
    cr.rectangle(-44 * s, -16 * s, 88 * s, 22 * s); cr.fill()
    cr.move_to(-40 * s, -6 * s); cr.line_to(-80 * s, 18 * s + 6 * math.sin(off * 6)); cr.set_line_width(8 * s); cr.stroke()
    cr.restore()


def scene_crowd(cr, t):
    dur = S["dur"]
    backdrops.draw(cr, S.get("setting", "rooftop"), t, G2)
    # fog beyond the edge
    fg = cairo.LinearGradient(EDGE - 120, 0, W, 0)
    fg.add_color_stop_rgba(0, 0.55, 0.6, 0.7, 0); fg.add_color_stop_rgba(1, 0.55, 0.6, 0.7, 0.85)
    cr.set_source(fg); cr.rectangle(EDGE - 120, 0, W, H); cr.fill()
    # lit doorway (left)
    door_a = ss(13, 15, t)
    cr.set_source_rgba(0.08, 0.09, 0.12, 1); cr.rectangle(40, G2 - 330, 150, 330); cr.fill()
    spot(cr, 115, G2 - 170, 260, 0.5 * door_a)
    cr.set_source_rgba(1, 0.92, 0.7, 0.15 + 0.8 * door_a); cr.rectangle(55, G2 - 315, 120, 315); cr.fill()
    # crowd: an endless stream walks right and disappears into the fog
    rows = [(G2 + 30, 0.5, 0.45), (G2 + 160, 0.66, 0.7), (G2 + 330, 0.84, 0.95)]
    v = 75
    for ri, (gy, sc, br) in enumerate(rows):
        gap = 210 * sc + 40
        span = EDGE + 200 + gap
        n = int(span / gap) + 1
        for j in range(n):
            x = (j * gap + ri * 70 + v * t) % span - 200
            off = (j * 1.7 + ri) % 6.28
            a = (1 - ss(EDGE - 170, EDGE + 20, x)) * ss(-200, -120, x)
            if a <= 0:
                continue
            P = walk(t * 7 + off, amp=1, lean=0.05)
            j2 = draw(cr, P, x, gy, scale=sc, col=mixc(GRAY, (0.35, 0.36, 0.42), 1 - br), face=dict(brow=0, mouth=0), alpha=a)
            blindfold(cr, j2, sc, a, t + off)
    # the ones who take it off: hero first, then two who follow
    tf0 = S["t_free"]
    gy, sc = G2 + 400, 0.92
    people = [("hero", tf0, 640, 400), ("f1", tf0 + 6.0, 600, 470), ("f2", tf0 + 8.2, 560, 540)]
    t_go = tf0 + 10.0                     # all walk to the door together
    for who, tf, xstop, xwait in people:
        if t < tf - 6:
            continue
        x0 = xstop - v * tf
        back = max(0, t - tf - 1.8)
        x = x0 + v * min(t, tf)
        if t > tf + 1.8:
            x = max(xwait, xstop - 110 * back)
        if t > t_go:
            x = max(xwait - 120 * (t - t_go), 60 + {"hero": 0, "f1": 40, "f2": 80}[who])
        moving = (t < tf - 0.3) or (tf + 1.8 < t and x > xwait + 1) or (t > t_go and x > 61 + {"hero": 0, "f1": 40, "f2": 80}[who])
        inside = ss(150, 100, x) if t > t_go else 0
        aa = (1 - inside) * ss(-200, -120, x)
        turn = ss(tf + 1.4, tf + 1.8, t)
        P = walk(t * 7 + len(who), amp=1 if moving else 0, lean=0.1)
        if 0 < t - tf < 1.4:   # hands to the face, pull the blindfold off
            u = ss(tf, tf + 1.2, t)
            P = walk(0, amp=0, arms=lambda sh: dict(elb0=(sh[0] + 50, sh[1] + 10), hand0=(sh[0] + 40 + 60 * u, sh[1] - 70 + 40 * u),
                                                    elb1=(sh[0] - 20, sh[1] + 20), hand1=(sh[0] + 10, sh[1] - 70)))
        if who == "hero" and tf + 1.8 < t < t_go and x <= xwait + 1:  # waits, hand out to the others
            P = walk(0, amp=0, arms=lambda sh: dict(elb0=(sh[0] - 60, sh[1] + 50), hand0=(sh[0] - 120, sh[1] + 40),
                                                    elb1=(sh[0], sh[1] + 85), hand1=(sh[0], sh[1] + 165)))
        free = ss(tf, tf + 1.0, t)
        col = mixc(GRAY, WHITE, free)
        if t < tf: mood = "calm"
        elif t < tf + 1.6: mood = "surprised"
        elif t < tf + 5.5: mood = "anxious" if who == "hero" else "surprised"
        elif t < t_go: mood = "smile"
        else: mood = "joy"
        j2 = draw(cr, P, x, gy, scale=sc, mirror=turn > 0.5 and not (who == "hero" and tf + 1.8 < t < t_go and x <= xwait + 1),
                  col=col, face=emo(mood, t), alpha=aa)
        if who == "hero" and tf + 1.8 < t < t_go and x <= xwait + 1:
            pass
        if t < tf + 0.9:
            blindfold(cr, j2, sc, aa, t)
        else:
            fall = ss(tf + 0.9, tf + 1.5, t)
            cr.set_source_rgba(0.9, 0.12, 0.18, (1 - ss(tf + 4, tf + 5, t)))
            cr.rectangle(xstop + 30, lerp(j2["head"][1], gy - 10, fall), 70, 13); cr.fill()
        if free > 0:
            spot(cr, j2["head"][0], j2["head"][1], 110, 0.25 * free * aa)
        if who == "hero":
            lab(cr, j2["head"][0], j2["head"][1] - 75, S["names"][1], GOLD, ss(tf + 0.6, tf + 1.2, t) * aa, 46)
    lab(cr, 520, G2 - 260, S["names"][0], (1, 0.4, 0.45), beat(t, 1.0, S["t_free"] - 0.5), 50)
    for (a0, a1, lines) in S["caps"]:
        cap(cr, lines, beat(t, a0, a1), y=1790)
    vignette(cr, 0.55)
    hook_and_end(cr, t, dur)


# ====================================================================== 5 AM (alarm)
G3 = 1450
PURPLE = hexc("#b48cff")
CYAN = hexc("#38d6e6")
BED_TOP = G3 - 250


def lying(cr, x, y, sc, col, face, a=1.0):
    P = walk(0, amp=0)
    cr.save(); cr.translate(x, y); cr.rotate(-math.pi / 2)
    draw(cr, P, 0, 0, scale=sc, col=col, face=face, alpha=a)
    cr.restore()


def scene_alarm(cr, t):
    dur = S["dur"]
    rounds = S["rounds"]           # [(t_start, day_label, winner)] winner: comfort|discipline
    cur = rounds[0]
    for rd in rounds:
        if t >= rd[0]: cur = rd
    t0, day, win = cur
    lt = t - t0
    D = win == "discipline"
    # room
    cr.set_source_rgb(*hexc("#1b1d33")); cr.paint()
    lg = cairo.LinearGradient(0, 560, 0, G3)
    lg.add_color_stop_rgb(0, *hexc("#262a52")); lg.add_color_stop_rgb(1, *hexc("#1d2040"))
    cr.set_source(lg); cr.rectangle(0, 560, W, G3 - 560); cr.fill()
    cr.set_source_rgba(0.35, 0.38, 0.6, 0.7); cr.set_line_width(16)
    cr.move_to(0, 560); cr.line_to(W, 560); cr.stroke()
    for x in range(-180, W + 200, 360):
        cr.move_to(x, 560); cr.line_to(x + 180, 430); cr.line_to(x + 360, 560); cr.stroke()
    # window with rain (dawn colour when you finally get up)
    dawn = ss(t0 + 3.5, t0 + 6, t) if D else 0
    wx, wy, ww, wh = 70, 700, 330, 300
    sky = cairo.LinearGradient(0, wy, 0, wy + wh)
    sky.add_color_stop_rgb(0, *mixc(hexc("#0b0d1e"), hexc("#3a3c78"), dawn)); sky.add_color_stop_rgb(1, *mixc(hexc("#14163a"), hexc("#f2a76b"), dawn))
    cr.set_source(sky); cr.rectangle(wx, wy, ww, wh); cr.fill()
    rr = random.Random(2); cr.set_line_width(2.5)
    for i in range(30):
        x = rr.uniform(wx + 8, wx + ww - 8); y = wy + 5 + (rr.uniform(0, wh - 30) + t * 480) % (wh - 30)
        cr.set_source_rgba(0.7, 0.8, 1, 0.55 * (1 - dawn)); cr.move_to(x, y); cr.line_to(x - 4, y + 22); cr.stroke()
    cr.set_source_rgba(0.6, 0.65, 0.85, 0.9); cr.set_line_width(10); cr.rectangle(wx, wy, ww, wh); cr.stroke()
    cr.move_to(wx + ww / 2, wy); cr.line_to(wx + ww / 2, wy + wh); cr.move_to(wx, wy + wh / 2); cr.line_to(wx + ww, wy + wh / 2); cr.stroke()
    # wall clock
    ring = beat(lt, 0.0, 1.8, 0.15) if not (D and lt > 5) else 0
    shake = math.sin(t * 60) * 7 * ring
    cx0, cy0 = 640 + shake, 790
    if ring > 0:
        spot(cr, cx0, cy0, 200, 0.4 * ring, (1, 0.3, 0.3))
    cr.set_source_rgb(*hexc("#0f1124")); cr.rectangle(cx0 - 130, cy0 - 62, 260, 124); cr.fill()
    cr.set_source_rgba(0.6, 0.65, 0.85, 0.9); cr.set_line_width(6); cr.rectangle(cx0 - 130, cy0 - 62, 260, 124); cr.stroke()
    cr.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(84)
    e = cr.text_extents("5:00"); cr.move_to(cx0 - e[2] / 2 - e[0], cy0 + 30)
    cr.set_source_rgba(1, 0.32 + 0.5 * (1 - ring) * (t % 1 < 0.5 or ring == 0), 0.3, 1); cr.show_text("5:00")
    # door (right): light pours in when discipline wins
    out = ss(3.4, 4.4, lt) if D else 0
    cr.set_source_rgb(*hexc("#3a2f3a")); cr.rectangle(800, G3 - 560, 250, 560); cr.fill()
    spot(cr, 925, G3 - 280, 420, 0.5 * out, (1, 0.85, 0.55))
    cr.set_source_rgba(1, 0.86, 0.6, out); cr.rectangle(815, G3 - 545, 220, 545); cr.fill()
    cr.set_source_rgb(*hexc("#4d3e4b")); cr.rectangle(815, G3 - 545, 220 * (1 - 0.85 * out), 545); cr.fill()
    # floor + bed
    cr.set_source_rgb(*hexc("#141629")); cr.rectangle(0, G3, W, H - G3); cr.fill()
    cr.set_source_rgb(*hexc("#5b4636")); cr.rectangle(20, BED_TOP + 70, 560, 180); cr.fill()
    cr.set_source_rgb(*hexc("#4a382b")); cr.rectangle(20, BED_TOP - 160, 34, 410); cr.fill()
    cr.set_source_rgb(*hexc("#c9c7f0")); cr.rectangle(54, BED_TOP, 526, 80); cr.fill()
    cr.set_source_rgb(*hexc("#eeedff")); cr.rectangle(64, BED_TOP - 46, 140, 50); cr.fill()
    # YOU
    up = ss(1.8, 3.0, lt) * (1 if D else (1 - ss(3.6, 4.6, lt)))
    walk_out = max(0.0, lt - 3.4) if D else 0
    you_x = min(930, 460 + 130 * walk_out)
    gone = ss(890, 930, you_x)
    if not D:
        face_you = emo("anxious" if lt < 2.2 else ("frustrated" if lt < 4.0 else "sad"), t)
        if day == rounds[1][1] and lt > 3.5: face_you = emo("crying", t)
    else:
        face_you = emo("doubt" if lt < 2.4 else ("proud" if lt < 4.5 else "joy"), t)
    if up < 0.05:   # asleep under the blanket
        lying(cr, 520, BED_TOP + 8, 0.78, WHITE, dict(brow=-4, mouth=-4))
        cr.set_source_rgba(*hexc("#9f9de0"), 1); cr.rectangle(250, BED_TOP - 40, 330, 120); cr.fill()
        lab(cr, 160, BED_TOP - 110, "Z z z", (0.8, 0.8, 1), 0.7 * (1 - ring), 40)
        jy = (160, BED_TOP - 80)
    elif not D or lt < 3.4:  # sitting on the edge of the bed, deciding
        jy = draw(cr, sit_floor(), 440, BED_TOP + 60, scale=0.82, col=WHITE, face=face_you)["head"]
    else:
        jy = draw(cr, walk(lt * 7, amp=1, lean=0.12), you_x, G3, scale=0.85, col=WHITE, face=face_you, alpha=1 - gone)["head"]
        hx, hy = jy  # wears the headband now
        cr.set_source_rgba(*CYAN, 1 - gone); cr.rectangle(hx - 34, hy - 26, 70, 13); cr.fill()
    lab(cr, jy[0], jy[1] - 80, S["names"][2], WHITE, (1 - gone) * ss(0.3, 0.9, lt), 46)
    # COMFORT: pulls you back to bed; shrinks every time discipline wins
    beaten = ss(3.4, 5.0, lt) if D else 0
    c_sc = 0.82 * (1 - 0.45 * beaten)
    c_a = 1 - 0.55 * beaten
    pull = ss(2.0, 3.0, lt) * (1 - ss(4.2, 5.2, lt)) if not D else ss(1.8, 2.6, lt) * (1 - ss(2.8, 3.4, lt))
    arms = lambda sh: dict(elb0=(sh[0] - 80, sh[1] + 40), hand0=(sh[0] - 150 - 50 * pull, sh[1] + 40),
                           elb1=(sh[0] - 70, sh[1] + 55), hand1=(sh[0] - 140 - 50 * pull, sh[1] + 60))
    jc = draw(cr, walk(0, amp=0, arms=arms), 680 - 60 * pull, G3, scale=c_sc, mirror=True, col=PURPLE,
              face=emo("smug" if not D else ("angry" if lt < 4.5 else "sad"), t), alpha=c_a)
    spot(cr, jc["hand0"][0], jc["hand0"][1], 90, 0.35 * pull * c_a, PURPLE)
    lab(cr, jc["head"][0], jc["head"][1] - 75, S["names"][0], PURPLE, c_a * ss(0.4, 1.0, t), 44)
    # DISCIPLINE: waits by the door, holds out a hand
    leave = ss(4.6, 6.0, lt) if D else 0
    offer = ss(1.4, 2.2, lt)
    arms2 = lambda sh: dict(elb0=(sh[0] - 60, sh[1] + 60), hand0=(sh[0] - 90 - 40 * offer, sh[1] + 100 - 50 * offer),
                            elb1=(sh[0] + 10, sh[1] + 85), hand1=(sh[0] + 20, sh[1] + 165))
    jd = draw(cr, walk(0, amp=0, arms=arms2), 960, G3, scale=0.85, mirror=True, col=WHITE,
              face=emo("joy" if D and lt > 3.4 else ("sad" if not D and lt > 4.0 else "calm"), t), alpha=1 - leave)
    hx, hy = jd["head"]
    cr.set_source_rgba(*CYAN, 1 - leave); cr.rectangle(hx - 36, hy - 26, 72, 13); cr.fill()
    lab(cr, hx - 20, hy - 140, S["names"][1], CYAN, ss(0.4, 1.0, t) * (1 - leave), 44)
    # day label + who won
    lab(cr, W / 2, 400, day, GOLD, beat(lt, 0.1, 5.8 if not D else 9.5), 66)
    res = S["win_c"] if not D else S["win_d"]
    cap(cr, [res], beat(lt, 4.0 if not D else 4.6, 5.8 if not D else 9.0), y=1640, colors=[PURPLE if not D else CYAN], size=54)
    vignette(cr, 0.55)
    hook_and_end(cr, t, dur)


# ====================================================================== SHE STAYED (wife supports husband)
G4 = 1400
HER = hexc("#ffe3ec")


def sign(cr, x, y, txt, col, a, w=300, h=120, rot=-0.06):
    if a <= 0: return
    cr.save(); cr.translate(x, y); cr.rotate(rot)
    cr.set_source_rgba(0, 0, 0, 0.35 * a); cr.rectangle(-w / 2 + 8, -h / 2 + 10, w, h); cr.fill()
    cr.set_source_rgba(0.97, 0.96, 0.92, a); cr.rectangle(-w / 2, -h / 2, w, h); cr.fill()
    cr.set_source_rgba(*col, a); cr.set_line_width(8); cr.rectangle(-w / 2 + 10, -h / 2 + 10, w - 20, h - 20); cr.stroke()
    cr.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(52)
    e = cr.text_extents(txt); cr.move_to(-e[2] / 2 - e[0], 18); cr.set_source_rgba(*col, a); cr.show_text(txt); cr.new_path()
    cr.restore()


def hearts(cr, x, y, t, a, n=5):
    if a <= 0: return
    for k in range(n):
        u = (t * 0.45 + k / n) % 1
        hx, hy = x + 60 * math.sin(k * 2.1 + t), y - 260 * u
        cr.save(); cr.translate(hx, hy); cr.scale(2.0, 2.0)
        cr.move_to(0, 6); cr.curve_to(-14, -4, -8, -16, 0, -8); cr.curve_to(8, -16, 14, -4, 0, 6)
        cr.set_source_rgba(1, 0.42, 0.55, a * (1 - u)); cr.fill(); cr.restore()


def scene_support(cr, t):
    dur = S["dur"]
    th = S["theme"]
    sick = th == "sick"
    backdrops.draw(cr, S["setting"], t, G4)
    cr.set_source_rgba(0, 0, 0, 0.12); cr.paint()
    T1, T2, T3, T4, T5 = 3.5, 8.0, 12.0, 16.0, 23.5      # she comes / kneels / he looks up / they rise / hug
    fixed = ss(T4 + 2.0, T4 + 3.0, t)
    # the problem, and what it becomes
    sx, sy = (760, G4 - 560) if not sick else (230, 760)
    sign(cr, sx, sy, S["problem"], hexc("#d0312d"), 1 - fixed)
    sign(cr, sx, sy, S["solved"], hexc("#2e9d4f"), fixed, rot=0.04)
    # HIM
    if sick:
        if t < T4:
            lying(cr, 800, G4 - 236, 0.8, WHITE, emo("sad" if t < T3 else "smile", t))
            jh = {"head": (800 - 405 * 0.8, G4 - 240)}
        else:
            up = ss(T4, T4 + 1.2, t)
            walk_x = min(690, 560 + 45 * max(0, t - (T4 + 1.5)))
            P = blend(sit_floor(), walk(t * 6 if T4 + 1.5 < t < T5 else 0, amp=1 if T4 + 1.5 < t < T5 else 0), up)
            if t >= T5: P = walk(0, amp=0, arms=reach(110, 30))
            jh = draw(cr, P, walk_x, G4 - (200 * (1 - up)), scale=0.9, col=WHITE, face=emo("proud" if t < T5 else "love", t))
    else:
        rise = ss(T4, T4 + 1.2, t)
        hx = 380 if t < T5 else lerp(380, 450, ss(T5, T5 + 0.8, t))
        P = blend(sit_floor(), walk((t - T4) * 6 if T4 + 1.2 < t < T5 - 0.6 else 0, amp=0.6 if T4 + 1.2 < t < T5 - 0.6 else 0), rise)
        if t > T5:
            P = walk(0, amp=0, arms=reach(110, 30))
        if t < T2: m = "crying" if t > 1.0 else "sad"
        elif t < T3: m = "crying"
        elif t < T4: m = "sad" if t < T3 + 1.5 else "smile"
        elif t < T5: m = "proud"
        else: m = "love"
        jh = draw(cr, P, hx, G4, scale=0.9, col=WHITE, face=emo(m, t))
    # HER: walks in from the right, kneels beside him, rises with him, hugs him
    if t < T1:
        hx2, P2, m2, mir = 1250, walk(0, amp=0), "calm", True
    elif t < T2:
        u = ss(T1, T2 - 0.5, t)
        hx2 = lerp(1250, 560 if not sick else 900, u); P2 = walk(t * 7, amp=1 if u < 1 else 0); m2 = "surprised" if u < 0.6 else "sad"; mir = True
    elif t < T4:
        hx2 = 560 if not sick else 900; P2 = blend(walk(0, amp=0), kneel(0.9), ss(T2, T2 + 0.8, t)); m2 = "sad" if t < T3 else "smile"; mir = True
    elif t < T5:
        k = ss(T4, T4 + 1.2, t)
        hx2 = 560 if not sick else min(840, 900 - 0 * t)
        P2 = blend(kneel(0.9), walk((t - T4) * 6, amp=0.6 if t > T4 + 1.2 else 0), k); m2 = "proud"; mir = not (t > T4 + 1.2)
    else:
        hx2 = 600 if not sick else 840; P2 = walk(0, amp=0, arms=reach(110, 30)); m2 = "love"; mir = True
    jw = draw(cr, P2, hx2, G4, scale=0.86, mirror=mir, col=HER, face=emo(m2, t), hair=True)
    # names
    la = ss(0.5, 1.2, t) * (1 - ss(dur - 5.5, dur - 5, t))
    lab(cr, jh["head"][0], jh["head"][1] - 85, S["names"][0], WHITE, la, 44)
    lab(cr, jw["head"][0], jw["head"][1] - 85, S["names"][1], hexc("#ff8fb1"), la * ss(T1, T1 + 0.6, t), 44)
    # hearts when she reaches him, and in the hug
    hearts(cr, (jh["head"][0] + jw["head"][0]) / 2, jh["head"][1] - 40, t, 0.8 * beat(t, T3, T4) + ss(T5, T5 + 0.6, t))
    # time passing
    for k, lbl in enumerate(S["periods"]):
        a0 = T4 + 0.4 + k * 2.3
        lab(cr, W / 2, 420, lbl, GOLD, beat(t, a0, a0 + 2.2, 0.25), 60)
    for (a0, a1, lines) in S["caps"]:
        cap(cr, lines, beat(t, a0, a1), y=1650, colors=[WHITE, hexc("#ff8fb1")])
    vignette(cr, 0.5)
    hook_and_end(cr, t, dur)


# ====================================================================== THE RING (knocked down, gets up)
G5 = 1480


def glove(cr, x, y, col, s=1.0):
    cr.set_source_rgba(0, 0, 0, 1); cr.arc(x, y, 30 * s, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgb(*col); cr.arc(x, y, 25 * s, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(1, 1, 1, 0.35); cr.arc(x - 8 * s, y - 8 * s, 8 * s, 0, 2 * math.pi); cr.fill()


def guard(punch=0.0):
    def f(sh):
        return dict(elb0=(sh[0] + 50 + 40 * punch, sh[1] + 60 - 30 * punch), hand0=(sh[0] + 70 + 140 * punch, sh[1] - 10 + 20 * punch),
                    elb1=(sh[0] + 35, sh[1] + 75), hand1=(sh[0] + 60, sh[1] + 5))
    return f


def ring_bg(cr, t):
    cr.set_source_rgb(*hexc("#0b0b12")); cr.paint()
    r = random.Random(8)
    for row in range(5):   # crowd
        for i in range(24):
            x = i * 48 + (row % 2) * 24 + r.uniform(-6, 6); y = 980 + row * 70
            cr.set_source_rgba(0.18, 0.18, 0.24, 1); cr.arc(x, y - 30 + 4 * math.sin(t * 4 + i + row), 20, 0, 2 * math.pi); cr.fill()
            cr.rectangle(x - 18, y - 10, 36, 60); cr.fill()
            if r.random() < 0.08:
                spot(cr, x, y - 40, 30, 0.6 * (0.5 + 0.5 * math.sin(t * 9 + i)), (1, 1, 0.9))
    spot(cr, W / 2, 700, 700, 0.25, (1, 0.95, 0.8))
    cr.set_source_rgba(1, 0.95, 0.85, 0.06)
    cr.move_to(W / 2 - 80, 0); cr.line_to(W / 2 + 80, 0); cr.line_to(W / 2 + 520, G5); cr.line_to(W / 2 - 520, G5); cr.close_path(); cr.fill()
    cr.set_source_rgb(*hexc("#2a5bd7")); cr.rectangle(0, G5, W, 40); cr.fill()      # apron
    cr.set_source_rgb(*hexc("#d8d8e0")); cr.rectangle(0, G5 - 6, W, 10); cr.fill()
    cr.set_source_rgb(*hexc("#121218")); cr.rectangle(0, G5 + 40, W, H - G5 - 40); cr.fill()
    for x in (40, W - 40):   # corner posts
        cr.set_source_rgb(*hexc("#c9c9d1")); cr.rectangle(x - 14, G5 - 430, 28, 430); cr.fill()


def ropes(cr, front):
    cols = ["#e23b3b", "#f2f2f2", "#2a5bd7"]
    for k, c in enumerate(cols):
        y = G5 - 130 - k * 110 + (20 if front else 0)
        cr.set_source_rgba(*hexc(c), 0.95 if front else 0.6); cr.set_line_width(12 if front else 8)
        cr.move_to(0, y); cr.curve_to(W * 0.33, y + 10, W * 0.66, y + 10, W, y); cr.stroke()


def scene_ring(cr, t):
    dur = S["dur"]
    ring_bg(cr, t)
    ropes(cr, False)
    downs = S["downs"]                 # times LIFE knocks YOU down
    t_win = S["t_win"]
    # YOU: guard, gets hit, falls, gets up (slower each time), then wins
    fall = 0.0; mood = "calm"; count = None
    for k, td in enumerate(downs):
        up_at = td + 3.4
        f = ss(td, td + 0.4, t) * (1 - ss(up_at, up_at + 0.8, t))
        if f > fall: fall = f
        if td <= t < up_at:
            count = min(int((t - td - 0.5) / 0.7) + 1, 4) if t > td + 0.5 else None
            mood = ["crying", "frustrated", "despair"][min(k, 2)]
        elif up_at <= t < up_at + 1.4:
            mood = "angry" if k < len(downs) - 1 else "proud"
    if t > t_win - 0.6: mood = "angry" if t < t_win + 0.4 else "joy"
    punch_you = beat(t, t_win - 0.2, t_win + 0.5, 0.12)
    bob = math.sin(t * 5) * 6
    xy = 300
    P = walk(0, amp=0, lean=0.12, arms=guard(punch_you))
    P = {k_: (v[0], v[1] + bob * (1 - fall)) for k_, v in P.items()}
    P = blend(P, sit_floor(), fall)
    cr.save(); cr.translate(xy, G5); cr.rotate(-0.35 * fall); cr.translate(-xy, -G5)
    jy = draw(cr, P, xy, G5, scale=1.2, col=WHITE, face=emo(mood, t))
    glove(cr, *jy["hand1"], hexc("#e23b3b"), 1.2); glove(cr, *jy["hand0"], hexc("#e23b3b"), 1.2)
    cr.restore()
    # LIFE: bigger, darker, punches at every knockdown; falls at the end
    lfall = ss(t_win + 0.3, t_win + 0.9, t)
    lp = max([beat(t, td - 0.25, td + 0.3, 0.12) for td in downs] or [0])
    lx = 760 - 50 * lp
    PL = walk(0, amp=0, lean=0.1, arms=guard(lp))
    PL = {k_: (v[0], v[1] + math.sin(t * 5 + 1) * 6 * (1 - lfall)) for k_, v in PL.items()}
    PL = blend(PL, sit_floor(), lfall)
    cr.save(); cr.translate(lx, G5); cr.rotate(0.35 * lfall); cr.translate(-lx, -G5)
    lmood = "smug" if t < t_win else ("surprised" if lfall < 0.8 else "sad")
    jl = draw(cr, PL, lx, G5, scale=1.38, mirror=True, col=hexc("#5a5d6b"), face=emo(lmood, t))
    glove(cr, *jl["hand1"], hexc("#1b1b22"), 1.35); glove(cr, *jl["hand0"], hexc("#1b1b22"), 1.35)
    cr.restore()
    if lp > 0.6:   # impact flash
        spot(cr, xy + 90, G5 - 500, 140, 0.6 * lp, (1, 1, 1))
    if punch_you > 0.5:
        spot(cr, lx - 80, G5 - 580, 160, 0.7 * punch_you, (1, 0.9, 0.5))
    ropes(cr, True)
    la = ss(0.4, 1.0, t) * (1 - ss(dur - 5.5, dur - 5, t))
    lab(cr, 300, G5 - 640, S["names"][0], GOLD, la, 50)
    lab(cr, 760, G5 - 740, S["names"][1], (1, 0.45, 0.45), la, 46)
    if count:
        lab(cr, W / 2, 760, str(count), WHITE, 1.0, 150)
    # knockdown tally
    n_down = sum(1 for td in downs if t > td)
    n_up = sum(1 for td in downs if t > td + 3.6)
    if n_down:
        lab(cr, W / 2, 470, f"DOWN: {n_down}   UP: {n_up}", (0.9, 0.9, 0.95), ss(downs[0] + 0.5, downs[0] + 1.0, t) * (1 - ss(dur - 5.5, dur - 5, t)), 50)
    for (a0, a1, lines) in S["caps"]:
        cap(cr, lines, beat(t, a0, a1), y=1660)
    vignette(cr, 0.6)
    hook_and_end(cr, t, dur)


SCENES = {"shot": scene_shot, "crowd": scene_crowd, "alarm": scene_alarm, "support": scene_support, "ring": scene_ring}


def frame(cr, t):
    SCENES[S["kind"]](cr, t)
    dur = S["dur"]
    fo = ss(dur - 0.6, dur, t) + (1 - ss(0, 0.4, t))
    if fo > 0:
        cr.set_source_rgba(0, 0, 0, min(1, fo)); cr.paint()


def main():
    import json
    cfg = json.load(open(sys.argv[1]))
    S.update(cfg["tale"]); S["dur"] = cfg["duration"]
    work = sys.argv[2] if len(sys.argv) > 2 else "."
    os.makedirs(work, exist_ok=True)
    stills = [float(a) for a in sys.argv[3].split(",")] if len(sys.argv) > 3 else []
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    if stills:
        for t in stills:
            cr.save(); frame(cr, t); cr.restore()
            surf.write_to_png(os.path.join(work, f"still_{t:05.2f}.png"))
        return
    tmp = os.path.join(work, "video_tmp.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                           "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(int(S["dur"] * FPS)):
        cr.save(); frame(cr, i / FPS); cr.restore()
        surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close()
    if ff.wait() != 0:
        raise SystemExit("ffmpeg failed")
    os.replace(tmp, os.path.join(work, "video.mp4"))


if __name__ == "__main__":
    main()
