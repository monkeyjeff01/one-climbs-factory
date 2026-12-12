"""Scene 'The Ladder': two vertical ladders. The loser climbs fast while 'the music' plays,
the music stops, he slows, hangs on, lets go and falls. The winner climbs rung by rung to the top.
Usage: python3 ladder.py episode.json out_dir [--stills t1,t2]
"""
import json, math, os, subprocess, sys
import numpy as np, cv2, cairocffi as cairo
from stairs import draw_figure, label, text_block, hexrgb, clamp, smooth, lerp, ik

FW, FH, FPS = 1080, 1920, 30
SC = 0.85
RUNG = 84                 # px between rungs (screen scale)
NR = 40                   # rungs to the top
BASE_Y = 0                # world y of rung 0 (world y grows downward, top is negative)
LADDERS = {0: 700, 1: 300}   # ladder x for winner (0) and loser (1)


def rung_y(k): return BASE_Y - k * RUNG


def climber(lx, h, t, lean=0.0):
    """Points of a figure climbing ladder at x=lx with progress h (rungs). Screen-scale coords around world."""
    k = math.floor(h); f = h - k
    # feet: one planted on rung k, the other moving from k-1 to k+1 (alternating)
    plant = (lx - 6, rung_y(k))
    mv = (lx - 6 - math.sin(math.pi * f) * 18, lerp(rung_y(k - 1), rung_y(k + 1), smooth(f)))
    feet = [plant, mv] if k % 2 == 0 else [mv, plant]
    hip_y = lerp(rung_y(k), rung_y(k + 1), smooth(f)) - 100 * SC
    hip = (lx - 52 * SC, hip_y)
    sh = (lx - 40 * SC + lean * 30, hip_y - 92 * SC)
    head = (sh[0] + 10 * SC, sh[1] - 52 * SC)
    # hands: on rungs above the shoulders, alternating with the opposite foot
    hk = k + 4
    hplant = (lx - 4, rung_y(hk))
    hmv = (lx - 4 - math.sin(math.pi * f) * 16, lerp(rung_y(hk - 1), rung_y(hk + 1), smooth(f)))
    hands = [hmv, hplant] if k % 2 == 0 else [hplant, hmv]
    P = {'hip': hip, 'sh': sh, 'head': head}
    for i, ft in enumerate(feet):
        a = ik(hip, ft, 54 * SC, 54 * SC, 1)[0]; b = ik(hip, ft, 54 * SC, 54 * SC, -1)[0]
        P[f'knee{i}'], P[f'foot{i}'] = (a if a[0] > b[0] else b), ft      # knees toward the ladder
    for i, hd in enumerate(hands):
        a = ik(sh, hd, 50 * SC, 46 * SC, 1)[0]; b = ik(sh, hd, 50 * SC, 46 * SC, -1)[0]
        P[f'elb{i}'], P[f'hand{i}'] = (a if a[0] < b[0] else b), hd        # elbows away from it
    return P


def unscale(P, ax, ay):
    """draw_figure uses unscaled line widths; draw inside a scaled context instead."""
    return {k: (ax + (v[0] - ax) / SC, ay + (v[1] - ay) / SC) for k, v in P.items()}


def draw_ladder(c, lx, cam):
    top = rung_y(NR)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for rx in (lx - 2, lx + 44):
        c.move_to(rx, top - cam); c.line_to(rx, BASE_Y + 400 - cam)
        c.set_source_rgb(.06, .06, .07); c.set_line_width(14); c.stroke_preserve()
        c.set_source_rgb(.55, .56, .58); c.set_line_width(8); c.stroke()
    for k in range(-6, NR + 1):
        y = rung_y(k) - cam
        if -50 < y < FH + 50:
            c.move_to(lx - 2, y); c.line_to(lx + 44, y)
            c.set_source_rgb(.06, .06, .07); c.set_line_width(10); c.stroke_preserve()
            c.set_source_rgb(.75, .76, .78); c.set_line_width(5); c.stroke()


def render(cfg, out, stills=None):
    os.makedirs(out, exist_ok=True)
    T = cfg["duration"]; n = int(T * FPS)
    cut = cfg.get("music_cut", [6.5, 8.2])[0]
    t_let = cfg.get("let_go", 10.6)
    v_win = NR / (T - 5.2)
    wl, ll = hexrgb(cfg.get("winner_label", "#ffffff")), hexrgb(cfg["loser_label"])
    # tracks
    hw, hl, hs_w, hs_l = 0.0, 0.0, [], []
    for i in range(n):
        t = i / FPS
        if t > 0.5: hw = min(hw + v_win / FPS, NR + 0.0)
        vl = 0.0
        if t > 0.5:
            vl = 3.1 if t < cut else 3.1 * clamp(1 - (t - cut) / 1.6) ** 1.5
        hl += vl / FPS; hs_w.append(hw); hs_l.append(hl)
    hang = hs_l[int(t_let * FPS)]
    # camera (world y of screen centre), smoothed
    cams, cur = [], None
    for i in range(n):
        t = i / FPS
        yw, yl = rung_y(hs_w[i]), rung_y(hs_l[i])
        wgt = 1 - smooth((t - t_let) / 2.0)
        tgt = lerp(yw, (yw + yl) / 2, wgt) - 80
        if t > T - 4.5: tgt = lerp(tgt, rung_y(NR) + 260, smooth((t - (T - 4.5)) / 1.5))
        cur = tgt if cur is None else lerp(cur, tgt, .07)
        cams.append(cur)
    frames = set(range(n)) if not stills else {int(s * FPS) for s in stills}
    ff = None
    if not stills:
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{FW}x{FH}",
                               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                               "-pix_fmt", "yuv420p", os.path.join(out, "video_tmp.mp4")], stdin=subprocess.PIPE)
    for i in range(n):
        if i not in frames: continue
        t = i / FPS; cam = cams[i] - FH / 2
        frame = np.zeros((FH, FW, 4), np.uint8)
        s = cairo.ImageSurface.create_for_data(memoryview(frame.reshape(-1)), cairo.FORMAT_ARGB32, FW, FH, FW * 4)
        c = cairo.Context(s)
        g = cairo.LinearGradient(0, 0, 0, FH)
        g.add_color_stop_rgb(0, .10, .10, .12); g.add_color_stop_rgb(1, .03, .03, .035); c.set_source(g); c.paint()
        c.set_source_rgba(1, 1, 1, .03); c.set_line_width(2)
        off = (-cam) % 90
        for y in range(int(off) - 90, FH, 90): c.move_to(0, y); c.line_to(FW, y); c.stroke()
        # top platform + light
        ty = rung_y(NR) - cam
        gg = cairo.RadialGradient(FW / 2, ty - 140, 0, FW / 2, ty - 140, 520)
        gg.add_color_stop_rgba(0, 1, .97, .88, .45); gg.add_color_stop_rgba(1, 1, .9, .7, 0)
        c.set_source(gg); c.paint()
        c.rectangle(150, ty, 780, 40); c.set_source_rgb(.5, .5, .52); c.fill()
        c.move_to(150, ty); c.line_to(930, ty); c.set_source_rgb(1, .96, .88); c.set_line_width(5); c.stroke()
        c.rectangle(FW / 2 - 45, ty - 200, 90, 200); c.set_source_rgb(1, .98, .93); c.fill()
        # ground
        gy = BASE_Y + 60 - cam
        if gy < FH: c.rectangle(0, gy, FW, FH - gy); c.set_source_rgb(.18, .18, .19); c.fill()
        for k, txt in ((0, "DAY 1"), (10, "DAY 90"), (20, "DAY 180"), (30, "DAY 270"), (NR, "DAY 365")):
            y = rung_y(k) - cam
            if -40 < y < FH + 40:
                c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(24)
                c.move_to(LADDERS[0] + 52, y + 8); c.set_source_rgba(.95, .82, .55, .85); c.show_text(txt)
        for lx in LADDERS.values(): draw_ladder(c, lx, cam)
        labs = []
        # loser
        lx = LADDERS[1]
        if t < t_let:
            h = hs_l[i]
            shake = math.sin(t * 40) * 4 * smooth((t - cut - 1.2) / 1.0)
            P = climber(lx, h, t)
            P = {k: (v[0] + shake, v[1] - cam) for k, v in P.items()}
            if t > cut + 1.4:   # one hand slips off
                P['hand1'] = (P['hand1'][0] - 30, P['hand1'][1] + 90); P['elb1'] = (P['elb1'][0] - 30, P['elb1'][1] + 40)
            a = 1.0
        else:
            ft = t - t_let
            P = climber(lx, hang, t)
            dy = 0.5 * 1500 * ft * ft; rot = -ft * 1.6
            cx, cy = P['hip']
            P = {k: (cx + (v[0] - cx) * math.cos(rot) - (v[1] - cy) * math.sin(rot) - ft * 40,
                     cy + dy - cam + (v[0] - cx) * math.sin(rot) + (v[1] - cy) * math.cos(rot)) for k, v in P.items()}
            a = 1 - smooth(ft / 1.6)
        hurt = smooth((t - cut) / 2.5)
        if a > 0.01:
            hx, hy = P['hip']; c.save(); c.translate(hx, hy); c.scale(SC, SC); c.translate(-hx, -hy)
            draw_figure(c, unscale(P, hx, hy), None, (.96, .96, .95), 0, {'brow': 3 + 5 * hurt, 'mouth': 4 * hurt, 'sweat': hurt}, 0, [], a)
            c.restore()
            labs.append((P['head'][0], P['head'][1] - 40, f"2. {cfg['loser']}", ll, a))
            # music notes while the music plays
            if t < cut:
                for j in range(3):
                    ph = (t * 1.3 + j / 3) % 1
                    nx, ny = P['head'][0] + 30 + ph * 60, P['head'][1] - 20 - ph * 120
                    c.select_font_face("DejaVu Sans"); c.set_font_size(46)
                    c.move_to(nx, ny); c.set_source_rgba(*ll, 1 - ph); c.show_text("♪")
        # winner
        lx = LADDERS[0]; h = hs_w[i]
        if h >= NR - 0.01:  # step onto the platform and walk to the door
            P = climber(lx, NR - 4, t)
            k = smooth((t - (0.5 + NR / v_win)) / 1.2)
            P = {kk: (v[0] - k * 160, v[1] - 4 * RUNG * (1 - 0) - cam) for kk, v in P.items()}
        else:
            P = climber(lx, h, t); P = {k: (v[0], v[1] - cam) for k, v in P.items()}
        hx, hy = P['hip']; c.save(); c.translate(hx, hy); c.scale(SC, SC); c.translate(-hx, -hy)
        draw_figure(c, unscale(P, hx, hy), None, (.96, .96, .95), 0, {'brow': 3, 'mouth': 0}, 0, [], 1.0)
        c.restore()
        labs.append((P['head'][0], P['head'][1] - 40, f"1. {cfg['winner']}", wl, 1.0))
        for x, y, txt, col, al in labs: label(c, x, y, txt, col, al, 36)
        ha = smooth(t / .4) * (1 - smooth((t - 2.2) / .3))
        if ha > 0: text_block(c, cfg["hook"], 260, 70, ha, [hexrgb(x) for x in cfg["hook_colors"]])
        for m in cfg.get("mid", []):
            ma = smooth((t - m["t"]) / .3) * (1 - smooth((t - m["t"] - m.get("dur", 3.4)) / .4))
            if ma > 0: text_block(c, m["lines"], 260, 62, ma, [hexrgb(x) for x in m["colors"]])
        ea = smooth((t - (T - 3.6)) / .6)
        if ea > 0: text_block(c, cfg["ending"], 260, 60, ea, [hexrgb(x) for x in cfg["ending_colors"]])
        s.flush()
        if stills: cv2.imwrite(os.path.join(out, f"still_{t:05.2f}.jpg"), frame[:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 88])
        else: ff.stdin.write(frame.tobytes())
    if ff:
        ff.stdin.close(); ff.wait(); os.replace(os.path.join(out, "video_tmp.mp4"), os.path.join(out, "video.mp4"))


if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1]))
    st = [float(v) for v in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
    render(cfg, sys.argv[2], st)
