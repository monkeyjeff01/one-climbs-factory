"""Cinematic grade for the backgrounds: muted, almost monochrome world with soft depth haze,
so the white hero (and his orange vest) is the only strong colour on screen."""
import cairocffi as cairo

GRADE = {"on": True, "sat": 0.85, "haze": 0.22, "tint": (0.82, 0.86, 0.92)}


def apply(cr, horizon_y=None, h=None):
    if not GRADE["on"]:
        return
    cr.save()
    cr.identity_matrix()
    cr.set_operator(cairo.OPERATOR_HSL_SATURATION)      # pull colour out of everything painted so far
    cr.set_source_rgb(0.5, 0.5, 0.5)
    cr.paint_with_alpha(GRADE["sat"])
    cr.set_operator(cairo.OPERATOR_SOFT_LIGHT)           # gentle cool cast
    cr.set_source_rgb(*GRADE["tint"])
    cr.paint_with_alpha(0.35)
    cr.set_operator(cairo.OPERATOR_OVER)
    tgt = cr.get_target()
    H = tgt.get_height() if hasattr(tgt, "get_height") else 1920
    W = tgt.get_width() if hasattr(tgt, "get_width") else 1080
    g = cairo.LinearGradient(0, 0, 0, H)                   # depth haze: lighter towards the horizon
    g.add_color_stop_rgba(0, 1, 1, 1, 0)
    g.add_color_stop_rgba(0.55, 0.92, 0.93, 0.95, GRADE["haze"])
    g.add_color_stop_rgba(0.75, 0.92, 0.93, 0.95, GRADE["haze"] * 0.6)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.12)
    cr.set_source(g); cr.rectangle(0, 0, W, H); cr.fill()
    cr.restore()
