"""Varied YouTube thumbnails for the long videos (1280x720), so the channel does not look like one template.
Four layouts, picked from the script's title_style (or thumb.layout), each with its own colour palette:
  split  - before / after halves (the original look, with varied colours and dividers)
  hero   - one big close-up of the hero with a feeling, words stacked on the side
  number - a giant number or stat, the hero reacting beside it
  duo    - the hero with other people, words in a top band
"""
import math, random, zlib
import cairocffi as cairo
import narrated as N
import backdrops, grade
from hands import hexc

TW, TH = 1280, 720
G = N.G
PALETTES = [  # (accent, accent2, text, dark tint)
    ("#ffd23f", "#ff5a5f", "#ffffff", (0.04, 0.05, 0.16)),
    ("#3ddc97", "#ffffff", "#ffffff", (0.02, 0.10, 0.10)),
    ("#ff8c42", "#ffe066", "#ffffff", (0.12, 0.05, 0.03)),
    ("#7cc6fe", "#ffd23f", "#ffffff", (0.03, 0.06, 0.18)),
    ("#ff4f79", "#ffe066", "#ffffff", (0.12, 0.03, 0.10)),
    ("#c3f73a", "#ffffff", "#ffffff", (0.05, 0.08, 0.04)),
]
LAYOUT_BY_STYLE = {"relato": "hero", "numero": "number", "leccion": "split", "pregunta": "duo"}


def font(cr, size, family="Poppins"):
    cr.select_font_face(family, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(size)


def text(cr, x, y, txt, size, col, lw=14, shadow=True, family="Poppins"):
    font(cr, size, family)
    cr.move_to(x, y); cr.text_path(txt)
    if shadow:
        cr.save(); cr.translate(6, 7); cr.set_source_rgba(0, 0, 0, 0.45); cr.fill_preserve(); cr.restore()
    cr.set_source_rgb(0.05, 0.05, 0.07); cr.set_line_width(lw); cr.set_line_join(cairo.LINE_JOIN_ROUND); cr.stroke_preserve()
    cr.set_source_rgb(*hexc(col)); cr.fill(); cr.new_path()


def fit(cr, txt, size, maxw, family="Poppins"):
    font(cr, size, family)
    while cr.text_extents(txt)[2] > maxw and size > 30:
        size -= 4; font(cr, size, family)
    return size


def place(cr, seg, cx, cy, zoom, flip=False):
    """Draw a scene with the hero's head near (cx, cy), scaled by zoom (1 = portrait size)."""
    h = N.scene(cairo.Context(cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None)), seg, 2.0, 0.0, 0.0, bg=False)
    OX = (2700 - 1080) / 2
    hx, hy = h[0] + OX, h[1]
    cr.save()
    cr.translate(cx, cy)
    cr.scale(-zoom if flip else zoom, zoom)
    cr.translate(-hx, -hy)
    cr.save(); cr.translate(-500, 0); backdrops.draw(cr, seg["setting"], 2.0, G); cr.restore()
    grade.apply(cr)
    cr.translate(OX, 0)
    if seg["scene"] in ("summit", "closing"):
        N.sunrise(cr, 1.0)
    N.scene(cr, seg, 2.0, 0.6, 0.0, bg=False)
    cr.restore()


def seg(scene, setting, emo):
    return dict(scene=scene, setting=setting, emo=emo, t0=0, dur=3, text="", otalk=0)


def tint(cr, col, a, x0=0, x1=TW):
    cr.set_source_rgba(*col, a); cr.rectangle(x0, 0, x1 - x0, TH); cr.fill()


def side_fade(cr, col, from_x, to_x, a=0.85):
    g = cairo.LinearGradient(from_x, 0, to_x, 0)
    g.add_color_stop_rgba(0, *col, 0); g.add_color_stop_rgba(1, *col, a)
    cr.set_source(g); cr.rectangle(min(from_x, to_x), 0, abs(to_x - from_x) + TW, TH); cr.fill()


def words_block(cr, words, x, y, maxw, pal, rnd, align="left", size=130):
    """Stack 1-3 lines; the longest-word line gets the accent colour."""
    lines = words if isinstance(words, list) else split_lines(words)
    hot = max(range(len(lines)), key=lambda i: len(lines[i])) if len(lines) > 1 else 0
    hot = rnd.choice([hot, len(lines) - 1])
    yy = y
    for i, ln in enumerate(lines):
        sz = fit(cr, ln, size, maxw)
        e = cr.text_extents(ln)
        xx = x if align == "left" else x - e[2] / 2 - e[0]
        text(cr, xx, yy, ln, sz, pal[0] if i == hot else pal[2], lw=max(10, sz // 9))
        yy += sz * 1.02
    return yy


def split_lines(t):
    w = t.split()
    if len(w) <= 2 and len(t) <= 12:
        return [t]
    best = min(range(1, len(w)), key=lambda k: max(len(" ".join(w[:k])), len(" ".join(w[k:]))))
    return [" ".join(w[:best]), " ".join(w[best:])]


def label(cr, x, y, txt, bg, fg, size=46, angle=0.0):
    font(cr, size); e = cr.text_extents(txt)
    cr.save(); cr.translate(x, y); cr.rotate(angle)
    pad = size * 0.32
    cr.set_source_rgb(*hexc(bg))
    r = 12; w, h = e[2] + pad * 2, size * 1.35
    cr.new_sub_path(); cr.arc(w - r, r, r, -math.pi / 2, 0); cr.arc(w - r, h - r, r, 0, math.pi / 2)
    cr.arc(r, h - r, r, math.pi / 2, math.pi); cr.arc(r, r, r, math.pi, 1.5 * math.pi); cr.close_path(); cr.fill()
    cr.set_source_rgb(*hexc(fg)); cr.move_to(pad - e[0], h * 0.72); cr.show_text(txt); cr.new_path()
    cr.restore()


# ---------- layouts ----------

def lay_split(cr, th, pal, rnd):
    for side in (0, 1):
        cr.save(); cr.rectangle(side * TW / 2, 0, TW / 2, TH); cr.clip()
        s = seg(th["right_scene" if side else "left_scene"], th["right_set" if side else "left_set"],
                th["right_emo" if side else "left_emo"])
        place(cr, s, side * TW / 2 + TW / 4, TH * 0.47, rnd.uniform(1.25, 1.5))
        if side == 0:
            tint(cr, (0.1, 0.12, 0.2), 0.45, 0, TW / 2)
            cr.set_source_rgba(0.5, 0.5, 0.55, 0.0)
        cr.restore()
    div = rnd.choice(["bar", "tear", "glow"])
    if div == "bar":
        cr.set_source_rgb(1, 1, 1); cr.rectangle(TW / 2 - 7, 0, 14, TH); cr.fill()
    elif div == "tear":
        cr.set_source_rgb(1, 1, 1); cr.move_to(TW / 2, 0)
        for k in range(13):
            cr.line_to(TW / 2 + (14 if k % 2 else -14), k * TH / 12)
        cr.set_line_width(10); cr.stroke()
    else:
        g = cairo.LinearGradient(TW / 2 - 60, 0, TW / 2 + 60, 0)
        g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(0.5, 1, 1, 1, 0.9); g.add_color_stop_rgba(1, 1, 1, 1, 0)
        cr.set_source(g); cr.rectangle(TW / 2 - 60, 0, 120, TH); cr.fill()
    ang = rnd.uniform(-0.05, 0.05)
    label(cr, rnd.uniform(40, 90), rnd.uniform(36, 70), th["left"], "#3a3f4b", "#ffffff", 50, ang)
    font(cr, 50); e = cr.text_extents(th["right"])
    label(cr, TW - e[2] - rnd.uniform(70, 120), rnd.uniform(36, 70), th["right"], pal[0], "#121212", 50, -ang)
    sz = fit(cr, th["text"], 112, TW - 140); e = cr.text_extents(th["text"])
    text(cr, TW / 2 - e[2] / 2 - e[0], TH - 48, th["text"], sz, pal[2], lw=16)


def lay_hero(cr, th, pal, rnd):
    right = rnd.random() < 0.5            # hero on the left or on the right
    s = seg(th.get("hero_scene", th["right_scene"]), th.get("hero_set", th["right_set"]), th.get("hero_emo", th["right_emo"]))
    hx = TW * (0.70 if right else 0.30)
    place(cr, s, hx, TH * rnd.uniform(0.44, 0.48), rnd.uniform(1.5, 1.7), flip=right)
    dark = pal[3]
    if right:
        side_fade(cr, dark, TW * 0.62, TW * 0.30, 0.9)
    else:
        side_fade(cr, dark, TW * 0.38, TW * 0.70, 0.9)
    x0 = 60 if right else TW * 0.53
    tag = th.get("tag") or th["right"]
    label(cr, x0, 70, tag, pal[1] if pal[1] != "#ffffff" else pal[0], "#121212", 44, rnd.uniform(-0.04, 0.02))
    words_block(cr, th["text"], x0, 300, TW * 0.44, pal, rnd, size=128)


def lay_number(cr, th, pal, rnd):
    s = seg(th["right_scene"], th["right_set"], th["right_emo"])
    place(cr, s, TW * 0.76, TH * 0.40, rnd.uniform(1.55, 1.8))
    side_fade(cr, pal[3], TW * 0.65, TW * 0.15, 0.92)
    big = th.get("number") or next((w for w in (th["right"], th["left"], th["text"]) if any(c.isdigit() for c in w)), th["right"])
    sz = fit(cr, big, 250, TW * 0.58)
    cr.save(); cr.translate(70, TH * 0.52); cr.rotate(rnd.uniform(-0.06, 0.0))
    text(cr, 0, 0, big, sz, pal[0], lw=20)
    cr.restore()
    words_block(cr, th["text"], 76, TH * 0.52 + 120, TW * 0.55, (pal[2], pal[2], pal[2], pal[3]), rnd, size=84)
    label(cr, 70, 54, th["left"], "#ffffff", "#121212", 40, rnd.uniform(-0.03, 0.03))


def lay_duo(cr, th, pal, rnd):
    s = seg(th.get("duo_scene", "friends"), th.get("duo_set", th["right_set"]), th.get("duo_emo", th["right_emo"]))
    place(cr, s, TW * rnd.uniform(0.36, 0.42), TH * 0.60, rnd.uniform(1.0, 1.15))
    g = cairo.LinearGradient(0, 0, 0, TH * 0.55)
    g.add_color_stop_rgba(0, *pal[3], 0.95); g.add_color_stop_rgba(1, *pal[3], 0)
    cr.set_source(g); cr.rectangle(0, 0, TW, TH * 0.55); cr.fill()
    words_block(cr, th["text"], TW / 2, 150, TW - 160, pal, rnd, align="center", size=118)
    font(cr, 42); e = cr.text_extents(th["right"])
    label(cr, TW - e[2] - 90, TH - 110, th["right"], pal[0], "#121212", 42, rnd.uniform(-0.05, 0.05))


LAYOUTS = {"split": lay_split, "hero": lay_hero, "number": lay_number, "duo": lay_duo}


def thumbnail(script, out):
    th = dict(left="BEFORE", right="AFTER", text=script.get("title", "ONE CLIMBS").upper()[:28], left_emo="sad", right_emo="joy",
              left_set="park_night", right_set="rooftop", left_scene="sad", right_scene="summit")
    th.update(script.get("thumb", {}))
    key = zlib.crc32(script.get("id", "x").encode())
    rnd = random.Random(key)
    lay = th.get("layout") or LAYOUT_BY_STYLE.get(script.get("title_style", "")) or list(LAYOUTS)[key % len(LAYOUTS)]
    pal = PALETTES[key % len(PALETTES)]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, TW, TH); cr = cairo.Context(surf)
    cr.set_source_rgb(0, 0, 0); cr.paint()
    LAYOUTS[lay](cr, th, pal, rnd)
    # subtle vignette so it never looks flat
    v = cairo.RadialGradient(TW / 2, TH / 2, TH * 0.45, TW / 2, TH / 2, TW * 0.75)
    v.add_color_stop_rgba(0, 0, 0, 0, 0); v.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    cr.set_source(v); cr.paint()
    surf.write_to_png(out)
    return lay
