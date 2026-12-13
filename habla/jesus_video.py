"""Habla Dios: Jesús en silueta a contraluz, hecho 100 % con código (cairo).
Uso: jesus_video.py config.json salida.mp4 [tiempos para fotos fijas...]
config: {"lines": [[inicio, fin, texto, palabra_dorada], ...], "dur": segundos, "seed": n, "palette": "sunset|dawn|rose"}
La animación base dura 15 s; si el video dura más, se estira para seguir a la voz."""
import json, math, random, subprocess, sys
import cairocffi as cairo

CFG = json.load(open(sys.argv[1]))
W, H, FPS = 1080, 1920, 30
DUR = float(CFG.get("dur", 15.0))
K = 15.0 / DUR  # reloj de la animación base
OUT = sys.argv[2]
GROUND = 1415
rnd = random.Random(CFG.get("seed", 7))
DROPS = [(rnd.uniform(-200, W + 200), rnd.uniform(0, H), rnd.uniform(0.7, 1.3)) for _ in range(260)]
CLOUDS = [(rnd.uniform(-100, W + 100), rnd.uniform(150, 800), rnd.uniform(160, 320)) for _ in range(14)]

LINES = [tuple(l) for l in CFG["lines"]]


def ss(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


def mix(c1, c2, t):
    return tuple(lerp(a, b, t) for a, b in zip(c1, c2))


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


STORM = [hexc("#141a26"), hexc("#262c38"), hexc("#3b414c")]
PALETTES = {"sunset": ["#2a1838", "#c9603a", "#ffd58c"],
            "dawn": ["#1c2a4a", "#d98a6a", "#fff0c0"],
            "rose": ["#3a1838", "#c04a6a", "#ffc8a0"]}
GOLD = [hexc(c) for c in PALETTES.get(CFG.get("palette", "sunset"), PALETTES["sunset"])]


def sky(cr, g):
    top, mid, hor = (mix(a, b, g) for a, b in zip(STORM, GOLD))
    lg = cairo.LinearGradient(0, 0, 0, GROUND)
    lg.add_color_stop_rgb(0, *top)
    lg.add_color_stop_rgb(0.55, *mid)
    lg.add_color_stop_rgb(1, *hor)
    cr.set_source(lg)
    cr.paint()


def sun_and_rays(cr, t, g):
    cx, cy = 560, 1080
    n = 26
    rot = t * 0.035
    for i in range(n):
        a0 = rot + i * 2 * math.pi / n
        a1 = a0 + math.pi / n * 0.55
        cr.move_to(cx, cy)
        cr.line_to(cx + 2600 * math.cos(a0), cy + 2600 * math.sin(a0))
        cr.line_to(cx + 2600 * math.cos(a1), cy + 2600 * math.sin(a1))
        cr.close_path()
        rg = cairo.RadialGradient(cx, cy, 0, cx, cy, 1500)
        rg.add_color_stop_rgba(0, 1, 0.95, 0.8, 0.03 + 0.16 * g)
        rg.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
        cr.set_source(rg)
        cr.fill()
    r = 220 + 160 * g
    rg = cairo.RadialGradient(cx, cy, 0, cx, cy, r * 2.2)
    rg.add_color_stop_rgba(0, 1, 0.98, 0.9, 0.18 + 0.82 * g)
    rg.add_color_stop_rgba(0.35, 1, 0.85, 0.55, 0.12 + 0.45 * g)
    rg.add_color_stop_rgba(1, 1, 0.7, 0.4, 0)
    cr.set_source(rg)
    cr.arc(cx, cy, r * 2.2, 0, 2 * math.pi)
    cr.fill()


def clouds(cr, t, g):
    for x, y, s in CLOUDS:
        dx = (x - 560) * 0.9 * g + 12 * t
        a = 0.55 * (1 - g) + 0.08
        col = mix(hexc("#0e121a"), hexc("#7a3a3a"), g)
        rg = cairo.RadialGradient(x + dx, y, 0, x + dx, y, s)
        rg.add_color_stop_rgba(0, *col, a)
        rg.add_color_stop_rgba(1, *col, 0)
        cr.set_source(rg)
        cr.save()
        cr.translate(x + dx, y)
        cr.scale(1.8, 0.7)
        cr.arc(0, 0, s, 0, 2 * math.pi)
        cr.restore()
        cr.fill()


def rain(cr, t, g):
    a = 0.35 * (1 - ss(8.6, 10.2, t))
    if a <= 0.01:
        return
    cr.set_line_width(2.2)
    cr.set_source_rgba(0.8, 0.85, 0.95, a)
    for x, y, sp in DROPS:
        yy = (y + t * 1500 * sp) % (H + 100) - 50
        xx = x - (yy - y) * 0.12 % W
        cr.move_to(xx, yy)
        cr.line_to(xx - 7, yy + 46 * sp)
    cr.stroke()


def hill(cr, g):
    cr.move_to(0, GROUND + 25)
    cr.curve_to(300, GROUND - 25, 700, GROUND - 15, W, GROUND + 15)
    cr.line_to(W, H)
    cr.line_to(0, H)
    cr.close_path()
    cr.set_source_rgb(*mix(hexc("#07080c"), hexc("#160c0a"), g))
    cr.fill()


def limb(cr, pts, w):
    cr.set_line_width(w)
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.move_to(*pts[0])
    for p in pts[1:]:
        cr.line_to(*p)
    cr.stroke()


def jesus(cr, t, g, alpha):
    if alpha <= 0:
        return
    x = 660 - 25 * ss(4.0, 8.5, t)
    col = hexc("#08080c")
    hx, hy = x - 6, 830
    rg = cairo.RadialGradient(hx, hy, 30, hx, hy, 115)
    rg.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.0)
    rg.add_color_stop_rgba(0.45, 1, 0.92, 0.65, 0.75 * alpha)
    rg.add_color_stop_rgba(0.62, 1, 0.85, 0.5, 0.35 * alpha)
    rg.add_color_stop_rgba(1, 1, 0.8, 0.4, 0)
    cr.set_source(rg)
    cr.arc(hx, hy, 115, 0, 2 * math.pi)
    cr.fill()
    cr.push_group()
    cr.set_source_rgb(*col)
    # robe
    cr.move_to(x - 8, 885)
    cr.curve_to(x - 60, 895, x - 78, 915, x - 80, 960)
    cr.curve_to(x - 92, 1120, x - 108, 1300, x - 118, GROUND + 4)
    cr.line_to(x + 108, GROUND + 4)
    cr.curve_to(x + 96, 1300, x + 84, 1120, x + 78, 960)
    cr.curve_to(x + 74, 915, x + 56, 895, x + 8, 885)
    cr.close_path()
    cr.fill()
    # robe hem flare
    cr.move_to(x - 118, GROUND + 4)
    cr.curve_to(x - 140, GROUND + 6, x - 150, GROUND - 6, x - 128, GROUND - 40)
    cr.line_to(x - 100, GROUND - 40)
    cr.close_path()
    cr.fill()
    # hair (long, to the shoulders)
    cr.save()
    cr.translate(x, 860)
    cr.scale(1.0, 1.55)
    cr.arc(0, 0, 44, 0, 2 * math.pi)
    cr.restore()
    cr.fill()
    # head (profile, facing the person)
    cr.arc(x - 6, 830, 38, 0, 2 * math.pi)
    cr.fill()
    cr.move_to(x - 40, 818)
    cr.line_to(x - 54, 842)
    cr.line_to(x - 40, 848)
    cr.close_path()
    cr.fill()
    # hair falling down the back
    cr.move_to(x + 4, 795)
    cr.curve_to(x + 52, 800, x + 62, 880, x + 70, 945)
    cr.line_to(x + 20, 930)
    cr.close_path()
    cr.fill()
    # beard
    cr.move_to(x - 40, 845)
    cr.curve_to(x - 44, 885, x - 20, 900, x - 4, 900)
    cr.curve_to(x + 12, 890, x + 18, 860, x + 20, 845)
    cr.close_path()
    cr.fill()
    # extended arm toward the person
    k = ss(5.0, 9.0, t)
    hand = (lerp(x - 70, 548, k), lerp(1080, 1112, k))
    elbow = (lerp(x - 85, (x - 70 + hand[0]) / 2, k), lerp(1000, 1035, k))
    limb(cr, [(x - 62, 935), elbow], 40)
    limb(cr, [elbow, hand], 30)
    # wide sleeve draping under the forearm
    mx, my = (elbow[0] + hand[0]) / 2, (elbow[1] + hand[1]) / 2
    cr.move_to(*elbow)
    cr.curve_to(mx + 10, my + 40, hand[0] + 30, hand[1] + 50, hand[0] + 20, hand[1] + 8)
    cr.line_to(*hand)
    cr.close_path()
    cr.fill()
    cr.arc(hand[0] - 6, hand[1] + 4, 16, 0, 2 * math.pi)
    cr.fill()
    cr.pop_group_to_source()
    cr.paint_with_alpha(alpha)
    # golden rim light on the edge facing the sun
    if g > 0.02:
        cr.save()
        rg = cairo.RadialGradient(560, 1080, 120, 560, 1080, 520)
        rg.add_color_stop_rgba(0, 1, 0.85, 0.55, 0.0)
        rg.add_color_stop_rgba(1, 1, 0.85, 0.55, 0.0)
        cr.restore()
    return hand


def person(cr, t, g):
    lift = ss(5.5, 10.0, t)
    col = hexc("#050507")
    cr.set_source_rgb(*col)
    hip = (452, 1318)
    neck = (lerp(402, 418, lift), lerp(1212, 1192, lift))
    head = (lerp(384, 408, lift), lerp(1190, 1148, lift))
    knee = (372, 1392)
    foot = (520, GROUND)
    limb(cr, [hip, knee], 62)
    limb(cr, [knee, (420, GROUND - 6), foot], 40)
    limb(cr, [neck, hip], 78)
    cr.arc(head[0], head[1], 32, 0, 2 * math.pi)
    cr.fill()
    # arm: hangs, then reaches up for His hand
    k = ss(5.6, 9.0, t)
    sh = (neck[0] + 14, neck[1] + 18)
    hand = (lerp(400, 532, k), lerp(1300, 1122, k))
    elbow = (lerp(395, 470, k), lerp(1262, 1178, k))
    limb(cr, [sh, elbow, hand], 26)
    cr.arc(hand[0], hand[1], 14, 0, 2 * math.pi)
    cr.fill()
    # other arm resting on the knee
    limb(cr, [sh, (420, 1290), (392, 1340)], 24)


def touch_glow(cr, t):
    a = ss(8.7, 9.3, t) * (1 - 0.55 * ss(9.6, 11.5, t))
    if a <= 0:
        return
    cx, cy = 540, 1116
    r = 60 + 380 * ss(8.7, 10.5, t)
    rg = cairo.RadialGradient(cx, cy, 0, cx, cy, r)
    rg.add_color_stop_rgba(0, 1, 1, 0.95, 0.95 * a)
    rg.add_color_stop_rgba(0.3, 1, 0.92, 0.7, 0.45 * a)
    rg.add_color_stop_rgba(1, 1, 0.85, 0.6, 0)
    cr.set_source(rg)
    cr.arc(cx, cy, r, 0, 2 * math.pi)
    cr.fill()


def text_line(cr, t, start, end, text, key):
    if not (start - 0.2 <= t <= end + 0.3):
        return
    fade = ss(start - 0.2, start + 0.1, t) * (1 - ss(end, end + 0.3, t))
    words = text.split(" ")
    cr.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(66)
    sp = cr.text_extents(" ")[4]
    # wrap into lines of max width
    lines, cur = [], []
    for w in words:
        test = " ".join(cur + [w])
        if cur and cr.text_extents(test)[4] > 900:
            lines.append(cur)
            cur = [w]
        else:
            cur.append(w)
    lines.append(cur)
    n_show = len(words) * ss(start, start + (end - start) * 0.55, t) + 0.999
    idx = 0
    y0 = 1600 - (len(lines) - 1) * 46
    for li, ln in enumerate(lines):
        widths = [cr.text_extents(w)[4] for w in ln]
        tot = sum(widths) + sp * (len(ln) - 1)
        x = (W - tot) / 2
        y = y0 + li * 92
        for w, wd in zip(ln, widths):
            if idx < n_show:
                pop = ss(idx, idx + 1, n_show)
                a = fade * pop
                cr.move_to(x, y + 10 * (1 - pop))
                cr.text_path(w)
                cr.set_source_rgba(0, 0, 0, 0.85 * a)
                cr.set_line_width(10)
                cr.set_line_join(cairo.LINE_JOIN_ROUND)
                cr.stroke_preserve()
                if w.strip('.,;:¿?¡!…') == key.strip('.,;:¿?¡!…'):
                    cr.set_source_rgba(1, 0.84, 0.2, a)
                else:
                    cr.set_source_rgba(1, 1, 1, a)
                cr.fill()
            idx += 1
            x += wd + sp


def watermark(cr):
    cr.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(40)
    txt = CFG.get("handle", "@HablaDios1")
    e = cr.text_extents(txt)
    cr.move_to((W - e[4]) / 2, 330)
    cr.set_source_rgba(1, 1, 1, 0.42)
    cr.show_text(txt)


def frame(cr, tr):
    t = tr * K
    g = ss(8.6, 11.2, t)
    sky(cr, g)
    sun_and_rays(cr, t, g)
    hill(cr, g)
    cr.save()
    cr.translate(540, GROUND)
    cr.scale(1.32, 1.32)
    cr.translate(-540, -GROUND)
    jesus(cr, t, g, ss(2.2, 4.4, t))
    person(cr, t, g)
    touch_glow(cr, t)
    cr.restore()
    rain(cr, t, g)
    # vignette
    rg = cairo.RadialGradient(W / 2, H * 0.55, 500, W / 2, H * 0.55, 1250)
    rg.add_color_stop_rgba(0, 0, 0, 0, 0)
    rg.add_color_stop_rgba(1, 0, 0, 0, 0.55)
    cr.set_source(rg)
    cr.paint()
    for ln in LINES:
        text_line(cr, tr, *ln)
    watermark(cr)
    # fade in / out
    a = 1 - ss(0, 0.6, tr) * (1 - ss(DUR - 0.6, DUR, tr))
    if a > 0:
        cr.set_source_rgba(0, 0, 0, a)
        cr.paint()


def main():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(surf)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "19", "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
    only = [float(a) for a in sys.argv[3:]]
    if only:
        for t in only:
            frame(cr, t)
            surf.write_to_png(f"still_{t:05.2f}.png")
        ff.stdin.close(); ff.wait(); return
    for i in range(int(DUR * FPS)):
        frame(cr, i / FPS)
        surf.flush()
        ff.stdin.write(bytes(surf.get_data()))
    ff.stdin.close()
    ff.wait()


if __name__ == "__main__":
    main()
