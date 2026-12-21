"""One Climbs: JOURNEY stories (original). Same goal, different ways of getting there.
Activities: marathon (running), mountain (climbing to a summit), bike (road race).
Fates: steady (never fast, never stops, finishes) | sprint (flies, burns out, stops)
       | quit (stops early, sits) | phone (stops to scroll) | fall (falls, gets up, finishes late)
Usage: journey.py episode.json workdir [stills]"""
import math, os, random, subprocess, sys
import cairocffi as cairo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stairs
from hands import walk, sit_floor, draw, blend, ss, lerp, hexc, mixc, emo

W, H, FPS = 1080, 1920, 30
WHITE = (0.95, 0.95, 0.97)
GOLD = hexc("#ffcf5a")
S = {}
LEN = 6000.0          # world length to the finish (px)


def ground_y(x):
    a = S["activity"]
    if a == "mountain":
        return 1500 - 0.42 * x - 30 * math.sin(x / 260)
    if a == "bike":
        return 1420 - 90 * math.sin(x / 700) - 40 * math.sin(x / 230)
    return 1420


def slope(x):
    return (ground_y(x + 5) - ground_y(x - 5)) / 10


# ------------------------------------------------------------------ motion
def track(ch, T):
    n = int(T * FPS); x = ch.get("x0", 0.0); out = []
    v0, fate = ch["speed"], ch["fate"]
    te = ch.get("t_event", 99)
    for i in range(n):
        t = i / FPS
        if t < 0.6: v = 0
        elif fate == "steady": v = v0
        elif fate == "sprint": v = v0 * (1 - ss(ch["t_tired"], te, t))
        elif fate in ("quit", "phone"): v = v0 * (1 - ss(te - 0.6, te, t))
        elif fate == "fall":
            v = v0 * (1 - 0.95 * (ss(te, te + 0.3, t) * (1 - ss(te + 1.6, te + 2.2, t))))
        else: v = v0
        x = min(x + v / FPS, LEN + 400); out.append(x)
    return out


def bike(cr, x, g, sc, ang, ph, col, a):
    """Bicycle with its rear wheel at x (feet line g). Returns saddle, bars and pedal points (screen)."""
    cr.new_path()
    cr.save(); cr.translate(x, g); cr.rotate(ang); cr.scale(sc, sc)
    R = 62
    rw, fw = (-95, -R), (95, -R)
    crank = (-5, -R + 4)
    seat, bars = (-45, -175), (70, -190)
    for wx, wy in (rw, fw):
        cr.set_source_rgba(0, 0, 0, a); cr.set_line_width(10); cr.arc(wx, wy, R, 0, 2 * math.pi); cr.stroke()
        cr.set_source_rgba(0.75, 0.78, 0.85, a); cr.set_line_width(3)
        for k in range(6):
            q = ph + k * math.pi / 3
            cr.move_to(wx, wy); cr.line_to(wx + R * math.cos(q), wy + R * math.sin(q)); cr.stroke()
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, c in ((13, (0, 0, 0)), (8, col)):
        cr.set_source_rgba(*c, a); cr.set_line_width(w)
        cr.move_to(*rw); cr.line_to(*crank); cr.line_to(*seat); cr.line_to(*rw); cr.stroke()
        cr.move_to(*crank); cr.line_to(bars[0] - 20, bars[1] + 30); cr.line_to(*seat); cr.stroke()
        cr.move_to(bars[0] - 20, bars[1] + 30); cr.line_to(*fw); cr.stroke()
        cr.move_to(bars[0] - 20, bars[1] + 30); cr.line_to(*bars); cr.stroke()
    pa = (crank[0] + 30 * math.cos(ph), crank[1] + 30 * math.sin(ph))
    pb = (crank[0] - 30 * math.cos(ph), crank[1] - 30 * math.sin(ph))
    cr.restore()
    m = lambda p: (x + sc * (p[0] * math.cos(ang) - p[1] * math.sin(ang)), g + sc * (p[0] * math.sin(ang) + p[1] * math.cos(ang)))
    return m(seat), m(bars), m(pa), m(pb)


def rider_pose(seat, bars, pa, pb, g, x, sc):
    """Pose in local figure coords (feet at x,g, scale sc) built from bike points."""
    L = lambda p: ((p[0] - x) / sc, (p[1] - g) / sc)
    hip = L(seat); hip = (hip[0], hip[1] - 8)
    hb = L(bars)
    sh = (hip[0] + 70, hip[1] - 120)
    head = (sh[0] + 30, sh[1] - 62)
    def knee(f):
        mx, my = (hip[0] + f[0]) / 2, (hip[1] + f[1]) / 2
        return (mx + 38, my - 10)
    fa, fb = L(pa), L(pb)
    return dict(hip=hip, sh=sh, head=head, foot0=fa, knee0=knee(fa), foot1=fb, knee1=knee(fb),
                elb0=((sh[0] + hb[0]) / 2, (sh[1] + hb[1]) / 2 + 20), hand0=hb,
                elb1=((sh[0] + hb[0]) / 2 - 6, (sh[1] + hb[1]) / 2 + 26), hand1=(hb[0] - 6, hb[1] + 4))


# ------------------------------------------------------------------ world
def sky(cr, t):
    a = S["activity"]
    if a == "mountain":
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, *hexc("#2b4c7e")); g.add_color_stop_rgb(0.7, *hexc("#8fb6dc")); g.add_color_stop_rgb(1, *hexc("#dce8f2"))
    elif a == "swim":
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, *hexc("#1c2a44")); g.add_color_stop_rgb(0.6, *hexc("#33507a")); g.add_color_stop_rgb(1, *hexc("#4d77a8"))
    elif a == "bike":
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, *hexc("#ff8a5c")); g.add_color_stop_rgb(0.55, *hexc("#ffc37f")); g.add_color_stop_rgb(1, *hexc("#ffe6b8"))
    else:
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgb(0, *hexc("#4f9be0")); g.add_color_stop_rgb(0.7, *hexc("#a8d3f4")); g.add_color_stop_rgb(1, *hexc("#e9f5ff"))
    cr.set_source(g); cr.paint()


def far_layer(cr, cx, cy, t):
    a = S["activity"]
    par = 0.15
    r = random.Random(7)
    if a == "mountain":   # far peaks + snow
        for k in range(8):
            px = k * 420 - (cx * par) % 420 - 200
            h = 380 + 180 * math.sin(k * 2.3)
            base = 1100 - (cy - 900) * 0.1
            cr.set_source_rgba(*hexc("#5d7aa0"), 0.9); cr.move_to(px - 330, base); cr.line_to(px, base - h); cr.line_to(px + 330, base); cr.close_path(); cr.fill()
            cr.set_source_rgba(1, 1, 1, 0.9); cr.move_to(px - 70, base - h + 90); cr.line_to(px, base - h); cr.line_to(px + 70, base - h + 90); cr.close_path(); cr.fill()
    elif a == "swim":     # stands full of people + ceiling lights
        for k in range(6):
            x = k * 220 - (cx * 0.05) % 220 + 60
            g = cairo.RadialGradient(x, 180, 0, x, 180, 160); g.add_color_stop_rgba(0, 1, 1, 0.95, 0.6); g.add_color_stop_rgba(1, 1, 1, 0.95, 0)
            cr.set_source(g); cr.arc(x, 180, 160, 0, 2 * math.pi); cr.fill()
        for row in range(6):
            for k in range(26):
                x = k * 46 - (cx * par) % 46 + (row % 2) * 23 - 20
                y = 700 + row * 80
                cr.set_source_rgba(0.12, 0.17, 0.27, 0.9); cr.arc(x, y + 4 * math.sin(t * 5 + k + row), 17, 0, 2 * math.pi); cr.fill()
                cr.rectangle(x - 15, y + 18, 30, 50); cr.fill()
    elif a == "bike":
        sun = cairo.RadialGradient(780, 520, 0, 780, 520, 300)
        sun.add_color_stop_rgba(0, 1, 0.95, 0.7, 0.95); sun.add_color_stop_rgba(1, 1, 0.8, 0.5, 0)
        cr.set_source(sun); cr.arc(780, 520, 300, 0, 2 * math.pi); cr.fill()
        for k in range(10):
            px = k * 300 - (cx * par) % 300 - 150
            cr.set_source_rgba(*hexc("#c9746a"), 0.6)
            cr.arc(px, 1150 + 40 * math.sin(k), 260, math.pi, 2 * math.pi); cr.fill()
    else:                 # marathon: city skyline
        for k in range(14):
            px = k * 120 - (cx * par) % 120 - 60
            h = 300 + 260 * abs(math.sin(k * 1.9))
            cr.set_source_rgba(*hexc("#7d9cc0"), 0.7); cr.rectangle(px, 1250 - h, 100, h); cr.fill()


def scr(p, cam):
    cx, cy, z = cam
    return ((p[0] - cx) * z + W / 2, (p[1] - cy) * z + H / 2)


def ground(cr, cam):
    a = S["activity"]
    cx, cy, z = cam
    x0 = cx - W / (2 * z) - 50; x1 = cx + W / (2 * z) + 50
    pts = [scr((x, ground_y(x)), cam) for x in range(int(x0), int(x1) + 40, 40)]
    col = {"mountain": ("#6b6f63", "#3d4038"), "bike": ("#3a3a40", "#26262b"), "marathon": ("#3b3f4a", "#2a2d35"), "swim": ("#2fa6d9", "#0b5a8c")}[a]
    cr.move_to(pts[0][0], H + 10)
    for p in pts: cr.line_to(*p)
    cr.line_to(pts[-1][0], H + 10); cr.close_path()
    g = cairo.LinearGradient(0, H * 0.4, 0, H); g.add_color_stop_rgb(0, *hexc(col[0])); g.add_color_stop_rgb(1, *hexc(col[1]))
    cr.set_source(g); cr.fill()
    cr.move_to(*pts[0])
    for p in pts: cr.line_to(*p)
    cr.set_source_rgba(1, 1, 1, 0.35 if a != "mountain" else 0.15); cr.set_line_width(5 * z); cr.stroke()
    if a == "swim":      # lane ropes + ripples
        for d in (-120, -60, 40, 100):
            for x in range(int(x0) // 40 * 40, int(x1), 40):
                p = scr((x, ground_y(x) + d), cam)
                cr.set_source_rgba(*((0.95, 0.25, 0.25) if (x // 40) % 2 else (1, 1, 1)), 0.9)
                cr.arc(p[0], p[1], 9 * z, 0, 2 * math.pi); cr.fill()
        r = random.Random(4)
        for i in range(30):
            px = (r.uniform(0, W) - cx * 0.4 * z) % W; py = H * 0.62 + r.uniform(0, H * 0.35)
            cr.set_source_rgba(1, 1, 1, 0.15); cr.set_line_width(3); cr.move_to(px, py); cr.line_to(px + 40, py); cr.stroke()
    elif a != "mountain":  # lane dashes
        for x in range(int(x0) // 160 * 160, int(x1), 160):
            p, q = scr((x, ground_y(x) + 60), cam), scr((x + 80, ground_y(x + 80) + 60), cam)
            cr.move_to(*p); cr.line_to(*q); cr.set_source_rgba(1, 1, 1, 0.4); cr.set_line_width(8 * z); cr.stroke()
    else:                # rocks
        r = random.Random(1)
        for x in range(0, int(LEN) + 600, 230):
            if x0 - 100 < x < x1 + 100:
                p = scr((x + r.uniform(-60, 60), ground_y(x) + 6), cam)
                cr.set_source_rgba(*hexc("#4c4f46"), 1); cr.arc(p[0], p[1], (14 + 10 * r.random()) * z, math.pi, 2 * math.pi); cr.fill()
            else:
                r.random(); r.random()


def props(cr, cam, t):
    a = S["activity"]
    cx, cy, z = cam
    if a == "marathon":   # spectators along the road
        r = random.Random(2)
        for x in range(-400, int(LEN) + 800, 70):
            sx = x + r.uniform(-20, 20); hh = r.uniform(0.75, 1.0); ph = r.uniform(0, 6)
            if abs(sx - cx) * z > W * 0.7: continue
            p = scr((sx, ground_y(sx) - 70), cam)
            cr.set_source_rgba(*hexc("#55606e"), 0.85)
            cr.arc(p[0], p[1] - 150 * hh * z, 22 * z, 0, 2 * math.pi); cr.fill()
            cr.rectangle(p[0] - 18 * z, p[1] - 128 * hh * z, 36 * z, 120 * hh * z); cr.fill()
            arm = 40 * z * (0.5 + 0.5 * math.sin(t * 8 + ph))
            cr.set_line_width(10 * z); cr.set_source_rgba(*hexc("#55606e"), 0.85)
            cr.move_to(p[0] + 14 * z, p[1] - 115 * hh * z); cr.line_to(p[0] + 30 * z, p[1] - 150 * hh * z - arm); cr.stroke()
    marks = S["marks"]
    for i, txt in enumerate(marks):
        x = LEN * (i + 1) / len(marks)
        if abs(x - cx) * z > W: continue
        b = scr((x, ground_y(x)), cam)
        if i == len(marks) - 1:   # finish / summit
            if a == "mountain":
                cr.set_source_rgba(0.2, 0.2, 0.2, 1); cr.set_line_width(8 * z); cr.move_to(*b); cr.line_to(b[0], b[1] - 300 * z); cr.stroke()
                cr.set_source_rgb(*hexc("#ff4b3e")); cr.move_to(b[0], b[1] - 300 * z); cr.line_to(b[0] + 120 * z, b[1] - 260 * z + 10 * math.sin(t * 5)); cr.line_to(b[0], b[1] - 220 * z); cr.close_path(); cr.fill()
            else:
                for dx in (-260, 260):
                    cr.set_source_rgba(0.15, 0.15, 0.18, 1); cr.rectangle(b[0] + dx * z - 8 * z, b[1] - 420 * z, 16 * z, 420 * z); cr.fill()
                cr.set_source_rgb(*hexc("#ff4b3e")); cr.rectangle(b[0] - 268 * z, b[1] - 440 * z, 536 * z, 90 * z); cr.fill()
                stairs.label(cr, b[0], b[1] - 378 * z, "SUMMIT" if a == "mountain" else "FINISH", (1, 1, 1), 1, 54 * z)
        else:
            cr.set_source_rgba(0.12, 0.12, 0.15, 1); cr.rectangle(b[0] - 5 * z, b[1] - 220 * z, 10 * z, 220 * z); cr.fill()
            cr.set_source_rgba(1, 1, 1, 0.95); cr.rectangle(b[0] - 110 * z, b[1] - 290 * z, 220 * z, 80 * z); cr.fill()
            cr.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(40 * z)
            e = cr.text_extents(txt); cr.move_to(b[0] - e[2] / 2 - e[0], b[1] - 236 * z); cr.set_source_rgb(0.1, 0.1, 0.12); cr.show_text(txt)
            cr.new_path()
    if a == "mountain":   # snow line near the top
        pass


# ------------------------------------------------------------------ frame
def frame(cr, t, tracks, cams, i):
    dur = S["dur"]; a = S["activity"]; chars = S["chars"]
    cam = cams[i]
    sky(cr, t)
    far_layer(cr, cam[0], cam[1], t)
    ground(cr, cam)
    props(cr, cam, t)
    z = cam[2]
    labs = []
    for ci in sorted(range(len(chars)), key=lambda j: -chars[j].get("depth", 0)):
        ch = chars[ci]; x = tracks[ci][i]; fate = ch["fate"]; te = ch.get("t_event", 99)
        dep = ch.get("depth", 0)
        gx, gy = x, ground_y(x) + dep
        p = scr((gx, gy), cam)
        sc = 0.95 * z * (1 - dep / 900)
        col = hexc(ch.get("color", "#f4f4f2"))
        v = (tracks[ci][i] - tracks[ci][max(0, i - 1)]) * FPS
        ang = math.atan(slope(x))
        alpha = 1.0
        stop_w = ss(te - 0.4, te + 0.4, t) if fate in ("sprint", "quit", "phone") else 0
        fall_w = ss(te, te + 0.3, t) * (1 - ss(te + 1.4, te + 2.0, t)) if fate == "fall" else 0
        done = x >= LEN
        lead_x = max(tr[i] for tr in tracks)
        passed = any(tracks[j][i] > x + 60 and tracks[j][max(0, i - 45)] <= x + 60 for j in range(len(chars)) if j != ci)
        if done: mood = "joy"
        elif fate == "steady": mood = "smile" if t < S["dur"] * 0.5 else ("tired" if t < S["dur"] * 0.7 else "proud")
        elif fate == "sprint":
            mood = "joy" if t < ch["t_tired"] else ("tired" if t < te - 1.2 else ("anxious" if t < te else ("crying" if t < te + 4 else "envy")))
        elif fate == "quit":
            mood = "doubt" if t < te - 1.5 else ("frustrated" if t < te + 1 else ("sad" if not passed else "envy"))
        elif fate == "phone":
            mood = "smile" if t < te else ("love" if t < S["dur"] - 6 else "surprised")
        elif fate == "fall":
            mood = "smile" if t < te else ("crying" if t < te + 1.8 else ("frustrated" if t < te + 3.5 else "proud"))
        else: mood = "calm"
        face = emo(mood, t)
        if fate != "steady" and t > te + 2.5 and fate != "fall":
            alpha = 1 - 0.35 * ss(te + 2.5, te + 4, t)
        if a == "bike":
            ph = x / 40
            seat, bars, pa, pb = bike(cr, p[0], p[1], sc * 1.25, ang * (1 - stop_w), ph, hexc(ch.get("bike", "#38d6e6")), alpha)
            P = rider_pose(seat, bars, pa, pb, p[1], p[0], sc)
            if stop_w > 0.5:   # off the bike, standing next to it
                P2 = walk(0, amp=0)
                if fate == "phone":
                    P2 = walk(0, amp=0, arms=lambda sh: dict(elb0=(sh[0] + 40, sh[1] + 70), hand0=(sh[0] + 70, sh[1] - 10),
                                                            elb1=(sh[0] - 10, sh[1] + 85), hand1=(sh[0], sh[1] + 160)))
                elif fate in ("quit", "sprint"):
                    P2 = sit_floor()
                P = P2
                jp = draw(cr, P, p[0] - 140 * z, p[1], scale=sc, col=col, face=face, alpha=alpha)
            else:
                jp = draw(cr, P, p[0], p[1], scale=sc, col=col, face=face, alpha=alpha)
        elif a == "swim":
            stopped = max(stop_w, fall_w)
            if stopped < 0.5:   # freestyle: body flat on the water, arms windmilling
                ph = x / 45
                arms = lambda sh: dict(elb0=(sh[0] + 90 * math.cos(ph), sh[1] - 90 * math.sin(ph) - 40), hand0=(sh[0] + 170 * math.cos(ph), sh[1] - 170 * math.sin(ph) - 60),
                                       elb1=(sh[0] - 90 * math.cos(ph), sh[1] + 90 * math.sin(ph) - 40), hand1=(sh[0] - 170 * math.cos(ph), sh[1] + 170 * math.sin(ph) - 60))
                P = walk(ph * 2, amp=0.6, arms=arms)
                cr.save(); cr.translate(p[0], p[1] - 10 * z); cr.rotate(math.pi / 2)
                jp = draw(cr, P, 0, 0, scale=sc, col=col, face=face, alpha=alpha)
                cr.restore()
                ang_ = math.pi / 2
                jp = {k_: (p[0] - (v[1] - p[1]) * 0 + 0, 0) for k_, v in jp.items()}
                jp["head"] = (p[0] + 405 * sc, p[1] - 30 * z)
                for k_ in range(3):   # splash
                    u = (t * 3 + k_ / 3) % 1
                    cr.set_source_rgba(1, 1, 1, 0.6 * (1 - u)); cr.arc(p[0] - 60 * z - 80 * u * z, p[1] - 20 * z - 30 * u * z, (6 + 10 * u) * z, 0, 2 * math.pi); cr.fill()
            else:              # treading water, only the head and shoulders show
                P = walk(0, amp=0, arms=lambda sh: dict(elb0=(sh[0] + 60, sh[1] + 40), hand0=(sh[0] + 110, sh[1] + 20), elb1=(sh[0] - 50, sh[1] + 40), hand1=(sh[0] - 100, sh[1] + 20)))
                jp = draw(cr, P, p[0], p[1] + 345 * sc, scale=sc, col=col, face=face, alpha=alpha)
        else:
            run = a == "marathon"
            ph = x / (55 if run else 40)
            amp = (1.5 if run else 1.0) if v > 5 else 0
            lean = (0.35 if run else 0.45) + (0.15 if fate == "sprint" and t < ch.get("t_tired", 0) else 0)
            P = walk(ph, amp=amp, lean=lean if v > 5 else 0.05)
            if run and v > 5:  # running arms: bent, pumping
                s = math.sin(ph)
                P.update(elb0=(P["sh"][0] - 40 * s, P["sh"][1] + 80), hand0=(P["sh"][0] - 40 * s + 45, P["sh"][1] + 40),
                         elb1=(P["sh"][0] + 40 * s, P["sh"][1] + 80), hand1=(P["sh"][0] + 40 * s + 45, P["sh"][1] + 40))
            if fate in ("quit", "sprint") and stop_w > 0:
                P = blend(P, sit_floor(), stop_w)
            if fate == "phone" and stop_w > 0:
                P = blend(P, walk(0, amp=0, arms=lambda sh: dict(elb0=(sh[0] + 40, sh[1] + 70), hand0=(sh[0] + 70, sh[1] - 10),
                                                                  elb1=(sh[0] - 10, sh[1] + 85), hand1=(sh[0], sh[1] + 160))), stop_w)
            if fall_w > 0:
                cr.save(); cr.translate(p[0], p[1]); cr.rotate(1.35 * fall_w); cr.translate(-p[0], -p[1])
            if a == "mountain":   # backpack
                cr.save(); cr.translate(p[0], p[1]); cr.rotate(ang * 0.6)
                bx, by = P["sh"][0] * sc - 48 * sc, P["sh"][1] * sc + 20 * sc
                cr.set_source_rgba(*hexc(ch.get("bike", "#e2763a")), alpha); cr.rectangle(bx - 30 * sc, by, 60 * sc, 110 * sc); cr.fill()
                cr.restore()
            cr.save(); cr.translate(p[0], p[1]); cr.rotate(ang * 0.6); cr.translate(-p[0], -p[1])
            jp = draw(cr, P, p[0], p[1], scale=sc, col=col, face=face, alpha=alpha)
            cr.restore()
            if fall_w > 0:
                cr.restore()
        if fate == "phone" and stop_w > 0.3:
            hx, hy = jp["hand0"]
            g = cairo.RadialGradient(hx, hy, 0, hx, hy, 90 * z); g.add_color_stop_rgba(0, .45, .75, 1, .5); g.add_color_stop_rgba(1, .45, .75, 1, 0)
            cr.set_source(g); cr.arc(hx, hy, 90 * z, 0, 2 * math.pi); cr.fill()
        if ch.get("pace") and t > 0.8:
            pass
        labs.append([jp["head"][0], jp["head"][1] - 70 * z, f"{ci + 1}. {ch['name']}", hexc(ch["label"]), alpha, 40 * max(z, 0.8)])
    if a == "swim":   # the water surface goes over every swimmer's body
        wy = scr((cam[0], ground_y(cam[0]) - 40), cam)[1]
        g = cairo.LinearGradient(0, wy, 0, H); g.add_color_stop_rgba(0, 0.18, 0.62, 0.86, 0.55); g.add_color_stop_rgba(1, 0.04, 0.3, 0.5, 0.85)
        cr.set_source(g); cr.rectangle(0, wy, W, H - wy); cr.fill()
        cr.set_source_rgba(1, 1, 1, 0.5); cr.set_line_width(3)
        cr.move_to(0, wy)
        for xx in range(0, W + 30, 30): cr.line_to(xx, wy + 4 * math.sin(xx * 0.05 + t * 4))
        cr.stroke()
    labs.sort(key=lambda L: -L[1])
    for j in range(len(labs)):
        for k in range(j):
            if abs(labs[j][0] - labs[k][0]) < 300 and abs(labs[j][1] - labs[k][1]) < 50:
                labs[j][1] = labs[k][1] - 50
    for L in labs: stairs.label(cr, *L)
    # captions
    stairs.FW = W
    ta = ss(0.2, 0.6, t) * (1 - ss(3.0, 3.4, t))
    if ta > 0: stairs.text_block(cr, S["hook"], 230, 66, ta, [WHITE, hexc(S["accent"])])
    for (a0, a1, lines, colhex) in S["mids"]:
        ma = ss(a0, a0 + 0.35, t) * (1 - ss(a1 - 0.35, a1, t))
        if ma > 0: stairs.text_block(cr, lines, 230, 58, ma, [hexc(c) for c in colhex] * 2)
    ea = ss(dur - 4.6, dur - 4.0, t)
    if ea > 0: stairs.text_block(cr, S["end"], 230, 62, ea, [WHITE, hexc(S["accent"])])
    q = "".join(ch for ch in S["q"] if ord(ch) < 0x2000).strip()
    stairs.label(cr, W / 2, 1860, q, (0.95, 0.95, 0.97), ss(dur - 3.4, dur - 2.8, t), 42)
    fo = ss(dur - 0.6, dur, t) + (1 - ss(0, 0.4, t))
    if fo > 0:
        cr.set_source_rgba(0, 0, 0, min(1, fo)); cr.paint()


def cameras(tracks):
    n = len(tracks[0]); cams = []; cur = None
    lead = [i for i, c in enumerate(S["chars"]) if c["fate"] == "steady"][0]
    for i in range(n):
        t = i / FPS
        xs = [tr[i] for tr in tracks]
        # follow the steady one, but keep the others in view while they matter
        act = [x for j, x in enumerate(xs) if t < S["chars"][j].get("t_event", 99) + 2.5]
        cx = 0.55 * xs[lead] + 0.45 * (sum(act) / len(act))
        spread = max(act) - min(act)
        z = max(0.72, min(1.1, 1150 / (spread + 650)))
        if t > S["dur"] - 5: z = lerp(z, 0.95, ss(S["dur"] - 5, S["dur"] - 3.5, t))
        cy = ground_y(cx) - 380 / z
        tgt = (cx + 60, cy, z)
        cur = tgt if cur is None else tuple(lerp(a, b, 0.07) for a, b in zip(cur, tgt))
        cams.append(cur)
    return cams


def main():
    import json
    global LEN
    cfg = json.load(open(sys.argv[1]))
    S.update(cfg["journey"]); S["dur"] = cfg["duration"]
    LEN = S.get("length", LEN)
    work = sys.argv[2] if len(sys.argv) > 2 else "."
    os.makedirs(work, exist_ok=True)
    stills = [float(a) for a in sys.argv[3].split(",")] if len(sys.argv) > 3 else []
    tracks = [track(c, S["dur"]) for c in S["chars"]]
    cams = cameras(tracks)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    if stills:
        for t in stills:
            i = min(int(t * FPS), len(cams) - 1)
            cr.save(); frame(cr, t, tracks, cams, i); cr.restore()
            surf.write_to_png(os.path.join(work, f"still_{t:05.2f}.png"))
        return
    tmp = os.path.join(work, "video_tmp.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                           "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(len(cams)):
        cr.save(); frame(cr, i / FPS, tracks, cams, i); cr.restore()
        surf.flush(); ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close()
    if ff.wait() != 0:
        raise SystemExit("ffmpeg failed")
    os.replace(tmp, os.path.join(work, "video.mp4"))


if __name__ == "__main__":
    main()
