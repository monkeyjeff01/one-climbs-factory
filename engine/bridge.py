"""Scene 'The Bridge': the long safe path (winner) vs the rope shortcut that snaps (loser).
Usage: python3 bridge.py episode.json out_dir [--stills t1,t2]
episode.json: {"duration":26, "winner":"PATIENCE", "loser":"SHORTCUTS", "loser_label":"#ff9f43",
               "hook":[...], "mid":[{"t":..,"lines":[..],"colors":[..]}], "ending":[..], "ending_colors":[..]}
"""
import json, math, os, subprocess, sys
import numpy as np, cv2, cairocffi as cairo
from stairs import draw_figure, label, text_block, hexrgb, clamp, smooth, lerp, ik

FW, FH, FPS = 1080, 1920, 30
SC = 0.62                       # character scale
CLIFF_Y, VALLEY_Y = 980, 1500
L_EDGE, R_EDGE = 250, 830       # chasm edges
GOAL_X = 985

# winner path: left cliff -> stairs down -> valley -> stairs up -> right cliff -> goal
N_STEPS = 9
def build_path():
    pts = [(40, CLIFF_Y), (L_EDGE - 10, CLIFF_Y)]
    sw, sh = 22, (VALLEY_Y - CLIFF_Y) / N_STEPS
    x, y = L_EDGE - 10, CLIFF_Y
    for _ in range(N_STEPS):
        y += sh; pts.append((x, y)); x += sw; pts.append((x, y))
    pts.append((R_EDGE - N_STEPS * sw + 10, VALLEY_Y))
    x, y = R_EDGE - N_STEPS * sw + 10, VALLEY_Y
    for _ in range(N_STEPS):
        y -= sh; pts.append((x, y)); x += sw; pts.append((x, y))
    pts.append((GOAL_X, CLIFF_Y))
    return pts
PATH = build_path()
SEG = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(PATH, PATH[1:])]
TOTAL = sum(SEG)

def at(d):
    d = clamp(d, 0, TOTAL)
    for (a, b), L in zip(zip(PATH, PATH[1:]), SEG):
        if d <= L: f = d / L if L else 0; return (lerp(a[0], b[0], f), lerp(a[1], b[1], f))
        d -= L
    return PATH[-1]

def ground_y(x, y_hint):
    """height of the walkable surface under x on the winner path (for planted feet)."""
    best = None
    for (a, b) in zip(PATH, PATH[1:]):
        if a[1] == b[1] and min(a[0], b[0]) - 1 <= x <= max(a[0], b[0]) + 1:
            if best is None or abs(a[1] - y_hint) < abs(best - y_hint): best = a[1]
    return best if best is not None else y_hint

def rope_y(x, sag=70):
    u = (x - L_EDGE) / (R_EDGE - L_EDGE)
    return CLIFF_Y + sag * 4 * u * (1 - u)

def pose_on(points_fn, d, stride, lift, lean, swing, t_walk):
    """Generic biped walking along a 1D course. points_fn(d)->(x, ground_y)."""
    k = math.floor(d / stride); f = d / stride - k
    plant = points_fn(k * stride)
    a, b = points_fn((k - 1) * stride), points_fn((k + 1) * stride)
    mv = (lerp(a[0], b[0], smooth(f)), lerp(a[1], b[1], smooth(f)) - math.sin(math.pi * f) * lift)
    feet = [plant, mv] if k % 2 == 0 else [mv, plant]
    mid = points_fn(d)
    hip = (mid[0] + 6 / SC, min(plant[1], mv[1] + math.sin(math.pi * f) * lift) - 96)
    return feet, hip, k + f

def figure_points(feet, hip, phase, lean, swing):
    P = {}
    for i, ft in enumerate(feet):
        k1 = ik(hip, ft, 54, 54, -1)[0]; k2 = ik(hip, ft, 54, 54, 1)[0]
        P[f'knee{i}'], P[f'foot{i}'] = (k2 if k2[0] > k1[0] else k1), ft
    sh = (hip[0] + math.sin(lean) * 92, hip[1] - math.cos(lean) * 92)
    head = (sh[0] + math.sin(lean) * 52, sh[1] - math.cos(lean) * 52)
    P['hip'], P['sh'], P['head'] = hip, sh, head
    for i, sg in ((0, 1), (1, -1)):
        a = lean + sg * math.sin(phase * math.pi) * swing
        elb = (sh[0] + math.sin(a) * 50, sh[1] + math.cos(a) * 50)
        hand = (elb[0] + math.sin(a + .6) * 46, elb[1] + math.cos(a + .6) * 46)
        P[f'elb{i}'], P[f'hand{i}'] = elb, hand
    return P

def scaled(P, ax, ay):
    return {k: (ax + (v[0] - ax) * SC, ay + (v[1] - ay) * SC) for k, v in P.items()}

def draw_bg(c, t):
    g = cairo.LinearGradient(0, 0, 0, FH)
    g.add_color_stop_rgb(0, .09, .09, .11); g.add_color_stop_rgb(1, .02, .02, .03); c.set_source(g); c.paint()
    c.set_source_rgba(1, 1, 1, .03); c.set_line_width(2)
    for x in range(0, FW, 70): c.move_to(x, 0); c.line_to(x, FH); c.stroke()
    # goal glow
    gg = cairo.RadialGradient(GOAL_X, CLIFF_Y - 120, 0, GOAL_X, CLIFF_Y - 120, 300)
    gg.add_color_stop_rgba(0, 1, .97, .88, .5); gg.add_color_stop_rgba(1, 1, .9, .7, 0)
    c.set_source(gg); c.arc(GOAL_X, CLIFF_Y - 120, 300, 0, 2 * math.pi); c.fill()
    c.rectangle(GOAL_X - 40, CLIFF_Y - 190, 80, 190); c.set_source_rgb(1, .98, .92); c.fill()
    # rock masses
    def rock(poly, top):
        c.move_to(*poly[0]); [c.line_to(*p) for p in poly[1:]]; c.close_path()
        gr = cairo.LinearGradient(0, top, 0, top + 700)
        gr.add_color_stop_rgb(0, .46, .46, .48); gr.add_color_stop_rgb(1, .12, .12, .13)
        c.set_source(gr); c.fill_preserve(); c.set_source_rgba(0, 0, 0, .5); c.set_line_width(3); c.stroke()
    left = [(0, CLIFF_Y)] + [p for p in PATH[1:2 + 2 * N_STEPS]] + [(PATH[1 + 2 * N_STEPS][0], FH), (0, FH)]
    rock(left, CLIFF_Y)
    i0 = 2 + 2 * N_STEPS
    right = [PATH[i0]] + PATH[i0 + 1:] + [(FW, CLIFF_Y), (FW, FH), (PATH[i0][0], FH)]
    rock(right, CLIFF_Y)
    c.rectangle(PATH[1 + 2 * N_STEPS][0] - 2, VALLEY_Y, PATH[i0][0] - PATH[1 + 2 * N_STEPS][0] + 4, FH - VALLEY_Y)
    c.set_source_rgb(.2, .2, .21); c.fill()
    # glowing edges on every flat tread of the long path
    for a, b in zip(PATH, PATH[1:]):
        if a[1] == b[1]:
            c.move_to(a[0], a[1]); c.line_to(b[0], b[1]); c.set_source_rgba(1, .95, .85, .9); c.set_line_width(4); c.stroke()
    # day markers along the long path
    for d, txt in ((0.05, "DAY 1"), (0.3, "DAY 90"), (0.5, "DAY 180"), (0.72, "DAY 270"), (0.93, "DAY 365")):
        x, y = at(TOTAL * d)
        c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(22)
        c.move_to(x - 30, y + 34); c.set_source_rgba(.95, .82, .55, .85); c.show_text(txt)

def draw_rope(c, t, snap_t, snap_x, crack_x):
    w = smooth((t - snap_t) / 1.2) if t > snap_t else 0
    def half(x0, x1, pivot, sign):
        ang = sign * w * 1.45
        c.save(); c.translate(pivot, CLIFF_Y); c.rotate(ang); c.translate(-pivot, -CLIFF_Y)
        for xx in range(int(min(x0, x1)), int(max(x0, x1)), 26):
            yy = rope_y(xx + 11)
            broken = xx > crack_x - 10 and xx < snap_x + 200 and t > 0
            c.rectangle(xx, yy - 4, 18, 9); c.set_source_rgb(*((.32, .22, .14) if broken else (.55, .40, .26))); c.fill()
        c.set_source_rgb(.7, .6, .45); c.set_line_width(3)
        for off in (-34, 0):
            c.move_to(x0, rope_y(x0) + off)
            for xx in np.linspace(x0, x1, 20): c.line_to(xx, rope_y(xx) + off)
            c.stroke()
        c.restore()
    if t < snap_t:
        half(L_EDGE, R_EDGE, L_EDGE, 1)
    else:
        half(L_EDGE, snap_x, L_EDGE, 1)
        half(snap_x, R_EDGE, R_EDGE, -1)

def render(cfg, out, stills=None):
    os.makedirs(out, exist_ok=True)
    T = cfg["duration"]; n = int(T * FPS)
    v_win = TOTAL / (T - 5.0)
    snap_t = cfg.get("snap_t", 5.2)
    snap_x = (L_EDGE + R_EDGE) / 2 + 20
    v_short = (snap_x - (L_EDGE - 60)) / (snap_t - 0.6)
    wl, ll = hexrgb(cfg.get("winner_label", "#ffffff")), hexrgb(cfg["loser_label"])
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
        draw_bg(c, t)
        # loser on the rope (world units = screen px; walker works in unscaled units around an anchor)
        xs = min(L_EDGE - 60 + v_short * max(0, t - 0.6), snap_x)
        crack_x = xs
        draw_rope(c, t, snap_t, snap_x, crack_x)
        def rope_pt(d, x0=L_EDGE - 60):
            x = x0 + d * SC
            return (x, rope_y(x) if L_EDGE <= x <= R_EDGE else CLIFF_Y)
        # winner on the long path
        dw = max(0.0, (t - 0.6) * v_win)
        def path_pt(d):
            x, y = at(d * SC); return (x, ground_y(x, y))
        labs = []
        for who in ("loser", "winner"):
            if who == "winner":
                d = dw / SC; feet, hip, ph = pose_on(path_pt, d, 60, 18, .1, .5, t)
                P = figure_points([(f[0], f[1]) for f in feet], hip, ph, .1, .5)
                ax, ay = at(dw); ay = ground_y(ax, ay)
                P = {k: (ax + (v[0] - ax) * SC, ay + (v[1] - ay) * SC) for k, v in P.items()}
                draw_figure(c, P, None, (.96, .96, .95), 0, {'brow': 3, 'mouth': 0}, 0, [], 1.0)
                labs.append((P['head'][0], P['head'][1] - 45, f"1. {cfg['winner']}", wl, 1.0))
            else:
                d = (xs - (L_EDGE - 60)) / SC
                feet, hip, ph = pose_on(lambda dd: rope_pt(dd), d, 70, 22, .35, .9, t)
                P = figure_points(feet, hip, ph, .35, .9)
                ax, ay = rope_pt(d)
                P = {k: (ax + (v[0] - ax) * SC, ay + (v[1] - ay) * SC) for k, v in P.items()}
                a = 1.0
                if t > snap_t:  # fall into the chasm, spinning, fading
                    ft = t - snap_t
                    dy = 0.5 * 1400 * ft * ft; rot = ft * 2.4
                    cx, cy = P['hip']
                    P = {k: (cx + (v[0] - cx) * math.cos(rot) - (v[1] - cy) * math.sin(rot),
                             cy + dy + (v[0] - cx) * math.sin(rot) + (v[1] - cy) * math.cos(rot)) for k, v in P.items()}
                    a = 1 - smooth(ft / 1.4)
                if a > 0.01:
                    draw_figure(c, P, None, (.96, .96, .95), 0, {'brow': 6, 'mouth': 2}, 0, [], a)
                    labs.append((P['head'][0], P['head'][1] - 45, f"2. {cfg['loser']}", ll, a))
        for x, y, txt, col, a in labs: label(c, x, y, txt, col, a, 36)
        ha = smooth(t / .4) * (1 - smooth((t - 2.1) / .3))
        if ha > 0: text_block(c, cfg["hook"], 300, 70, ha, [hexrgb(x) for x in cfg["hook_colors"]])
        for m in cfg.get("mid", []):
            ma = smooth((t - m["t"]) / .4) * (1 - smooth((t - m["t"] - 3.4) / .4))
            if ma > 0: text_block(c, m["lines"], 300, 62, ma, [hexrgb(x) for x in m["colors"]])
        ea = smooth((t - (T - 3.6)) / .6)
        if ea > 0: text_block(c, cfg["ending"], 300, 60, ea, [hexrgb(x) for x in cfg["ending_colors"]])
        s.flush()
        if stills: cv2.imwrite(os.path.join(out, f"still_{t:05.2f}.jpg"), frame[:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 88])
        else: ff.stdin.write(frame.tobytes())
    if ff:
        ff.stdin.close(); ff.wait(); os.replace(os.path.join(out, "video_tmp.mp4"), os.path.join(out, "video.mp4"))

if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1]))
    st = [float(v) for v in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
    render(cfg, sys.argv[2], st)
