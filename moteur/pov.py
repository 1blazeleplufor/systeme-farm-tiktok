"""POV du 4e gars dans un SUV premium la nuit à Rotterdam."""
import sys
sys.argv = [sys.argv[0]] + sys.argv[1:]
import cairo, math, random, subprocess
import numpy as np
import scene as S
from scene import glow, beat_phase, frame_val, INK, Slime, W, H, FPS

OUT = sys.argv[1] if len(sys.argv) > 1 else "pov.mp4"
DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 18.0
rr = random.Random(3)
AMB1, AMB2 = (1.0, 0.25, 0.75), (0.25, 0.75, 1.0)


def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()


def amb_strip(c, pts, t, width=7):
    bass = frame_val(S.BASS, t)
    g = cairo.LinearGradient(pts[0][0], pts[0][1], pts[-1][0], pts[-1][1])
    g.add_color_stop_rgb(0, *AMB1); g.add_color_stop_rgb(1, *AMB2)
    for wdt, a in ((width * 5, 0.10 + 0.15 * bass), (width * 2.2, 0.25 + 0.2 * bass), (width, 1)):
        c.move_to(*pts[0])
        if len(pts) == 3:
            c.curve_to(*pts[1], *pts[1], *pts[2])
        else:
            for p in pts[1:]:
                c.line_to(*p)
        c.set_source(g); c.set_line_width(wdt); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.push_group(); c.stroke(); c.pop_group_to_source(); c.paint_with_alpha(a)
        c.set_source(g)


def leather(c, x0, y0, x1, y1, base=(0.09, 0.07, 0.11)):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *[min(1, v * 1.8) for v in base]); g.add_color_stop_rgb(1, *[v * 0.5 for v in base])
    return g



# ---------------- traffic ----------------
CAR_COLS = [(0.08, 0.08, 0.1), (0.85, 0.86, 0.9), (0.4, 0.42, 0.48), (0.15, 0.2, 0.45), (0.5, 0.08, 0.12), (0.9, 0.9, 0.92)]
SAME = [dict(X=0.0, z0=13, v=0.0, col=0), dict(X=3.6, z0=8, v=-1.3, col=1), dict(X=3.6, z0=30, v=-0.6, col=4),
        dict(X=0.0, z0=48, v=0.5, col=3), dict(X=3.6, z0=60, v=-0.9, col=2), dict(X=0.0, z0=75, v=0.3, col=5)]
ONC = [dict(X=-5.0, z0=10, col=2), dict(X=-8.4, z0=33, col=0), dict(X=-5.0, z0=55, col=5), dict(X=-8.4, z0=78, col=3)]


def _car_box(X, z, front):
    sc = F / max(z, 0.5)
    cx, gy = proj(X, 1.3, z)
    return cx, gy, sc


def draw_car_rear(c, X, z, col, t, brake):
    cx, gy, sc = _car_box(X, z, False)
    w, h = 1.95 * sc, 1.55 * sc
    # light reflections on the wet-looking road
    for sx in (-1, 1):
        g = cairo.LinearGradient(0, gy, 0, gy + 1.6 * sc)
        g.add_color_stop_rgba(0, 1, 0.1, 0.15, 0.45 if brake else 0.3); g.add_color_stop_rgba(1, 1, 0.1, 0.15, 0)
        c.rectangle(cx + sx * w * 0.38 - 0.12 * sc, gy, 0.24 * sc, 1.6 * sc); c.set_source(g); c.fill()
    # shadow + wheels
    c.save(); c.translate(cx, gy); c.scale(w * 0.62, 0.12 * sc); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(0, 0, 0, 0.6); c.fill()
    for sx in (-1, 1):
        c.rectangle(cx + sx * w * 0.36 - 0.14 * sc, gy - 0.35 * sc, 0.28 * sc, 0.35 * sc); c.set_source_rgb(0.02, 0.02, 0.03); c.fill()
    # body
    rrect(c, cx - w / 2, gy - h * 0.62, w, h * 0.5, 0.18 * sc)
    g = cairo.LinearGradient(0, gy - h * 0.62, 0, gy - h * 0.12)
    g.add_color_stop_rgb(0, *[min(1, v * 1.25 + 0.05) for v in col]); g.add_color_stop_rgb(1, *[v * 0.55 for v in col])
    c.set_source(g); c.fill()
    # cabin
    c.move_to(cx - w * 0.47, gy - h * 0.6); c.line_to(cx - w * 0.36, gy - h); c.line_to(cx + w * 0.36, gy - h); c.line_to(cx + w * 0.47, gy - h * 0.6); c.close_path()
    c.set_source_rgb(*[v * 0.85 for v in col]); c.fill()
    c.move_to(cx - w * 0.41, gy - h * 0.63); c.line_to(cx - w * 0.33, gy - h * 0.95); c.line_to(cx + w * 0.33, gy - h * 0.95); c.line_to(cx + w * 0.41, gy - h * 0.63); c.close_path()
    g = cairo.LinearGradient(cx - w / 2, 0, cx + w / 2, 0)
    g.add_color_stop_rgb(0, 0.05, 0.05, 0.1); g.add_color_stop_rgb(0.5, 0.18, 0.14, 0.3); g.add_color_stop_rgb(1, 0.05, 0.05, 0.1)
    c.set_source(g); c.fill()
    # full-width LED light bar + corner lights
    ty = gy - h * 0.5
    a = 1.0 if brake else 0.75
    glow(c, cx, ty, w * 0.9, (1, 0.1, 0.15), 0.35 * a)
    c.rectangle(cx - w * 0.46, ty - 0.035 * sc, w * 0.92, 0.07 * sc); c.set_source_rgba(1, 0.15, 0.2, a); c.fill()
    for sx in (-1, 1):
        rrect(c, cx + sx * w * 0.46 - (0.32 * sc if sx > 0 else 0), ty - 0.09 * sc, 0.32 * sc, 0.18 * sc, 0.05 * sc)
        c.set_source_rgba(1, 0.2, 0.25, a); c.fill()
        glow(c, cx + sx * w * 0.38, ty, 0.6 * sc, (1, 0.15, 0.2), 0.6 * a)
    if brake:
        c.rectangle(cx - w * 0.12, gy - h * 0.97, w * 0.24, 0.04 * sc); c.set_source_rgb(1, 0.2, 0.25); c.fill()
    # plate
    c.rectangle(cx - 0.26 * sc, gy - h * 0.34, 0.52 * sc, 0.12 * sc); c.set_source_rgb(0.92, 0.92, 0.85); c.fill()
    c.rectangle(cx - 0.26 * sc, gy - h * 0.34, 0.05 * sc, 0.12 * sc); c.set_source_rgb(0.1, 0.2, 0.7); c.fill()
    # roof highlight from street lights
    c.move_to(cx - w * 0.33, gy - h); c.line_to(cx + w * 0.33, gy - h); c.set_source_rgba(1, 0.9, 0.7, 0.35); c.set_line_width(max(1, 0.03 * sc)); c.stroke()


def draw_car_front(c, X, z, col, t):
    cx, gy, sc = _car_box(X, z, True)
    w, h = 1.95 * sc, 1.55 * sc
    # headlight beams on the road
    for sx in (-1, 1):
        c.move_to(cx + sx * w * 0.36, gy - h * 0.45)
        c.line_to(cx + sx * w * 0.36 - 1.2 * sc, gy + 3 * sc); c.line_to(cx + sx * w * 0.36 + 1.2 * sc, gy + 3 * sc); c.close_path()
        c.set_source_rgba(1, 0.97, 0.85, 0.08); c.fill()
    c.save(); c.translate(cx, gy); c.scale(w * 0.62, 0.12 * sc); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(0, 0, 0, 0.6); c.fill()
    rrect(c, cx - w / 2, gy - h * 0.6, w, h * 0.5, 0.18 * sc); c.set_source_rgb(*[v * 0.7 for v in col]); c.fill()
    c.move_to(cx - w * 0.45, gy - h * 0.58); c.line_to(cx - w * 0.33, gy - h); c.line_to(cx + w * 0.33, gy - h); c.line_to(cx + w * 0.45, gy - h * 0.58); c.close_path()
    c.set_source_rgb(0.06, 0.06, 0.1); c.fill()
    # grille
    rrect(c, cx - w * 0.22, gy - h * 0.42, w * 0.44, h * 0.18, 0.06 * sc); c.set_source_rgb(0.03, 0.03, 0.05); c.fill()
    # headlights: big glare + anamorphic streak
    for sx in (-1, 1):
        hx, hy = cx + sx * w * 0.36, gy - h * 0.45
        glow(c, hx, hy, 2.6 * sc + 30, (0.85, 0.92, 1), 0.55)
        glow(c, hx, hy, 0.5 * sc + 6, (1, 1, 1), 1.0)
        c.rectangle(hx - 4.5 * sc, hy - max(1, 0.02 * sc), 9 * sc, max(2, 0.04 * sc)); c.set_source_rgba(0.7, 0.85, 1, 0.35); c.fill()
        c.rectangle(hx - 0.22 * sc, hy - 0.04 * sc, 0.44 * sc, 0.08 * sc); c.set_source_rgb(1, 1, 1); c.fill()


def car_z(i, d, t):
    """Distance d'une voiture. Aucune ne surgit ni ne disparaît près de nous :
    - voie de droite (on les double) : elles sortent par la droite de l'écran (z -> 1.3), puis reviennent tout au fond ;
    - notre voie (elles s'éloignent) : elles partent au loin et s'effacent, sans jamais réapparaître devant nous ;
    - en face : elles sortent par la gauche de l'écran, phares compris."""
    if d["X"] == 0.0 and i == 0:
        return 8.5 + 2 * math.sin(t * 0.35)
    if d["v"] > 0:
        return 6 + (d["z0"] - 6 + d["v"] * t) % 400
    return 1.3 + (d["z0"] - 1.3 + d["v"] * t) % 88.7


def car_alpha(z, zmax=90.0):
    return max(0.0, min(1.0, (zmax - z) / 12))  # fondu au loin (là où elles sont minuscules) : 0 % au point de réapparition


def draw_traffic(c, t):
    cars = []
    for i, d in enumerate(SAME):
        z = car_z(i, d, t)
        brake = (math.sin(t * 0.9 + i * 2.3) > 0.75)
        cars.append((z, "r", d, brake))
    for d in ONC:
        z = 0.45 + (d["z0"] - (SPEED + 13) * t) % 86.45
        cars.append((z, "f", d, False))
    # median barrier
    a, b = proj(-2.6, 1.3, 70), proj(-2.6, 1.3, 1)
    a2, b2 = proj(-2.6, 0.5, 70), proj(-2.6, 0.5, 1)
    c.move_to(*a); c.line_to(*b); c.line_to(*b2); c.line_to(*a2); c.close_path(); c.set_source_rgb(0.25, 0.24, 0.3); c.fill()
    for z, kind, d, brake in sorted(cars, key=lambda v: -v[0]):
        a = car_alpha(z, 86.9 if kind == "f" else 90.0)
        if a <= 0 or z < (1.3 if (kind == "r" and d["X"] != 0.0) else 0.45 if kind == "f" else 2.2):
            continue
        col = CAR_COLS[d["col"]]
        c.push_group()
        if kind == "r":
            draw_car_rear(c, d["X"], z, col, t, brake)
        else:
            draw_car_front(c, d["X"], z, col, t)
        c.pop_group_to_source(); c.paint_with_alpha(a)


def draw_side_car(c, x, y, k, col, facing):
    """Side view of a car passing next to us (for the window shots). facing=+1 -> front on the right."""
    L, Hh = 560 * k, 170 * k
    c.save(); c.translate(x, y); c.scale(facing, 1)
    glow(c, L / 2 + 40 * k, -70 * k, 260 * k, (0.9, 0.95, 1), 0.5)
    glow(c, -L / 2, -80 * k, 120 * k, (1, 0.1, 0.15), 0.6)
    c.move_to(-L / 2, -40 * k); c.curve_to(-L / 2, -110 * k, -L / 2 + 20 * k, -120 * k, -L / 2 + 60 * k, -120 * k)
    c.line_to(-L / 2 + 140 * k, -Hh); c.line_to(L / 2 - 200 * k, -Hh); c.line_to(L / 2 - 110 * k, -120 * k)
    c.curve_to(L / 2 - 20 * k, -110 * k, L / 2, -90 * k, L / 2, -40 * k); c.line_to(L / 2, -20 * k); c.line_to(-L / 2, -20 * k); c.close_path()
    g = cairo.LinearGradient(0, -Hh, 0, 0); g.add_color_stop_rgb(0, *[min(1, v * 1.3 + 0.08) for v in col]); g.add_color_stop_rgb(1, *[v * 0.5 for v in col])
    c.set_source(g); c.fill()
    c.move_to(-L / 2 + 150 * k, -Hh + 10 * k); c.line_to(L / 2 - 205 * k, -Hh + 10 * k); c.line_to(L / 2 - 130 * k, -122 * k); c.line_to(-L / 2 + 80 * k, -122 * k); c.close_path()
    c.set_source_rgb(0.08, 0.07, 0.14); c.fill()
    c.move_to(-L / 2 + 10 * k, -70 * k); c.line_to(L / 2 - 10 * k, -70 * k); c.set_source_rgba(1, 1, 1, 0.2); c.set_line_width(3); c.stroke()
    for wx in (-L / 2 + 110 * k, L / 2 - 110 * k):
        c.arc(wx, -20 * k, 45 * k, 0, 2 * math.pi); c.set_source_rgb(0.03, 0.03, 0.04); c.fill()
        c.arc(wx, -20 * k, 26 * k, 0, 2 * math.pi); c.set_source_rgb(0.5, 0.5, 0.56); c.fill()
    rrect(c, L / 2 - 50 * k, -95 * k, 48 * k, 18 * k, 6 * k); c.set_source_rgb(1, 1, 1); c.fill()
    rrect(c, -L / 2, -100 * k, 26 * k, 20 * k, 6 * k); c.set_source_rgb(1, 0.15, 0.2); c.fill()
    c.restore()


# ---------------- outside, forward perspective ----------------
VPX, VPY, F = 540, 700, 330
BLOCKS = []
for side in (-1, 1):
    z = 0
    for k in range(40):
        ln = rr.uniform(8, 16)
        BLOCKS.append(dict(side=side, z=z, len=ln, h=rr.uniform(14, 45), col=rr.choice([(0.12, 0.08, 0.22), (0.1, 0.1, 0.2), (0.15, 0.08, 0.18)]),
                           lit=[[rr.random() < 0.5 for _ in range(10)] for _ in range(4)], wc=rr.choice(S.WARM), neon=rr.random() < 0.3,
                           ncol=rr.choice([AMB1, AMB2, (1, 0.8, 0.3)])))
        z += ln + rr.uniform(1, 4)
BLOCK_LOOP = z
SPEED = 16.0


def proj(X, Y, z):
    z = max(0.3, z)
    return VPX + X * F / z, VPY + Y * F / z


HAZE = (0.32, 0.2, 0.36)


def _lit(col, f, add=0.0):
    return tuple(min(1.0, v * f + add) for v in col)


def _quad(c, pts):
    c.move_to(*pts[0])
    for p_ in pts[1:]:
        c.line_to(*p_)
    c.close_path()


def _mix(a, b, k):
    return tuple(a[i] * (1 - k) + b[i] * k for i in range(3))


def _grid(bl):
    """Plan de façade d'un immeuble (étages, colonnes, fenêtres allumées, vitrines) : tiré une fois par immeuble."""
    if "grid" not in bl:
        r = random.Random(int(bl["z"] * 1000) + (7 if bl["side"] > 0 else 3))
        fl = max(3, int(bl["h"] / 3.1))
        cols = max(2, int(bl["len"] / 2.3))
        bl["grid"] = dict(fl=fl, cols=cols, lit=[[r.random() < 0.38 for _ in range(cols)] for _ in range(fl)],
                          warm=[[r.uniform(0.75, 1.0) for _ in range(cols)] for _ in range(fl)],
                          shop=[r.random() < 0.75 for _ in range(cols)], awn=r.choice([(0.55, 0.1, 0.12), (0.1, 0.25, 0.2), (0.12, 0.12, 0.3), (0.5, 0.35, 0.1)]),
                          depth=r.uniform(10, 16), roof=[(r.uniform(0.1, 0.9), r.uniform(0.6, 1.6)) for _ in range(r.randint(1, 3))],
                          sign=r.random() < 0.35, sign_z=r.uniform(0.2, 0.8))
    return bl["grid"]


def draw_block_3d(c, bl, z1, t):
    """Immeuble en volume le long de la route : façade côté route + pignon face à nous + toit, étages, fenêtres, vitrines."""
    g = _grid(bl)
    side = bl["side"]
    z1c = max(z1, 0.55)
    z2 = z1 + bl["len"]
    X = 11 * side
    X2 = X + side * g["depth"]
    GND, top = 1.3, 1.3 - bl["h"]
    fog = min(0.7, (z1 / 95) ** 1.3)
    base = bl["col"]
    face = _mix(base, HAZE, fog)
    # pignon (face tournée vers nous) : visible quand l'immeuble est devant
    if z1 > 0.6:
        cap = _mix(_lit(base, 0.62), HAZE, fog)
        _quad(c, [proj(X, GND, z1), proj(X2, GND, z1), proj(X2, top, z1), proj(X, top, z1)])
        c.set_source_rgb(*cap); c.fill_preserve(); c.set_source_rgba(0, 0, 0, 0.55); c.set_line_width(1.5); c.stroke()
        # fenêtres du pignon (petites, rares)
        for j in range(1, g["fl"]):
            for k in range(2):
                if not g["lit"][j][k]:
                    continue
                xa = X + side * g["depth"] * (0.25 + 0.4 * k); xb = xa + side * g["depth"] * 0.14
                ya = GND - (j + 0.25) * bl["h"] / g["fl"]; yb = ya - bl["h"] / g["fl"] * 0.5
                _quad(c, [proj(xa, ya, z1), proj(xb, ya, z1), proj(xb, yb, z1), proj(xa, yb, z1)])
                c.set_source_rgba(*_mix(bl["wc"], HAZE, fog), 0.75); c.fill()
    # façade côté route, dégradé : plus claire en bas (lampadaires), plus sombre en haut
    pts = [proj(X, GND, z1c), proj(X, GND, z2), proj(X, top, z2), proj(X, top, z1c)]
    _quad(c, pts)
    ya_, yb_ = pts[3][1], pts[0][1]
    gr = cairo.LinearGradient(0, ya_, 0, yb_)
    gr.add_color_stop_rgb(0, *_lit(face, 0.7)); gr.add_color_stop_rgb(0.75, *face); gr.add_color_stop_rgb(1, *_lit(face, 1.35, 0.03))
    c.set_source(gr); c.fill_preserve(); c.set_source_rgba(0, 0, 0, 0.6); c.set_line_width(1.6); c.stroke()
    fh = bl["h"] / g["fl"]
    seg = bl["len"] / g["cols"]
    big = z1c < 40
    # lignes d'étage (bandeaux)
    if big:
        for j in range(1, g["fl"]):
            yy = GND - j * fh
            a_, b_ = proj(X, yy, z1c), proj(X, yy, z2)
            c.move_to(*a_); c.line_to(*b_); c.set_source_rgba(0, 0, 0, 0.28); c.set_line_width(max(1, 6 / z1c)); c.stroke()
    # fenêtres en perspective
    for j in range(1, g["fl"]):
        y_top = GND - (j + 0.78) * fh; y_bot = GND - (j + 0.22) * fh
        for i in range(g["cols"]):
            za = z1 + (i + 0.22) * seg; zb = za + seg * 0.56
            if za < 0.8:
                continue
            q = [proj(X, y_bot, za), proj(X, y_bot, zb), proj(X, y_top, zb), proj(X, y_top, za)]
            if abs(q[1][0] - q[0][0]) < 0.6:
                continue
            _quad(c, q)
            if g["lit"][j][i]:
                w = _mix(_lit(bl["wc"], g["warm"][j][i]), HAZE, fog * 0.6)
                c.set_source_rgb(*w)
            else:
                c.set_source_rgb(*_mix((0.06, 0.07, 0.16), HAZE, fog))
            c.fill()
            if big and za < 22:  # encadrement + appui de fenêtre sur les immeubles proches
                _quad(c, q); c.set_source_rgba(0, 0, 0, 0.5); c.set_line_width(max(1, 4 / za)); c.stroke()
    # rez-de-chaussée : vitrines éclairées + store coloré
    shop_top = GND - fh * 0.95
    for i in range(g["cols"]):
        za = z1 + (i + 0.08) * seg; zb = za + seg * 0.84
        if za < 0.8:
            continue
        q = [proj(X, GND - 0.15, za), proj(X, GND - 0.15, zb), proj(X, shop_top, zb), proj(X, shop_top, za)]
        if abs(q[1][0] - q[0][0]) < 0.6:
            continue
        _quad(c, q)
        if g["shop"][i]:
            gr2 = cairo.LinearGradient(0, q[2][1], 0, q[0][1])
            gr2.add_color_stop_rgb(0, *_mix((0.55, 0.36, 0.2), HAZE, fog * 0.5)); gr2.add_color_stop_rgb(1, *_mix((0.98, 0.8, 0.52), HAZE, fog * 0.5))
            c.set_source(gr2)
        else:
            c.set_source_rgb(*_mix((0.18, 0.18, 0.22), HAZE, fog))   # rideau de fer
        c.fill()
        if g["shop"][i] and za < 25:                         # montants de vitrine
            for f_ in (0.33, 0.66):
                zz_ = za + (zb - za) * f_
                p1_, p2_ = proj(X, GND - 0.15, zz_), proj(X, shop_top, zz_)
                c.move_to(*p1_); c.line_to(*p2_); c.set_source_rgba(0.1, 0.06, 0.08, 0.7); c.set_line_width(max(1, 5 / za)); c.stroke()
        if g["shop"][i] and big:
            aw = [proj(X - side * 0.6, shop_top, za), proj(X - side * 0.6, shop_top, zb), proj(X, shop_top - fh * 0.25, zb), proj(X, shop_top - fh * 0.25, za)]
            _quad(c, aw); c.set_source_rgb(*_mix(g["awn"], HAZE, fog)); c.fill()
    # halo des vitrines sur le trottoir
    if z1c < 45:
        a_, b_ = proj(X - side * 2.5, GND, z1c), proj(X, GND, z2)
        c.save(); c.set_operator(cairo.OPERATOR_ADD)
        _quad(c, [proj(X, GND, z1c), proj(X, GND, z2), proj(X - side * 2.8, GND, z2), proj(X - side * 2.8, GND, z1c)])
        c.set_source_rgba(0.35, 0.25, 0.12, 0.35 * (1 - fog)); c.fill(); c.restore()
    # corniche en saillie + toit
    cor = [proj(X - side * 0.5, top, z1c), proj(X - side * 0.5, top, z2), proj(X - side * 0.5, top + 0.7, z2), proj(X - side * 0.5, top + 0.7, z1c)]
    _quad(c, cor); c.set_source_rgb(*_mix(_lit(base, 1.5, 0.05), HAZE, fog)); c.fill()
    if z1 > 0.6:
        _quad(c, [proj(X - side * 0.5, top, z1), proj(X2, top, z1), proj(X2, top - 0.25, z1), proj(X - side * 0.5, top - 0.25, z1)])
        c.set_source_rgb(*_mix(_lit(base, 1.3), HAZE, fog)); c.fill()
    for (u, hh) in g["roof"]:                                  # cheminées / édicules sur le toit
        zz = z1 + u * bl["len"]
        if zz < 1:
            continue
        xa, xb = X + side * 1.5, X + side * 3.5
        _quad(c, [proj(xa, top, zz), proj(xb, top, zz), proj(xb, top - hh, zz), proj(xa, top - hh, zz)])
        c.set_source_rgb(*_mix(_lit(base, 0.8), HAZE, fog)); c.fill()
    # enseigne verticale lumineuse (drapeau) sur certains immeubles
    if g["sign"] and bl.get("neon", False) and z1c < 60:
        zz = z1 + g["sign_z"] * bl["len"]
        if zz > 1:
            ya, yb = GND - fh * 1.2, GND - fh * 3.2
            q = [proj(X, ya, zz), proj(X - side * 1.8, ya, zz), proj(X - side * 1.8, yb, zz), proj(X, yb, zz)]
            _quad(c, q); c.set_source_rgb(*bl["ncol"]); c.fill_preserve(); c.set_source_rgba(0, 0, 0, 0.6); c.set_line_width(1); c.stroke()
            cx_, cy_ = proj(X - side * 0.9, (ya + yb) / 2, zz)
            glow(c, cx_, cy_, 260 / zz, bl["ncol"], 0.5)
    # trottoir (bordure)
    a_, b_ = proj(X - side * 2.8, GND, z1c), proj(X - side * 2.8, GND, z2)
    c.move_to(*a_); c.line_to(*b_); c.set_source_rgba(0.6, 0.55, 0.7, 0.35 * (1 - fog)); c.set_line_width(max(1, 8 / z1c)); c.stroke()


def draw_outside_forward(c, t, yaw=0):
    # sky + skyline + bridge far ahead
    c.set_source_surface(S.SKY, 0, -150); c.paint()
    c.save(); c.translate(VPX - 650 - yaw * 0.2, VPY - 520); c.scale(0.5, 0.5)
    c.set_source_surface(S.NEAR, -900, 0); c.paint(); c.restore()
    k = 0.42 + 0.02 * t
    c.save(); c.translate(VPX - 620 * k * 1.0 - yaw * 0.3, VPY - 990 * k + 2); c.scale(k, k)
    c.set_source_surface(S.BRIDGE, 0, 0); c.paint(); c.restore()
    # ground
    c.rectangle(0, VPY, W, H); c.set_source_rgb(0.06, 0.04, 0.1); c.fill()
    # road
    for X0, X1, col in ((-10.5, 5.5, (0.1, 0.08, 0.14)),):
        a, b = proj(X0, 1.3, 60), proj(X1, 1.3, 60)
        cc, d = proj(X1, 1.3, 0.8), proj(X0, 1.3, 0.8)
        c.move_to(*a); c.line_to(*b); c.line_to(*cc); c.line_to(*d); c.close_path()
        c.set_source_rgb(*col); c.fill()
    off = (t * SPEED) % 8
    for i in range(10):
        z1 = i * 8 - off + 1
        z2 = z1 + 3
        if z1 < 0.5:
            continue
        for X in (-1.8, 1.8, 5.4, -6.7):
            p1, p2, p3, p4 = proj(X - 0.08, 1.3, z2), proj(X + 0.08, 1.3, z2), proj(X + 0.08, 1.3, z1), proj(X - 0.08, 1.3, z1)
            c.move_to(*p1); c.line_to(*p2); c.line_to(*p3); c.line_to(*p4); c.close_path()
            c.set_source_rgba(1, 1, 0.9, 0.7); c.fill()
    # buildings both sides (far to near)
    zc = t * SPEED
    vis = []
    for bl in BLOCKS:
        z1 = (bl["z"] - zc) % BLOCK_LOOP
        if z1 < 90:
            vis.append((z1, bl))
    for z1, bl in sorted(vis, key=lambda v: -v[0]):
        draw_block_3d(c, bl, z1, t)
    # street lamps
    off = (t * SPEED) % 14
    for i in range(7):
        z = i * 14 - off + 2
        if z < 0.8:
            continue
        for side in (-1, 1):
            X = 7.5 * side
            bx, by = proj(X, 1.3, z)
            tx, ty = proj(X, -5, z)
            c.move_to(bx, by); c.line_to(tx, ty); c.set_source_rgb(0.05, 0.04, 0.08); c.set_line_width(max(2, 40 / z)); c.stroke()
            lx, ly = proj(X - 1.2 * side, -5, z)
            glow(c, lx, ly, 900 / z, (1, 0.8, 0.5), 0.6)
            c.arc(lx, ly, max(2, 50 / z), 0, 2 * math.pi); c.set_source_rgb(1, 0.95, 0.8); c.fill()
    draw_traffic(c, t)


# ---------------- slimes for POV ----------------
def draw_arm(c, sl, sx, sy, ex, ey, side, k):
    mx, my = (sx + ex) / 2 + side * 10 * k, (sy + ey) / 2 + 18 * k
    for wdt, col in ((20 * k, INK), (11 * k, sl.color)):
        c.move_to(sx, sy); c.curve_to(mx, my, mx, my, ex, ey)
        c.set_source_rgb(*col); c.set_line_width(wdt); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.arc(ex, ey, 15 * k, 0, 2 * math.pi); c.set_source_rgb(*sl.color); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(5 * k); c.stroke()


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


VAPES = []  # start times, filled once the shot list is known


def _vk(t):
    for v in VAPES:
        if 0 <= t - v < 4.0:
            return t - v
    return None


def vape_lift(t):
    u = _vk(t)
    if u is None:
        return 0.0
    if u < 0.6:
        return ease(u / 0.6)
    if u < 1.5:
        return 1.0
    if u < 2.0:
        return 1 - ease((u - 1.5) / 0.5)
    return 0.0


def vape_inhale(t):
    u = _vk(t)
    return u is not None and 0.6 < u < 1.5


def vape_clouds(c, t, sl, p, bob):
    u = _vk(t)
    if u is None or u < 1.5:
        return
    ox, oy = sl.to_screen(0, sl.h * 1.0, p, bob)
    rnd2 = random.Random(int(VAPES.index(next(v for v in VAPES if 0 <= t - v < 4.0))))
    for i in range(16):
        birth = 1.5 + i * 0.07
        age = u - birth
        if age < 0:
            continue
        life = age / 2.4
        if life > 1:
            continue
        dx = rnd2.uniform(-1, 1)
        x = ox + dx * 160 * life + 60 * math.sin(age * 1.5 + i)
        y = oy - 40 - 380 * life ** 0.8
        r = 40 + 130 * life + rnd2.uniform(-10, 10)
        a = 0.45 * (1 - life) ** 1.3
        g = cairo.RadialGradient(x, y, 0, x, y, r)
        g.add_color_stop_rgba(0, 0.95, 0.93, 1, a); g.add_color_stop_rgba(0.7, 0.9, 0.85, 1, a * 0.6); g.add_color_stop_rgba(1, 0.9, 0.85, 1, 0)
        c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()


class BackSlime(Slime):
    """Seen from behind (front seats), looking at the road."""
    def face(self, c, t, p, bob):
        pass

    def accessory(self, c, t, p, bob):
        k = self.w / 100
        if self.name == "driver":  # backwards cap: visor towards us
            pts = [self.to_screen(x, y, p, bob) for x, y in
                   [(-self.w * 0.85, self.h * 0.9), (-self.w * 0.6, self.h * 1.16), (self.w * 0.6, self.h * 1.16), (self.w * 0.85, self.h * 0.9)]]
            c.move_to(*pts[0]); c.curve_to(*pts[1], *pts[2], *pts[3]); c.close_path()
            c.set_source_rgb(0.08, 0.08, 0.1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
            a, b = self.to_screen(-self.w * 0.55, self.h * 0.92, p, bob), self.to_screen(self.w * 0.55, self.h * 0.92, p, bob)
            c.move_to(*a); c.curve_to(a[0], a[1] + 50, b[0], b[1] + 50, *b); c.close_path()
            c.set_source_rgb(0.12, 0.12, 0.15); c.fill_preserve(); c.set_source_rgb(*INK); c.stroke()
        elif self.name == "girl":  # two puff buns with bows + hoop earrings
            for side in (-1, 1):
                bx, by = self.to_screen(side * self.w * 0.55, self.h * 1.08, p, bob)
                c.arc(bx, by, self.w * 0.38, 0, 2 * math.pi); c.set_source_rgb(0.12, 0.06, 0.1); c.fill_preserve()
                c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
                for q in range(6):
                    a = q * 1.05 + side
                    c.arc(bx + self.w * 0.22 * math.cos(a), by + self.w * 0.22 * math.sin(a), self.w * 0.09, 0, 2 * math.pi)
                    c.set_source_rgba(0.3, 0.15, 0.25, 0.6); c.fill()
                kx, ky = self.to_screen(side * self.w * 0.32, self.h * 0.98, p, bob)
                c.save(); c.translate(kx, ky); c.scale(k, k)
                for s2 in (-1, 1):
                    c.move_to(0, 0); c.curve_to(s2 * 30, -22, s2 * 34, 20, 0, 0)
                c.set_source_rgb(1, 0.85, 0.2); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
                c.restore()
                sw = 0.25 * math.sin(t * 6 + side)
                ex, ey = self.to_screen(side * self.w * 0.98, self.h * 0.6, p, bob)
                c.arc(ex + 18 * k * math.sin(sw), ey + 22 * k, 16 * k, 0, 2 * math.pi)
                c.set_source_rgb(1, 0.82, 0.25); c.set_line_width(5 * k); c.stroke()
        else:  # passenger: sunglasses temples + gold chain on the back of the neck
            for side in (-1, 1):
                a = self.to_screen(side * self.w * 1.0, self.h * 0.72, p, bob)
                b = self.to_screen(side * self.w * 0.7, self.h * 0.74, p, bob)
                c.move_to(*a); c.line_to(*b); c.set_source_rgb(*INK); c.set_line_width(8 * k); c.stroke()
            a = self.to_screen(-self.w * 0.8, self.h * 0.42, p, bob)
            b = self.to_screen(self.w * 0.8, self.h * 0.42, p, bob)
            m = self.to_screen(0, self.h * 0.36, p, bob)
            for i in range(17):
                u = i / 16
                x = (1 - u) ** 2 * a[0] + 2 * u * (1 - u) * m[0] + u * u * b[0]
                y = (1 - u) ** 2 * a[1] + 2 * u * (1 - u) * m[1] + u * u * b[1]
                c.arc(x, y, 6 * k, 0, 2 * math.pi); c.set_source_rgb(1, 0.82, 0.25); c.fill_preserve()
                c.set_source_rgb(0.5, 0.35, 0.05); c.set_line_width(2); c.stroke()

    def arms(self, c, t, p, bob, wheel=None):
        k = self.w / 100
        if self.name == "driver":  # both hands on the wheel, small steering
            st = 12 * math.sin(t * 0.8)
            lift = vape_lift(t)
            for side, (hx, hy) in ((-1, (72, 1285 + st * 0.5)), (1, (508, 1285 - st * 0.5))):
                sx, sy = self.to_screen(side * self.w * 0.88, self.h * 0.4, p, bob)
                if side == -1 and lift > 0:
                    fx, fy = self.to_screen(-self.w * 0.62, self.h * 0.62, p, bob)
                    hx, hy = hx + (fx - hx) * lift, hy + (fy - hy) * lift
                    draw_arm(c, self, sx, sy, hx, hy + bob, side, k)
                    # vape device in hand
                    c.save(); c.translate(hx + 8 * k, hy + bob - 10 * k); c.rotate(-0.4)
                    rrect(c, -9 * k, -40 * k, 18 * k, 48 * k, 7 * k); c.set_source_rgb(0.15, 0.15, 0.2); c.fill_preserve()
                    c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
                    if vape_inhale(t):
                        glow(c, 0, -34 * k, 30 * k, (0.4, 0.9, 1), 0.8)
                    c.restore()
                    continue
                draw_arm(c, self, sx, sy, hx + st * 0.3, hy + bob, side, k)
        elif self.name == "girl":  # both hands up, dancing
            for side, ang in ((-1, p["armL"]), (1, p["armR"])):
                sx, sy = self.to_screen(side * self.w * 0.88, self.h * 0.42, p, bob)
                a = ang if side > 0 else math.pi - ang
                L = self.w * 1.05
                draw_arm(c, self, sx, sy, sx + L * math.cos(a), sy + L * math.sin(a), side, k)
        else:  # passenger: right hand up, pumping to the beat
            g = math.sin(math.pi * t * 136 / 60)
            sx, sy = self.to_screen(self.w * 0.88, self.h * 0.42, p, bob)
            a = -1.35 + 0.25 * g
            L = self.w * 1.1
            draw_arm(c, self, sx, sy, sx + L * math.cos(a), sy + L * math.sin(a), 1, k)


DRIVER = BackSlime("driver", 270, 1380, 175, 440, (0.25, 0.9, 0.5), AMB1, 2.9)
PASS = BackSlime("girl", 790, 1430, 175, 450, (1.0, 0.45, 0.72), AMB2, 1.7)
REAR = Slime("rear", 540, 1820, 260, 680, (1.0, 0.55, 0.15), AMB1, 0.3)


def seat_back(c, x, y, w, h, t):
    rrect(c, x, y, w, h, 70)
    c.set_source(leather(c, x, y, x + w, y + h, (0.12, 0.09, 0.13))); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    # quilting
    c.save(); rrect(c, x, y, w, h, 70); c.clip()
    for i in range(1, 6):
        c.move_to(x + 30, y + i * 60 + 20); c.line_to(x + w - 30, y + i * 60 + 20)
    for j in range(1, 5):
        c.move_to(x + j * w / 5, y + 40); c.line_to(x + j * w / 5, y + h)
    c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(3); c.stroke()
    c.rectangle(x, y, w, 30); c.set_source_rgba(1, 1, 1, 0.05); c.fill()
    c.restore()


def shot_interior(c, t):
    # windshield view
    c.save()
    c.move_to(120, 300); c.curve_to(400, 250, 680, 250, 960, 300); c.line_to(1080, 1020); c.line_to(0, 1020); c.close_path()
    c.clip()
    draw_outside_forward(c, t)
    # glass reflections
    for k in range(3):
        x = 200 + k * 300 + 40 * math.sin(t * 0.5 + k)
        c.move_to(x, 300); c.line_to(x + 60, 300); c.line_to(x - 140, 1000); c.line_to(x - 200, 1000); c.close_path()
        c.set_source_rgba(1, 1, 1, 0.035); c.fill()
    c.restore()
    # headliner
    c.move_to(0, 0); c.line_to(W, 0); c.line_to(W, 330); c.line_to(960, 300); c.curve_to(680, 250, 400, 250, 120, 300); c.line_to(0, 330); c.close_path()
    c.set_source(leather(c, 0, 0, 0, 330, (0.1, 0.09, 0.12))); c.fill()
    amb_strip(c, [(60, 230), (540, 175), (1020, 230)], t, 5)
    # A pillars
    for pts in ([(0, 300), (125, 300), (40, 1020), (0, 1040)], [(W, 300), (955, 300), (1040, 1020), (W, 1040)]):
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.close_path(); c.set_source_rgb(0.07, 0.06, 0.09); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    # rear-view mirror
    c.move_to(540, 270); c.line_to(540, 300); c.set_source_rgb(*INK); c.set_line_width(12); c.stroke()
    rrect(c, 410, 295, 260, 80, 30); c.set_source_rgb(0.08, 0.07, 0.1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    rrect(c, 425, 307, 230, 56, 22); c.set_source_rgb(0.15, 0.1, 0.25); c.fill()
    glow(c, 470 + 30 * math.sin(t), 335, 30, (1, 0.9, 0.6), 0.6)
    # dashboard
    c.move_to(0, 1000); c.curve_to(300, 940, 780, 940, W, 1000); c.line_to(W, 1330); c.line_to(0, 1330); c.close_path()
    c.set_source(leather(c, 0, 950, 0, 1330, (0.1, 0.08, 0.12))); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    amb_strip(c, [(20, 1035), (540, 985), (1060, 1035)], t, 6)
    # hyperscreen-style display
    rrect(c, 120, 1060, 860, 170, 26); c.set_source_rgb(0.02, 0.02, 0.04); c.fill_preserve()
    c.set_source_rgb(0.3, 0.3, 0.38); c.set_line_width(4); c.stroke()
    # cluster (left)
    for k, r in enumerate((44, 30)):
        c.arc(200 + k * 0, 1145, r, math.pi * 0.75, math.pi * 2.25); c.set_source_rgba(*AMB2, 0.8); c.set_line_width(5); c.stroke()
    c.arc(200, 1145, 44, math.pi * 0.75, math.pi * (0.75 + 0.9 + 0.2 * math.sin(t))); c.set_source_rgb(*AMB1); c.set_line_width(7); c.stroke()
    # media tile
    g = cairo.LinearGradient(330, 1080, 450, 1210); g.add_color_stop_rgb(0, 0.9, 0.2, 0.6); g.add_color_stop_rgb(1, 0.25, 0.1, 0.9)
    rrect(c, 330, 1085, 120, 120, 14); c.set_source(g); c.fill()
    c.select_font_face(S.FONT_TITLE); c.set_font_size(30); c.move_to(472, 1130); c.set_source_rgb(1, 1, 1); c.show_text(S.MORCEAU)
    c.select_font_face(S.FONT_SUB); c.set_font_size(24); c.move_to(472, 1165); c.set_source_rgba(1, 1, 1, 0.7); c.show_text(S.ARTISTE)
    rrect(c, 472, 1185, 220, 6, 3); c.set_source_rgba(1, 1, 1, 0.25); c.fill()
    rrect(c, 472, 1185, 220 * (0.2 + t / DUR * 0.1), 6, 3); c.set_source_rgb(*AMB1); c.fill()
    # equalizer bars
    for i in range(14):
        v = frame_val(S.ENV, t - i * 0.02) * 0.6 + frame_val(S.BASS, t) * 0.4 * (1 - i / 14) + 0.15 * abs(math.sin(t * 7 + i))
        hgt = 15 + 100 * min(1, v)
        x = 730 + i * 17
        g = cairo.LinearGradient(0, 1205 - hgt, 0, 1205); g.add_color_stop_rgb(0, *AMB1); g.add_color_stop_rgb(1, *AMB2)
        c.rectangle(x, 1205 - hgt, 11, hgt); c.set_source(g); c.fill()
    # turbine vents
    for vx in (95, 985):
        c.arc(vx, 1270, 48, 0, 2 * math.pi); c.set_source_rgb(0.55, 0.55, 0.62); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
        c.arc(vx, 1270, 38, 0, 2 * math.pi); c.set_source_rgb(0.04, 0.04, 0.06); c.fill()
        for k in range(6):
            a = k * math.pi / 3 + t * 0.4
            c.move_to(vx, 1270); c.line_to(vx + 36 * math.cos(a), 1270 + 36 * math.sin(a))
        c.set_source_rgb(0.4, 0.4, 0.48); c.set_line_width(4); c.stroke()
        c.arc(vx, 1270, 44, 0, 2 * math.pi); c.set_source_rgba(*AMB1, 0.6 + 0.4 * frame_val(S.BASS, t)); c.set_line_width(4); c.stroke()
    # steering wheel (left hand drive)
    wx, wy = 290, 1300
    c.save(); c.translate(wx, wy); c.scale(1.3, 0.75)
    c.arc(0, 0, 175, 0, 2 * math.pi); c.set_source_rgb(0.05, 0.04, 0.07); c.set_line_width(36); c.stroke()
    c.arc(0, 0, 175, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.08); c.set_line_width(6); c.stroke()
    for a in (0, math.pi, math.pi / 2):
        c.move_to(0, 0); c.line_to(170 * math.cos(a), 170 * math.sin(a))
    c.set_source_rgb(0.08, 0.07, 0.1); c.set_line_width(30); c.stroke()
    c.arc(0, 0, 55, 0, 2 * math.pi); c.set_source_rgb(0.1, 0.09, 0.13); c.fill_preserve(); c.set_source_rgb(0.5, 0.5, 0.6); c.set_line_width(3); c.stroke()
    c.restore()
    bob = 4 * frame_val(S.BASS, t)
    # slimes in front seats
    p_d = DRIVER.draw(c, t, bob)
    p_p = PASS.draw(c, t, bob)
    seat_back(c, 30, 1250, 470, 800, t)
    seat_back(c, 600, 1330, 470, 700, t)
    # centre console
    c.move_to(480, 1330); c.line_to(620, 1330); c.line_to(700, 1920); c.line_to(400, 1920); c.close_path()
    c.set_source(leather(c, 0, 1600, 0, 1920)); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    amb_strip(c, [(485, 1345), (615, 1345)], t, 5)
    DRIVER.arms(c, t, p_d, bob, wheel=(330, 1180))
    PASS.arms(c, t, p_p, bob)
    vape_clouds(c, t, DRIVER, p_d, bob)


def shot_window(c, t, side=1):
    """Looking out of a side window. side=1 right window, -1 left window (behind the rear buddy)."""
    # outside: reuse the river layers, scrolling fast
    c.save()
    c.translate(0, -120)
    tt = t * 6
    c.set_source_surface(S.SKY, 0, 0); c.paint()
    for name, surf in (("far", S.FAR), ("near", S.NEAR), ("bridge", S.BRIDGE)):
        v, off, _ = S.LAYER[name]
        M = surf.get_width() - W
        A = (off + v * tt) % M
        x = -A if side > 0 else -(M - A)
        c.set_source_surface(surf, x, 0); c.paint()
    S.WATER_TOP = 1060
    g = cairo.LinearGradient(0, 1060, 0, 1600)
    g.add_color_stop_rgb(0, 0.12, 0.06, 0.25); g.add_color_stop_rgb(1, 0.03, 0.02, 0.09)
    c.rectangle(0, 1060, W, 600); c.set_source(g); c.fill()
    for k in range(40):
        x = (k * 97 - side * t * 380) % 1200 - 60
        yy = 1080 + (k * 37) % 300
        c.rectangle(x, yy, 18 + (k % 5) * 6, 3); c.set_source_rgba(*S.WARM[k % 4], 0.45); c.fill()
    # quay railing posts whizzing by
    for k in range(8):
        x = (k * 170 - side * t * 1400) % 1360 - 140
        c.rectangle(x, 1250, 16, 160); c.set_source_rgb(0.05, 0.04, 0.08); c.fill()
    c.rectangle(0, 1250, W, 14); c.set_source_rgb(0.05, 0.04, 0.08); c.fill()
    for k in range(3):
        x = (k * 520 - side * t * 900) % 1560 - 240
        glow(c, x, 500, 220, (1, 0.8, 0.5), 0.5)
        c.rectangle(x - 8, 500, 16, 1000); c.set_source_rgb(0.04, 0.03, 0.06); c.fill()
    for j, (period, off, kk, colid) in enumerate(((5.0, 0.8, 1.15, 1), (7.0, 3.4, 1.0, 3), (6.0, 2.0, 1.25, 4))):
        u = ((t + off) % period) / 1.6
        if u < 1:
            x = -400 + u * 1900 if j != 1 else 1500 - u * 1900
            facing = (-side if j != 1 else side)
            draw_side_car(c, x if side < 0 else W - x, 1265, kk, CAR_COLS[colid], facing)
    c.restore()


def window_frame(c, t, x, y, w, h):
    """Draws interior around a window hole (even-odd)."""
    c.rectangle(0, 0, W, H)
    rrect(c, x, y, w, h, 60)
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    c.set_source(leather(c, 0, 0, 0, H, (0.1, 0.08, 0.12))); c.fill()
    c.set_fill_rule(cairo.FILL_RULE_WINDING)
    rrect(c, x, y, w, h, 60); c.set_source_rgb(0.6, 0.6, 0.7); c.set_line_width(10); c.stroke()
    rrect(c, x - 8, y - 8, w + 16, h + 16, 66); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    # glass tint + reflection
    c.save(); rrect(c, x, y, w, h, 60); c.clip()
    c.set_source_rgba(0.1, 0.0, 0.2, 0.18); c.paint()
    c.move_to(x + 80, y); c.line_to(x + 200, y); c.line_to(x + 40, y + h); c.line_to(x - 80, y + h); c.close_path()
    c.set_source_rgba(1, 1, 1, 0.05); c.fill()
    c.restore()


def shot_side_left(c, t):
    c.save(); c.translate(W, 0); c.scale(-1, 1)
    shot_side(c, t, mirrored=True)
    c.restore()


def shot_side(c, t, mirrored=False):
    shot_window(c, t, -1)
    window_frame(c, t, 90, 330, 900, 820)
    # door panel
    c.rectangle(0, 1220, W, 700); c.set_source(leather(c, 0, 1220, 0, H, (0.12, 0.09, 0.14))); c.fill()
    c.move_to(0, 1220); c.line_to(W, 1220); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    amb_strip(c, [(40, 1300), (1040, 1290)], t, 7)
    # speaker grille
    c.arc(330, 1600, 130, 0, 2 * math.pi); c.set_source_rgb(0.55, 0.55, 0.6); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    pump = 1 + 0.04 * frame_val(S.BASS, t)
    for r in range(1, 9):
        for k in range(int(r * 7)):
            a = k * 2 * math.pi / (r * 7)
            c.arc(330 + r * 14 * pump * math.cos(a), 1600 + r * 14 * pump * math.sin(a), 3, 0, 2 * math.pi)
    c.set_source_rgb(0.15, 0.15, 0.18); c.fill()
    # chrome handle + window switches
    rrect(c, 640, 1420, 260, 40, 20); c.set_source_rgb(0.7, 0.7, 0.78); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    rrect(c, 660, 1520, 220, 90, 20); c.set_source_rgb(0.06, 0.05, 0.08); c.fill()
    for k in range(4):
        rrect(c, 675 + k * 52, 1540, 36, 50, 10); c.set_source_rgb(0.2, 0.2, 0.25); c.fill()


def shot_rear(c, t):
    shot_window(c, t, -1)
    window_frame(c, t, 120, 380, 840, 700)
    # rear bench behind him
    rrect(c, -60, 900, 1200, 1100, 90); c.set_source(leather(c, 0, 900, 0, H, (0.13, 0.1, 0.14))); c.fill()
    for j in range(1, 7):
        c.move_to(j * 160, 960); c.line_to(j * 160, H)
    c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(4); c.stroke()
    amb_strip(c, [(60, 300), (1020, 300)], t, 5)
    bob = 6 * frame_val(S.BASS, t)
    p = REAR.draw(c, t, bob)
    # seat belt
    a = REAR.to_screen(REAR.w * 0.85, REAR.h * 0.42, p, bob)
    b = REAR.to_screen(-REAR.w * 0.3, REAR.h * 0.02, p, bob)
    c.move_to(*a); c.line_to(*b); c.set_source_rgb(0.1, 0.1, 0.12); c.set_line_width(40); c.stroke()
    c.move_to(*a); c.line_to(*b); c.set_source_rgba(1, 1, 1, 0.08); c.set_line_width(4); c.stroke()
    REAR.arms(c, t, p, bob)


SHOTS = {"I": shot_interior, "S": shot_side, "L": shot_side_left}
# cut every 8 beats
cuts = [S.BEATS[i] for i in range(16, len(S.BEATS) - 8, 16)]
_base = ["I", "S", "I", "L"]
SEQ = [_base[i % 4] for i in range(len(cuts) + 1)]
_dirs = {("I", "S"): 1, ("S", "I"): -1, ("I", "L"): -1, ("L", "I"): 1}
_starts = [0.0] + list(cuts)
VAPES.extend([_starts[i] + 1.6 for i in range(len(SEQ)) if SEQ[i] == "I"][:3])
DIRS = [_dirs[(SEQ[i], SEQ[i + 1])] for i in range(len(cuts))]
PAN = 0.32


def shot_at(t):
    k = sum(1 for x in cuts if t >= x)
    return k


STILLS = {int((VAPES[0] + 0.9) * 30), int((VAPES[0] + 2.6) * 30), 300, 830}


def render():
    import time as _time
    _t0 = _time.time()
    _n = int(DUR * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-i", "extract.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], stdin=subprocess.PIPE)
    out = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    bufA = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    bufB = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    for f in range(int(DUR * FPS)):
        t = f / FPS
        ph, idx = beat_phase(t)
        nod = math.exp(-ph * 5) * (1 if idx % 2 == 0 else 0.5)
        # nearest cut for whip pan
        trans = None
        for i, ct in enumerate(cuts):
            if abs(t - ct) < PAN / 2:
                trans = (i, (t - ct + PAN / 2) / PAN)
        oc = cairo.Context(out)
        oc.set_source_rgb(0, 0, 0); oc.paint()
        # POV head movement: nod on the beat + handheld sway
        oc.translate(W / 2, H / 2)
        oc.rotate(0.012 * math.sin(t * 1.3) + 0.01 * nod)
        _k = shot_at(t); _st = ([0.0] + list(cuts))[_k]; _en = (list(cuts) + [DUR])[_k]
        _u = max(0.0, min(1.0, (t - _st) / max(0.5, _en - _st))); _u = _u * _u * (3 - 2 * _u)
        sc = 1.06 + 0.04 * (_u if _k % 2 == 0 else 1 - _u)  # travelling lent, jamais de bord noir
        oc.scale(sc, sc)
        oc.translate(-W / 2 + 6 * math.sin(t * 0.9), -H / 2 + 22 * nod + 5 * math.sin(t * 1.7))
        if trans is None:
            c = cairo.Context(bufA)
            c.set_source_rgb(0.05, 0.04, 0.07); c.paint()
            SHOTS[SEQ[shot_at(t)]](c, t)
            oc.set_source_surface(bufA, 0, 0); oc.paint()
        else:
            i, u = trans
            u = u * u * (3 - 2 * u)
            d = DIRS[i]
            for bf, sh in ((bufA, SEQ[i]), (bufB, SEQ[i + 1])):
                cx_ = cairo.Context(bf); cx_.set_source_rgb(0.05, 0.04, 0.07); cx_.paint()
                SHOTS[sh](cx_, t)
            blur = math.sin(math.pi * u)
            n = 5
            for s in range(n):
                uu = u + (s - n / 2) * 0.035 * blur
                off = -d * uu * W
                oc.set_source_surface(bufA, off, 0); oc.paint_with_alpha(1 / n if blur > 0.05 else 1)
                oc.set_source_surface(bufB, off + d * W, 0); oc.paint_with_alpha(1 / n if blur > 0.05 else 1)
                if blur <= 0.05:
                    break
        # caption (screen-fixed)
        cc = cairo.Context(out)
        S.caption(cc, t)
        # fondu au noir sur la fin
        if t > DUR - 0.6:
            cc.set_source_rgba(0, 0, 0, min(1, (t - (DUR - 0.6)) / 0.6)); cc.paint()
        # subtle vignette
        g = cairo.RadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1150)
        g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.55)
        cc.set_source(g); cc.paint()
        out.flush()
        ff.stdin.write(bytes(out.get_data()))
        _pct = int((f + 1) * 100 / _n)
        if _pct // 5 != getattr(render, "_last", -1) or f == _n - 1:
            render._last = _pct // 5
            el = _time.time() - _t0
            done = (f + 1) / _n
            reste = el / done - el
            bar = "#" * int(done * 20) + "-" * (20 - int(done * 20))
            msg = f"[{bar}] {done * 100:3.0f} %  -  video {t:4.0f}s / {DUR:.0f}s  -  ecoule {int(el // 60)}:{int(el % 60):02d}  -  reste ~{int(reste // 60)}:{int(reste % 60):02d}"
            print("  " + msg, file=sys.stderr, flush=True)
            if sys.platform == "win32":
                try:
                    import ctypes
                    ctypes.windll.kernel32.SetConsoleTitleW(f"Rendu {done * 100:.0f} % - reste ~{int(reste // 60)}:{int(reste % 60):02d}")
                except Exception:
                    pass
        if f in STILLS:
            out.write_to_png(f"pov_{f}.png")
    ff.stdin.close(); ff.wait()
    print("  Termine en %d:%02d" % ((_time.time() - _t0) // 60, (_time.time() - _t0) % 60), file=sys.stderr, flush=True)


if __name__ == '__main__':
    render()
