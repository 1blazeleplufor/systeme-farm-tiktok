"""Décors de Las Vegas : le Strip et ses casinos néon, les fontaines, la pyramide au faisceau, le désert et la tour."""
import cairo, math, random
import scene as S
import pov as P
from scene import glow, W, H
import decor_commun as D

R = random.Random(91)
NEON = [(1, 0.25, 0.55), (1, 0.8, 0.2), (0.3, 0.9, 1), (0.75, 0.35, 1), (1, 0.45, 0.15)]
LIGHTS = [(1, 0.35, 0.6), (1, 0.8, 0.3), (0.4, 0.9, 1)]
ORDER = ["strip", "fontaines", "pyramide", "desert"]


def casino(c, rr, x, base, w, h, col):
    """Tour d'hôtel-casino + façade basse couverte d'ampoules et d'enseignes."""
    D.tower(c, rr, x + w * 0.15, base - 120, w * 0.7, h, (0.12, 0.09, 0.2), 0.55, cols=rr.choice([(1, 0.85, 0.55), (1, 0.75, 0.5)]))
    c.set_line_width(6); c.move_to(x + w * 0.15, base - 120 - h); c.line_to(x + w * 0.85, base - 120 - h); c.set_source_rgb(*col); c.stroke()
    glow(c, x + w / 2, base - 120 - h, w * 0.6, col, 0.45)
    c.rectangle(x, base - 120, w, 120); c.set_source_rgb(0.1, 0.05, 0.12); c.fill()
    for k in range(int(w / 14)):  # rangées d'ampoules
        for row in (0, 1):
            c.arc(x + 7 + k * 14, base - 112 + row * 96, 3.5, 0, 2 * math.pi); c.set_source_rgb(1, 0.9, 0.55); c.fill()
    c.rectangle(x + 20, base - 90, w - 40, 50); c.set_source_rgb(*col); c.fill()  # enseigne
    c.rectangle(x + 28, base - 82, w - 56, 34); c.set_source_rgb(0.12, 0.05, 0.14); c.fill()
    for k in range(int((w - 70) / 26)):
        c.rectangle(x + 36 + k * 26, base - 76, 16, 22); c.set_source_rgb(*col); c.fill()
    glow(c, x + w / 2, base - 65, w * 0.7, col, 0.4)


def make_far():
    s, c = D.surf(2600, 1100)
    rr = random.Random(2)
    c.move_to(0, 1100)  # montagnes du désert
    for x in range(0, 2601, 20):
        c.line_to(x, 930 - 110 * (0.5 + 0.35 * math.sin(x / 260) + 0.15 * math.sin(x / 83 + 2)))
    c.line_to(2600, 1100); c.close_path(); c.set_source_rgb(0.16, 0.08, 0.22); c.fill()
    for _ in range(140):
        c.arc(rr.uniform(0, 2600), rr.uniform(960, 1060), rr.uniform(0.8, 1.6), 0, 2 * math.pi)
        c.set_source_rgba(*rr.choice(D.SODIUM), rr.uniform(0.4, 0.9)); c.fill()
    return s


def make_near():
    s, c = D.surf(3000, 1100)
    rr = random.Random(4)
    x = 0
    while x < 3000:
        w = rr.uniform(160, 260)
        casino(c, rr, x, 1060, w, rr.uniform(200, 500), rr.choice(NEON))
        x += w + rr.uniform(10, 40)
    return s


def make_bridge():
    """Vue pare-brise : le Strip au bout de la route, avec la grande tour."""
    s, c = D.surf(1600)
    rr = random.Random(5)
    base = 990
    for k, (hx, hh) in enumerate(((250, 420), (430, 560), (980, 500), (1180, 380))):
        casino(c, rr, hx - 100, base, 200, hh, NEON[k % len(NEON)])
    tx = 700  # tour d'observation
    c.move_to(tx - 30, base); c.line_to(tx - 12, base - 760); c.line_to(tx + 12, base - 760); c.line_to(tx + 30, base); c.close_path()
    c.set_source_rgb(0.8, 0.8, 0.86); c.fill()
    c.save(); c.translate(tx, base - 790); c.scale(1, 0.45); c.arc(0, 0, 80, 0, 2 * math.pi); c.restore(); c.set_source_rgb(0.85, 0.85, 0.9); c.fill()
    for k in range(10):
        c.rectangle(tx - 70 + k * 14, base - 796, 8, 10); c.set_source_rgb(0.4, 0.85, 1); c.fill()
    c.rectangle(tx - 5, base - 900, 10, 110); c.set_source_rgb(0.85, 0.85, 0.9); c.fill()
    glow(c, tx, base - 905, 45, (1, 0.2, 0.25), 0.9)
    glow(c, tx, base - 790, 220, (0.4, 0.85, 1), 0.35)
    return s


def make_strip():
    s, c = D.surf(2800)
    rr = random.Random(31)
    x = 0
    while x < 2800:
        w = rr.uniform(260, 380)
        casino(c, rr, x, 1020, w, rr.uniform(380, 820), rr.choice(NEON))
        x += w + rr.uniform(10, 40)
    for px in range(160, 2800, 330):
        D.palm(c, px, 1030, rr.uniform(460, 600), rr.uniform(-30, 30), 0, rim=(1, 0.4, 0.6))
    return s


def make_fontaines():
    s, c = D.surf(2800)
    rr = random.Random(41)
    base = 1000
    # grand hôtel incurvé derrière le bassin
    c.move_to(500, base - 60); c.curve_to(900, base - 640, 1900, base - 640, 2300, base - 60); c.close_path()
    c.set_source_rgb(0.2, 0.17, 0.25); c.fill()
    for row in range(18):
        y = base - 90 - row * 28
        span = 850 * (1 - (row / 22) ** 2)
        for k in range(int(span / 18)):
            if rr.random() < 0.6:
                c.rectangle(1400 - span + k * 36, y, 12, 14); c.set_source_rgba(1, 0.88, 0.6, rr.uniform(0.5, 1)); c.fill()
    glow(c, 1400, base - 300, 700, (1, 0.85, 0.6), 0.2)
    x = 0
    while x < 2800:  # casinos sur les côtés
        w = rr.uniform(240, 320)
        if x + w < 480 or x > 2300:
            casino(c, rr, x, base + 20, w, rr.uniform(300, 600), rr.choice(NEON))
        x += w + 20
    return s


def make_pyramide():
    s, c = D.surf(2800)
    rr = random.Random(51)
    base = 1000
    px = 1400
    c.move_to(px - 480, base + 20); c.line_to(px, base - 460); c.line_to(px + 480, base + 20); c.close_path()
    g = cairo.LinearGradient(px - 480, 0, px + 480, 0)
    g.add_color_stop_rgb(0, 0.08, 0.07, 0.14); g.add_color_stop_rgb(1, 0.18, 0.15, 0.26)
    c.set_source(g); c.fill()
    for row in range(14):  # rangées de fenêtres en biais
        y = base - row * 32
        hw = 480 * (1 - (row * 32 + 20) / 480)
        for k in range(int(hw / 22)):
            if rr.random() < 0.45:
                c.rectangle(px - hw + 10 + k * 44, y - 12, 14, 8); c.set_source_rgba(1, 0.85, 0.55, 0.8); c.fill()
    # faisceau vers le ciel
    g = cairo.LinearGradient(px - 40, 0, px + 40, 0)
    g.add_color_stop_rgba(0, 0.8, 0.9, 1, 0); g.add_color_stop_rgba(0.5, 0.9, 0.95, 1, 0.75); g.add_color_stop_rgba(1, 0.8, 0.9, 1, 0)
    c.rectangle(px - 40, 0, 80, base - 460); c.set_source(g); c.fill()
    glow(c, px, base - 460, 160, (0.9, 0.95, 1), 0.7)
    x = 0
    while x < 2800:
        w = rr.uniform(240, 320)
        if x + w < 850 or x > 1950:
            casino(c, rr, x, base + 20, w, rr.uniform(260, 520), rr.choice(NEON))
        x += w + 20
    return s


def make_desert():
    s, c = D.surf(2800)
    rr = random.Random(61)
    base = 1000
    # la ville au loin qui brille, puis le panneau de bienvenue
    for _ in range(600):
        c.arc(rr.uniform(0, 2800), rr.uniform(base - 160, base - 40), rr.uniform(0.8, 2.2), 0, 2 * math.pi)
        c.set_source_rgba(*rr.choice(NEON + D.SODIUM), rr.uniform(0.4, 1)); c.fill()
    glow(c, 1400, base - 100, 1200, (1, 0.5, 0.4), 0.18)
    c.rectangle(0, base - 40, 2800, 60); c.set_source_rgb(0.12, 0.07, 0.12); c.fill()
    sx = 900  # panneau losange « WELCOME »
    c.rectangle(sx - 10, base - 320, 20, 300); c.set_source_rgb(0.8, 0.8, 0.85); c.fill()
    c.move_to(sx, base - 520); c.line_to(sx + 220, base - 400); c.line_to(sx, base - 280); c.line_to(sx - 220, base - 400); c.close_path()
    c.set_source_rgb(0.95, 0.95, 0.92); c.fill_preserve(); c.set_source_rgb(1, 0.85, 0.3); c.set_line_width(6); c.stroke()
    c.select_font_face(S.FONT_TITLE); c.set_font_size(52)
    e = c.text_extents("WELCOME"); c.move_to(sx - e.x_advance / 2, base - 385); c.set_source_rgb(0.85, 0.1, 0.2); c.show_text("WELCOME")
    glow(c, sx, base - 400, 300, (1, 0.9, 0.6), 0.3)
    for k in range(6):  # cactus / yuccas en silhouette
        cx_ = 200 + k * 470 + rr.uniform(-60, 60)
        c.rectangle(cx_ - 8, base - 140, 16, 120); c.rectangle(cx_ - 38, base - 100, 30, 10); c.rectangle(cx_ - 38, base - 130, 10, 40)
        c.set_source_rgb(0.05, 0.03, 0.07); c.fill()
    return s


SCENES = {"strip": make_strip(), "fontaines": make_fontaines(), "pyramide": make_pyramide(), "desert": make_desert()}
S.SKY = D.sky((0.02, 0.02, 0.1), (0.14, 0.05, 0.26), (0.5, 0.16, 0.42), (1, 0.45, 0.3), moon=(860, 480), stars=90, seed=13, haze=(1, 0.35, 0.55))
S.FAR, S.NEAR, S.BRIDGE = make_far(), make_near(), make_bridge()
D.recolor_blocks(R, [(0.14, 0.08, 0.22), (0.12, 0.08, 0.2)], NEON)
for _b in P.BLOCKS:
    _b["neon"] = R.random() < 0.7
D.roadside_palms(rim=(1, 0.4, 0.6), spacing=13)


def shot_window_scene(c, t, side):
    name = getattr(P, "_SCENE", "strip")
    tt = t * 6
    c.save(); c.translate(0, -120)
    c.set_source_surface(S.SKY, 0, 0); c.paint()
    c.set_source_surface(S.FAR, D.scroll(S.FAR.get_width(), 10, 300, tt, side), 0); c.paint()
    sf = SCENES[name]
    ox = D.scroll(sf.get_width(), 60, 200, tt, side)
    c.set_source_surface(sf, ox, 0); c.paint()
    if name == "fontaines":
        D.water(c, 1000, t, side, NEON, moon_x=None)
        ph = (t * 0.9) % 1  # jets d'eau qui montent et redescendent
        for k in range(14):
            x = ox + 900 + k * 75
            if -50 < x < W + 50:
                hgt = 340 * math.sin(math.pi * ((ph + k * 0.07) % 1))
                g = cairo.LinearGradient(0, 1000 - hgt, 0, 1000)
                g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(1, 0.85, 0.92, 1, 0.75)
                c.move_to(x - 6, 1000); c.curve_to(x - 4, 1000 - hgt * 0.6, x - 1, 1000 - hgt, x, 1000 - hgt)
                c.curve_to(x + 1, 1000 - hgt, x + 4, 1000 - hgt * 0.6, x + 6, 1000); c.close_path(); c.set_source(g); c.fill()
        D.railing(c, t, side)
    elif name == "desert":
        c.rectangle(0, 1000, W, 600); c.set_source_rgb(0.08, 0.05, 0.09); c.fill()
        for k in range(10):
            x = (k * 140 - side * t * 1500) % 1400 - 160
            c.rectangle(x, 1090, 70, 8); c.set_source_rgba(1, 0.85, 0.4, 0.5); c.fill()
    else:
        D.street(c, t, side, NEON)
        if name == "strip":
            for k in range(2):
                x = (k * 720 - side * t * 520) % 1500 - 260
                D.palm(c, x, 1330, 880, -side * 40, 10 * math.sin(t + k), rim=(1, 0.4, 0.6))
    if name != "desert":
        D.lamps(c, t, side, (1, 0.6, 0.5))
    D.cars(c, t, side)
    c.restore()


P.shot_window = shot_window_scene
