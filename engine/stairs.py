"""Stair-climb metaphor short: one virtue walks steadily, the other burns out.
Usage: python3 stairs.py config.json out_dir [--stills t1,t2,...]
"""
import json, math, sys, os, subprocess
import numpy as np, cv2, cairocffi as cairo

FW, FH, FPS = 1080, 1920, 30
W, H, DEP = 130, 95, 320          # step width, riser height, stair depth (bg px)
N = 18                             # steps before the landing
X0, Y0 = 1500, 3500                # projection origin inside background
BGW, BGH = 4900, 4900
LANE_FRONT, LANE_BACK = 70, 235

def proj(x, y, z):
    return X0 + x - 0.55 * z, Y0 - y - 0.35 * z

def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def smooth(f): f = clamp(f); return f * f * (3 - 2 * f)
def lerp(a, b, t): return a + (b - a) * t

# ---------------------------------------------------------------- background
def configure(n):
    global N, Y0, BGW, BGH
    N = n
    Y0 = (N + 1) * H + 1700
    BGW = X0 + N * W + 2100
    BGH = Y0 + 1500

def build_bg(cfg):
    configure(N)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, BGW, BGH)
    c = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, BGH)
    g.add_color_stop_rgb(0, .07, .07, .08); g.add_color_stop_rgb(1, .03, .03, .035)
    c.set_source(g); c.paint()
    # curtain folds on the back wall
    for i in range(0, BGW, 90):
        a = 0.025 + 0.02 * math.sin(i * 0.05)
        c.set_source_rgba(1, 1, 1, a); c.rectangle(i, 0, 40, BGH); c.fill()
    def poly(pts, rgb):
        c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()
        c.set_source_rgb(*rgb); c.fill_preserve()
        c.set_source_rgba(0, 0, 0, .35); c.set_line_width(2); c.stroke()
    bottom = -1400
    # floor
    poly([proj(-2600, 0, 0), proj(0, 0, 0), proj(0, 0, DEP), proj(-2600, 0, DEP)], (.36, .36, .37))
    poly([proj(-2600, 0, 0), proj(0, 0, 0), proj(0, bottom, 0), proj(-2600, bottom, 0)], (.22, .22, .23))
    top_land = N * W + 1400
    for i in range(N + 1):
        x0, x1 = i * W, (i + 1) * W if i < N else top_land
        y = (i + 1) * H
        poly([proj(x0, y - H, 0), proj(x0, y - H, DEP), proj(x0, y, DEP), proj(x0, y, 0)], (.30, .30, .32))  # riser
        poly([proj(x0, y, 0), proj(x1, y, 0), proj(x1, y, DEP), proj(x0, y, DEP)], (.58, .58, .60))          # tread
        pts = [proj(x0, y, 0), proj(x1, y, 0), proj(x1, bottom, 0), proj(x0, bottom, 0)]
        c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()
        gr = cairo.LinearGradient(0, pts[0][1], 0, pts[0][1] + 900)
        gr.add_color_stop_rgb(0, .40, .40, .42); gr.add_color_stop_rgb(1, .10, .10, .11)
        c.set_source(gr); c.fill_preserve(); c.set_source_rgba(0, 0, 0, .4); c.set_line_width(2); c.stroke()
    # day labels on block fronts
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    for step, txt in cfg["step_labels"].items():
        i = int(step); sx, sy = proj(i * W + W / 2, (i + 1) * H - 38, 0)
        c.set_font_size(26); e = c.text_extents(txt)
        c.move_to(sx - e[2] / 2 - e[0], sy); c.set_source_rgba(.95, .82, .55, .9); c.show_text(txt)
    # goal doorway on the landing
    gx = N * W + 520
    dl, dr = proj(gx, (N + 1) * H, DEP * 0.85), proj(gx + 200, (N + 1) * H, DEP * 0.85)
    door = [dl, dr, (dr[0], dr[1] - 400), (dl[0], dl[1] - 400)]
    arr = np.ndarray((BGH, BGW, 4), np.uint8, surf.get_data())
    # glow layer at quarter size: tread nosings + doorway
    q = np.zeros((BGH // 4, BGW // 4, 3), np.float32)
    for i in range(N + 1):
        a, b = proj(i * W, (i + 1) * H, 0), proj(i * W, (i + 1) * H, DEP)
        cv2.line(q, (int(a[0] / 4), int(a[1] / 4)), (int(b[0] / 4), int(b[1] / 4)), (0.75, 0.9, 1.0), 2, cv2.LINE_AA)
    cv2.fillConvexPoly(q, (np.array(door) / 4).astype(np.int32), (0.85, 0.95, 1.0), cv2.LINE_AA)
    glow = cv2.GaussianBlur(q, (0, 0), 6) * 1.6 + cv2.GaussianBlur(q, (0, 0), 30) * 2.2 + q * 0.6
    glow = np.clip(glow * 255, 0, 255).astype(np.uint8)
    glow = cv2.resize(glow, (BGW, BGH), interpolation=cv2.INTER_LINEAR)
    base = cv2.add(np.ascontiguousarray(arr[:, :, :3]), glow)
    tile = np.random.default_rng(3).normal(0, 6, (512, 512)).astype(np.int16)
    reps = (BGH // 512 + 1, BGW // 512 + 1)
    nz = np.tile(tile, reps)[:BGH, :BGW]
    base = np.clip(base.astype(np.int16) + nz[:, :, None], 0, 255).astype(np.uint8)
    out = np.dstack([base, np.full((BGH, BGW), 255, np.uint8)])
    return np.ascontiguousarray(out), door

# ---------------------------------------------------------------- characters
def tread(j):
    if j < 0: return (-W * 0.5 + (j + 1) * W, 0.0)
    return (j * W + W * 0.5, (j + 1) * H)

def walk_pose(s):
    """Feet/hip world positions (x,y) for stair progress s (steps)."""
    k = math.floor(s); f = s - k
    plant = tread(k - 1)
    a, b = tread(k - 2), tread(k)
    fy = lerp(a[1], b[1], smooth(f * 1.7)) + math.sin(math.pi * f) * 0.45 * H
    fx = lerp(a[0], b[0], smooth((f - 0.12) / 0.88))
    move = (fx, fy)
    feet = [plant, move] if k % 2 == 0 else [move, plant]
    hip_y = lerp(plant[1], b[1], smooth((f - 0.25) / 0.75)) + 96
    hip_x = 0.5 * (plant[0] + move[0]) + 8
    return feet, (hip_x, hip_y), f, k

def ik(h, f, l1, l2, bend=1):
    dx, dy = f[0] - h[0], f[1] - h[1]; d = math.hypot(dx, dy)
    d = clamp(d, 1e-3, l1 + l2 - 1e-3)
    a = math.atan2(dy, dx)
    cosb = clamp((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)
    ang = a + bend * math.acos(cosb)
    knee = (h[0] + l1 * math.cos(ang), h[1] + l1 * math.sin(ang))
    end = (knee[0] + l2 * math.cos(a - 0 if False else math.atan2(f[1] - knee[1], f[0] - knee[0])),
           knee[1] + l2 * math.sin(math.atan2(f[1] - knee[1], f[0] - knee[0])))
    return knee, end

class Ctx:
    def __init__(self, c, cam): self.c, self.cam = c, cam

OUTFIT = {"vest": "#ff7a1a", "vest_from": 0.5}   # Sam's signature short orange vest (only on the white hero)
HERO_COL = (0.95, 0.95, 0.97)


def _hex(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def _outfit_back(c, P, alpha):
    if "backpack" in OUTFIT:
        (hx, hy), (sx, sy) = P['hip'], P['sh']
        dx, dy = sx - hx, sy - hy; L = math.hypot(dx, dy) or 1; ux, uy = dx / L, dy / L; nx, ny = -uy, ux
        cx, cy = hx + dx * 0.55 - nx * 34, hy + dy * 0.55 - ny * 34
        c.save(); c.translate(cx, cy); c.rotate(math.atan2(dy, dx) + math.pi / 2)
        col = _hex(OUTFIT["backpack"])
        for w, cc in ((9, (0, 0, 0)), (0, col)):
            c.new_sub_path(); r = 14; W_, H_ = 44 + w, 70 + w
            c.arc(W_ / 2 - r, -H_ / 2 + r, r, -math.pi / 2, 0); c.arc(W_ / 2 - r, H_ / 2 - r, r, 0, math.pi / 2)
            c.arc(-W_ / 2 + r, H_ / 2 - r, r, math.pi / 2, math.pi); c.arc(-W_ / 2 + r, -H_ / 2 + r, r, math.pi, 1.5 * math.pi)
            c.close_path(); c.set_source_rgba(*cc, alpha); c.fill()
        c.set_source_rgba(*(v * 0.75 for v in col), alpha); c.rectangle(-16, 6, 32, 20); c.fill()
        c.restore()


def _outfit_front(c, P, alpha, t):
    (hx, hy), (sx, sy) = P['hip'], P['sh']
    dx, dy = sx - hx, sy - hy; L = math.hypot(dx, dy) or 1; ux, uy = dx / L, dy / L; nx, ny = -uy, ux
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    if "vest" in OUTFIT:
        col = _hex(OUTFIT["vest"]); dark = tuple(v * 0.72 for v in col)
        top = OUTFIT.get("vest_from", 0.5)        # 0 = down to the hip, 0.5 = chest only (short vest)
        a0 = (hx + dx * top, hy + dy * top); a1 = (sx - ux * 2, sy - uy * 2)
        for w, cc in ((70, (0, 0, 0)), (61, col)):
            c.move_to(*a0); c.line_to(*a1); c.set_line_width(w); c.set_source_rgba(*cc, alpha); c.stroke()
        c.set_line_width(3.5); c.set_source_rgba(*dark, alpha)        # puffer quilting
        for k in [q for q in (0.28, 0.52, 0.76) if q > top + 0.08] or [top + (1 - top) * 0.5]:
            px, py = hx + dx * k, hy + dy * k
            c.move_to(px - nx * 27, py - ny * 27); c.line_to(px + nx * 27, py + ny * 27); c.stroke()
        c.set_line_width(4); c.set_source_rgba(0.15, 0.15, 0.18, alpha)   # zipper on the chest side
        c.move_to(hx + dx * (top + 0.02) - nx * 20, hy + dy * (top + 0.02) - ny * 20); c.line_to(sx - ux * 6 - nx * 20, sy - uy * 6 - ny * 20); c.stroke()
        # collar
        c.set_source_rgba(*dark, alpha)
        c.move_to(sx - nx * 24, sy - ny * 24); c.line_to(sx + ux * 8 - nx * 8, sy + uy * 8 - ny * 8); c.line_to(sx + nx * 26, sy + ny * 26)
        c.line_to(sx - ux * 10 + nx * 22, sy - uy * 10 + ny * 22); c.line_to(sx - ux * 12 - nx * 20, sy - uy * 12 - ny * 20); c.close_path(); c.fill()
    if "backpack" in OUTFIT:   # strap over the chest
        c.set_line_width(9); c.set_source_rgba(0, 0, 0, alpha)
        c.move_to(sx + nx * 6, sy + ny * 6); c.line_to(hx + dx * 0.35 - nx * 22, hy + dy * 0.35 - ny * 22); c.stroke()
        c.set_line_width(5); c.set_source_rgba(*_hex(OUTFIT["backpack"]), alpha)
        c.move_to(sx + nx * 6, sy + ny * 6); c.line_to(hx + dx * 0.35 - nx * 22, hy + dy * 0.35 - ny * 22); c.stroke()
    if "scarf" in OUTFIT:
        col = _hex(OUTFIT["scarf"])
        wave = math.sin(t * 5) * 8
        c.move_to(sx - nx * 14, sy - ny * 14)
        c.curve_to(sx - nx * 44 - ux * 4, sy - ny * 44 - uy * 4 + wave, sx - nx * 62 - ux * 26, sy - ny * 62 - uy * 26 + wave * 1.5,
                   sx - nx * 80 - ux * 36, sy - ny * 80 - uy * 36 + wave * 2)
        for w, cc in ((24, (0, 0, 0)), (16, col)):
            c.set_line_width(w); c.set_source_rgba(*cc, alpha); c.stroke_preserve()
        c.new_path()
        for w, cc in ((30, (0, 0, 0)), (22, col)):
            c.move_to(sx - nx * 24 - ux * 2, sy - ny * 24 - uy * 2); c.line_to(sx + nx * 24 - ux * 2, sy + ny * 24 - uy * 2)
            c.set_line_width(w); c.set_source_rgba(*cc, alpha); c.stroke()


def _look_head(c, hx, hy, L, alpha):
    """Character accessories on the head (local coords, face looks right): hair, glasses, mustache, beard, cap, bun."""
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    hair = L.get("hair")
    hcol = _hex(L.get("hair_col", "#9a9aa0" if hair in ("grey", "bun_grey") else "#2b2b30"))
    if hair in ("grey", "sides"):          # bald top, tufts over the ears and the back
        for dx, dy, r in ((-30, -8, 15), (-38, 8, 13), (-22, -24, 13)):
            c.arc(hx + dx, hy + dy, r + 4, 0, 6.29); c.set_source_rgba(0, 0, 0, alpha); c.fill()
        for dx, dy, r in ((-30, -8, 15), (-38, 8, 13), (-22, -24, 13)):
            c.arc(hx + dx, hy + dy, r, 0, 6.29); c.set_source_rgba(*hcol, alpha); c.fill()
    elif hair in ("short", "dark"):        # short hair cap on top
        c.new_path(); c.arc(hx, hy, 44.5, math.pi * 1.0, math.pi * 1.78); c.line_to(hx + 6, hy - 22); c.close_path(); c.set_source_rgba(0, 0, 0, alpha); c.fill()
        c.new_path(); c.arc(hx, hy - 1, 40, math.pi * 1.03, math.pi * 1.75); c.line_to(hx + 4, hy - 24); c.close_path(); c.set_source_rgba(*hcol, alpha); c.fill()
    elif hair in ("bun", "bun_grey"):      # hair on top with a bun at the back
        c.arc(hx - 34, hy - 34, 19, 0, 6.29); c.set_source_rgba(0, 0, 0, alpha); c.fill()
        c.arc(hx - 34, hy - 34, 15, 0, 6.29); c.set_source_rgba(*hcol, alpha); c.fill()
        c.new_path(); c.arc(hx, hy, 44.5, math.pi * 1.0, math.pi * 1.9); c.close_path(); c.set_source_rgba(0, 0, 0, alpha); c.fill()
        c.new_path(); c.arc(hx, hy - 1, 40, math.pi * 1.03, math.pi * 1.88); c.close_path(); c.set_source_rgba(*hcol, alpha); c.fill()
    elif hair == "curly":
        for k in range(7):
            a = math.pi * (1.0 + k * 0.14)
            c.arc(hx + math.cos(a) * 38, hy + math.sin(a) * 38, 14, 0, 6.29); c.set_source_rgba(*hcol, alpha); c.fill()
    if L.get("cap"):
        cc = _hex(L["cap"])
        c.new_path(); c.arc(hx, hy - 4, 44, math.pi, 2 * math.pi); c.close_path(); c.set_source_rgba(0, 0, 0, alpha); c.fill()
        c.new_path(); c.arc(hx, hy - 6, 40, math.pi, 2 * math.pi); c.close_path(); c.set_source_rgba(*cc, alpha); c.fill()
        c.rectangle(hx + 10, hy - 12, 48, 10); c.set_source_rgba(*cc, alpha); c.fill()
    if L.get("glasses"):
        c.set_line_width(4); c.set_source_rgba(0.1, 0.1, 0.12, alpha)
        c.arc(hx + 17, hy - 4, 11, 0, 6.29); c.stroke()
        c.move_to(hx + 6, hy - 6); c.line_to(hx - 26, hy - 10); c.stroke()
    if L.get("mustache"):
        mc = _hex(L.get("mustache_col", "#8d8d93" if hair in ("grey", "bun_grey") else "#2b2b30"))
        c.set_source_rgba(*mc, alpha)
        c.move_to(hx + 4, hy + 14); c.curve_to(hx + 12, hy + 8, hx + 24, hy + 8, hx + 32, hy + 15)
        c.curve_to(hx + 24, hy + 19, hx + 12, hy + 19, hx + 4, hy + 14); c.fill()
    if L.get("beard"):
        bc = _hex(L.get("beard_col", "#8d8d93" if hair in ("grey", "bun_grey") else "#2b2b30"))
        c.new_path(); c.arc(hx + 8, hy + 6, 36, math.pi * 0.05, math.pi * 0.75); c.set_line_width(12); c.set_source_rgba(*bc, alpha); c.stroke()


def _look_body(c, P, L, alpha):
    if L.get("tie"):
        (hx, hy), (sx, sy) = P['hip'], P['sh']
        dx, dy = hx - sx, hy - sy
        tx, ty = sx + dx * 0.08 + 14, sy + dy * 0.08
        c.move_to(tx - 7, ty); c.line_to(tx + 7, ty); c.line_to(tx + 10, ty + dy * 0.45); c.line_to(tx, ty + dy * 0.55); c.line_to(tx - 10, ty + dy * 0.45)
        c.close_path(); c.set_source_rgba(*_hex(L["tie"]), alpha); c.fill_preserve(); c.set_source_rgba(0, 0, 0, alpha); c.set_line_width(3); c.stroke()


def draw_figure(c, P, body, col, lean, face, swing, wounds, alpha):
    """P: dict of screen-space joints. Draw outline-then-fill capsules."""
    LW = 30
    segs_back = [(P['hip'], P['knee1'], P['foot1']), (P['sh'], P['elb1'], P['hand1'])]
    segs_front = [(P['hip'], P['knee0'], P['foot0']), (P['sh'], P['elb0'], P['hand0'])]
    def path(seq):
        c.move_to(*seq[0]); [c.line_to(*p) for p in seq[1:]]
    def capsule(seq, w, fill):
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        path(seq); c.set_source_rgba(0, 0, 0, alpha); c.set_line_width(w + 9); c.stroke()
        path(seq); c.set_source_rgba(*fill, alpha); c.set_line_width(w); c.stroke()
        # soft shading: darker lower edge, bright highlight on the upper-left edge (gives volume)
        c.save(); c.translate(w * 0.16, w * 0.14)
        path(seq); c.set_source_rgba(*(v * 0.78 for v in fill), alpha * 0.55); c.set_line_width(w * 0.42); c.stroke()
        c.restore()
        c.save(); c.translate(-w * 0.17, -w * 0.15)
        path(seq); c.set_source_rgba(1, 1, 1, alpha * 0.55); c.set_line_width(w * 0.22); c.stroke()
        c.restore()
    shade = tuple(v * 0.8 for v in col)
    hero = bool(OUTFIT) and tuple(round(v, 2) for v in col) == HERO_COL
    capsule(segs_back[0], LW, shade); capsule(segs_back[1], LW - 4, shade)
    if hero:
        _outfit_back(c, P, alpha)
    capsule([P['hip'], P['sh']], 52, col)
    if hero:
        _outfit_front(c, P, alpha, face.get('t', 0.0))
    capsule(segs_front[0], LW, col)
    # head (cartoon stories draw it bigger: face['head_scale'])
    hx, hy = P['head']; r = 40
    hsc = face.get('head_scale', 1.0)
    c.save()
    if hsc != 1.0:
        c.translate(hx, hy - r * (hsc - 1) * 0.9); c.scale(hsc, hsc); c.translate(-hx, -hy)
    c.arc(hx, hy, r + 4.5, 0, 2 * math.pi); c.set_source_rgba(0, 0, 0, alpha); c.fill()
    hg = cairo.RadialGradient(hx - r * 0.35, hy - r * 0.4, r * 0.1, hx, hy, r * 1.05)
    hg.add_color_stop_rgba(0, *(min(1, v * 1.08 + 0.05) for v in col), alpha)
    hg.add_color_stop_rgba(0.7, *col, alpha)
    hg.add_color_stop_rgba(1, *(v * 0.78 for v in col), alpha)
    c.arc(hx, hy, r, 0, 2 * math.pi); c.set_source(hg); c.fill()
    # face (looking right): eye with a white glint, rosy cheek
    ex, ey = hx + 17, hy - 4
    c.set_source_rgba(0.95, 0.55, 0.55, alpha * 0.22)
    c.arc(hx + 14, hy + 12, 8, 0, 2 * math.pi); c.fill()
    c.set_line_width(4.5); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if face.get('blink', 0) > 0.5:   # blink: a closed lid
        c.set_source_rgba(0.08, 0.08, 0.1, alpha)
        c.move_to(ex - 7, ey); c.line_to(ex + 7, ey); c.stroke()
    elif face.get('happy', 0) > 0.5:   # closed happy eye  ^
        c.set_source_rgba(0.08, 0.08, 0.1, alpha)
        c.move_to(ex - 7, ey + 2); c.line_to(ex, ey - 5); c.line_to(ex + 7, ey + 2); c.stroke()
    else:
        er = 5.5 * (1 + 0.45 * face.get('wide', 0))
        c.set_source_rgba(0.08, 0.08, 0.1, alpha)
        c.arc(ex, ey, er, 0, 2 * math.pi); c.fill()
        c.set_source_rgba(1, 1, 1, alpha * 0.9)
        c.arc(ex + 1.8, ey - 2, 1.8, 0, 2 * math.pi); c.fill()
        if face.get('side', 0) > 0:   # envious side-eye: heavy lid
            c.set_source_rgba(*col, alpha); c.rectangle(ex - 9, ey - 10, 18, 7 * face['side']); c.fill()
    c.set_source_rgba(0.08, 0.08, 0.1, alpha)
    tilt = face['brow']
    c.move_to(ex - 13, ey - 12 - tilt); c.line_to(ex + 10, ey - 12 + tilt); c.stroke()
    if face.get('talk', 0) > 0.06:   # talking: the mouth opens with the voice
        k = min(1.0, face['talk']); mx, my = hx + 17, hy + 22
        c.save(); c.translate(mx, my); c.scale(1.0, 0.25 + 0.95 * k)
        c.arc(0, 0, 10, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(0.25, 0.04, 0.06, alpha); c.fill()
        c.save(); c.translate(mx, my + 5 * k); c.scale(1.0, 0.35 * k + 0.05)
        c.arc(0, 0, 6, 0, math.pi); c.restore()
        c.set_source_rgba(0.95, 0.45, 0.5, alpha); c.fill()
    elif 'smile' in face:   # curved mouth: +1 big smile, -1 deep frown; 'open' opens it
        k = face['smile']; mx, my = hx + 16, hy + 21
        c.move_to(mx - 12, my - 4 * k); c.curve_to(mx - 4, my + 9 * k, mx + 6, my + 9 * k, mx + 13, my - 4 * k)
        if face.get('open', 0) > 0:
            c.close_path(); c.fill_preserve()
        c.stroke()
    else:
        c.move_to(hx + 8, hy + 20); c.line_to(hx + 24, hy + 20 + face['mouth']); c.stroke()
    tt = face.get('t', 0.0)
    if face.get('tears', 0) > 0:      # streams down the cheek + falling drops
        ta = alpha * min(1, face['tears'])
        c.set_source_rgba(0.45, 0.75, 1, ta); c.set_line_width(5)
        c.move_to(ex - 2, ey + 6); c.curve_to(ex - 4, ey + 16, ex - 1, ey + 26, ex - 3, ey + 36); c.stroke()
        for k in range(2):
            u = (tt * 1.6 + k * 0.5) % 1
            c.arc(ex - 3, ey + 38 + u * 60, 4.5 * (1 - 0.4 * u), 0, 2 * math.pi); c.fill()
    sym = face.get('sym'); sa = alpha * face.get('sym_a', 1.0)
    if sym and sa > 0:
        sx, sy = hx + 46, hy - 50
        c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND)
        if sym == 'anger':       # pulsing cross-vein
            k = 1 + 0.15 * math.sin(tt * 12)
            c.set_source_rgba(0.95, 0.2, 0.2, sa)
            for a_ in (0.3, 1.87, 3.44, 5.0):
                c.move_to(sx + 6 * k * math.cos(a_), sy + 6 * k * math.sin(a_)); c.line_to(sx + 16 * k * math.cos(a_ + 0.4), sy + 16 * k * math.sin(a_ + 0.4)); c.stroke()
        elif sym == 'anxiety':   # jittery lines + sweat drops
            c.set_source_rgba(0.55, 0.8, 1, sa)
            for k in range(3):
                j = math.sin(tt * 30 + k) * 3
                c.move_to(sx - 8 + k * 12 + j, sy + 4); c.line_to(sx - 2 + k * 12 + j, sy - 16); c.stroke()
            c.arc(hx - 34, hy - 10 + (tt * 40) % 30, 6, 0, 2 * math.pi); c.fill()
        elif sym == 'joy':       # sparkles
            c.set_source_rgba(1, 0.85, 0.3, sa)
            for k, (dx, dy) in enumerate(((0, 0), (26, 18), (-10, 30))):
                r_ = 9 * (0.6 + 0.4 * math.sin(tt * 8 + k * 2))
                c.move_to(sx + dx - r_, sy + dy); c.line_to(sx + dx + r_, sy + dy); c.move_to(sx + dx, sy + dy - r_); c.line_to(sx + dx, sy + dy + r_); c.stroke()
        elif sym == 'despair':   # rain cloud over the head
            cx_, cy_ = hx, hy - 95
            c.set_source_rgba(0.35, 0.38, 0.45, sa)
            for dx, r_ in ((-22, 18), (0, 24), (22, 18)):
                c.arc(cx_ + dx, cy_, r_, 0, 2 * math.pi); c.fill()
            c.set_source_rgba(0.45, 0.7, 1, sa); c.set_line_width(3)
            for k in range(4):
                u = (tt * 2 + k * 0.25) % 1
                c.move_to(cx_ - 24 + k * 16, cy_ + 20 + u * 40); c.line_to(cx_ - 26 + k * 16, cy_ + 30 + u * 40); c.stroke()
        elif sym == 'envy':      # green swirl
            c.set_source_rgba(0.35, 0.85, 0.35, sa); c.set_line_width(4)
            for k in range(3):
                c.arc(sx + k * 10, sy - k * 8, 6 + k * 3, tt * 4 + k, tt * 4 + k + 4.5); c.stroke()
        elif sym == 'love':
            c.set_source_rgba(1, 0.4, 0.55, sa)
            c.save(); c.translate(sx, sy - 10 * ((tt * 0.8) % 1)); c.scale(1.4, 1.4)
            c.move_to(0, 6); c.curve_to(-14, -4, -8, -16, 0, -8); c.curve_to(8, -16, 14, -4, 0, 6); c.fill(); c.restore()
        elif sym == 'question':
            label(c, sx, sy, "?", (1, 1, 1), sa, 46)
        elif sym == 'alert':
            label(c, sx, sy, "!", (1, 0.85, 0.3), sa, 50)
    if face.get('sweat'):
        c.set_source_rgba(.6, .8, 1, alpha * face['sweat'])
        c.arc(hx - 18, hy - 12, 5, 0, 2 * math.pi); c.fill()
    if face.get('look'):
        _look_head(c, hx, hy, face['look'], alpha)
    c.restore()
    # wounds: slashes with drips, anchored along body segments
    for (seg, u, off, drip, size) in wounds:
        a, b = {'torso': (P['hip'], P['sh']), 'leg': (P['hip'], P['knee0']), 'shin': (P['knee0'], P['foot0']),
                'arm': (P['sh'], P['elb0']), 'thigh2': (P['hip'], P['knee1'])}[seg]
        px, py = lerp(a[0], b[0], u) + off, lerp(a[1], b[1], u)
        c.set_source_rgba(.62, .02, .04, alpha)
        c.set_line_width(5)
        for k in range(3):
            c.move_to(px - size + k * 7, py - 6 + k * 2); c.line_to(px - size + 10 + k * 7, py + 6 + k * 2); c.stroke()
        if drip > 0:
            c.set_source_rgba(.75, .03, .05, alpha); c.set_line_width(6)
            c.move_to(px, py + 6); c.line_to(px, py + 6 + drip); c.stroke()
            c.arc(px, py + 6 + drip, 4.5, 0, 2 * math.pi); c.fill()
    if face.get('look'):
        _look_body(c, P, face['look'], alpha)
    capsule(segs_front[1], LW - 4, col)

def label(c, x, y, txt, rgb, alpha, size=44):
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size); e = c.text_extents(txt)
    tx, ty = x - e[2] / 2 - e[0], y
    c.move_to(tx, ty); c.text_path(txt)
    c.set_source_rgba(0, 0, 0, alpha * .85); c.set_line_width(8); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgba(*rgb, alpha); c.fill()

def text_block(c, lines, y, size, alpha, colors):
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)   # shrink to fit the frame width
    widest = max([c.text_extents(ln)[2] for ln in lines] or [0])
    if widest > FW - 70:
        size = size * (FW - 70) / widest
    for i, ln in enumerate(lines):
        c.set_font_size(size); e = c.text_extents(ln)
        c.move_to(FW / 2 - e[2] / 2 - e[0], y + i * size * 1.25); c.text_path(ln)
        c.set_source_rgba(0, 0, 0, alpha * .9); c.set_line_width(10); c.stroke_preserve()
        c.set_source_rgba(*colors[i], alpha); c.fill()

# ---------------------------------------------------------------- timeline
def hexrgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

def make_tracks(cfg):
    T = cfg["duration"]; n = int(T * FPS)
    win_speed = cfg["winner_speed"]
    # loser: sprint, slow down, collapse
    lo_v0, t_fast, t_stop = cfg["loser_speed"], cfg["loser_fast_until"], cfg["loser_stop_at"]
    win, lose = [], []
    s_l = 0.0
    for i in range(n):
        t = i / FPS
        s_w = clamp((t - 0.4) * win_speed, 0, N + 4.2)
        win.append(s_w)
        v = lo_v0 if t < t_fast else lo_v0 * clamp(1 - (t - t_fast) / (t_stop - t_fast), 0, 1) ** 1.3
        if t < 0.4: v = 0
        s_l += v / FPS; lose.append(s_l)
    return win, lose

def pose_world(s, lane, lean, collapse=0.0, at_top=False):
    s_eff = s
    feet, hip, f, k = walk_pose(max(s_eff, 0.0001) + 1.0)
    if s >= N + 0.0:   # on landing: walk flat
        extra = (s - N) * W * 1.1
        ytop = (N + 1) * H
        ph = (s - N) * 1.0
        f = ph % 1; k = int(ph)
        base = N * W + W * 0.5 + extra
        pl = (base - 30 + (0 if k % 2 else 0), ytop)
        mv = (base + lerp(-60, 60, smooth(f)), ytop + math.sin(math.pi * f) * 18)
        feet = [pl, mv] if k % 2 == 0 else [mv, pl]
        hip = (base + 10, ytop + 96)
    hip = (hip[0], hip[1] - collapse * 62)
    shoulder = (hip[0] + math.sin(lean + collapse * 0.9) * 92, hip[1] + math.cos(lean + collapse * 0.9) * 92)
    head = (shoulder[0] + math.sin(lean + collapse * 1.2) * 52, shoulder[1] + math.cos(lean + collapse * 1.2) * 52)
    return feet, hip, shoulder, head, f, k

def to_screen(pt, lane, cam):
    sx, sy = proj(pt[0], pt[1], lane)
    cx, cy, z = cam
    return ((sx - cx) * z + FW / 2, (sy - cy) * z + FH / 2)

def figure_points(s, lane, lean, cam, collapse, swing_amp):
    feet, hip, sh, head, f, k = pose_world(s, lane, lean, collapse)
    L1 = L2 = 54
    P = {}
    sc = lambda p: to_screen(p, lane, cam)
    for idx, ft in enumerate(feet):
        knee, end = ik(hip, ft, L1, L2, bend=-1 if True else 1)
        # make knee point forward (+x): pick solution with larger x
        knee2, _ = ik(hip, ft, L1, L2, bend=1)
        if knee2[0] > knee[0]: knee = knee2
        if collapse > 0:  # kneel: knees drop forward
            knee = (lerp(knee[0], hip[0] + 40, collapse), lerp(knee[1], hip[1] - 50, collapse))
            ft_c = (lerp(ft[0], hip[0] - 40, collapse), lerp(ft[1], hip[1] - 60 - 10, collapse))
            ft = (ft_c[0], min(ft_c[1], ft[1])) if False else ft_c
        P['knee%d' % idx], P['foot%d' % idx] = sc(knee), sc(ft)
    P['hip'], P['sh'], P['head'] = sc(hip), sc(sh), sc(head)
    phase = (k + f) * math.pi
    for idx, sgn in ((0, 1), (1, -1)):
        a = lean + math.pi + sgn * math.sin(phase) * swing_amp
        a = lerp(a, math.pi + 0.15, collapse)
        elb = (sh[0] + math.sin(a) * 50 * -1, sh[1] + math.cos(a) * 50)
        a2 = a - 0.6 * (1 - collapse)
        hand = (elb[0] - math.sin(a2) * 46, elb[1] + math.cos(a2) * 46)
        P['elb%d' % idx], P['hand%d' % idx] = sc(elb), sc(hand)
    return P

def render(cfg, out_dir, stills=None):
    os.makedirs(out_dir, exist_ok=True)
    bg, door = build_bg(cfg)
    win, lose = make_tracks(cfg)
    n = len(win); T = cfg["duration"]
    wcol, lcol = hexrgb(cfg["winner_color"]), hexrgb(cfg["loser_color"])
    t_stop = cfg["loser_stop_at"]
    # camera path (smoothed)
    cams = []; cur = None
    for i in range(n):
        t = i / FPS
        pw = proj(tread(int(win[i]))[0] + 0, (min(win[i], N) + 1) * H, LANE_FRONT)
        pw = proj(lerp(0, 1, 1) * (min(win[i], N + 4) * W), (min(win[i], N) + 1) * H + 120, LANE_FRONT)
        pl = proj(lose[i] * W, (lose[i] + 1) * H + 120, LANE_BACK)
        wl = 1 - smooth((t - (t_stop + 1.2)) / 2.5)
        cx = lerp(pw[0], 0.5 * (pw[0] + pl[0]), wl); cy = lerp(pw[1], 0.5 * (pw[1] + pl[1]), wl)
        sep = math.hypot(pw[0] - pl[0], pw[1] - pl[1]) * wl
        z = clamp(1000 / (sep + 600), 0.74, 1.08)
        if t > T - 3.2: z = lerp(z, 0.95, smooth((t - (T - 3.2)) / 1.5))
        tgt = (cx + 40, cy - 40, z)
        cur = tgt if cur is None else tuple(lerp(a, b, 0.08) for a, b in zip(cur, tgt))
        cams.append(cur)
    # vignette
    yy, xx = np.mgrid[0:FH, 0:FW].astype(np.float32)
    vig = 1 - 0.55 * np.clip(((xx - FW / 2) / (FW * .75)) ** 2 + ((yy - FH / 2) / (FH * .62)) ** 2, 0, 1)
    vig = np.dstack([vig] * 3 + [np.ones_like(vig)]).astype(np.float32)
    # blood splats left on treads (world)
    splats = []
    last_k = -1
    frames = range(n) if not stills else [int(t * FPS) for t in stills]
    ff = None
    if not stills:
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                               "-s", f"{FW}x{FH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                               "-crf", "18", "-pix_fmt", "yuv420p", os.path.join(out_dir, "video_tmp.mp4")],
                              stdin=subprocess.PIPE)
    rng = np.random.default_rng(7)
    wound_plan = []
    for j in range(9):
        wound_plan.append((cfg["wound_start"] + j * 0.6, ['torso', 'leg', 'arm', 'shin', 'torso', 'thigh2', 'leg', 'torso', 'arm'][j],
                           0.15 + 0.7 * rng.random(), rng.uniform(-14, 14), 10 + 6 * rng.random()))
    for i in range(n):
        t = i / FPS
        k_l = int(lose[i])
        if t > cfg["wound_start"] and k_l != last_k and k_l < N:
            splats.append((k_l, rng.uniform(-30, 30), rng.uniform(.6, 1.2), t)); last_k = k_l
        if i not in frames: continue
        cx, cy, z = cams[i]
        cw, ch = FW / z, FH / z
        x0, y0 = int(cx - cw / 2), int(cy - ch / 2)
        crop = bg[max(y0, 0):y0 + int(ch), max(x0, 0):x0 + int(cw)]
        frame = cv2.resize(crop, (FW, FH), interpolation=cv2.INTER_LINEAR)
        frame = np.ascontiguousarray(frame)
        cam = (x0 + cw / 2, y0 + ch / 2, FW / cw)
        surf = cairo.ImageSurface.create_for_data(memoryview(frame.reshape(-1)), cairo.FORMAT_ARGB32, FW, FH, FW * 4)
        c = cairo.Context(surf)
        # splats
        for (k, dx, sz, ts) in splats:
            if ts > t: continue
            grow = smooth((t - ts) / 0.4)
            sx, sy = to_screen((k * W + W / 2 + dx, (k + 1) * H), LANE_BACK, cam)
            c.save(); c.translate(sx, sy); c.scale(1, 0.38)
            c.arc(0, 0, 26 * sz * grow * cam[2], 0, 2 * math.pi); c.set_source_rgba(.5, .02, .03, .9); c.fill()
            c.arc(30 * sz * cam[2], 8, 9 * sz * grow * cam[2], 0, 2 * math.pi); c.fill()
            c.restore()
        # loser state
        collapse = smooth((t - t_stop) / 1.1)
        fade = 1 - 0.45 * smooth((t - t_stop - 1.5) / 2)
        hurt = smooth((t - cfg["wound_start"]) / (t_stop - cfg["wound_start"]))
        lc = tuple(lerp(v, g, hurt * .35) for v, g in zip(lcol, (0.75, 0.66, 0.66)))
        wounds = [(seg, u, off, 22 * smooth((t - ts) / 1.2) + 4 * math.sin(t * 3 + u * 9), size)
                  for (ts, seg, u, off, size) in wound_plan if t > ts]
        lean_l = 0.35 + 0.2 * hurt
        Pl = figure_points(lose[i], LANE_BACK, lean_l, cam, collapse, 0.9 * (1 - hurt * .6))
        Pw = figure_points(win[i], LANE_FRONT, 0.12, cam, 0.0, 0.55)
        scale = cam[2]
        for P, col, wd, face, nm, ncol, a in (
                (Pl, lc, wounds, {'brow': 6 + 4 * hurt, 'mouth': 4 * hurt, 'sweat': hurt}, cfg["loser"], hexrgb(cfg["loser_label"]), fade),
                (Pw, wcol, [], {'brow': 3, 'mouth': 0}, cfg["winner"], (1, 1, 1), 1.0)):
            c.save()
            hx, hy = P['hip']; c.translate(hx, hy); c.scale(scale, scale); c.translate(-hx, -hy)
            P2 = {kk: (hx + (v[0] - hx) / scale, hy + (v[1] - hy) / scale) for kk, v in P.items()}
            draw_figure(c, P2, None, col, 0, face, 0, wd, a)
            c.restore()
            lx, ly = P['head']
            label(c, lx + 10, ly - 70 * scale, nm, ncol, a * (0.0 if t < 0.3 else 1), 46 * max(scale, .8))
        # hook + ending text
        ta = smooth(t / 0.4) * (1 - smooth((t - 3.0) / 0.5))
        if ta > 0:
            text_block(c, cfg["hook"], 300, 70, ta, [(1, 1, 1), hexrgb(cfg["loser_label"])])
        ea = smooth((t - (T - 3.0)) / 0.6)
        if ea > 0:
            text_block(c, cfg["ending"], 300, 66, ea, [hexrgb(cfg["loser_label"]), (1, 1, 1)])
        surf.flush()
        flare = smooth((t - (T - 2.2)) / 1.0) * 0.35
        f32 = frame.astype(np.float32) * vig
        if flare > 0: f32 = f32 + flare * 255 * (1 - vig) * 0 + flare * 120
        out = np.clip(f32, 0, 255).astype(np.uint8)
        if stills:
            cv2.imwrite(os.path.join(out_dir, f"still_{t:05.2f}.jpg"), out[:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 88])
        else:
            ff.stdin.write(out.tobytes())
    if ff:
        ff.stdin.close(); ff.wait()
        os.replace(os.path.join(out_dir, "video_tmp.mp4"), os.path.join(out_dir, "video.mp4"))

if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1]))
    st = None
    if len(sys.argv) > 4 and sys.argv[3] == "--stills":
        st = [float(v) for v in sys.argv[4].split(",")]
    render(cfg, sys.argv[2], st)
