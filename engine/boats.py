"""Scene 'The Boats': 4 rowers in stacked lanes race to a lit island; a storm hits.
Roles: winner (steady), fader (fast start, gives up, drifts), complainer (stops to complain, drifts back),
breaker (rows frantically, snaps the oar, capsizes).
Usage: python3 boats.py episode.json out_dir [--stills t1,t2]
"""
import json, math, os, subprocess, sys
import numpy as np, cv2, cairocffi as cairo
from stairs import draw_figure, label, text_block, hexrgb, clamp, smooth, lerp

FW, FH, FPS = 1080, 1920, 30
SC = 0.6
LANES = [560, 860, 1160, 1460]          # water level of each lane (top to bottom)
X0, XEND = 120, 860


def track(role, T, storm):
    xs, x, n = [], X0, int(T * FPS)
    for i in range(n):
        t = i / FPS
        if t < 0.5: v = 0
        elif role == "winner": v = (XEND - X0) / (T - 5.0)
        elif role == "fader": v = 58 if t < 6 else (58 * clamp(1 - (t - 6) / 3) - 10 * smooth((t - 9) / 2))
        elif role == "complainer": v = 36 if t < storm else -16 * smooth((t - storm - 0.5) / 1.5)
        elif role == "breaker": v = 64 if t < storm + 2.5 else 0
        x += v / FPS; xs.append(x)
    return xs


def wave_y(x, t, amp, k=0.018, w=2.2, ph=0.0):
    return amp * math.sin(k * x - w * t + ph) + amp * 0.4 * math.sin(2.3 * k * x + 1.3 * w * t + ph)


def rower(c, bx, wy, t, phase, mode, alpha, tilt=0.0):
    """Boat + seated rower. mode: row / slump / complain / broken."""
    c.save(); c.translate(bx, wy); c.rotate(tilt)
    # hull
    c.move_to(-120, -38); c.line_to(120, -38); c.line_to(92, 6); c.line_to(-92, 6); c.close_path()
    c.set_source_rgba(.05, .05, .06, alpha); c.set_line_width(10); c.stroke_preserve()
    c.set_source_rgba(.55, .38, .24, alpha); c.fill()
    c.move_to(-110, -24); c.line_to(110, -24); c.set_source_rgba(.35, .23, .14, alpha); c.set_line_width(5); c.stroke()
    # figure (unscaled units inside a scaled context)
    c.save(); c.translate(-10, -44); c.scale(SC, SC)
    s = math.sin(phase * 2 * math.pi)
    lean = {"row": -0.15 + 0.35 * s, "slump": 0.55, "complain": -0.1, "broken": 0.2 + 0.3 * math.sin(t * 9)}[mode]
    hip = (0, 0)
    sh = (math.sin(lean) * 92, -math.cos(lean) * 92)
    head = (sh[0] + math.sin(lean) * 52, sh[1] - math.cos(lean) * 52)
    P = {'hip': hip, 'sh': sh, 'head': head,
         'knee0': (48, -40), 'foot0': (95, 4), 'knee1': (40, -36), 'foot1': (88, 6)}
    if mode == "row":
        handle = (sh[0] + 55 + 35 * math.cos(phase * 2 * math.pi), sh[1] + 52)
    elif mode == "slump":
        handle = (60, 30)
    elif mode == "complain":
        handle = (sh[0] + 30, sh[1] - 60 - 10 * math.sin(t * 6))   # arms up, complaining
    else:
        handle = (sh[0] + 50, sh[1] + 40 + 20 * math.sin(t * 12))
    for i, off in ((0, 0), (1, -8)):
        hx, hy = handle[0] + off, handle[1] + off * 0.5
        P[f'elb{i}'] = ((sh[0] + hx) / 2 - 10, (sh[1] + hy) / 2 + 18 if mode != "complain" else (sh[1] + hy) / 2)
        P[f'hand{i}'] = (hx, hy)
    draw_figure(c, P, None, (.96, .96, .95), 0, {'brow': 3 if mode == "row" else -3, 'mouth': 0 if mode == "row" else 4,
                                                  'sweat': 1.0 if mode in ("broken", "slump") else 0}, 0, [], alpha)
    c.restore()
    # oar: from the hands, through the oarlock, into the water
    hand_w = (-10 + handle[0] * SC, -44 + handle[1] * SC)
    lock = (30, -40)
    if mode in ("row", "broken"):
        dx, dy = lock[0] - hand_w[0], lock[1] - hand_w[1]
        blade = (lock[0] + dx * 2.6, lock[1] + dy * 2.6 + 30)
        c.move_to(*hand_w); c.line_to(*blade)
        c.set_source_rgba(.05, .05, .06, alpha); c.set_line_width(11); c.stroke_preserve()
        c.set_source_rgba(.78, .62, .42, alpha); c.set_line_width(6); c.stroke()
    elif mode == "slump":
        c.move_to(-60, -30); c.line_to(140, 0); c.set_source_rgba(.78, .62, .42, alpha); c.set_line_width(6); c.stroke()
    c.restore()
    return (bx - 10 + math.sin(lean) * 140 * SC, wy - 44 - 150 * SC)


def bubble(c, x, y, txt, a):
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(34)
    e = c.text_extents(txt); w, h = e[2] + 40, 62
    bx, by = clamp(x - w / 2, 20, FW - w - 20), y - h
    c.new_sub_path(); r = 18
    c.arc(bx + w - r, by + r, r, -math.pi / 2, 0); c.arc(bx + w - r, by + h - r, r, 0, math.pi / 2)
    c.line_to(x + 18, by + h); c.line_to(x, by + h + 22); c.line_to(x - 6, by + h)
    c.arc(bx + r, by + h - r, r, math.pi / 2, math.pi); c.arc(bx + r, by + r, r, math.pi, 3 * math.pi / 2); c.close_path()
    c.set_source_rgba(1, 1, 1, a); c.fill_preserve(); c.set_source_rgba(0, 0, 0, a); c.set_line_width(4); c.stroke()
    c.move_to(bx + 20 - e[0], by + 43); c.set_source_rgba(.08, .08, .1, a); c.show_text(txt)


def render(cfg, out, stills=None):
    os.makedirs(out, exist_ok=True)
    T = cfg["duration"]; n = int(T * FPS); storm = cfg.get("storm", 7.6)
    chars = cfg["characters"]                      # 4 entries: name, role, label
    tracks = [track(ch["role"], T, storm) for ch in chars]
    brk = storm + 2.5
    rng = np.random.default_rng(3)
    drops = rng.uniform(0, 1, (220, 3))
    frames = set(range(n)) if not stills else {int(s * FPS) for s in stills}
    ff = None
    if not stills:
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{FW}x{FH}",
                               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                               "-pix_fmt", "yuv420p", os.path.join(out, "video_tmp.mp4")], stdin=subprocess.PIPE)
    for i in range(n):
        if i not in frames: continue
        t = i / FPS
        st = smooth((t - storm) / 1.5)
        frame = np.zeros((FH, FW, 4), np.uint8)
        s = cairo.ImageSurface.create_for_data(memoryview(frame.reshape(-1)), cairo.FORMAT_ARGB32, FW, FH, FW * 4)
        c = cairo.Context(s)
        g = cairo.LinearGradient(0, 0, 0, FH)
        g.add_color_stop_rgb(0, lerp(.10, .05, st), lerp(.11, .06, st), lerp(.14, .09, st))
        g.add_color_stop_rgb(1, .02, .03, .05); c.set_source(g); c.paint()
        # island + lighthouse glow on the right
        gg = cairo.RadialGradient(1000, 420, 0, 1000, 420, 520)
        gg.add_color_stop_rgba(0, 1, .96, .85, .5); gg.add_color_stop_rgba(1, 1, .9, .7, 0)
        c.set_source(gg); c.paint()
        c.move_to(905, FH); c.line_to(905, 470); c.line_to(960, 420); c.line_to(FW, 400); c.line_to(FW, FH); c.close_path()
        ig = cairo.LinearGradient(0, 400, 0, FH); ig.add_color_stop_rgb(0, .45, .45, .47); ig.add_color_stop_rgb(1, .12, .12, .13)
        c.set_source(ig); c.fill()
        c.rectangle(985, 270, 60, 150); c.set_source_rgb(1, .98, .92); c.fill()
        amp = lerp(7, 22, st)
        labs = []
        for li, (ch, xs) in enumerate(zip(chars, tracks)):
            wy0 = LANES[li]
            # water of this lane
            c.move_to(0, FH)
            for x in range(0, 910, 20): c.line_to(x, wy0 + wave_y(x, t, amp, ph=li))
            c.line_to(905, FH); c.close_path()
            wg = cairo.LinearGradient(0, wy0, 0, wy0 + 260)
            wg.add_color_stop_rgba(0, .16, .26, .36, .95); wg.add_color_stop_rgba(1, .04, .07, .1, .95)
            c.set_source(wg); c.fill()
            c.move_to(0, wy0 + wave_y(0, t, amp, ph=li))
            for x in range(0, 910, 20): c.line_to(x, wy0 + wave_y(x, t, amp, ph=li))
            c.set_source_rgba(.75, .85, .95, .7); c.set_line_width(3); c.stroke()
            # boat
            bx = xs[i]; role = ch["role"]
            wy = wy0 + wave_y(bx, t, amp, ph=li) - 6
            slope = math.atan(amp * 0.018 * math.cos(0.018 * bx - 2.2 * t + li))
            mode, alpha, tilt = "row", 1.0, slope * 0.6
            phase = (t * (1.6 if role in ("winner", "complainer") else 2.4)) % 1
            if role == "fader" and t > 7.5: mode = "slump"
            if role == "complainer" and t > storm + 0.3: mode = "complain"
            if role == "breaker" and t > brk:
                mode = "broken"; ft = t - brk
                tilt += smooth((ft - 0.6) / 1.2) * math.pi * 0.95
                wy += smooth((ft - 1.2) / 1.8) * 120
                alpha = 1 - smooth((ft - 1.6) / 1.4)
            if alpha > 0.02:
                hd = rower(c, bx, wy, t, phase, mode, alpha, tilt)
                labs.append((hd[0], hd[1] - 20, f"{li + 1}. {ch['name']}", hexrgb(ch["label"]), alpha))
            if role == "breaker" and brk < t < brk + 1.6:   # the snapped half of the oar flying off
                ft = t - brk
                c.save(); c.translate(bx + 120 + ft * 160, wy - 60 - ft * 140 + 0.5 * 900 * ft * ft); c.rotate(ft * 9)
                c.move_to(-50, 0); c.line_to(50, 0); c.set_source_rgb(.78, .62, .42); c.set_line_width(7); c.stroke(); c.restore()
            if role == "complainer":
                for (a0, a1, txt) in ch.get("bubbles", []):
                    ba = smooth((t - a0) / .25) * (1 - smooth((t - a1) / .25))
                    if ba > 0: bubble(c, bx + 10, wy - 205, txt, ba)
        for x, y, txt, col, a in labs: label(c, x, y, txt, col, a, 32)
        # rain + lightning
        if st > 0:
            c.set_source_rgba(.7, .8, .9, .35 * st); c.set_line_width(2)
            for d in drops:
                x = (d[0] * FW + t * 260) % FW; y = (d[1] * FH + t * 1500 * (0.7 + d[2] * .5)) % FH
                c.move_to(x, y); c.line_to(x - 9, y + 34); c.stroke()
            for lt in (storm, storm + 5.3):
                fl = math.exp(-((t - lt) / 0.08) ** 2)
                if fl > 0.02: c.set_source_rgba(1, 1, 1, .5 * fl); c.paint()
        ha = smooth(t / .4) * (1 - smooth((t - 2.6) / .3))
        if ha > 0: text_block(c, cfg["hook"], 230, 68, ha, [hexrgb(x) for x in cfg["hook_colors"]])
        for m in cfg.get("mid", []):
            ma = smooth((t - m["t"]) / .3) * (1 - smooth((t - m["t"] - m.get("dur", 3.0)) / .4))
            if ma > 0: text_block(c, m["lines"], 230, 62, ma, [hexrgb(x) for x in m["colors"]])
        ea = smooth((t - (T - 3.8)) / .6)
        if ea > 0: text_block(c, cfg["ending"], 200, 56, ea, [hexrgb(x) for x in cfg["ending_colors"]])
        s.flush()
        if stills: cv2.imwrite(os.path.join(out, f"still_{t:05.2f}.jpg"), frame[:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 88])
        else: ff.stdin.write(frame.tobytes())
    if ff:
        ff.stdin.close(); ff.wait(); os.replace(os.path.join(out, "video_tmp.mp4"), os.path.join(out, "video.mp4"))


if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1]))
    st = [float(v) for v in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
    render(cfg, sys.argv[2], st)
