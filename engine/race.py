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


VP = (700, 560)          # vanishing point of the 3/4 camera
Z0, Z1 = 1.12, 5.6       # depth of the start line (near) and the finish line (far)


def proj(lat, z):
    """Ground point of lane position `lat` (0 = left edge, 4 = right edge) at depth z -> screen."""
    return VP[0] + (lat - 2.6) * 300 / z, VP[1] + 1250 / z


DEPTH = 16.0             # length of the race in ground units (3/4 camera)


def persp_track(c, cam):
    """Dark track seen at a 3/4 angle from a camera that follows the leader."""
    for a0, a1, shade in ((-3.5, 0, .10), (4, 7.5, .10)):     # sidewalks on both sides
        q = [proj(a0, 0.95), proj(a1, 0.95), proj(a1, 40), proj(a0, 40)]
        c.move_to(*q[0]); [c.line_to(*v) for v in q[1:]]; c.close_path(); c.set_source_rgb(shade, shade, shade + .01); c.fill()
    p0, p1, p2, p3 = proj(0, 0.95), proj(4, 0.95), proj(4, 40), proj(0, 40)
    c.move_to(*p0); c.line_to(*p1); c.line_to(*p2); c.line_to(*p3); c.close_path()
    tg = cairo.LinearGradient(0, VP[1], 0, FH); tg.add_color_stop_rgb(0, .04, .04, .045); tg.add_color_stop_rgb(1, .13, .13, .14)
    c.set_source(tg); c.fill()
    for lat in range(5):
        a, b = proj(lat, 0.95), proj(lat, 40)
        c.move_to(*a); c.line_to(*b); c.set_source_rgba(.85, .68, .32, .85); c.set_line_width(5); c.stroke()
    k0 = math.floor(cam)                       # distance marks sliding past = speed
    for k in range(k0, k0 + 30, 2):
        z = k - cam
        if z < 0.95: continue
        a, b = proj(0, z), proj(-0.25, z)
        c.move_to(*a); c.line_to(*b); c.set_source_rgba(.85, .68, .32, .6); c.set_line_width(max(1.5, 6 / z)); c.stroke()
    zf = DEPTH - cam                            # finish line + lit arch, visible from the start
    if zf > 0.95:
        la, lb = proj(-0.15, zf), proj(4.15, zf)
        hgt = 980 / zf
        glow = cairo.RadialGradient((la[0] + lb[0]) / 2, la[1] - hgt * 0.8, 0, (la[0] + lb[0]) / 2, la[1] - hgt * 0.8, 1400 / zf)
        glow.add_color_stop_rgba(0, 1, .85, .5, .35); glow.add_color_stop_rgba(1, 1, .85, .5, 0); c.set_source(glow); c.paint()
        for px in (la[0], lb[0]):
            c.move_to(px, la[1]); c.line_to(px, la[1] - hgt); c.set_source_rgb(.85, .85, .88); c.set_line_width(max(2, 26 / zf)); c.stroke()
        bh = 230 / zf
        c.rectangle(la[0], la[1] - hgt, lb[0] - la[0], bh); c.set_source_rgb(.1, .1, .11); c.fill_preserve()
        c.set_source_rgb(1, .8, .3); c.set_line_width(max(1, 8 / zf)); c.stroke()
        c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(max(8, 160 / zf))
        e = c.text_extents("FINISH"); c.move_to((la[0] + lb[0]) / 2 - e[2] / 2 - e[0], la[1] - hgt + bh / 2 + e[3] / 2)
        c.set_source_rgb(1, .85, .4); c.show_text("FINISH")
        fa, fb = proj(0, zf), proj(4, zf)
        for k in range(16):
            u0, u1 = k / 16, (k + 1) / 16
            c.move_to(lerp(fa[0], fb[0], u0), fa[1]); c.line_to(lerp(fa[0], fb[0], u1), fa[1])
            c.set_source_rgb(*((1, 1, 1) if k % 2 else (.15, .15, .15))); c.set_line_width(max(3, 18 / zf)); c.stroke()


def _cap(c, pts, w, col):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for lw, cc in ((w + 9, (0, 0, 0)), (w, col)):
        c.move_to(*pts[0]); [c.line_to(*q) for q in pts[1:]]
        c.set_line_width(lw); c.set_source_rgb(*cc); c.stroke()


SIDE_KINDS = ["tree", "tree", "people", "stall", "bench", "tree", "people", "lamp"]
STALL_NAMES = ["SNACKS", "COFFEE", "SALE", "FAST FOOD", "TV", "GAMES", "SODA"]


def side_items(cam):
    """Roadside things (trees, people, stalls, benches, lamps) every few metres on both sides, fixed in the world."""
    out = []
    for k in range(int(cam) - 1, int(cam) + 40):
        for side in (0, 1):
            r = (k * 7919 + side * 104729) % 1000 / 1000.0
            kind = SIDE_KINDS[int(r * 997) % len(SIDE_KINDS)]
            z = k * 0.9 + side * 0.45 - cam
            if 1.05 < z < 30:
                lat = (-0.9 - r * 0.8) if side == 0 else (4.9 + r * 0.8)
                out.append((z, kind, lat, k * 2 + side))
    return out


def draw_side(c, kind, lat, z, seed, t):
    x, y = proj(lat, z); sc = 1.9 / z
    c.save(); c.translate(x, y); c.scale(sc, sc)
    if kind == "tree":
        c.move_to(-12, 0); c.line_to(-8, -260); c.line_to(8, -260); c.line_to(12, 0); c.close_path(); c.set_source_rgb(.16, .16, .17); c.fill()
        sw = 6 * math.sin(t * 1.3 + seed)
        for dx, dy, r in ((0, -330, 110), (-70, -270, 80), (70, -270, 80)):
            c.arc(dx + sw, dy, r, 0, 6.29); c.set_source_rgb(.30, .31, .33); c.fill()
        c.arc(-25 + sw, -360, 60, 0, 6.29); c.set_source_rgb(.38, .39, .41); c.fill()
    elif kind == "lamp":
        c.move_to(0, 0); c.line_to(0, -420); c.set_source_rgb(.2, .2, .22); c.set_line_width(10); c.stroke()
        gg = cairo.RadialGradient(0, -420, 0, 0, -420, 120); gg.add_color_stop_rgba(0, 1, .9, .7, .7); gg.add_color_stop_rgba(1, 1, .9, .7, 0)
        c.set_source(gg); c.arc(0, -420, 120, 0, 6.29); c.fill()
    elif kind == "bench":
        c.rectangle(-90, -70, 180, 16); c.set_source_rgb(.42, .42, .44); c.fill()
        c.rectangle(-90, -120, 180, 14); c.fill()
        for lx in (-80, 70): c.rectangle(lx, -70, 10, 70); c.fill()
        if seed % 3 == 0:     # someone sitting and watching
            draw(c, sit_floor(), -10, -60, scale=0.55, col=(0.66, 0.67, 0.7), face=emo("smile", t))
    elif kind == "stall":
        name = STALL_NAMES[seed % len(STALL_NAMES)]
        c.rectangle(-110, -190, 220, 190); c.set_source_rgb(.24, .24, .26); c.fill()
        for i in range(9):
            c.rectangle(-125 + i * 28, -235, 28, 45); c.set_source_rgb(*((.85, .85, .88) if i % 2 else (.35, .35, .38))); c.fill()
        gg = cairo.RadialGradient(0, -140, 0, 0, -140, 220); gg.add_color_stop_rgba(0, 1, .85, .55, .3); gg.add_color_stop_rgba(1, 1, .85, .55, 0)
        c.set_source(gg); c.arc(0, -140, 220, 0, 6.29); c.fill()
        c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(34)
        e = c.text_extents(name); c.move_to(-e[2] / 2 - e[0], -250); c.set_source_rgb(1, .86, .55); c.show_text(name)
        draw(c, walk(0, amp=0), 0, -20, scale=0.5, col=(0.6, 0.61, 0.64), face=emo("smile", t))
    elif kind == "people":    # small crowd cheering on the runners
        for j, dx in enumerate((-70, 0, 70)):
            up = (seed + j) % 2 == 0
            a = 30 * math.sin(t * 6 + seed + j)
            arms = (lambda sh, a=a: dict(elb0=(sh[0] + 20, sh[1] - 40), hand0=(sh[0] + 30, sh[1] - 120 + a * 0.3),
                                         elb1=(sh[0] - 20, sh[1] - 40), hand1=(sh[0] - 30, sh[1] - 120 - a * 0.3))) if up else None
            draw(c, walk(0, amp=0, arms=arms), dx, 0, scale=0.55 + 0.05 * j, mirror=lat > 2, col=(0.62 + 0.04 * j, 0.63 + 0.04 * j, 0.66 + 0.04 * j),
                 face=emo("joy" if up else "smile", t))
    c.restore()


def back_runner(c, x, g, sc, t, state, col, hero, k):
    """Runner seen from behind, heading into the picture towards the finish line (3/4 camera)."""
    c.save(); c.translate(x, g); c.scale(sc, sc)
    ph = t * 2 * math.pi * 1.6 + k
    shade = tuple(v * 0.8 for v in col)
    rg = cairo.RadialGradient(0, 4, 0, 0, 4, 70)           # contact shadow
    rg.add_color_stop_rgba(0, 0, 0, 0, .35); rg.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.save(); c.scale(1, 0.25); c.set_source(rg); c.arc(0, 16, 70, 0, 6.29); c.fill(); c.restore()
    if state == "sit":
        hip, sh, head = (0, -70), (-4, -220), (-6, -292)
        _cap(c, [(-28, -60), (-60, -10)], 30, shade); _cap(c, [(28, -60), (60, -10)], 30, shade)
        arms = [[(-30, -200), (-52, -120), (-40, -70)], [(30, -200), (52, -120), (40, -70)]]
    elif state == "tired":       # bent over, hands on knees
        hip, sh, head = (0, -170), (0, -250), (0, -300)
        _cap(c, [(-24, -170), (-34, -90), (-30, 0)], 30, shade); _cap(c, [(24, -170), (34, -90), (30, 0)], 30, col)
        arms = [[(-30, -240), (-48, -160), (-36, -100)], [(30, -240), (48, -160), (36, -100)]]
    elif state in ("phone", "stand"):
        b = 4 * math.sin(t * 2)
        hip, sh, head = (0, -175), (0, -330 + b), (0 if state == "stand" else 8, -405 + b + (12 if state == "phone" else 0))
        _cap(c, [(-22, -175), (-26, -90), (-26, 0)], 30, shade); _cap(c, [(22, -175), (26, -90), (26, 0)], 30, col)
        if state == "stand":   # arms up at the finish
            arms = [[(-30, -320), (-70, -400), (-80, -470)], [(30, -320), (70, -400), (80, -470)]]
        else:                  # elbows bent, looking down at the phone
            arms = [[(-30, -320), (-46, -250), (-14, -270)], [(30, -320), (46, -250), (14, -270)]]
    else:                        # running away from the camera
        s1 = math.sin(ph); bob = -abs(s1) * 14
        hip, sh, head = (0, -175 + bob), (2 * s1, -330 + bob), (3 * s1, -405 + bob * 0.8)
        for side, sgn in ((-1, 1), (1, -1)):
            lift = max(0, sgn * s1)              # this foot is in the air (bent, shorter, higher)
            knee = (side * 24, -95 - 45 * lift + bob * 0.5)
            foot = (side * 22, -10 - 70 * lift)
            _cap(c, [(side * 22, -175 + bob), knee, foot], 30, col if side > 0 else shade)
        sw = 40 * s1
        arms = [[(-30, -320 + bob), (-48, -255 + bob + sw * 0.5), (-36, -205 + bob + sw)],
                [(30, -320 + bob), (48, -255 + bob - sw * 0.5), (36, -205 + bob - sw)]]
    _cap(c, [hip, sh], 54, col)
    if hero:   # Sam's orange vest, seen from the back
        _cap(c, [(sh[0] + (hip[0] - sh[0]) * 0.5, sh[1] + (hip[1] - sh[1]) * 0.5), (sh[0], sh[1] + 6)], 62, (1.0, 0.48, 0.10))
        c.move_to(sh[0] - 22, sh[1] + 40); c.line_to(sh[0] + 22, sh[1] + 40)
        c.set_source_rgb(0.72, 0.34, 0.07); c.set_line_width(3.5); c.stroke()
    for arm in arms:
        _cap(c, arm, 26, col)
    hx, hy = head
    c.arc(hx, hy, 44.5, 0, 6.29); c.set_source_rgb(0, 0, 0); c.fill()
    hg = cairo.RadialGradient(hx - 14, hy - 16, 4, hx, hy, 42)
    hg.add_color_stop_rgb(0, *(min(1, v * 1.08 + 0.05) for v in col)); hg.add_color_stop_rgb(1, *(v * 0.78 for v in col))
    c.arc(hx, hy, 40, 0, 6.29); c.set_source(hg); c.fill()
    c.restore()
    return (x + head[0] * sc, g + head[1] * sc)


def render_persp_frame(c, cfg, chars, tracks, stops, i, t, T):
    g = cairo.LinearGradient(0, 0, 0, FH)
    g.add_color_stop_rgb(0, .03, .03, .035); g.add_color_stop_rgb(1, .06, .06, .065); c.set_source(g); c.paint()
    lg = cairo.RadialGradient(VP[0], VP[1] + 120, 0, VP[0], VP[1] + 120, 700)
    lg.add_color_stop_rgba(0, 1, .9, .7, .16); lg.add_color_stop_rgba(1, 1, .9, .7, 0); c.set_source(lg); c.paint()
    dep = lambda x: clamp((x - X0) / (XEND - X0)) * DEPTH
    wi = next(k for k, ch in enumerate(chars) if ch["role"] == "winner")
    cam = min(dep(tracks[wi][i]), DEPTH) - 1.9     # follow the leader, stop at the finish
    persp_track(c, cam)
    items = []
    for li, (ch, xs) in enumerate(zip(chars, tracks)):
        role = ch["role"]; x = xs[i]; stop = stops[role]
        items.append((dep(x) - cam, li, ch, role, x, stop))
        if role == "comfort":
            items.append((dep(X0 + 58 * (stop - 0.6) + 60) - cam + 0.3, li, None, "stand", 0, 0))
    for z, kind, lat, sd in side_items(cam):
        items.append((z, -1, kind, "side", lat, sd))
    labs = []
    for z, li, ch, role, x, stop in sorted(items, key=lambda it: -it[0]):
        if role == "side":
            draw_side(c, ch, x, z, stop, t)
            continue
        if z < 1.3:             # fell behind the camera
            continue
        lat = li + 0.5
        if role == "stand":
            sx, sy = proj(lat + 0.95, z)
            c.save(); c.translate(sx, sy); c.scale(2.2 / z, 2.2 / z); comfort_stand(c, 0, 0); c.restore()
            continue
        sx, sy = proj(lat, z)
        state = "run"
        if role == "sprinter" and t > stop + 0.8: state = "tired" if t < stop + 4 else "sit"
        if role == "distracted" and t > stop: state = "phone"
        if role == "comfort" and t > stop + 0.3: state = "sit"
        if role == "winner" and x >= XEND - 5: state = "stand"
        hd = back_runner(c, sx, sy, 1.9 / z, t + li * 0.37, state, HERO if role == "winner" else GREY, role == "winner", li)
        labs.append((hd[0], hd[1] - 70 / z, ch["name"].title(), hexrgb(ch["label"]), 1.0, max(22, min(54, int(96 / z)))))
    for x, y, txt, col, a, sz in labs:
        label(c, x, y, txt, col, a, sz)


def draw_texts(c, cfg, t, T):
    ha = smooth(t / .4) * (1 - smooth((t - 2.6) / .3))
    if ha > 0: text_block(c, cfg["hook"], 230, 68, ha, [hexrgb(x) for x in cfg["hook_colors"]])
    for m in cfg.get("mid", []):
        ma = smooth((t - m["t"]) / .3) * (1 - smooth((t - m["t"] - m.get("dur", 3.0)) / .4))
        if ma > 0: text_block(c, m["lines"], 230, 62, ma, [hexrgb(x) for x in m["colors"]])
    ea = smooth((t - (T - 3.8)) / .6)
    if ea > 0: text_block(c, cfg["ending"], 200, 56, ea, [hexrgb(x) for x in cfg["ending_colors"]])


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
        if cfg.get("view") == "persp":
            render_persp_frame(c, cfg, chars, tracks, stops, i, t, T)
            draw_texts(c, cfg, t, T)
            s.flush()
            if stills: cv2.imwrite(os.path.join(out, f"still_{t:05.2f}.jpg"), frame[:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 88])
            else: ff.stdin.write(frame.tobytes())
            continue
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
        draw_texts(c, cfg, t, T)
        s.flush()
        if stills: cv2.imwrite(os.path.join(out, f"still_{t:05.2f}.jpg"), frame[:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 88])
        else: ff.stdin.write(frame.tobytes())
    if ff:
        ff.stdin.close(); ff.wait(); os.replace(os.path.join(out, "video_tmp.mp4"), os.path.join(out, "video.mp4"))


if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1]))
    st = [float(v) for v in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
    render(cfg, sys.argv[2], st)
