"""Décors de Los Angeles : downtown, Hollywood, Santa Monica, Griffith. Même principe que rotterdam.py."""
import cairo, math, random
import scene as S
import pov as P
from scene import glow, W, H, INK

R = random.Random(23)
WARM = S.WARM
SODIUM = [(1, 0.72, 0.38), (1, 0.62, 0.3), (1, 0.85, 0.55)]
NEON = [(1, 0.3, 0.65), (0.3, 0.9, 1), (1, 0.85, 0.3), (0.7, 0.4, 1)]
# lumières qui balaient l'habitacle (voir cut.py)
LIGHTS = [(1, 0.74, 0.42), (1, 0.42, 0.72), (0.55, 0.82, 1)]
ORDER = ["downtown", "hollywood", "santa_monica", "griffith"]
PALM = (0.035, 0.025, 0.07)


def surf(w, h=1100):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    return s, cairo.Context(s)


# ---------- palmiers ----------
def palm(c, x, by, h, lean=0.0, sway=0.0, col=PALM, rim=None):
    """Palmier en silhouette : x,by = pied ; h = hauteur en px ; lean = décalage du sommet (px)."""
    tx, ty = x + lean + sway * 0.4, by - h
    w0, w1 = max(2.0, h * 0.045), max(1.2, h * 0.022)
    c.move_to(x - w0, by)
    c.curve_to(x - w0 * 0.7 + lean * 0.1, by - h * 0.4, tx - w1 - lean * 0.2, ty + h * 0.45, tx - w1, ty)
    c.line_to(tx + w1, ty)
    c.curve_to(tx + w1 - lean * 0.2, ty + h * 0.45, x + w0 * 0.7 + lean * 0.1, by - h * 0.4, x + w0, by)
    c.close_path(); c.set_source_rgb(*col); c.fill()
    L = h * 0.42
    for k in range(9):
        a = -math.pi + (k + 0.5) * math.pi / 9 * 1.0 + (k - 4) * 0.02
        a = -math.pi * 0.98 + k * (math.pi * 1.96) / 8.0
        wob = sway * 0.015 * (1 if k % 2 else -1)
        ex, ey = tx + math.cos(a + wob) * L, ty + math.sin(a + wob) * L * 0.5 + L * 0.42
        c1 = (tx + math.cos(a) * L * 0.55, ty + math.sin(a) * L * 0.6 - L * 0.12)
        c.move_to(tx, ty)
        c.curve_to(c1[0], c1[1] - L * 0.08, ex - (ex - tx) * 0.15, ey - L * 0.35, ex, ey)
        c.curve_to(ex - (ex - tx) * 0.15, ey - L * 0.18, c1[0], c1[1] + L * 0.1, tx, ty)
        c.close_path()
        c.set_source_rgb(*col); c.fill()
    if rim:
        glow(c, tx, ty, L * 0.9, rim, 0.12)


def windows(c, x, y, w, h, lit=0.5, cell=(16, 20), cols=None):
    nx, ny = max(1, int(w / cell[0])), max(1, int(h / cell[1]))
    for i in range(nx):
        for j in range(ny):
            if R.random() < lit:
                c.rectangle(x + 4 + i * w / nx, y + 6 + j * h / ny, w / nx - 5, h / ny - 8)
                c.set_source_rgba(*(cols or R.choice(WARM)), R.uniform(0.45, 1)); c.fill()


def tower(c, x, base, w, h, body=(0.1, 0.08, 0.2), lit=0.5, cols=None):
    g = cairo.LinearGradient(x, 0, x + w, 0)
    g.add_color_stop_rgb(0, *[v * 0.85 for v in body]); g.add_color_stop_rgb(1, *[min(1, v * 1.25) for v in body])
    c.rectangle(x, base - h, w, h); c.set_source(g); c.fill()
    c.rectangle(x, base - h, w, 3); c.set_source_rgba(1, 1, 1, 0.14); c.fill()
    windows(c, x, base - h, w, h, lit, cols=cols)


# ---------- ciel, collines, skyline (vue pare-brise) ----------
def make_sky():
    s, c = surf(W, H)
    g = cairo.LinearGradient(0, 0, 0, 1250)
    g.add_color_stop_rgb(0, 0.02, 0.03, 0.11)
    g.add_color_stop_rgb(0.45, 0.13, 0.06, 0.27)
    g.add_color_stop_rgb(0.8, 0.52, 0.2, 0.36)
    g.add_color_stop_rgb(1, 0.95, 0.5, 0.32)
    c.set_source(g); c.paint()
    rr = random.Random(3)
    for _ in range(70):
        x, y = rr.uniform(0, W), rr.uniform(0, 560)
        c.arc(x, y, rr.uniform(0.7, 1.9), 0, 2 * math.pi)
        c.set_source_rgba(1, 1, 1, rr.uniform(0.2, 0.7)); c.fill()
    glow(c, 870, 520, 200, (1, 0.92, 0.85), 0.16)
    c.arc(870, 520, 50, 0, 2 * math.pi); c.set_source_rgb(1, 0.96, 0.88); c.fill()
    c.arc(888, 510, 43, 0, 2 * math.pi); c.set_source_rgb(0.14, 0.07, 0.27); c.fill()
    glow(c, 540, 1130, 700, (1, 0.5, 0.3), 0.16)  # voile orange de la ville
    return s


def make_far():
    """Collines lointaines + lueur de la ville, défile très lentement."""
    s, c = surf(2600, 1100)
    rr = random.Random(5)
    for layer, (col, amp, yb) in enumerate((((0.17, 0.08, 0.26), 120, 960), ((0.1, 0.05, 0.19), 90, 1010))):
        ph = rr.uniform(0, 6)
        c.move_to(0, 1100)
        for x in range(0, 2601, 20):
            y = yb - amp * (0.55 + 0.3 * math.sin(x / 310 + ph) + 0.2 * math.sin(x / 97 + ph * 2) + 0.15 * math.sin(x / 600 + 1))
            c.line_to(x, y)
        c.line_to(2600, 1100); c.close_path(); c.set_source_rgb(*col); c.fill()
        for _ in range(110 if layer else 70):
            x = rr.uniform(0, 2600); y = rr.uniform(yb - amp * 0.6, yb + 40)
            c.arc(x, y, rr.uniform(0.8, 1.7), 0, 2 * math.pi)
            c.set_source_rgba(*rr.choice(SODIUM + [(1, 1, 0.9)]), rr.uniform(0.4, 0.9)); c.fill()
    return s


def make_near():
    """Skyline de downtown posé sur l'horizon (vue pare-brise, échelle 0,5)."""
    s, c = surf(3000, 1100)
    base = 1060
    rr = random.Random(9)
    x = 0
    while x < 3000:
        w, h = rr.uniform(70, 160), rr.uniform(120, 330)
        if 1300 < x < 2750:
            h = rr.uniform(260, 560)
        tower(c, x, base, w, h, (rr.uniform(0.08, 0.14), rr.uniform(0.06, 0.1), rr.uniform(0.18, 0.28)), 0.5)
        if rr.random() < 0.25:
            glow(c, x + w / 2, base - h - 6, 28, (1, 0.2, 0.25), 0.8)
        x += w + rr.uniform(8, 40)
    c.rectangle(0, base - 6, 3000, 80); c.set_source_rgb(0.05, 0.03, 0.09); c.fill()
    return s


def hero_tower_crown(c, cx, top, w, col):
    """Couronne en escalier éclairée (type tour de verre)."""
    for k in range(4):
        ww = w * (1 - k * 0.2)
        c.rectangle(cx - ww / 2, top - k * 26, ww, 26)
        c.set_source_rgba(*col, 0.9 - k * 0.12); c.fill()
    glow(c, cx, top - 40, 120, col, 0.35)


def make_bridge():
    """Échangeur de freeway devant + tours de downtown qui montent derrière (grossit en s'approchant)."""
    s, c = surf(1600, 1100)
    rr = random.Random(12)
    deck = 990
    # tours derrière le pont
    heroes = [(430, 560, 150), (610, 640, 120), (780, 520, 140)]
    for hx, hh, hw in heroes:
        tower(c, hx - hw / 2, deck, hw, hh, (0.1, 0.09, 0.24), 0.5)
    hero_tower_crown(c, 430, deck - 560, 110, (0.6, 0.85, 1))
    # tour à flèche lumineuse
    c.move_to(610 - 8, deck - 640); c.line_to(610, deck - 740); c.line_to(610 + 8, deck - 640); c.close_path()
    c.set_source_rgb(0.9, 0.35, 0.75); c.fill()
    glow(c, 610, deck - 735, 110, (1, 0.35, 0.8), 0.7)
    glow(c, 780, deck - 520, 80, (0.4, 0.85, 1), 0.4)
    for bx in (150, 250, 1000, 1150, 1300):
        h2 = rr.uniform(220, 420)
        tower(c, bx - 55, deck, 110, h2, (0.09, 0.07, 0.19), 0.45)
    # tablier du freeway
    c.rectangle(0, deck, 1600, 30); c.set_source_rgb(0.12, 0.1, 0.16); c.fill()
    c.rectangle(0, deck - 14, 1600, 14); c.set_source_rgb(0.2, 0.17, 0.25); c.fill()
    for i in range(0, 1600, 36):
        c.arc(i + 18, deck - 18, 3.5, 0, 2 * math.pi); c.set_source_rgb(1, 0.78, 0.45); c.fill()
        if i % 144 == 0:
            glow(c, i + 18, deck - 18, 30, (1, 0.7, 0.4), 0.45)
    for i in range(34):  # voitures sur le freeway : feux rouges / blancs
        x = rr.uniform(0, 1600)
        col = (1, 0.15, 0.2) if rr.random() < 0.55 else (1, 0.95, 0.85)
        glow(c, x, deck - 30, 16, col, 0.9)
    for px in (330, 800, 1270):  # piles
        c.rectangle(px - 34, deck + 30, 68, 80); c.set_source_rgb(0.08, 0.06, 0.12); c.fill()
    return s


# ---------- décors de vitre ----------
def make_downtown():
    s, c = surf(2800)
    base = 1000
    rr = random.Random(31)
    x = 0
    while x < 2800:
        w, h = rr.uniform(110, 230), rr.uniform(260, 900)
        body = rr.choice([(0.09, 0.08, 0.2), (0.07, 0.1, 0.22), (0.12, 0.07, 0.2), (0.08, 0.12, 0.2)])
        tower(c, x, base + 20, w, h, body, rr.uniform(0.35, 0.6), cols=rr.choice([None, (0.6, 0.85, 1), (1, 0.8, 0.5)]))
        if rr.random() < 0.4:
            hero_tower_crown(c, x + w / 2, base + 20 - h, w * 0.55, rr.choice([(0.6, 0.85, 1), (1, 0.4, 0.8), (1, 0.85, 0.5)]))
        elif rr.random() < 0.5:
            glow(c, x + w / 2, base + 14 - h, 26, (1, 0.2, 0.25), 0.9)
        x += w + rr.uniform(0, 26)
    # tour à flèche
    c.rectangle(1380, base - 560, 14, 570); c.set_source_rgb(0.55, 0.5, 0.75); c.fill()
    glow(c, 1387, base - 575, 120, (1, 0.35, 0.8), 0.6)
    # passerelle suspendue entre deux tours
    c.rectangle(600, base - 330, 160, 18); c.set_source_rgb(0.2, 0.18, 0.3); c.fill()
    windows(c, 604, base - 328, 152, 14, 0.8, (14, 14))
    return s


def make_hollywood():
    s, c = surf(2800)
    base = 1000
    rr = random.Random(41)
    # colline + panneau
    c.move_to(500, base); c.curve_to(800, base - 330, 1300, base - 380, 1750, base - 100); c.line_to(1900, base); c.close_path()
    c.set_source_rgb(0.1, 0.06, 0.16); c.fill()
    for k, ch in enumerate("HOLLYWOOD"):
        lx = 940 + k * 46
        c.rectangle(lx, base - 275 + k % 2 * 2, 32, 52); c.set_source_rgb(0.96, 0.96, 0.98); c.fill()
        glow(c, lx + 16, base - 250, 40, (1, 0.95, 0.9), 0.35)
        c.rectangle(lx + 9, base - 266, 14, 30); c.set_source_rgb(0.1, 0.06, 0.16); c.fill()
    # rangées de petits immeubles néon
    x = 0
    while x < 2800:
        w, h = rr.uniform(150, 280), rr.uniform(150, 330)
        body = rr.choice([(0.12, 0.07, 0.2), (0.09, 0.09, 0.2), (0.15, 0.08, 0.17)])
        tower(c, x, base + 20, w, h, body, 0.35)
        col = rr.choice(NEON)
        c.set_line_width(5)
        c.rectangle(x + 8, base + 20 - h + 10, w - 16, h - 40); c.set_source_rgba(*col, 0.55); c.stroke()
        glow(c, x + w / 2, base + 20 - h * 0.5, w * 0.7, col, 0.22)
        if rr.random() < 0.5:  # enseigne verticale
            c.rectangle(x + w - 36, base - h - 30, 22, 150); c.set_source_rgb(*col); c.fill()
            glow(c, x + w - 25, base - h + 40, 70, col, 0.5)
        if rr.random() < 0.4:  # fronton de cinéma : rangée d'ampoules
            for k in range(14):
                c.arc(x + 20 + k * (w - 40) / 13, base + 20 - 70, 4, 0, 2 * math.pi); c.set_source_rgb(1, 0.9, 0.55); c.fill()
            glow(c, x + w / 2, base - 50, w * 0.6, (1, 0.85, 0.5), 0.3)
        x += w + rr.uniform(10, 40)
    # palmiers
    for px in range(140, 2800, 310):
        palm(c, px + rr.uniform(-30, 30), base + 30, rr.uniform(480, 640), rr.uniform(-40, 40), 0, rim=(1, 0.5, 0.7))
    return s


def make_pier():
    s, c = surf(2800)
    base = 1000
    rr = random.Random(51)
    # falaise / immeubles bas côté terre
    x = 0
    while x < 2800:
        w, h = rr.uniform(110, 200), rr.uniform(120, 260)
        tower(c, x, base - 20, w, h, (0.1, 0.07, 0.18), 0.4)
        x += w + rr.uniform(6, 30)
    c.rectangle(0, base - 20, 2800, 60); c.set_source_rgb(0.05, 0.03, 0.09); c.fill()
    # jetée : tablier + pieux + baraques éclairées
    deck = base + 10
    c.rectangle(1050, deck, 1250, 22); c.set_source_rgb(0.24, 0.15, 0.13); c.fill()
    for px in range(1070, 2300, 45):
        c.rectangle(px, deck + 22, 10, 70); c.set_source_rgb(0.08, 0.05, 0.08); c.fill()
    for k, (bx, bw, bh) in enumerate(((1120, 130, 90), (1290, 110, 120), (1900, 160, 100), (2090, 120, 80))):
        c.rectangle(bx, deck - bh, bw, bh); c.set_source_rgb(0.13, 0.08, 0.16); c.fill()
        col = NEON[k % 4]
        c.rectangle(bx - 6, deck - bh - 12, bw + 12, 12); c.set_source_rgb(*col); c.fill()
        glow(c, bx + bw / 2, deck - bh / 2, bw, col, 0.35)
    for lx in range(1060, 2300, 38):  # guirlande de lumières
        c.arc(lx, deck - 6, 3, 0, 2 * math.pi); c.set_source_rgb(1, 0.9, 0.6); c.fill()
    for px in range(180, 1000, 260):
        palm(c, px, base - 10, rr.uniform(420, 560), rr.uniform(-30, 30), 0, rim=(1, 0.6, 0.4))
    return s


def make_griffith():
    s, c = surf(2800)
    base = 1000
    rr = random.Random(61)
    # tapis de lumières de la ville
    for row in range(26):
        y = 650 + row * 14
        n = 90 + row * 9
        for _ in range(n):
            x = rr.uniform(0, 2800)
            a = 0.35 + row * 0.022
            c.arc(x, y + rr.uniform(-4, 4), rr.uniform(0.8, 1.6 + row * 0.04), 0, 2 * math.pi)
            c.set_source_rgba(*rr.choice(SODIUM + [(1, 1, 0.9), (1, 0.6, 0.3), (0.8, 0.9, 1)]), min(1, a)); c.fill()
    for i in range(7):  # rubans de freeway
        y0 = 720 + i * 34
        c.move_to(0, y0)
        for x in range(0, 2801, 60):
            c.line_to(x, y0 + 14 * math.sin(x / 260 + i))
        c.set_source_rgba(1, 0.3, 0.3 if i % 2 else 0.6, 0.5); c.set_line_width(2.4); c.stroke()
    glow(c, 1400, 760, 1100, (1, 0.5, 0.3), 0.12)
    # colline + observatoire
    c.move_to(1100, base); c.curve_to(1350, base - 210, 1800, base - 240, 2200, base); c.close_path()
    c.set_source_rgb(0.05, 0.03, 0.09); c.fill()
    ox, oy = 1700, base - 215
    c.rectangle(ox - 230, oy - 70, 460, 70); c.set_source_rgb(0.9, 0.9, 0.93); c.fill()
    c.rectangle(ox - 230, oy - 70, 460, 6); c.set_source_rgb(1, 1, 1); c.fill()
    for k in range(9):
        c.rectangle(ox - 215 + k * 49, oy - 62, 14, 56); c.set_source_rgb(0.55, 0.55, 0.62); c.fill()
    for dx, r in ((-190, 34), (190, 34), (0, 56)):
        c.save(); c.translate(ox + dx, oy - 70); c.scale(1, 1)
        c.arc(0, 0, r, math.pi, 2 * math.pi); c.set_source_rgb(0.5, 0.75, 0.68); c.fill(); c.restore()
        c.rectangle(ox + dx - r, oy - 72, 2 * r, 5); c.set_source_rgb(0.95, 0.95, 0.97); c.fill()
    c.rectangle(ox - 4, oy - 150, 8, 40); c.set_source_rgb(0.85, 0.85, 0.9); c.fill()  # antenne
    glow(c, ox, oy - 40, 360, (1, 0.92, 0.75), 0.34)
    # éclairage au sol des pelouses
    glow(c, ox, oy + 10, 280, (0.8, 0.95, 0.85), 0.14)
    return s


SCENES = {"downtown": make_downtown(), "hollywood": make_hollywood(), "santa_monica": make_pier(), "griffith": make_griffith()}
S.SKY, S.FAR, S.NEAR, S.BRIDGE = make_sky(), make_far(), make_near(), make_bridge()

# ---------- pare-brise : palmiers le long de la route + immeubles plus bas ----------
for _b in P.BLOCKS:
    _b["h"] = max(8, _b["h"] * 0.55) if _b["z"] % 3 else _b["h"] * 0.85
    _b["col"] = (R.uniform(0.09, 0.15), R.uniform(0.06, 0.1), R.uniform(0.17, 0.26))
    _b["ncol"] = R.choice([(1, 0.3, 0.65), (0.3, 0.9, 1), (1, 0.75, 0.3)])

_orig_traffic = P.draw_traffic


def _traffic_with_palms(c, t):
    zc = t * P.SPEED
    off = zc % 11
    items = []
    for i in range(9):
        z = i * 11 - off + 3
        if z < 1.2:
            continue
        for side in (-1, 1):
            items.append((z, side))
    for z, side in sorted(items, key=lambda v: -v[0]):
        X = 8.6 * side
        bx, by = P.proj(X, 1.3, z)
        tx, ty = P.proj(X, -3.9, z)
        hpx = by - ty
        if hpx < 18:
            continue
        sway = 6 * math.sin(t * 0.8 + z * 0.4) * hpx / 400
        palm(c, bx, by, hpx, lean=-side * hpx * 0.06, sway=sway, rim=(1, 0.6, 0.4) if z > 14 else None)
    _orig_traffic(c, t)


P.draw_traffic = _traffic_with_palms


# ---------- vitres ----------
def _scroll(sw, v, off, tt, side):
    M = sw - W
    A = (off + v * tt) % M
    return -A if side > 0 else -(M - A)


def _water(c, top, t, side):
    g = cairo.LinearGradient(0, top, 0, top + 600)
    g.add_color_stop_rgb(0, 0.14, 0.07, 0.24); g.add_color_stop_rgb(1, 0.02, 0.02, 0.08)
    c.rectangle(0, top, W, 600); c.set_source(g); c.fill()
    # reflet de lune
    for k in range(14):
        y = top + 20 + k * 15
        wv = 90 - k * 3
        x = 870 + 20 * math.sin(t * 1.7 + k)
        c.rectangle(x - wv / 2, y, wv, 4); c.set_source_rgba(1, 0.95, 0.85, 0.35 - k * 0.018); c.fill()
    for k in range(40):
        x = (k * 97 - side * t * 380) % 1200 - 60
        yy = top + 15 + (k * 37) % 300
        c.rectangle(x, yy, 16 + (k % 5) * 7, 3); c.set_source_rgba(*NEON[k % 4], 0.35); c.fill()


def _wheel(c, t, cx, cy, r):
    glow(c, cx, cy, r * 1.5, (1, 0.5, 0.8), 0.18)
    c.set_line_width(5); c.arc(cx, cy, r, 0, 2 * math.pi); c.set_source_rgba(0.85, 0.85, 1, 0.85); c.stroke()
    c.arc(cx, cy, r * 0.62, 0, 2 * math.pi); c.set_line_width(3); c.stroke()
    for k in range(12):
        a = k * math.pi / 6 + t * 0.25
        c.move_to(cx, cy); c.line_to(cx + r * math.cos(a), cy + r * math.sin(a))
    c.set_line_width(3); c.set_source_rgba(0.85, 0.85, 1, 0.6); c.stroke()
    for k in range(12):
        a = k * math.pi / 6 + t * 0.25
        gx, gy = cx + r * math.cos(a), cy + r * math.sin(a)
        col = NEON[(k + int(t * 2)) % 4]
        glow(c, gx, gy, 30, col, 0.7)
        c.arc(gx, gy, 9, 0, 2 * math.pi); c.set_source_rgb(*col); c.fill()
    c.arc(cx, cy, 14, 0, 2 * math.pi); c.set_source_rgb(0.9, 0.9, 1); c.fill()


def shot_window_scene(c, t, side):
    name = getattr(P, "_SCENE", "downtown")
    tt = t * 6
    c.save(); c.translate(0, -120)
    c.set_source_surface(S.SKY, 0, 0); c.paint()
    c.set_source_surface(S.FAR, _scroll(S.FAR.get_width(), 10, 300, tt, side), 0); c.paint()
    sf = SCENES[name]
    ox = _scroll(sf.get_width(), 60, 200, tt, side)
    c.set_source_surface(sf, ox, 0); c.paint()
    if name == "santa_monica":
        wx = ox + 1700
        if -300 < wx < W + 300:
            _wheel(c, t, wx, 760, 230)
        _water(c, 1010, t, side)
    elif name == "griffith":
        c.rectangle(0, 1000, W, 600); c.set_source_rgb(0.04, 0.03, 0.07); c.fill()
    else:
        c.rectangle(0, 1000, W, 600); c.set_source_rgb(0.09, 0.07, 0.12); c.fill()
        c.rectangle(0, 1000, W, 40); c.set_source_rgb(0.19, 0.16, 0.23); c.fill()
        for k in range(8):  # néons / vitrines qui défilent sur le trottoir
            x = (k * 160 - side * t * 600) % 1280 - 100
            glow(c, x, 1030, 90, NEON[k % 4] if name == "hollywood" else WARM[k % 4], 0.35)
        if name == "hollywood":  # étoiles du trottoir
            for k in range(9):
                x = (k * 150 - side * t * 600) % 1350 - 100
                c.save(); c.translate(x, 1020); c.scale(1, 0.35)
                for j in range(5):
                    a = -math.pi / 2 + j * 2 * math.pi / 5
                    c.line_to(20 * math.cos(a), 20 * math.sin(a))
                    a2 = a + math.pi / 5
                    c.line_to(8 * math.cos(a2), 8 * math.sin(a2))
                c.close_path(); c.restore()
                c.set_source_rgba(1, 0.4, 0.7, 0.45); c.fill()
        for k in range(10):  # tirets de la route
            x = (k * 140 - side * t * 1500) % 1400 - 160
            c.rectangle(x, 1090, 70, 8); c.set_source_rgba(1, 1, 0.9, 0.5); c.fill()
    # premier plan : palmiers (ville) ou glissières (côte / collines)
    if name in ("santa_monica", "griffith"):
        for k in range(8):
            x = (k * 170 - side * t * 1400) % 1360 - 140
            c.rectangle(x, 1250, 16, 160); c.set_source_rgb(0.05, 0.04, 0.08); c.fill()
        c.rectangle(0, 1250, W, 14); c.set_source_rgb(0.05, 0.04, 0.08); c.fill()
    else:
        for k in range(2):
            x = (k * 720 - side * t * 520) % 1500 - 260
            palm(c, x, 1330, 880, -side * 40, 10 * math.sin(t + k), rim=(1, 0.6, 0.4))
    for k in range(3):  # lampadaires qui filent
        x = (k * 520 - side * t * 900) % 1560 - 240
        glow(c, x, 500, 220, (1, 0.74, 0.4), 0.5)
        c.rectangle(x - 8, 500, 16, 1000); c.set_source_rgb(0.04, 0.03, 0.06); c.fill()
    for j, (period, off, kk, colid) in enumerate(((5.0, 0.8, 1.15, 1), (7.0, 3.4, 1.0, 3), (6.0, 2.0, 1.25, 4))):
        u = ((t + off) % period) / 1.6
        if u < 1:
            x = -400 + u * 1900 if j != 1 else 1500 - u * 1900
            facing = (-side if j != 1 else side)
            P.draw_side_car(c, x if side < 0 else W - x, 1265, kk, P.CAR_COLS[colid], facing)
    c.restore()


P.shot_window = shot_window_scene


# =============================================================== v2 : un monument entier par vitre (méthode Paris v2)
import decor_commun as D


def us_bank(c, cx, base, h, t):
    """U.S. Bank Tower : cylindre à gradins, couronne de verre illuminée."""
    rr = random.Random(11)
    for k, (w, hh) in enumerate(((170, h * 0.62), (150, h * 0.2), (126, h * 0.12))):
        y = base - sum(x[1] for x in ((170, h * 0.62), (150, h * 0.2), (126, h * 0.12))[:k])
        g = cairo.LinearGradient(cx - w / 2, 0, cx + w / 2, 0)
        g.add_color_stop_rgb(0, 0.06, 0.07, 0.15); g.add_color_stop_rgb(0.45, 0.2, 0.22, 0.34); g.add_color_stop_rgb(1, 0.05, 0.06, 0.13)
        c.rectangle(cx - w / 2, y - hh, w, hh); c.set_source(g); c.fill()
        D.windows(c, rr, cx - w / 2, y - hh, w, hh, 0.5, cols=(1, 0.85, 0.6), cell=(12, 15))
    top = base - h * 0.94
    cw = 110  # couronne de verre
    c.move_to(cx - cw / 2, top); c.line_to(cx - cw / 2 + 8, top - h * 0.08); c.line_to(cx + cw / 2 - 8, top - h * 0.08); c.line_to(cx + cw / 2, top); c.close_path()
    col = [(0.4, 0.9, 1), (1, 0.4, 0.7), (1, 0.85, 0.4)][int(t / 4) % 3]
    c.set_source_rgb(*col); c.fill()
    glow(c, cx, top - h * 0.04, 150, col, 0.55)


def wilshire_grand(c, cx, base, h, t):
    """Wilshire Grand Center : tour de verre effilée, voile lumineuse et flèche."""
    w = 160
    c.move_to(cx - w / 2, base); c.line_to(cx - w / 2 + 6, base - h); c.line_to(cx + w / 2 - 30, base - h - 30); c.line_to(cx + w / 2, base); c.close_path()
    g = cairo.LinearGradient(cx - w / 2, 0, cx + w / 2, 0); g.add_color_stop_rgb(0, 0.08, 0.12, 0.26); g.add_color_stop_rgb(1, 0.18, 0.28, 0.46)
    c.set_source(g); c.fill()
    for j in range(int(h / 14)):  # bandes LED qui défilent sur la façade
        a = 0.25 + 0.55 * (0.5 + 0.5 * math.sin(t * 2 - j * 0.35))
        c.rectangle(cx - w / 2 + 6, base - 10 - j * 14, w - 12, 3); c.set_source_rgba(0.55, 0.85, 1, a); c.fill()
    c.move_to(cx + w / 2 - 30, base - h - 30); c.line_to(cx + w / 2 - 44, base - h - 150); c.line_to(cx + w / 2 - 40, base - h - 28); c.close_path()
    c.set_source_rgb(0.85, 0.9, 1); c.fill()
    glow(c, cx + w / 2 - 42, base - h - 140, 40, (0.7, 0.9, 1), 0.7)


def downtown_cluster(c, cx, base, t):
    rr = random.Random(21)
    for dx, w, h in ((-420, 120, 280), (-300, 110, 330), (330, 130, 300), (450, 110, 250), (-520, 90, 200), (540, 100, 220)):
        tower(c, cx + dx - w / 2, base, w, h, (0.07, 0.07, 0.17), 0.35)
    wilshire_grand(c, cx + 170, base, 360, t)
    us_bank(c, cx - 130, base, 420, t)


def hollywood(c, cx, base, t):
    """Collines d'Hollywood, lettres blanches sous un projecteur, Capitol Records au premier plan."""
    rr = random.Random(31)
    for k, (col, amp, yb) in enumerate((((0.09, 0.06, 0.16), 200, base - 120), ((0.06, 0.04, 0.11), 150, base - 40))):
        c.move_to(cx - 1400, base)
        for i in range(0, 2801, 40):
            x = cx - 1400 + i
            y = yb - amp * (0.55 + 0.45 * math.sin(i * 0.0045 + k * 1.3)) * (0.7 + 0.3 * math.sin(i * 0.013))
            c.line_to(x, y)
        c.line_to(cx + 1400, base); c.close_path(); c.set_source_rgb(*col); c.fill()
        for _ in range(90 if k else 40):  # lumières des maisons dans les collines
            x = cx + rr.uniform(-1300, 1300)
            c.arc(x, rr.uniform(yb - amp * 0.6, base), rr.uniform(1.2, 2.6), 0, 2 * math.pi); c.set_source_rgba(*rr.choice(SODIUM), 0.8); c.fill()
    lx, ly = cx - 40, base - 270  # lettres
    glow(c, lx + 240, ly - 40, 420, (1, 0.95, 0.85), 0.28)
    c.select_font_face(S.FONT_TITLE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(78)
    x = lx - 180
    for i, ch in enumerate("HOLLYWOOD"):
        c.save(); c.move_to(x, ly + 10 * math.sin(i * 0.5)); c.set_source_rgb(0.95, 0.95, 0.93); c.show_text(ch); c.restore()
        x += c.text_extents(ch).x_advance + 6
    px = cx + 600  # Capitol Records : disques empilés
    for k in range(11):
        y = base + 40 - k * 34
        rad = 110 - k * 3
        c.save(); c.translate(px, y); c.scale(rad, 12); c.arc(0, 0, 1, 0, math.pi); c.restore(); c.set_source_rgb(0.72, 0.72, 0.78); c.fill()
        c.rectangle(px - rad * 0.92, y - 30, rad * 1.84, 30); c.set_source_rgb(0.12, 0.12, 0.2); c.fill()
        for q in range(9):
            c.rectangle(px - rad * 0.8 + q * rad * 0.19, y - 24, rad * 0.11, 16); c.set_source_rgba(1, 0.85, 0.55, 0.85 if (q + k) % 3 else 0.25); c.fill()
    top = base + 40 - 11 * 34
    c.save(); c.translate(px, top); c.scale(70, 22); c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore(); c.set_source_rgb(0.75, 0.75, 0.8); c.fill()
    c.rectangle(px - 3, top - 150, 6, 140); c.set_source_rgb(0.8, 0.8, 0.85); c.fill()
    glow(c, px, top - 152, 30, (1, 0.15, 0.2), 0.95 if (t % 1.2) < 0.6 else 0.15)


def ferris(c, cx, cy, r, t):
    """Grande roue de Santa Monica : rayons LED animés, nacelles."""
    glow(c, cx, cy, r * 1.4, (1, 0.5, 0.7), 0.25)
    rot = t * 0.18
    for k in range(20):
        a = rot + k * math.pi / 10
        col = NEON[(k + int(t * 3)) % 4]
        c.move_to(cx, cy); c.line_to(cx + r * math.cos(a), cy + r * math.sin(a)); c.set_source_rgba(*col, 0.9); c.set_line_width(4); c.stroke()
    for rr_, col in ((r, NEON[int(t * 2) % 4]), (r * 0.66, NEON[(int(t * 2) + 1) % 4]), (r * 0.33, NEON[(int(t * 2) + 2) % 4])):
        c.arc(cx, cy, rr_, 0, 2 * math.pi); c.set_source_rgb(*col); c.set_line_width(6); c.stroke()
    for k in range(20):  # nacelles
        a = rot + k * math.pi / 10
        gx, gy = cx + r * math.cos(a), cy + r * math.sin(a)
        c.rectangle(gx - 11, gy + 2, 22, 18); c.set_source_rgb(0.9, 0.9, 0.95); c.fill()
    for sx in (-1, 1):
        c.move_to(cx, cy); c.line_to(cx + sx * r * 0.55, cy + r + 70); c.set_source_rgb(0.75, 0.75, 0.82); c.set_line_width(10); c.stroke()
    c.arc(cx, cy, 18, 0, 2 * math.pi); c.set_source_rgb(1, 1, 1); c.fill()


def pier(c, cx, base, t):
    deck = base - 70
    c.rectangle(cx - 1400, deck, 2800, 22); c.set_source_rgb(0.25, 0.18, 0.2); c.fill()
    for k in range(-30, 31):  # pilotis
        c.rectangle(cx + k * 46 - 5, deck + 22, 10, 90); c.set_source_rgb(0.12, 0.08, 0.12); c.fill()
    for k in range(-14, 15):  # guirlande de la jetée
        c.arc(cx + k * 95, deck - 12, 4, 0, 2 * math.pi); c.set_source_rgb(1, 0.85, 0.55); c.fill()
        glow(c, cx + k * 95, deck - 12, 30, (1, 0.8, 0.5), 0.4)
    rx = cx - 360  # montagnes russes
    c.move_to(rx - 220, deck)
    c.curve_to(rx - 160, deck - 260, rx - 80, deck - 260, rx - 20, deck - 120)
    c.curve_to(rx + 40, deck - 20, rx + 120, deck - 220, rx + 200, deck - 150)
    c.set_source_rgb(0.95, 0.25, 0.35); c.set_line_width(7); c.stroke()
    for k in range(10):
        x = rx - 200 + k * 42
        c.move_to(x, deck); c.line_to(x, deck - 40 - 140 * math.sin(math.pi * k / 9)); c.set_source_rgba(0.7, 0.7, 0.78, 0.7); c.set_line_width(3); c.stroke()
    ferris(c, cx + 160, deck - 280, 220, t)
    c.select_font_face(S.FONT_TITLE); c.set_font_size(30)  # arche d'entrée
    txt = "SANTA MONICA"
    e = c.text_extents(txt)
    ax = cx + 560
    c.move_to(ax - 180, deck); c.curve_to(ax - 180, deck - 140, ax + 180, deck - 140, ax + 180, deck); c.set_source_rgb(0.3, 0.75, 0.75); c.set_line_width(14); c.stroke()
    c.move_to(ax - e.x_advance / 2, deck - 70); c.set_source_rgb(1, 0.9, 0.5); c.show_text(txt)
    glow(c, ax, deck - 80, 160, (1, 0.85, 0.5), 0.4)


def griffith(c, cx, base, t):
    """Observatoire Griffith sur sa colline, la ville qui scintille en contrebas jusqu'à l'horizon."""
    rr = random.Random(41)
    hx = cx
    c.move_to(hx - 700, base - 80); c.curve_to(hx - 320, base - 330, hx + 320, base - 330, hx + 700, base - 80); c.line_to(hx + 700, base); c.line_to(hx - 700, base); c.close_path()
    c.set_source_rgb(0.07, 0.04, 0.11); c.fill()
    ox, oy = hx, base - 262
    stone = cairo.LinearGradient(0, oy - 130, 0, oy + 10); stone.add_color_stop_rgb(0, 0.55, 0.52, 0.58); stone.add_color_stop_rgb(1, 0.92, 0.86, 0.76)
    dome = cairo.LinearGradient(ox - 80, 0, ox + 80, 0); dome.add_color_stop_rgb(0, 0.12, 0.2, 0.2); dome.add_color_stop_rgb(0.4, 0.4, 0.5, 0.46); dome.add_color_stop_rgb(1, 0.1, 0.16, 0.17)
    glow(c, ox, oy - 60, 260, (1, 0.92, 0.8), 0.25)
    c.rectangle(ox - 190, oy - 50, 380, 58); c.set_source(stone); c.fill()
    for i in range(8):
        c.rectangle(ox - 172 + i * 46, oy - 38, 16, 30); c.set_source_rgba(1, 0.85, 0.55, 0.9); c.fill()
    c.rectangle(ox - 60, oy - 105, 120, 60); c.set_source(stone); c.fill()
    for i in range(6):
        c.rectangle(ox - 52 + i * 20, oy - 98, 6, 50); c.set_source_rgba(0.35, 0.3, 0.32, 0.6); c.fill()
    c.arc(ox, oy - 105, 64, math.pi, 2 * math.pi); c.set_source(dome); c.fill()
    for sx in (-1, 1):
        c.rectangle(ox + sx * 165 - 26, oy - 82, 52, 36); c.set_source(stone); c.fill()
        c.arc(ox + sx * 165, oy - 82, 28, math.pi, 2 * math.pi); c.set_source(dome); c.fill()
    c.rectangle(ox - 3, oy - 200, 6, 32); c.set_source_rgb(0.7, 0.7, 0.72); c.fill()
    for _ in range(1100):  # la ville en contrebas
        y = rr.uniform(base - 120, base)
        x = rr.uniform(-60, W + 60)
        c.arc(x, y, rr.uniform(0.8, 2.6) * (0.5 + (y - base + 120) / 120), 0, 2 * math.pi)
        c.set_source_rgba(*rr.choice(SODIUM + [(0.9, 0.95, 1)]), rr.uniform(0.4, 1)); c.fill()
    glow(c, 540, base - 50, 900, (1, 0.6, 0.35), 0.15)


def shot_window_scene_v2(c, t, side):
    name = getattr(P, "_SCENE", "downtown")
    tt = t * 6
    c.save(); c.translate(0, -120)
    c.set_source_surface(S.SKY, 0, 0); c.paint()
    if name == "santa_monica":
        c.set_source_surface(S.FAR, _scroll(S.FAR.get_width(), 6, 300, tt, side), -80); c.paint()
        D.night_water(c, 930, a=(0.14, 0.07, 0.24))
        x = D.drift(t, side, 45, 220)
        pier(c, x, 1000, t)
        D.reflets(c, [(x + 160, 220, (1, 0.45, 0.75)), (x + 560, 80, (1, 0.85, 0.5))] + [(x + k * 95, 14, (1, 0.85, 0.55)) for k in range(-6, 7)], 960, t)
    elif name == "griffith":
        griffith(c, D.drift(t, side, 40, 200), 1000, t)
        c.rectangle(0, 1000, W, 600); c.set_source_rgb(0.04, 0.03, 0.07); c.fill()
    else:
        c.set_source_surface(S.FAR, _scroll(S.FAR.get_width(), 8, 300, tt, side), 0); c.paint()
        if name == "downtown":
            downtown_cluster(c, D.drift(t, side, 45, 200), 1000, t)
        else:
            hollywood(c, D.drift(t, side, 35, 160), 1000, t)
        D.street(c, t, side, NEON if name == "hollywood" else None)
    if name in ("santa_monica", "griffith"):
        D.railing(c, t, side)
    else:
        for k in range(2):
            x = (k * 720 - side * t * 520) % 1500 - 260
            palm(c, x, 1330, 880, -side * 40, 10 * math.sin(t + k), rim=(1, 0.6, 0.4))
    D.lamps(c, t, side, (1, 0.74, 0.4))
    D.cars(c, t, side)
    c.restore()


P.shot_window = shot_window_scene_v2
