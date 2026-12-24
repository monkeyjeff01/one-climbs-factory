"""The cast of the stories: people who appear next to Sam (dad, mom, friend, boss, kid, grandma...) and animals.
A story line can say  "with": "dad"  (and "pet": "dog") and the scene draws that character with its own look."""
import math
import cairocffi as cairo
from hands import draw, walk, emo

LOOKS = {   # col = body colour (never the hero's pure white, so no orange vest), scale = size relative to Sam
    "dad":     dict(col=(0.86, 0.86, 0.89), scale=1.04, hair="grey", glasses=True, mustache=True, hunch=0.06),
    "mom":     dict(col=(0.89, 0.88, 0.90), scale=0.97, hair="bun", hair_col="#5a4a44"),
    "grandma": dict(col=(0.88, 0.87, 0.89), scale=0.9, hair="bun_grey", glasses=True, hunch=0.12),
    "grandpa": dict(col=(0.86, 0.86, 0.88), scale=0.94, hair="grey", glasses=True, beard=True, hunch=0.12),
    "friend":  dict(col=(0.84, 0.86, 0.90), scale=1.0, cap="#3a86ff"),
    "leo":     dict(col=(0.84, 0.86, 0.90), scale=1.0, hair="curly"),
    "sister":  dict(col=(0.90, 0.88, 0.90), scale=0.93, hair="bun", hair_col="#2b2b30"),
    "boss":    dict(col=(0.82, 0.83, 0.86), scale=1.06, hair="short", tie="#c0392b"),
    "coworker": dict(col=(0.84, 0.85, 0.88), scale=0.98, hair="short", hair_col="#6b5a4e"),
    "kid":     dict(col=(0.90, 0.90, 0.93), scale=0.68, hair="short", hair_col="#3b3b40"),
    "doctor":  dict(col=(0.92, 0.93, 0.95), scale=1.0, hair="short", glasses=True),
    "coach":   dict(col=(0.83, 0.84, 0.87), scale=1.05, cap="#e63946"),
}


def look(name):
    return LOOKS.get(name, LOOKS["friend"])


def person(cr, name, P, x, g, scale, face, mirror=False):
    """Draw a cast member; returns the joints in screen coords."""
    L = look(name)
    f = dict(face or {}); f["look"] = L
    if L.get("hunch"):
        h = L["hunch"]
        P = dict(P, sh=(P["sh"][0] + 40 * h, P["sh"][1] + 8 * h), head=(P["head"][0] + 70 * h, P["head"][1] + 12 * h))
    return draw(cr, P, x, g, scale=scale * L["scale"], mirror=mirror, col=L["col"], face=f)


def dog(cr, x, g, scale, t, mirror=False, moving=False, happy=True):
    """A friendly side-view dog (faces right) with a wagging tail and a bouncy walk."""
    cr.save(); cr.translate(x, g); cr.scale(-scale if mirror else scale, scale)
    col = (0.80, 0.80, 0.83); dark = (0.62, 0.62, 0.66)
    ph = t * 9 if moving else 0
    bob = -abs(math.sin(ph)) * 6 if moving else 2 * math.sin(t * 2)
    rg = cairo.RadialGradient(0, 4, 0, 0, 4, 90)
    rg.add_color_stop_rgba(0, 0, 0, 0, .28); rg.add_color_stop_rgba(1, 0, 0, 0, 0)
    cr.save(); cr.scale(1, .2); cr.set_source(rg); cr.arc(0, 20, 90, 0, 6.29); cr.fill(); cr.restore()
    cr.set_line_cap(cairo.LINE_CAP_ROUND)
    def cap(pts, w, c):
        for lw, cc in ((w + 8, (0, 0, 0)), (w, c)):
            cr.move_to(*pts[0]); [cr.line_to(*q) for q in pts[1:]]; cr.set_line_width(lw); cr.set_source_rgb(*cc); cr.stroke()
    for k, (lx, off) in enumerate(((-45, 0), (40, math.pi))):        # back legs (darker), then body
        a = 18 * math.sin(ph + off) if moving else 0
        cap([(lx, -60 + bob), (lx + a * 0.6, -28), (lx + a, 0)], 16, dark)
    wag = math.sin(t * (14 if happy else 4)) * (0.6 if happy else 0.2)
    cr.save(); cr.translate(-62, -78 + bob); cr.rotate(-0.9 + wag)
    cap([(0, 0), (0, -48)], 12, col); cr.restore()
    cap([(-55, -72 + bob), (45, -72 + bob)], 46, col)                     # body
    for k, (lx, off) in enumerate(((-35, math.pi), (52, 0))):           # front legs
        a = 18 * math.sin(ph + off) if moving else 0
        cap([(lx, -60 + bob), (lx + a * 0.6, -28), (lx + a, 0)], 16, col)
    hx, hy = 78, -112 + bob + (3 * math.sin(t * 3) if not moving else 0)
    cr.arc(hx, hy, 34, 0, 6.29); cr.set_source_rgb(0, 0, 0); cr.fill()
    cr.arc(hx, hy, 30, 0, 6.29); cr.set_source_rgb(*col); cr.fill()
    cr.save(); cr.translate(hx + 26, hy + 8); cr.scale(1.3, 0.85); cr.arc(0, 0, 14, 0, 6.29); cr.restore()
    cr.set_source_rgb(0, 0, 0); cr.set_line_width(4); cr.stroke_preserve(); cr.set_source_rgb(*col); cr.fill()
    cr.arc(hx + 44, hy + 4, 6, 0, 6.29); cr.set_source_rgb(0.08, 0.08, 0.1); cr.fill()      # nose
    cr.arc(hx + 10, hy - 6, 5, 0, 6.29); cr.fill()                                             # eye
    cr.save(); cr.translate(hx - 14, hy - 14); cr.rotate(0.5 + 0.15 * math.sin(t * 5))      # floppy ear
    cr.move_to(0, 0); cr.curve_to(-6, 22, -2, 40, 8, 44); cr.curve_to(16, 30, 14, 10, 8, 0); cr.close_path()
    cr.set_source_rgb(0, 0, 0); cr.set_line_width(4); cr.stroke_preserve(); cr.set_source_rgb(*dark); cr.fill(); cr.restore()
    if happy:
        cr.move_to(hx + 26, hy + 18); cr.curve_to(hx + 30, hy + 30, hx + 36, hy + 30, hx + 38, hy + 22)
        cr.set_source_rgb(0.95, 0.45, 0.5); cr.set_line_width(7); cr.stroke()
    cr.restore()
