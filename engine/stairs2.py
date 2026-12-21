"""Multi-character stair episode. Usage: python3 stairs2.py episode.json out_dir [--stills t1,t2]
Fates: win | burnout (bleeds, collapses) | quit (sits down) | phone (stops, stares at phone)
       | obsessed (sprints, falls again and again, crawls, gets up and keeps going, battered)
"""
import json, math, sys, os, subprocess
import numpy as np, cv2, cairocffi as cairo
from hands import emo
from stairs import (FW, FH, FPS, W, H, DEP, N, build_bg, proj, tread, walk_pose, ik, draw_figure,
                    label, text_block, hexrgb, clamp, smooth, lerp)

LANES = {1: [70], 2: [70, 235], 3: [45, 160, 275], 4: [35, 120, 205, 290]}

def fallw(ch, t):
    w = 0.0
    for tf in ch.get("falls", []):
        w = max(w, smooth((t - tf) / 0.45) * (1 - smooth((t - tf - 1.3) / 0.6)))
    if ch["fate"] == "relapse":
        w = max(w, smooth((t - ch["t_event"]) / 0.9))
    return w

def track(ch, T):
    n = int(T * FPS); s = 0.0; out = []
    v0, fate = ch["speed"], ch["fate"]
    te = ch.get("t_event", 99); tdec = ch.get("decel", 0.8)
    for i in range(n):
        t = i / FPS
        if t < 0.4: v = 0
        elif fate == "win": v = v0
        elif fate == "relapse":
            nf = sum(1 for tf in ch["falls"] if t > tf + 1.9)
            v = v0 * (0.82 ** nf) * (1 - fallw(ch, t)) * (1 - smooth((t - ch["t_event"]) / 0.5))
        elif fate == "obsessed":  # never stops: crawls through every fall
            v = v0 * (1 - 0.7 * fallw(ch, t))
        elif fate == "lag":
            v = v0 * (1 - 0.75 * smooth((t - 0.4) / ch.get("t_event", T)))
        elif fate == "burnout":
            v = v0 if t < ch["t_fast"] else v0 * clamp(1 - (t - ch["t_fast"]) / (te - ch["t_fast"])) ** 1.3
        else:
            v = v0 * (1 - smooth((t - te) / tdec))
        s = min(s + v / FPS, N + 4.2); out.append(s)
    return out

def to_screen(pt, lane, cam):
    sx, sy = proj(pt[0], pt[1], lane); cx, cy, z = cam
    return ((sx - cx) * z + FW / 2, (sy - cy) * z + FH / 2)

def points(s, lane, cam, lean, swing, mode, w):
    """mode: walk/collapse/sit/phone with blend weight w (0..1)."""
    sc = lambda p: to_screen(p, lane, cam)
    if s >= N:
        ytop = (N + 1) * H; ph = (s - N); f = ph % 1; k = int(ph)
        base = N * W + W * 0.5 + (s - N) * W * 1.1
        pl = (base - 30, ytop); mv = (base + lerp(-60, 60, smooth(f)), ytop + math.sin(math.pi * f) * 18)
        feet = [pl, mv] if k % 2 == 0 else [mv, pl]; hip = (base + 10, ytop + 96)
    else:
        feet, hip, f, k = walk_pose(max(s, 1e-4) + 1.0)
    ks = math.floor(s + 1.0)
    # standing still: both feet on the current tread
    if mode in ("sit", "phone") and w > 0:
        tx, ty = tread(ks - 1)
        stand = [(tx - 18, ty), (tx + 22, ty)]
        feet = [(lerp(a[0], b[0], min(1, w * 2)), lerp(a[1], b[1], min(1, w * 2))) for a, b in zip(feet, stand)]
        hip = (lerp(hip[0], tx, min(1, w * 2)), lerp(hip[1], ty + 100, min(1, w * 2)))
    tor_a = lean; head_a = lean
    if mode == "collapse":
        hip = (hip[0], hip[1] - w * 62); tor_a = lean + w * 0.9; head_a = lean + w * 1.2
    if mode == "sit":
        tx, ty = tread(ks - 1)
        hip = (lerp(hip[0], tx - 20, w), lerp(hip[1], ty + 28, w))
        feet = [(lerp(feet[0][0], tx + 55, w), lerp(feet[0][1], ty, w)), (lerp(feet[1][0], tx + 75, w), lerp(feet[1][1], ty, w))]
        tor_a = lerp(lean, 0.38, w); head_a = lerp(lean, 1.0, w)
    if mode == "phone":
        tor_a = lerp(lean, 0.22, w); head_a = lerp(lean, 0.75, w)
    sh = (hip[0] + math.sin(tor_a) * 92, hip[1] + math.cos(tor_a) * 92)
    head = (sh[0] + math.sin(head_a) * 52, sh[1] + math.cos(head_a) * 52)
    P = {}
    for idx, ft in enumerate(feet):
        k1, _ = ik(hip, ft, 54, 54, -1); k2, _ = ik(hip, ft, 54, 54, 1)
        knee = k2 if k2[0] > k1[0] else k1
        if mode == "collapse" and w > 0:
            knee = (lerp(knee[0], hip[0] + 40, w), lerp(knee[1], hip[1] - 50, w))
            ft = (lerp(ft[0], hip[0] - 40, w), lerp(ft[1], hip[1] - 70, w))
        if mode == "sit" and w > 0:
            knee = (lerp(knee[0], hip[0] + 45 + idx * 10, w), lerp(knee[1], hip[1] + 40, w))
        P['knee%d' % idx], P['foot%d' % idx] = sc(knee), sc(ft)
    P['hip'], P['sh'], P['head'] = sc(hip), sc(sh), sc(head)
    phase = (k + f) * math.pi
    for idx, sgn in ((0, 1), (1, -1)):
        a = tor_a + math.pi + sgn * math.sin(phase) * swing * (1 - w)
        if mode == "collapse": a = lerp(a, math.pi + 0.15, w)
        elb = (sh[0] - math.sin(a) * 50, sh[1] + math.cos(a) * 50)
        a2 = a - 0.6
        hand = (elb[0] - math.sin(a2) * 46, elb[1] + math.cos(a2) * 46)
        if mode == "sit":  # forearms resting on knees
            kx, ky = hip[0] + 50, hip[1] + 40
            elb = (lerp(elb[0], kx - 5, w), lerp(elb[1], ky + 5, w)); hand = (lerp(hand[0], kx + 38, w), lerp(hand[1], ky - 5, w))
        if mode == "phone" and idx == 0:  # hold phone in front of face
            elb = (lerp(elb[0], sh[0] + 30, w), lerp(elb[1], sh[1] - 40, w))
            hand = (lerp(hand[0], head[0] + 42, w), lerp(hand[1], head[1] - 22, w))
        P['elb%d' % idx], P['hand%d' % idx] = sc(elb), sc(hand)
    return P

def render(cfg, out_dir, stills=None):
    global N
    import stairs
    N = stairs.N = cfg.get("steps", 18)
    os.makedirs(out_dir, exist_ok=True)
    bg, _ = build_bg(cfg)
    T = cfg["duration"]; n = int(T * FPS)
    chars = cfg["characters"]; lanes = LANES[len(chars)]
    for ch, ln in zip(chars, lanes): ch["lane"] = ln; ch["track"] = track(ch, T)
    win = next(c for c in chars if c["fate"] == "win")
    rng = np.random.default_rng(7)
    for ch in chars:
        if ch["fate"] in ("burnout", "relapse", "obsessed"):
            ch["wounds"] = [(ch["t_wound"] + j * 0.6, ['torso', 'leg', 'arm', 'shin', 'torso', 'thigh2', 'leg', 'torso', 'arm'][j],
                             0.15 + 0.7 * rng.random(), rng.uniform(-14, 14), 10 + 6 * rng.random()) for j in range(9)]
    # camera
    t_follow = max([c.get("t_event", 0) for c in chars if c["fate"] not in ("win", "lag", "obsessed")] or [T]) + 1.2
    cams, cur = [], None
    for i in range(n):
        t = i / FPS
        act = [c for c in chars if not (c["fate"] in ("quit", "phone") and t > c.get("t_event", 99) + 3)] or chars
        pts = [proj(min(c["track"][i], N + 4) * W, (min(c["track"][i], N) + 1) * H + 120, c["lane"]) for c in act]
        pw = proj(min(win["track"][i], N + 4) * W, (min(win["track"][i], N) + 1) * H + 120, win["lane"])
        wl = 1 - smooth((t - t_follow) / 2.5)
        mx = sum(p[0] for p in pts) / len(pts); my = sum(p[1] for p in pts) / len(pts)
        cx, cy = lerp(pw[0], mx, wl), lerp(pw[1], my, wl)
        foc = next((c for c in chars if c["name"] == cfg.get("cam_focus")), None)
        if foc is not None:  # keep the star of the episode near the centre
            fi = foc["track"][i]
            pf = proj(min(fi, N + 4) * W, (min(fi, N) + 1) * H + 120, foc["lane"])
            cx, cy = lerp(cx, pf[0], 0.45), lerp(cy, pf[1], 0.45)
        sep = max(math.hypot(a[0] - b[0], a[1] - b[1]) for a in pts for b in pts) * wl
        z = clamp(1000 / (sep + 600), cfg.get("min_zoom", 0.66), cfg.get("max_zoom", 1.08))
        if t > T - 3.2: z = lerp(z, 0.95, smooth((t - (T - 3.2)) / 1.5))
        tgt = (cx + 40, cy - 40, z)
        cur = tgt if cur is None else tuple(lerp(a, b, 0.08) for a, b in zip(cur, tgt))
        cams.append(cur)
    yy, xx = np.mgrid[0:FH, 0:FW].astype(np.float32)
    vig = 1 - 0.55 * np.clip(((xx - FW / 2) / (FW * .75)) ** 2 + ((yy - FH / 2) / (FH * .62)) ** 2, 0, 1)
    vig = np.dstack([vig] * 3 + [np.ones_like(vig)]).astype(np.float32)
    frames = set(range(n)) if not stills else {int(t * FPS) for t in stills}
    ff = None
    if not stills:
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{FW}x{FH}",
                               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                               "-pix_fmt", "yuv420p", os.path.join(out_dir, "video_tmp.mp4")], stdin=subprocess.PIPE)
    splats, last_k = [], {}
    for i in range(n):
        t = i / FPS
        for ci, ch in enumerate(chars):
            if ch["fate"] in ("burnout", "relapse", "obsessed") and t > ch["t_wound"]:
                k = int(ch["track"][i])
                if last_k.get(ci) != k and k < N:
                    splats.append((ch["lane"], k, rng.uniform(-30, 30), rng.uniform(.6, 1.2), t)); last_k[ci] = k
        if i not in frames: continue
        cx, cy, z = cams[i]; cw, chh = FW / z, FH / z
        x0, y0 = int(cx - cw / 2), int(cy - chh / 2)
        frame = np.ascontiguousarray(cv2.resize(bg[max(y0, 0):y0 + int(chh), max(x0, 0):x0 + int(cw)], (FW, FH)))
        cam = (x0 + cw / 2, y0 + chh / 2, FW / cw)
        surf = cairo.ImageSurface.create_for_data(memoryview(frame.reshape(-1)), cairo.FORMAT_ARGB32, FW, FH, FW * 4)
        c = cairo.Context(surf)
        for (ln, k, dx, sz, ts) in splats:
            if ts > t: continue
            g = smooth((t - ts) / 0.4); sx, sy = to_screen((k * W + W / 2 + dx, (k + 1) * H), ln, cam)
            c.save(); c.translate(sx, sy); c.scale(1, 0.38)
            c.arc(0, 0, 26 * sz * g * cam[2], 0, 2 * math.pi); c.set_source_rgba(.5, .02, .03, .9); c.fill(); c.restore()
        labs = []
        for ci in sorted(range(len(chars)), key=lambda j: -chars[j]["lane"]):
            ch = chars[ci]; fate = ch["fate"]; te = ch.get("t_event", 99)
            col = hexrgb(ch.get("color", "#f4f4f2")); a = 1.0; wounds = []
            face = emo('calm' if t < T * 0.6 else 'smile', t)
            if fate == 'win' and ch['track'][i] >= N: face = emo('joy', t)
            mode, w, lean, swing = "walk", 0.0, ch.get("lean", 0.12), ch.get("swing", 0.55)
            if fate == "burnout":
                hurt = smooth((t - ch["t_wound"]) / (te - ch["t_wound"]))
                col = tuple(lerp(v, g, hurt * .35) for v, g in zip(col, (0.75, 0.66, 0.66)))
                wounds = [(sg, u, off, 22 * smooth((t - ts) / 1.2) + 4 * math.sin(t * 3 + u * 9), size)
                          for (ts, sg, u, off, size) in ch["wounds"] if t > ts]
                mode, w = "collapse", smooth((t - te) / 1.1); lean = lean + 0.2 * hurt; swing *= (1 - hurt * .6)
                face = emo('anxious' if hurt < 0.5 else ('despair' if t > te else 'tired'), t)
            elif fate == "relapse":
                hurt = smooth((t - ch["t_wound"]) / (te - ch["t_wound"]))
                col = tuple(lerp(v, g, hurt * .35) for v, g in zip(col, (0.75, 0.66, 0.66)))
                wounds = [(sg, u, off, 22 * smooth((t - ts) / 1.2) + 4 * math.sin(t * 3 + u * 9), size)
                          for (ts, sg, u, off, size) in ch["wounds"] if t > ts]
                mode, w = "collapse", fallw(ch, t); lean = lean + 0.2 * hurt; swing *= (1 - hurt * .5)
                face = emo('anxious' if hurt < 0.5 else ('despair' if t > te else 'tired'), t)
            elif fate == "obsessed":
                hurt = smooth((t - ch["t_wound"]) / (T * 0.75 - ch["t_wound"]))
                col = tuple(lerp(v, g, hurt * .3) for v, g in zip(col, (0.78, 0.66, 0.66)))
                wounds = [(sg, u, off, 22 * smooth((t - ts) / 1.2) + 4 * math.sin(t * 3 + u * 9), size)
                          for (ts, sg, u, off, size) in ch["wounds"] if t > ts]
                mode, w = "collapse", fallw(ch, t); lean = lean + 0.25 * hurt; swing *= (1 - hurt * .4)
                face = emo('crying' if w > 0.3 else ('angry' if hurt > 0.5 else 'frustrated'), t)
                if ch['track'][i] >= N: face = emo('proud', t)
            elif fate == "lag":
                slow = smooth(t / te); lean = lean + 0.25 * slow; swing *= (1 - 0.6 * slow)
                face = emo('tired' if slow > 0.4 else 'doubt', t)
            elif fate == "quit":
                mode, w = "sit", smooth((t - te - 0.5) / 1.0); face = emo('joy' if t < te - 0.5 else ('sad' if t < te + 4 else 'envy'), t)
            elif fate == "phone":
                mode, w = "phone", smooth((t - te - 0.3) / 0.8); face = emo('love' if w > 0.5 else 'smile', t)
            if fate not in ("win", "lag", "obsessed"): a = 1 - 0.45 * smooth((t - te - 1.5) / 2)
            P = points(ch["track"][i], ch["lane"], cam, lean, swing, mode, w)
            sc = cam[2]; hx, hy = P['hip']
            c.save(); c.translate(hx, hy); c.scale(sc, sc); c.translate(-hx, -hy)
            P2 = {kk: (hx + (v[0] - hx) / sc, hy + (v[1] - hy) / sc) for kk, v in P.items()}
            draw_figure(c, P2, None, col, 0, face, 0, wounds, a)
            if fate == "phone" and w > 0.05:
                px, py = P2['hand0']
                g = cairo.RadialGradient(px, py, 0, px, py, 110)
                g.add_color_stop_rgba(0, .45, .75, 1, .55 * w * a); g.add_color_stop_rgba(1, .45, .75, 1, 0)
                c.set_source(g); c.arc(px, py, 110, 0, 2 * math.pi); c.fill()
                c.save(); c.translate(px, py); c.rotate(-0.3)
                c.rectangle(-13, -24, 26, 46); c.set_source_rgba(0, 0, 0, a); c.fill()
                c.rectangle(-10, -21, 20, 38); c.set_source_rgba(.55, .82, 1, a * w); c.fill(); c.restore()
            c.restore()
            lx, ly = P['head']
            labs.append([lx + 10, ly - 70 * sc, f'{ci + 1}. {ch["name"]}', hexrgb(ch["label"]), a, 42 * max(sc, .8)])
        labs.sort(key=lambda L: -L[1])
        for j in range(len(labs)):
            for k in range(j):
                if abs(labs[j][0] - labs[k][0]) < 320 and abs(labs[j][1] - labs[k][1]) < 52:
                    labs[j][1] = labs[k][1] - 52
        for L in labs: label(c, *L)
        ta = smooth(t / 0.4) * (1 - smooth((t - 3.2) / 0.5))
        if ta > 0: text_block(c, cfg["hook"], 260, 64, ta, [hexrgb(x) for x in cfg["hook_colors"]])
        for mt in cfg.get("midtexts", []):
            ma = smooth((t - mt["t"]) / 0.4) * (1 - smooth((t - mt["t"] - 3.2) / 0.4))
            if ma > 0: text_block(c, mt["lines"], 260, 60, ma, [hexrgb(x) for x in mt["colors"]])
        ea = smooth((t - (T - 3.4)) / 0.6)
        if ea > 0: text_block(c, cfg["ending"], 260, 64, ea, [hexrgb(x) for x in cfg["ending_colors"]])
        surf.flush()
        f32 = frame.astype(np.float32) * vig
        fl = smooth((t - (T - 2.2)) / 1.0) * 0.3
        out = np.clip(f32 + fl * 110, 0, 255).astype(np.uint8)
        if stills: cv2.imwrite(os.path.join(out_dir, f"still_{t:05.2f}.jpg"), out[:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 88])
        else: ff.stdin.write(out.tobytes())
    if ff:
        ff.stdin.close(); ff.wait()
        os.replace(os.path.join(out_dir, "video_tmp.mp4"), os.path.join(out_dir, "video.mp4"))

if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1]))
    st = [float(v) for v in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
    render(cfg, sys.argv[2], st)
