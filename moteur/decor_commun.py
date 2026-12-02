"""Outils partagés par les villes : surfaces, tours éclairées, palmiers, défilement, voitures et lampadaires des vitres."""
import cairo, math, random
import scene as S
import pov as P
from scene import glow, W, H

WARM = S.WARM
SODIUM = [(1, 0.72, 0.38), (1, 0.62, 0.3), (1, 0.85, 0.55)]
PALM = (0.035, 0.025, 0.07)


def surf(w, h=1100):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    return s, cairo.Context(s)


def windows(c, rr, x, y, w, h, lit=0.5, cell=(16, 20), cols=None):
    nx, ny = max(1, int(w / cell[0])), max(1, int(h / cell[1]))
    for i in range(nx):
        for j in range(ny):
            if rr.random() < lit:
                c.rectangle(x + 4 + i * w / nx, y + 6 + j * h / ny, w / nx - 5, h / ny - 8)
                c.set_source_rgba(*(cols or rr.choice(WARM)), rr.uniform(0.45, 1)); c.fill()


def tower(c, rr, x, base, w, h, body=(0.1, 0.08, 0.2), lit=0.5, cols=None, cell=(16, 20)):
    g = cairo.LinearGradient(x, 0, x + w, 0)
    g.add_color_stop_rgb(0, *[v * 0.85 for v in body]); g.add_color_stop_rgb(1, *[min(1, v * 1.25) for v in body])
    c.rectangle(x, base - h, w, h); c.set_source(g); c.fill()
    c.rectangle(x, base - h, w, 3); c.set_source_rgba(1, 1, 1, 0.14); c.fill()
    windows(c, rr, x, base - h, w, h, lit, cell=cell, cols=cols)


def palm(c, x, by, h, lean=0.0, sway=0.0, col=PALM, rim=None):
    tx, ty = x + lean + sway * 0.4, by - h
    w0, w1 = max(2.0, h * 0.045), max(1.2, h * 0.022)
    c.move_to(x - w0, by)
    c.curve_to(x - w0 * 0.7 + lean * 0.1, by - h * 0.4, tx - w1 - lean * 0.2, ty + h * 0.45, tx - w1, ty)
    c.line_to(tx + w1, ty)
    c.curve_to(tx + w1 - lean * 0.2, ty + h * 0.45, x + w0 * 0.7 + lean * 0.1, by - h * 0.4, x + w0, by)
    c.close_path(); c.set_source_rgb(*col); c.fill()
    L = h * 0.42
    for k in range(9):
        a = -math.pi * 0.98 + k * (math.pi * 1.96) / 8.0
        wob = sway * 0.015 * (1 if k % 2 else -1)
        ex, ey = tx + math.cos(a + wob) * L, ty + math.sin(a + wob) * L * 0.5 + L * 0.42
        c1 = (tx + math.cos(a) * L * 0.55, ty + math.sin(a) * L * 0.6 - L * 0.12)
        c.move_to(tx, ty)
        c.curve_to(c1[0], c1[1] - L * 0.08, ex - (ex - tx) * 0.15, ey - L * 0.35, ex, ey)
        c.curve_to(ex - (ex - tx) * 0.15, ey - L * 0.18, c1[0], c1[1] + L * 0.1, tx, ty)
        c.close_path(); c.set_source_rgb(*col); c.fill()
    if rim:
        glow(c, tx, ty, L * 0.9, rim, 0.12)


def sky(top, mid, low, horizon, moon=(870, 520), stars=70, seed=3, haze=(1, 0.5, 0.3)):
    s, c = surf(W, H)
    g = cairo.LinearGradient(0, 0, 0, 1250)
    g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(0.45, *mid); g.add_color_stop_rgb(0.8, *low); g.add_color_stop_rgb(1, *horizon)
    c.set_source(g); c.paint()
    rr = random.Random(seed)
    for _ in range(stars):
        c.arc(rr.uniform(0, W), rr.uniform(0, 560), rr.uniform(0.7, 1.9), 0, 2 * math.pi)
        c.set_source_rgba(1, 1, 1, rr.uniform(0.2, 0.7)); c.fill()
    if moon:
        mx, my = moon
        glow(c, mx, my, 200, (1, 0.92, 0.85), 0.16)
        c.arc(mx, my, 50, 0, 2 * math.pi); c.set_source_rgb(1, 0.96, 0.88); c.fill()
        c.arc(mx + 18, my - 10, 43, 0, 2 * math.pi); c.set_source_rgb(*mid); c.fill()
    glow(c, 540, 1130, 700, haze, 0.16)
    return s


def scroll(sw, v, off, tt, side):
    M = sw - W
    A = (off + v * tt) % M
    return -A if side > 0 else -(M - A)


def water(c, top, t, side, cols, moon_x=870):
    g = cairo.LinearGradient(0, top, 0, top + 600)
    g.add_color_stop_rgb(0, 0.12, 0.08, 0.24); g.add_color_stop_rgb(1, 0.02, 0.02, 0.08)
    c.rectangle(0, top, W, 600); c.set_source(g); c.fill()
    if moon_x is not None:
        for k in range(14):
            y = top + 20 + k * 15
            wv = 90 - k * 3
            x = moon_x + 20 * math.sin(t * 1.7 + k)
            c.rectangle(x - wv / 2, y, wv, 4); c.set_source_rgba(1, 0.95, 0.85, 0.35 - k * 0.018); c.fill()
    for k in range(40):
        x = (k * 97 - side * t * 380) % 1200 - 60
        yy = top + 15 + (k * 37) % 300
        c.rectangle(x, yy, 16 + (k % 5) * 7, 3); c.set_source_rgba(*cols[k % len(cols)], 0.38); c.fill()


def street(c, t, side, neon=None, dash=True):
    c.rectangle(0, 1000, W, 600); c.set_source_rgb(0.09, 0.07, 0.12); c.fill()
    c.rectangle(0, 1000, W, 40); c.set_source_rgb(0.19, 0.16, 0.23); c.fill()
    for k in range(8):
        x = (k * 160 - side * t * 600) % 1280 - 100
        glow(c, x, 1030, 90, (neon or WARM)[k % len(neon or WARM)], 0.35)
    if dash:
        for k in range(10):
            x = (k * 140 - side * t * 1500) % 1400 - 160
            c.rectangle(x, 1090, 70, 8); c.set_source_rgba(1, 1, 0.9, 0.5); c.fill()


def railing(c, t, side):
    for k in range(8):
        x = (k * 170 - side * t * 1400) % 1360 - 140
        c.rectangle(x, 1250, 16, 160); c.set_source_rgb(0.05, 0.04, 0.08); c.fill()
    c.rectangle(0, 1250, W, 14); c.set_source_rgb(0.05, 0.04, 0.08); c.fill()


def lamps(c, t, side, col=(1, 0.74, 0.4)):
    for k in range(3):
        x = (k * 520 - side * t * 900) % 1560 - 240
        glow(c, x, 500, 220, col, 0.5)
        c.rectangle(x - 8, 500, 16, 1000); c.set_source_rgb(0.04, 0.03, 0.06); c.fill()


def cars(c, t, side):
    for j, (period, off, kk, colid) in enumerate(((5.0, 0.8, 1.15, 1), (7.0, 3.4, 1.0, 3), (6.0, 2.0, 1.25, 4))):
        u = ((t + off) % period) / 1.6
        if u < 1:
            x = -400 + u * 1900 if j != 1 else 1500 - u * 1900
            facing = (-side if j != 1 else side)
            P.draw_side_car(c, x if side < 0 else W - x, 1265, kk, P.CAR_COLS[colid], facing)


def roadside_palms(rim=(1, 0.6, 0.4), spacing=11, X=8.6):
    """Ajoute des palmiers le long de la route dans la vue pare-brise."""
    orig = P.draw_traffic

    def f(c, t):
        zc = t * P.SPEED
        off = zc % spacing
        items = []
        for i in range(9):
            z = i * spacing - off + 3
            if z < 1.2:
                continue
            for side in (-1, 1):
                items.append((z, side))
        for z, side in sorted(items, key=lambda v: -v[0]):
            bx, by = P.proj(X * side, 1.3, z)
            tx, ty = P.proj(X * side, -3.9, z)
            hpx = by - ty
            if hpx < 18:
                continue
            sway = 6 * math.sin(t * 0.8 + z * 0.4) * hpx / 400
            palm(c, bx, by, hpx, lean=-side * hpx * 0.06, sway=sway, rim=rim if z > 14 else None)
        orig(c, t)
    P.draw_traffic = f


def recolor_blocks(rr, cols, neons, low=None):
    for b in P.BLOCKS:
        if low:
            b["h"] = max(8, b["h"] * low[0]) if b["z"] % 3 else b["h"] * low[1]
        b["col"] = rr.choice(cols)
        b["ncol"] = rr.choice(neons)


# ---------------------------------------------------------------- monuments « héros » des vitres (méthode Paris v2)
def local_t(t):
    """Temps écoulé depuis le début du plan en cours."""
    start = max([0.0] + [float(x) for x in getattr(P, "cuts", []) if x <= t])
    return t - start


def drift(t, side, speed=50, span=260):
    """Abscisse d'un monument lointain : il traverse lentement la vitre pendant le plan (toujours visible en entier)."""
    return 540 + side * (span - speed * local_t(t))


def reflets(c, items, top, t):
    """Reflets verticaux qui ondulent dans l'eau sous chaque lumière : items = [(x, largeur, couleur)]."""
    for x, wd, col in items:
        for k in range(16):
            y = top + 12 + k * 18
            ww = wd * (1 - k / 22) * (0.75 + 0.25 * math.sin(t * 3 + k * 1.7 + x * 0.01))
            c.rectangle(x - ww / 2 + 6 * math.sin(t * 2 + k), y, ww, 5)
            c.set_source_rgba(*col, 0.5 * (1 - k / 16)); c.fill()


def night_water(c, top, h=600, a=(0.14, 0.09, 0.26), b=(0.03, 0.03, 0.09)):
    g = cairo.LinearGradient(0, top, 0, top + h * 0.7)
    g.add_color_stop_rgb(0, *a); g.add_color_stop_rgb(1, *b)
    c.rectangle(0, top, W, h); c.set_source(g); c.fill()


def bulbs(c, pts, t, col=(1, 0.88, 0.55), r=4, chase=True):
    """Rangée d'ampoules qui « courent » (enseignes de casino)."""
    for i, (x, y) in enumerate(pts):
        on = (not chase) or ((i + int(t * 10)) % 3 != 0)
        c.arc(x, y, r, 0, 2 * math.pi); c.set_source_rgba(*col, 1 if on else 0.25); c.fill()
        if on:
            glow(c, x, y, r * 4, col, 0.35)
