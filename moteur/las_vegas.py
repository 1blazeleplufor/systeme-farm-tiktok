"""Décors de Las Vegas : le Strip et ses casinos néon, les fontaines, la pyramide au faisceau, le désert et la tour."""
import cairo, math, random
import scene as S
import pov as P
from scene import glow, W, H
import decor_commun as D

R = random.Random(91)
NEON = [(1, 0.25, 0.55), (1, 0.8, 0.2), (0.3, 0.9, 1), (0.75, 0.35, 1), (1, 0.45, 0.15)]
LIGHTS = [(1, 0.35, 0.6), (1, 0.8, 0.3), (0.4, 0.9, 1)]
ORDER = ["welcome", "fontaines", "luxor", "sphere"]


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


# =============================================================== v2 : un monument entier par vitre (méthode Paris v2)
def welcome_sign(c, cx, base, t):
    """Panneau « Welcome to Fabulous Las Vegas » : losange blanc, ampoules qui courent, étoile rouge."""
    w, h = 560, 340
    top = base - 450
    for sx in (-1, 1):  # deux poteaux
        c.rectangle(cx + sx * 120 - 9, top + h - 20, 18, base - top - h + 20); c.set_source_rgb(0.75, 0.75, 0.8); c.fill()
    glow(c, cx, top + h / 2, w, (1, 0.95, 0.8), 0.35)
    c.move_to(cx, top); c.line_to(cx + w / 2, top + h * 0.42); c.line_to(cx, top + h); c.line_to(cx - w / 2, top + h * 0.42); c.close_path()
    c.set_source_rgb(0.96, 0.95, 0.9); c.fill()
    pts = []
    corners = [(cx, top + 14), (cx + w / 2 - 24, top + h * 0.42), (cx, top + h - 14), (cx - w / 2 + 24, top + h * 0.42)]
    for k in range(4):
        a, b = corners[k], corners[(k + 1) % 4]
        for q in range(10):
            u = q / 10
            pts.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
    D.bulbs(c, pts, t, (1, 0.85, 0.35), 6)
    c.select_font_face(S.FONT_SUB); c.set_font_size(26)
    for txt, y, sz, col in (("WELCOME", top + h * 0.37, 56, (0.85, 0.1, 0.2)), ("TO FABULOUS", top + h * 0.5, 26, (0.15, 0.3, 0.75)),
                            ("LAS VEGAS", top + h * 0.67, 50, (0.85, 0.1, 0.2))):
        c.select_font_face(S.FONT_TITLE); c.set_font_size(sz)
        e = c.text_extents(txt); c.move_to(cx - e.x_advance / 2, y); c.set_source_rgb(*col); c.show_text(txt)
    sy = top - 40  # étoile rouge
    c.move_to(cx, sy - 40)
    for j in range(1, 10):
        a = -math.pi / 2 + j * math.pi / 5
        r = 40 if j % 2 == 0 else 17
        c.line_to(cx + r * math.cos(a), sy + r * math.sin(a))
    c.close_path(); c.set_source_rgb(0.9, 0.12, 0.2); c.fill()
    glow(c, cx, sy, 70, (1, 0.2, 0.3), 0.6 if int(t * 3) % 2 else 0.3)


def strat(c, cx, base, h):
    """Tour Strat au loin : fût élancé, nacelle lumineuse, flèche."""
    c.move_to(cx - 22, base); c.line_to(cx - 9, base - h); c.line_to(cx + 9, base - h); c.line_to(cx + 22, base); c.close_path()
    c.set_source_rgb(0.55, 0.55, 0.62); c.fill()
    c.save(); c.translate(cx, base - h - 18); c.scale(1, 0.45); c.arc(0, 0, 58, 0, 2 * math.pi); c.restore(); c.set_source_rgb(0.7, 0.7, 0.78); c.fill()
    for k in range(9):
        c.rectangle(cx - 50 + k * 12, base - h - 24, 7, 9); c.set_source_rgb(0.4, 0.9, 1); c.fill()
    glow(c, cx, base - h - 18, 150, (0.4, 0.85, 1), 0.4)
    c.rectangle(cx - 3, base - h - 110, 6, 90); c.set_source_rgb(0.8, 0.8, 0.86); c.fill()
    glow(c, cx, base - h - 112, 22, (1, 0.2, 0.25), 0.9)


def bellagio(c, cx, base, t):
    """Hôtel Bellagio : grande façade courbe crème, toits à l'italienne, éclairée par en dessous."""
    rr = random.Random(5)
    w, h = 900, 250
    glow(c, cx, base - h * 0.5, w * 0.7, (1, 0.85, 0.6), 0.22)
    c.save(); c.translate(cx, base)
    for px, ty in ((-w * 0.32, -h * 1.05), (0, -h * 1.3), (w * 0.32, -h * 1.05)):  # campaniles (derrière la façade)
        c.rectangle(px - 38, ty, 76, -ty); c.set_source_rgb(0.62, 0.5, 0.42); c.fill()
        for q in range(3):
            c.rectangle(px - 24 + q * 18, ty + 18, 10, 20); c.set_source_rgba(1, 0.85, 0.55, 0.9); c.fill()
        c.move_to(px - 48, ty); c.line_to(px, ty - 42); c.line_to(px + 48, ty); c.close_path(); c.set_source_rgb(0.45, 0.2, 0.16); c.fill()
    c.move_to(-w / 2, 0); c.line_to(-w / 2, -h * 0.6); c.curve_to(-w * 0.25, -h * 1.05, w * 0.25, -h * 1.05, w / 2, -h * 0.6); c.line_to(w / 2, 0); c.close_path()
    g = cairo.LinearGradient(0, -h, 0, 0); g.add_color_stop_rgb(0, 0.32, 0.25, 0.3); g.add_color_stop_rgb(1, 0.72, 0.56, 0.45)
    c.set_source(g); c.fill()
    for j in range(14):  # rangées de fenêtres qui suivent la courbe
        y = -18 - j * 21
        half = w / 2 if y > -h * 0.6 else w / 2 * math.sqrt(max(0, 1 - ((y + h * 0.6) / (-h * 0.42)) ** 2))
        n = int(half * 2 / 16)
        for i in range(n):
            if rr.random() < 0.6:
                c.rectangle(-half + 6 + i * 16, y, 9, 11); c.set_source_rgba(1, 0.85, 0.55, rr.uniform(0.55, 1)); c.fill()
    c.restore()


def fountains(c, cx, top, t, w=1000):
    """Fontaines du Bellagio : jets qui dansent sur les basses de la musique."""
    bass = S.frame_val(S.BASS, t)
    env = S.frame_val(S.ENV, t)
    n = 22
    for k in range(n):
        x = cx - w / 2 + k * w / (n - 1)
        wave = 0.5 + 0.5 * math.sin(t * 2.2 + k * 0.55)
        hgt = 80 + 320 * (0.35 * wave + 0.4 * bass + 0.25 * env) * (0.7 + 0.3 * math.sin(k * 1.3))
        g = cairo.LinearGradient(0, top - hgt, 0, top)
        g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(0.25, 0.95, 0.97, 1, 0.65); g.add_color_stop_rgba(1, 0.85, 0.92, 1, 0.9)
        c.move_to(x - 9, top); c.curve_to(x - 6, top - hgt * 0.6, x - 2, top - hgt, x, top - hgt)
        c.curve_to(x + 2, top - hgt, x + 6, top - hgt * 0.6, x + 9, top); c.close_path(); c.set_source(g); c.fill()
        glow(c, x, top - hgt, 40, (0.9, 0.95, 1), 0.35)
    glow(c, cx, top, w * 0.6, (0.85, 0.92, 1), 0.2 + 0.25 * bass)


def luxor(c, cx, base, t):
    """Pyramide du Luxor : verre noir, arêtes lumineuses, faisceau vers le ciel, sphinx."""
    w, h = 760, 470
    c.move_to(cx, base - h); c.line_to(cx + w / 2, base); c.line_to(cx - w / 2, base); c.close_path()
    g = cairo.LinearGradient(cx - w / 2, 0, cx + w / 2, 0); g.add_color_stop_rgb(0, 0.04, 0.04, 0.08); g.add_color_stop_rgb(0.5, 0.12, 0.11, 0.2); g.add_color_stop_rgb(1, 0.05, 0.05, 0.1)
    c.set_source(g); c.fill()
    c.save()
    c.move_to(cx, base - h); c.line_to(cx + w / 2, base); c.line_to(cx - w / 2, base); c.close_path(); c.clip()
    rr = random.Random(3)
    for j in range(24):  # fenêtres le long des étages inclinés
        y = base - 14 - j * 18
        half = (base - y) / h
        half = w / 2 * (1 - (base - y) / h)
        for i in range(int(half * 2 / 13)):
            if rr.random() < 0.45:
                c.rectangle(cx - half + 4 + i * 13, y, 7, 6); c.set_source_rgba(1, 0.85, 0.6, 0.85); c.fill()
    c.restore()
    c.set_line_width(4); c.set_source_rgb(1, 0.92, 0.75)
    c.move_to(cx - w / 2, base); c.line_to(cx, base - h); c.line_to(cx + w / 2, base); c.stroke()
    glow(c, cx, base - h, 60, (1, 1, 0.95), 0.9)
    bw = 26 + 6 * math.sin(t * 2)  # faisceau
    g = cairo.LinearGradient(0, base - h, 0, -200); g.add_color_stop_rgba(0, 0.9, 0.95, 1, 0.8); g.add_color_stop_rgba(1, 0.9, 0.95, 1, 0.12)
    c.move_to(cx - 6, base - h); c.line_to(cx - bw, -200); c.line_to(cx + bw, -200); c.line_to(cx + 6, base - h); c.close_path(); c.set_source(g); c.fill()
    sx = cx + w * 0.52  # sphinx
    c.move_to(sx - 120, base); c.line_to(sx - 120, base - 50); c.line_to(sx - 40, base - 60); c.line_to(sx - 30, base - 130); c.line_to(sx + 10, base - 140)
    c.line_to(sx + 30, base - 120); c.line_to(sx + 40, base - 70); c.line_to(sx + 120, base - 60); c.line_to(sx + 120, base); c.close_path()
    c.set_source_rgb(0.75, 0.6, 0.4); c.fill()
    glow(c, sx, base - 80, 160, (1, 0.8, 0.5), 0.35)


def sphere(c, cx, base, t):
    """La Sphere : globe LED géant qui affiche un œil qui regarde autour de lui, puis une planète."""
    r = 250
    cy = base - r + 30
    glow(c, cx, cy, r * 1.6, (0.4, 0.7, 1), 0.3)
    c.save(); c.arc(cx, cy, r, 0, 2 * math.pi); c.clip()
    mode = int(t / 8) % 2
    if mode == 0:  # œil
        c.set_source_rgb(0.95, 0.93, 0.9); c.paint()
        g = cairo.RadialGradient(cx, cy, r * 0.6, cx, cy, r); g.add_color_stop_rgba(0, 1, 0.8, 0.8, 0); g.add_color_stop_rgba(1, 0.8, 0.3, 0.35, 0.6)
        c.set_source(g); c.paint()
        lx = cx + r * 0.3 * math.sin(t * 0.7)
        ly = cy + r * 0.12 * math.sin(t * 0.45)
        ir = cairo.RadialGradient(lx, ly, 10, lx, ly, r * 0.42)
        ir.add_color_stop_rgb(0, 0.3, 0.8, 0.9); ir.add_color_stop_rgb(0.6, 0.15, 0.45, 0.75); ir.add_color_stop_rgb(1, 0.05, 0.15, 0.3)
        c.arc(lx, ly, r * 0.42, 0, 2 * math.pi); c.set_source(ir); c.fill()
        c.arc(lx, ly, r * 0.17, 0, 2 * math.pi); c.set_source_rgb(0.02, 0.02, 0.04); c.fill()
        c.arc(lx - r * 0.12, ly - r * 0.12, r * 0.06, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.9); c.fill()
        bl = (t % 4.0)  # clignement
        if bl < 0.25:
            k = math.sin(math.pi * bl / 0.25)
            c.rectangle(cx - r, cy - r, 2 * r, 2 * r * k); c.set_source_rgb(0.75, 0.55, 0.5); c.fill()
    else:  # planète bleue qui tourne
        g = cairo.RadialGradient(cx - r * 0.3, cy - r * 0.3, 10, cx, cy, r); g.add_color_stop_rgb(0, 0.4, 0.75, 1); g.add_color_stop_rgb(1, 0.03, 0.1, 0.35)
        c.set_source(g); c.paint()
        rr = random.Random(4)
        for k in range(9):
            x = cx - r + ((rr.uniform(0, 2 * r) + t * 40) % (2.6 * r)) - 0.3 * r
            c.save(); c.translate(x, cy + rr.uniform(-r * 0.7, r * 0.7)); c.scale(rr.uniform(60, 120), rr.uniform(25, 60)); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
            c.set_source_rgba(0.3, 0.65, 0.35, 0.85); c.fill()
    c.set_source_rgba(0, 0, 0, 0.25)  # trame de pixels LED
    for k in range(-30, 31):
        c.rectangle(cx - r, cy + k * 9, 2 * r, 2)
    c.fill()
    c.restore()
    c.arc(cx, cy, r, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.25); c.set_line_width(3); c.stroke()


def shot_window_scene_v2(c, t, side):
    name = getattr(P, "_SCENE", "welcome")
    tt = t * 6
    c.save(); c.translate(0, -120)
    c.set_source_surface(S.SKY, 0, 0); c.paint()
    c.set_source_surface(S.FAR, D.scroll(S.FAR.get_width(), 8, 300, tt, side), 0); c.paint()
    if name == "welcome":
        strat(c, D.drift(t, side, 15, -300), 1000, 560)
        welcome_sign(c, D.drift(t, side, 55, 240), 1000, t)
        D.street(c, t, side, NEON)
    elif name == "fontaines":
        x = D.drift(t, side, 40, 200)
        bellagio(c, x, 900, t)
        D.night_water(c, 900, a=(0.1, 0.12, 0.3))
        D.reflets(c, [(x - 300 + k * 100, 40, (1, 0.85, 0.55)) for k in range(7)], 900, t)
        fountains(c, x, 960, t)
        D.railing(c, t, side)
    elif name == "luxor":
        luxor(c, D.drift(t, side, 45, 220), 1000, t)
        D.street(c, t, side, NEON)
    else:
        sphere(c, D.drift(t, side, 45, 220), 1000, t)
        D.street(c, t, side, NEON)
    if name in ("welcome", "luxor"):
        for k in range(2):
            x = (k * 720 - side * t * 520) % 1500 - 260
            D.palm(c, x, 1330, 880, -side * 40, 10 * math.sin(t + k), rim=(1, 0.4, 0.6))
    D.lamps(c, t, side, (1, 0.6, 0.5))
    D.cars(c, t, side)
    c.restore()


P.shot_window = shot_window_scene_v2
