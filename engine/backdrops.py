"""Background settings for the One Climbs story scenes. draw(cr, name, t, G) paints the whole frame
behind the characters; G is the floor line (y). Every setting is drawn by code, 1080x1920.
Settings: park, park_night, gym, bedroom, club, street, office, rooftop, beach"""
import math, random
import cairocffi as cairo

W, H = 1080, 1920
NAMES = ["park", "park_night", "gym", "bedroom", "club", "street", "office", "rooftop", "beach", "hospital", "church", "school", "kitchen"]


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def grad(cr, stops, y0=0, y1=H, x0=None):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for o, c in stops:
        g.add_color_stop_rgb(o, *hexc(c))
    cr.set_source(g)
    cr.rectangle(0, y0, W, y1 - y0)
    cr.fill()


def glow(cr, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, a)
    g.add_color_stop_rgba(1, *col, 0)
    cr.set_source(g)
    cr.arc(x, y, r, 0, 2 * math.pi)
    cr.fill()


def rect(cr, x, y, w, h, col, a=1.0):
    cr.set_source_rgba(*hexc(col), a)
    cr.rectangle(x, y, w, h)
    cr.fill()


def floor(cr, G, top, bottom, line=None):
    grad(cr, [(0, top), (1, bottom)], G, H)
    if line:
        rect(cr, 0, G, W, 10, line)


def tree(cr, x, G, s, trunk, leaves):
    cr.set_source_rgb(*hexc(trunk))
    cr.move_to(x - 16 * s, G); cr.line_to(x - 9 * s, G - 330 * s); cr.line_to(x + 9 * s, G - 330 * s); cr.line_to(x + 16 * s, G)
    cr.close_path(); cr.fill()
    for dx, dy, r in ((0, -420, 130), (-90, -340, 95), (90, -350, 100), (0, -540, 95), (-60, -480, 85), (70, -470, 90)):
        cr.set_source_rgb(*hexc(leaves))
        cr.arc(x + dx * s, G + dy * s, r * s, 0, 2 * math.pi); cr.fill()


def lamp_post(cr, x, G, on=1.0):
    rect(cr, x - 6, G - 520, 12, 520, "#1d2230")
    rect(cr, x - 6, G - 524, 70, 12, "#1d2230")
    glow(cr, x + 58, G - 505, 220, (1, 0.85, 0.55), 0.45 * on)
    cr.set_source_rgba(1, 0.9, 0.6, 0.06 * on)
    cr.move_to(x + 40, G - 505); cr.line_to(x + 80, G - 505); cr.line_to(x + 230, G); cr.line_to(x - 110, G); cr.close_path(); cr.fill()


# ------------------------------------------------------------------------------------------------ settings
def park(cr, t, G, night=False):
    if night:
        grad(cr, [(0, "#0b1230"), (0.6, "#1d2a55"), (1, "#2c3a66")], 0, G)
        r = random.Random(3)
        for i in range(70):
            cr.set_source_rgba(1, 1, 1, r.uniform(0.3, 0.9) * (0.7 + 0.3 * math.sin(t * 2 + i)))
            cr.arc(r.uniform(0, W), r.uniform(0, G - 500), r.uniform(1, 2.6), 0, 2 * math.pi); cr.fill()
        glow(cr, 820, 330, 160, (1, 1, 0.9), 0.5)
        cr.set_source_rgb(*hexc("#f4f1df")); cr.arc(820, 330, 52, 0, 2 * math.pi); cr.fill()
    else:
        grad(cr, [(0, "#5fa8e8"), (0.65, "#a9d6f5"), (1, "#e8f4ff")], 0, G)
        glow(cr, 860, 300, 260, (1, 0.95, 0.75), 0.7)
        for k, (cx, cy) in enumerate(((200, 330), (640, 240), (980, 420))):  # drifting clouds
            x = (cx + t * 12 * (1 + k * 0.3)) % (W + 300) - 150
            for dx, r in ((-50, 45), (0, 62), (55, 48)):
                cr.set_source_rgba(1, 1, 1, 0.85); cr.arc(x + dx, cy, r, 0, 2 * math.pi); cr.fill()
    hill = "#2c4d3a" if not night else "#14261e"
    cr.set_source_rgb(*hexc(hill))
    cr.move_to(0, G - 160); cr.curve_to(300, G - 300, 650, G - 170, W, G - 260); cr.line_to(W, G); cr.line_to(0, G); cr.close_path(); cr.fill()
    leaves, trunk = ("#2f6b45", "#4a3426") if not night else ("#173826", "#20160f")
    tree(cr, 120, G, 1.0, trunk, leaves)
    tree(cr, 960, G, 0.85, trunk, leaves)
    # bench + path
    rect(cr, 700, G - 120, 240, 16, "#5b3b28" if not night else "#2a1c13")
    rect(cr, 700, G - 185, 240, 14, "#5b3b28" if not night else "#2a1c13")
    for bx in (715, 915):
        rect(cr, bx, G - 120, 12, 120, "#3b2a1e")
    if night:
        lamp_post(cr, 520, G)
    floor(cr, G, "#3f7a4a" if not night else "#16301f", "#2a5634" if not night else "#0c1a11", "#4f8f5a" if not night else "#1e3d28")
    rect(cr, 0, G + 120, W, 70, "#c9b58f" if not night else "#3b3528", 0.7)


def gym(cr, t, G):
    grad(cr, [(0, "#2b2f3a"), (1, "#3d4352")], 0, G)
    for x in range(-60, W + 100, 270):  # high windows
        rect(cr, x + 40, 160, 190, 120, "#7d93b8", 0.35)
    rect(cr, 0, 300, W, 18, "#1f232c")
    for x in (160, 540, 920):  # ceiling lights
        rect(cr, x - 90, 330, 180, 14, "#f2f2ea")
        glow(cr, x, 345, 260, (1, 1, 0.95), 0.25)
    # wall stripe + mirrors
    rect(cr, 0, G - 420, W, 26, "#e2a340")
    for x in (60, 420, 780):
        rect(cr, x, G - 380, 260, 300, "#9fb3cf", 0.18)
    # dumbbell rack
    rect(cr, 40, G - 150, 330, 14, "#15171d")
    for i in range(6):
        cx = 70 + i * 52
        rect(cr, cx - 16, G - 182, 32, 34, "#262a33"); rect(cr, cx - 4, G - 170, 8, 10, "#9aa0ab")
    # weight bench + barbell
    rect(cr, 760, G - 110, 220, 22, "#a8332e")
    rect(cr, 780, G - 88, 14, 88, "#15171d"); rect(cr, 945, G - 88, 14, 88, "#15171d")
    rect(cr, 690, G - 260, 360, 10, "#c9ccd3")
    for px in (700, 1020):
        rect(cr, px - 14, G - 300, 28, 90, "#15171d")
    floor(cr, G, "#8a5a36", "#5a3a22", "#b07a4a")
    for x in range(0, W, 120):
        cr.set_source_rgba(0, 0, 0, 0.12); cr.rectangle(x, G + 10, 3, H - G); cr.fill()


def bedroom(cr, t, G):
    grad(cr, [(0, "#1d2040"), (1, "#2c2f5c")], 0, G)
    rect(cr, 90, 640, 320, 300, "#0e1028")
    r = random.Random(9)
    for i in range(30):
        cr.set_source_rgba(1, 1, 1, r.uniform(0.2, 0.7)); cr.arc(r.uniform(100, 400), r.uniform(650, 930), 1.6, 0, 2 * math.pi); cr.fill()
    cr.set_source_rgba(0.6, 0.65, 0.85, 0.9); cr.set_line_width(10); cr.rectangle(90, 640, 320, 300); cr.stroke()
    cr.move_to(250, 640); cr.line_to(250, 940); cr.stroke()
    glow(cr, 830, G - 260, 260, (1, 0.75, 0.45), 0.35)  # bedside lamp
    rect(cr, 760, G - 160, 150, 160, "#3a2c2a")
    cr.set_source_rgb(*hexc("#f2d39a")); cr.move_to(790, G - 320); cr.line_to(880, G - 320); cr.line_to(860, G - 250); cr.line_to(810, G - 250); cr.close_path(); cr.fill()
    rect(cr, 831, G - 250, 8, 90, "#6b5a4a")
    for i, c in enumerate(("#8b5cf6", "#22d3ee", "#f472b6")):  # posters
        rect(cr, 520 + i * 80, 700, 60, 90, c, 0.55)
    floor(cr, G, "#2a2340", "#17142a", "#3a3158")
    rect(cr, 300, G + 60, 480, 60, "#5a3d6b", 0.6)  # rug


def club(cr, t, G):
    grad(cr, [(0, "#07040f"), (1, "#160a2a")], 0, G)
    cols = [(1, 0.2, 0.6), (0.2, 0.8, 1), (0.7, 0.3, 1), (1, 0.8, 0.2)]
    for i, c in enumerate(cols):  # sweeping beams
        a = math.sin(t * 1.3 + i * 1.7) * 0.6
        x0 = 140 + i * 270
        cr.save(); cr.translate(x0, 150); cr.rotate(a)
        g = cairo.LinearGradient(0, 0, 0, 1500)
        g.add_color_stop_rgba(0, *c, 0.45); g.add_color_stop_rgba(1, *c, 0)
        cr.set_source(g); cr.move_to(-8, 0); cr.line_to(8, 0); cr.line_to(120, 1500); cr.line_to(-120, 1500); cr.close_path(); cr.fill()
        cr.restore()
        glow(cr, x0, 150, 60, c, 0.8)
    # disco ball
    glow(cr, W / 2, 330, 180, (1, 1, 1), 0.25)
    cr.set_source_rgb(0.8, 0.8, 0.85); cr.arc(W / 2, 330, 60, 0, 2 * math.pi); cr.fill()
    for k in range(10):
        cr.set_source_rgba(1, 1, 1, 0.5 + 0.5 * math.sin(t * 6 + k)); cr.rectangle(W / 2 - 50 + (k % 5) * 20, 300 + (k // 5) * 30, 10, 10); cr.fill()
    # DJ booth
    rect(cr, 330, G - 260, 420, 160, "#1a1030")
    for i in range(12):
        lv = 0.5 + 0.5 * math.sin(t * 8 + i * 0.9)
        rect(cr, 350 + i * 33, G - 140 - 80 * lv, 22, 80 * lv, "#ff3fa4" if i % 2 else "#3fd6ff", 0.9)
    floor(cr, G, "#120a20", "#050208")
    for i in range(8):  # glowing floor tiles
        for j in range(4):
            c = cols[(i + j + int(t * 2)) % 4]
            cr.set_source_rgba(*c, 0.18); cr.rectangle(i * 135 + 4, G + 14 + j * 100, 127, 92); cr.fill()


def street(cr, t, G):
    grad(cr, [(0, "#141a33"), (0.7, "#2d3557"), (1, "#3b3f60")], 0, G)
    r = random.Random(11)
    x = -40
    while x < W:
        bw, bh = r.uniform(140, 260), r.uniform(500, 1100)
        rect(cr, x, G - bh, bw, bh, "#1a1f35")
        for yy in range(int(G - bh + 40), int(G - 80), 70):
            for xx in range(int(x + 20), int(x + bw - 30), 50):
                if r.random() < 0.55:
                    rect(cr, xx, yy, 28, 38, "#ffd27a", 0.55)
        x += bw + 10
    lamp_post(cr, 140, G); lamp_post(cr, 760, G)
    # passing car lights
    cx = (t * 380) % (W + 600) - 300
    glow(cr, cx, G + 40, 120, (1, 0.9, 0.7), 0.35)
    floor(cr, G, "#262a3a", "#14161f", "#3a3f55")
    for i in range(6):  # road markings
        rect(cr, i * 200 + 30 - (t * 120) % 200, G + 160, 110, 12, "#d9d2a8", 0.6)


def office(cr, t, G):
    grad(cr, [(0, "#d9dde4"), (1, "#bfc6d1")], 0, G)
    rect(cr, 0, 260, W, 520, "#8fb3d9")  # glass wall with skyline
    r = random.Random(5)
    for i in range(10):
        bx, bh = r.uniform(0, W), r.uniform(150, 420)
        rect(cr, bx, 780 - bh, r.uniform(70, 140), bh, "#6b86a6", 0.6)
    for x in range(0, W + 1, 216):
        rect(cr, x - 6, 260, 12, 520, "#e9edf2")
    rect(cr, 0, 770, W, 16, "#e9edf2")
    for x in (180, 560, 900):  # desks with monitors
        rect(cr, x - 130, G - 230, 260, 18, "#e6e2da")
        rect(cr, x - 120, G - 212, 14, 212, "#8a8f98"); rect(cr, x + 106, G - 212, 14, 212, "#8a8f98")
        rect(cr, x - 60, G - 340, 120, 80, "#20242c"); rect(cr, x - 54, G - 334, 108, 68, "#4aa3ff", 0.5 + 0.2 * math.sin(t * 2 + x))
        rect(cr, x - 8, G - 260, 16, 30, "#20242c")
    floor(cr, G, "#9aa1ad", "#6b7280", "#b6bcc6")


def rooftop(cr, t, G):
    grad(cr, [(0, "#1a2236"), (0.6, "#3a4258"), (1, "#0c0f18")], 0, H)
    r = random.Random(4)
    for i in range(14):
        bx, bw, bh = r.uniform(-50, 1050), r.uniform(70, 160), r.uniform(250, 700)
        rect(cr, bx, G - 180 - bh, bw, bh + 200, "#1f2433", 0.55)
        for k in range(int(bh / 60)):
            rect(cr, bx + 14, G - 160 - bh + k * 60, bw - 28, 8, "#ffd98a", 0.10)
    rect(cr, 0, G, W, H - G, "#20242f"); rect(cr, 0, G, W, 26, "#2c3140")
    for x in range(0, W, 90):
        rect(cr, x, G + 6, 45, 12, "#e6c04a", 0.35)


def beach(cr, t, G):
    grad(cr, [(0, "#ff9a6b"), (0.45, "#ffc98b"), (0.7, "#ffe2b0")], 0, G - 260)
    glow(cr, W / 2, G - 300, 300, (1, 0.85, 0.5), 0.6)
    cr.set_source_rgb(*hexc("#ffdb8a")); cr.arc(W / 2, G - 300, 90, math.pi, 2 * math.pi); cr.fill()
    grad(cr, [(0, "#2f6f9a"), (1, "#4b9ac2")], G - 300, G)
    for i in range(8):  # waves
        y = G - 280 + i * 36
        cr.set_source_rgba(1, 1, 1, 0.25); cr.set_line_width(4)
        cr.move_to(0, y)
        for x in range(0, W + 40, 40):
            cr.line_to(x, y + 6 * math.sin(x * 0.03 + t * 2 + i))
        cr.stroke()
    # palm
    cr.set_source_rgb(*hexc("#3b2a1c")); cr.set_line_width(26)
    cr.move_to(930, G + 40); cr.curve_to(900, G - 250, 960, G - 450, 900, G - 620); cr.stroke()
    for a in (-2.6, -2.0, -1.2, -0.6, 0.1):
        cr.save(); cr.translate(900, G - 620); cr.rotate(a + 0.05 * math.sin(t * 2))
        cr.set_source_rgb(*hexc("#2f6b3d")); cr.scale(1, 0.28); cr.arc(110, 0, 120, 0, 2 * math.pi); cr.restore(); cr.fill()
    floor(cr, G, "#e8c98f", "#cfa865")



def hospital(cr, t, G):
    grad(cr, [(0, "#dfe9ee"), (1, "#c3d3db")], 0, G)
    rect(cr, 0, G - 520, W, 14, "#9fb7c4")
    rect(cr, 640, 560, 330, 260, "#a9cbe0")   # window
    cr.set_source_rgba(1, 1, 1, 0.9); cr.set_line_width(10); cr.rectangle(640, 560, 330, 260); cr.stroke()
    cr.move_to(805, 560); cr.line_to(805, 820); cr.stroke()
    # heart monitor with a moving pulse
    rect(cr, 90, 640, 230, 160, "#1b2430"); cr.set_source_rgba(0.3, 1, 0.5, 0.95); cr.set_line_width(4)
    cr.move_to(100, 720)
    for i in range(0, 211, 6):
        u = ((i + t * 120) % 70)
        y = 720 - (40 if 30 < u < 34 else (-25 if 34 <= u < 38 else 0))
        cr.line_to(100 + i, y)
    cr.stroke()
    rect(cr, 200, 800, 10, G - 800, "#7d8a95")   # IV stand
    rect(cr, 175, 590, 60, 80, "#e8f2f8"); rect(cr, 205, 670, 3, 140, "#9ac0d8")
    # bed
    rect(cr, 330, G - 230, 520, 40, "#f4f7f9"); rect(cr, 330, G - 190, 520, 20, "#8fa5b3")
    rect(cr, 340, G - 170, 14, 170, "#8fa5b3"); rect(cr, 826, G - 170, 14, 170, "#8fa5b3")
    rect(cr, 330, G - 330, 16, 140, "#8fa5b3"); rect(cr, 360, G - 268, 140, 40, "#ffffff")
    floor(cr, G, "#b9c6cc", "#93a3ab", "#d7e1e6")
    for x in range(0, W, 160):
        cr.set_source_rgba(0, 0, 0, 0.06); cr.rectangle(x, G + 10, 3, H - G); cr.fill()


def church(cr, t, G):
    grad(cr, [(0, "#2a1f2e"), (1, "#4a3640")], 0, G)
    for k, x in enumerate((120, 440, 760)):   # stained glass windows
        cr.save(); cr.translate(x + 100, 560)
        cr.move_to(-90, 320); cr.line_to(-90, 0); cr.arc(0, 0, 90, math.pi, 2 * math.pi); cr.line_to(90, 320); cr.close_path()
        cr.restore()
        g = cairo.LinearGradient(x, 470, x + 200, 880)
        for o, c in ((0, "#e94f64"), (0.33, "#f6c24a"), (0.66, "#4aa3e9"), (1, "#7d4ae9")):
            g.add_color_stop_rgb(o, *hexc(c))
        cr.set_source(g); cr.fill()
        glow(cr, x + 100, 700, 260, (1, 0.85, 0.6), 0.18 + 0.05 * math.sin(t + k))
    # light rays
    cr.set_source_rgba(1, 0.9, 0.7, 0.06)
    for x in (220, 540, 860):
        cr.move_to(x - 60, 880); cr.line_to(x + 60, 880); cr.line_to(x + 260, G); cr.line_to(x - 40, G); cr.close_path(); cr.fill()
    # cross + pews
    rect(cr, W / 2 - 10, 260, 20, 150, "#d9b36a"); rect(cr, W / 2 - 50, 300, 100, 18, "#d9b36a")
    for i in range(3):
        y = G - 140 + i * 0
        rect(cr, 40 + i * 360, G - 150, 300, 20, "#5a3b2a"); rect(cr, 40 + i * 360, G - 60, 300, 18, "#5a3b2a")
        rect(cr, 50 + i * 360, G - 150, 14, 150, "#3b261b"); rect(cr, 316 + i * 360, G - 150, 14, 150, "#3b261b")
    floor(cr, G, "#5a2c2c", "#2e1616", "#7a3a3a")


def school(cr, t, G):
    grad(cr, [(0, "#f2e6c9"), (1, "#e0cfa8")], 0, G)
    rect(cr, 120, 470, 840, 420, "#2f4a3a")   # chalkboard
    cr.set_source_rgba(0.6, 0.45, 0.3, 1); cr.set_line_width(18); cr.rectangle(120, 470, 840, 420); cr.stroke()
    cr.set_source_rgba(1, 1, 1, 0.75); cr.set_line_width(4)
    cr.move_to(180, 560); cr.line_to(420, 560); cr.move_to(180, 620); cr.line_to(520, 620); cr.move_to(180, 680); cr.line_to(360, 680); cr.stroke()
    cr.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); cr.set_font_size(64)
    cr.move_to(620, 640); cr.show_text("A + B = ?"); cr.new_path()
    rect(cr, 900, 280, 100, 100, "#ffffff"); cr.set_source_rgba(0.1, 0.1, 0.1, 1); cr.set_line_width(5)
    cr.arc(950, 330, 44, 0, 2 * math.pi); cr.stroke(); cr.move_to(950, 330); cr.line_to(950 + 30 * math.cos(t), 330 + 30 * math.sin(t)); cr.stroke()
    for x in (90, 430, 770):   # desks
        rect(cr, x, G - 170, 220, 18, "#b07a4a"); rect(cr, x + 10, G - 152, 12, 152, "#6b4a2e"); rect(cr, x + 198, G - 152, 12, 152, "#6b4a2e")
        rect(cr, x + 60, G - 200, 90, 32, "#3a6fb0")
    floor(cr, G, "#a8a49a", "#7f7b72", "#c4c0b6")


def kitchen(cr, t, G):
    grad(cr, [(0, "#3a3350"), (1, "#4c4466")], 0, G)
    glow(cr, W / 2, 330, 300, (1, 0.85, 0.55), 0.35)
    rect(cr, W / 2 - 4, 0, 8, 300, "#222222"); cr.set_source_rgb(*hexc("#f2d39a")); cr.arc(W / 2, 320, 40, math.pi, 2 * math.pi); cr.fill()
    rect(cr, 0, G - 330, W, 20, "#2a2438")   # counter + cabinets
    for x in range(20, W, 210):
        rect(cr, x, 560, 180, 220, "#5c5478"); rect(cr, x + 80, 650, 20, 40, "#cfc7e8")
    rect(cr, 280, G - 210, 520, 26, "#8b5a3c")   # table
    rect(cr, 300, G - 184, 16, 184, "#5a3a26"); rect(cr, 764, G - 184, 16, 184, "#5a3a26")
    rect(cr, 360, G - 250, 60, 40, "#e9e3f8"); rect(cr, 640, G - 246, 90, 36, "#ffffff", 0.9)  # mug + papers
    floor(cr, G, "#2a2438", "#17131f", "#3c3450")

def draw(cr, name, t, G):
    if name == "park": park(cr, t, G)
    elif name == "park_night": park(cr, t, G, night=True)
    elif name == "gym": gym(cr, t, G)
    elif name == "bedroom": bedroom(cr, t, G)
    elif name == "club": club(cr, t, G)
    elif name == "street": street(cr, t, G)
    elif name == "office": office(cr, t, G)
    elif name == "rooftop": rooftop(cr, t, G)
    elif name == "beach": beach(cr, t, G)
    elif name == "hospital": hospital(cr, t, G)
    elif name == "church": church(cr, t, G)
    elif name == "school": school(cr, t, G)
    elif name == "kitchen": kitchen(cr, t, G)


if __name__ == "__main__":  # contact sheet of every setting
    import sys
    from PIL import Image
    import io
    tiles = []
    for n in NAMES:
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
        draw(c, n, 3.0, 1380)
        b = io.BytesIO(); s.write_to_png(b); tiles.append(Image.open(io.BytesIO(b.getvalue())).convert("RGB").resize((270, 480)))
    sh = Image.new("RGB", (270 * len(tiles), 480))
    for i, im in enumerate(tiles): sh.paste(im, (i * 270, 0))
    sh.save(sys.argv[1] if len(sys.argv) > 1 else "backdrops.jpg", quality=85)
