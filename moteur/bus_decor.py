"""Bus de nuit, v2 : DÉCOR seul (intérieur d'un bus articulé de nuit + la ville qui défile derrière les vitres).
Nouveau fichier : bus.py (v1) n'est pas modifié. Aucun personnage ici : le décor est validé d'abord, les persos viennent ensuite.

  python bus_decor.py --planche sortie.jpg [t]      planche 3x2 des plans (sans vidéo, sans son)

Chaque plan est une fonction shot(c, t, u) comme dans solo.py, pour brancher plus tard solo.run("bus", SHOTS, ...).
Géométrie en mètres. x : gauche(-)/droite(+), y : hauteur (plancher = 0), z : vers l'arrière du bus (l'avant est à z<0).
Les sièges regardent vers l'avant (vers -z), donc vers la caméra placée à l'avant.
"""
import math, os, random, sys
import cairo
import numpy as np

W, H = 1080, 1920
INK = (0.05, 0.03, 0.1)
FONT = "DejaVu Sans"

# ------------------------------------------------------------------ géométrie (m)
XW = 1.25                 # demi-largeur intérieure
YC = 2.30                 # plafond
XC = 0.98                 # bord du plafond plat (au-delà : gorge inclinée jusqu'aux murs)
YWT = 2.02                # haut des murs (début de la gorge)
WY0, WY1 = 0.98, 1.96     # vitres latérales
ZF, ZR = -0.6, 11.6       # avant (derrière la caméra) / mur arrière
ZP = 8.1                  # début de la partie surélevée (au-dessus du moteur)
YP = 0.30                 # hauteur de cette plate-forme
AISLE = 0.34              # demi-largeur de l'allée
DOOR = (4.55, 5.95)       # porte du milieu (côté droit)
HERO_ROW = 3.2            # rangée de la place du héros (côté gauche, contre la vitre)

LEFT_ROWS = [1.55, 2.38, 3.2, 4.02, 4.84, 5.66, 6.48, 7.3, 8.45, 9.3]
RIGHT_ROWS = [1.75, 2.58, 3.4, 6.48, 7.3, 8.45, 9.3]
BENCH_Z = 10.75           # banquette du fond
POLES = [(-AISLE - 0.02, 2.0), (AISLE + 0.02, 2.2), (-AISLE - 0.02, 3.62), (AISLE + 0.02, 4.4), (AISLE + 0.02, 6.1),
         (-AISLE - 0.02, 5.25), (-AISLE - 0.02, 6.9), (AISLE + 0.02, 7.7), (0.0, 5.2)]
STOP_POLES = {1, 2, 4, 6}    # poteaux qui portent un bouton « arrêt »

# palette : nuit, néons froids LED + touches chaudes de la rue
C_FLOOR = (0.30, 0.31, 0.36)
C_WALL_LOW = (0.20, 0.23, 0.31)
C_WALL = (0.58, 0.61, 0.68)
C_CEIL = (0.62, 0.65, 0.72)
C_FAB = (0.10, 0.14, 0.33)
C_SHELL = (0.34, 0.36, 0.42)
C_POLE = (0.96, 0.74, 0.12)
C_FRAME = (0.11, 0.11, 0.14)
FOG = (0.09, 0.08, 0.18)
FAB_DOTS = [(0.20, 0.78, 0.78), (0.90, 0.30, 0.56), (0.98, 0.76, 0.22), (0.55, 0.62, 0.95)]


# ------------------------------------------------------------------ caméra 3D (lacet + tangage) avec découpe au plan proche
class Cam:
    def __init__(s, x, y, z, yaw=0.0, pitch=0.0, F=800.0, cx=W / 2, cy=H / 2):
        s.x, s.y, s.z, s.F, s.cx, s.cy = x, y, z, F, cx, cy
        s.cyw, s.syw, s.cp, s.sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)

    def cam(s, p):
        dx, dy, dz = p[0] - s.x, p[1] - s.y, p[2] - s.z
        x1 = dx * s.cyw - dz * s.syw
        z1 = dx * s.syw + dz * s.cyw
        return (x1, dy * s.cp - z1 * s.sp, dy * s.sp + z1 * s.cp)

    def scr(s, q):
        return (s.cx + s.F * q[0] / q[2], s.cy - s.F * q[1] / q[2])

    def P(s, p):
        q = s.cam(p)
        return s.scr((q[0], q[1], max(0.05, q[2])))

    def depth(s, p):
        return s.cam(p)[2]

    def px(s, p, m):
        """Taille écran (px) d'une longueur m à la position p."""
        return s.F * m / max(0.05, s.cam(p)[2])


NEAR = 0.06
CAM = Cam(0, 1.5, 0)


def clip_poly(qs):
    out = []
    n = len(qs)
    for i in range(n):
        a, b = qs[i], qs[(i + 1) % n]
        ia, ib = a[2] >= NEAR, b[2] >= NEAR
        if ia:
            out.append(a)
        if ia != ib:
            k = (NEAR - a[2]) / (b[2] - a[2])
            out.append(tuple(a[j] + (b[j] - a[j]) * k for j in range(3)))
    return out


def path3(c, pts3):
    qs = clip_poly([CAM.cam(p) for p in pts3])
    if len(qs) < 3:
        return False
    pp = [CAM.scr(q) for q in qs]
    c.move_to(*pp[0])
    for q in pp[1:]:
        c.line_to(*q)
    c.close_path()
    return True


def poly(c, pts3, col, alpha=1.0, line=0.0, lcol=INK, la=0.55):
    if not path3(c, pts3):
        return
    c.set_source_rgba(*col, alpha)
    if line:
        c.fill_preserve(); c.set_source_rgba(*lcol, la); c.set_line_width(line); c.stroke()
    else:
        c.fill_preserve(); c.set_line_width(0.8); c.stroke()      # couture anti-crénelage


def seg3(c, a, b, col, w_m, alpha=1.0, cap=cairo.LINE_CAP_ROUND, minw=1.0):
    """Segment 3D dont l'épaisseur suit la profondeur (tube vu de face)."""
    qa, qb = CAM.cam(a), CAM.cam(b)
    if qa[2] < NEAR and qb[2] < NEAR:
        return
    if qa[2] < NEAR or qb[2] < NEAR:
        k = (NEAR - qa[2]) / (qb[2] - qa[2])
        qm = tuple(qa[j] + (qb[j] - qa[j]) * k for j in range(3))
        if qa[2] < NEAR:
            qa = qm
        else:
            qb = qm
    A, B = CAM.scr(qa), CAM.scr(qb)
    wa, wb = max(minw, CAM.F * w_m / qa[2]), max(minw, CAM.F * w_m / qb[2])
    dx, dy = B[0] - A[0], B[1] - A[1]
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    c.move_to(A[0] + nx * wa / 2, A[1] + ny * wa / 2); c.line_to(B[0] + nx * wb / 2, B[1] + ny * wb / 2)
    c.line_to(B[0] - nx * wb / 2, B[1] - ny * wb / 2); c.line_to(A[0] - nx * wa / 2, A[1] - ny * wa / 2); c.close_path()
    c.set_source_rgba(*col, alpha); c.fill()
    if cap == cairo.LINE_CAP_ROUND:
        for P_, w_ in ((A, wa), (B, wb)):
            c.arc(P_[0], P_[1], w_ / 2, 0, 2 * math.pi); c.fill()
    return A, B, wa, wb


def glow(c, x, y, r, col, a):
    if r <= 1 or a <= 0:
        return
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(0.4, *col, a * 0.35); g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()


def glow3(c, p, r_m, col, a, sy=1.0):
    if CAM.depth(p) < NEAR:
        return
    x, y = CAM.P(p)
    c.save(); c.translate(x, y); c.scale(1, sy); glow(c, 0, 0, CAM.px(p, r_m), col, a); c.restore()


def mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


LEDX = (-0.52, 0.52)


def sh(base, p, k=1.0, up=0.0):
    """Lumière de l'intérieur : rampes LED au plafond + brume vers l'arrière (distance caméra)."""
    lx = max(math.exp(-((p[0] - x) ** 2) / 0.9) for x in LEDX)
    hy = max(0.0, min(1.0, p[1] / YC))
    l = (0.50 + 0.30 * lx * (0.4 + 0.6 * hy) + up) * k
    if p[2] > ZR - 1.2:
        l *= 0.92
    d = max(0.0, CAM.depth(p))
    f = min(0.55, 1 - math.exp(-d / 16.0))
    return mix(tuple(min(1, v * l) for v in base), FOG, f)


def bil(q, u, v):
    """Point du quadrilatère q (4 coins 3D : bas-g, bas-d, haut-d, haut-g) aux coordonnées u, v dans [0, 1]."""
    a = [q[0][i] + (q[1][i] - q[0][i]) * u for i in range(3)]
    b = [q[3][i] + (q[2][i] - q[3][i]) * u for i in range(3)]
    return tuple(a[i] + (b[i] - a[i]) * v for i in range(3))


def font(c, size, bold=True):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)


_SCRATCH = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 4, 4))


def quad_text(c, q, txt, col, size_m, u=0.5, v=0.5, align="c", alpha=1.0, bold=True, glow_a=0.0):
    """Texte posé en vraie perspective sur le plan du quadrilatère q : le contour des lettres est projeté point par point."""
    sc = _SCRATCH
    sc.new_path(); sc.identity_matrix()
    fo = cairo.FontOptions(); fo.set_hint_metrics(cairo.HINT_METRICS_OFF); fo.set_hint_style(cairo.HINT_STYLE_NONE); sc.set_font_options(fo)
    font(sc, size_m * 1000, bold)                           # 1 unité = 1 mm (précision de l'aplatissement des courbes)
    e = sc.text_extents(txt)
    x0 = {"c": -e.x_advance / 2, "l": 0, "r": -e.x_advance}[align]
    sc.move_to(x0, e.height / 2); sc.text_path(txt)
    path = sc.copy_path_flat()
    Lu, Lv = math.dist(q[0], q[1]), math.dist(q[0], q[3])

    def to_scr(x, y):
        p3 = bil(q, u + x / 1000 / Lu, v - y / 1000 / Lv)
        if CAM.depth(p3) < NEAR:
            return None
        return CAM.P(p3)

    def trace():
        ok = True
        for kind, pts in path:
            if kind == cairo.PATH_MOVE_TO:
                pp = to_scr(*pts); ok = pp is not None
                if ok:
                    c.move_to(*pp)
            elif kind == cairo.PATH_LINE_TO and ok:
                pp = to_scr(*pts)
                if pp:
                    c.line_to(*pp)
            elif kind == cairo.PATH_CLOSE_PATH and ok:
                c.close_path()
    if glow_a:
        c.save(); c.set_operator(cairo.OPERATOR_ADD); trace(); c.set_source_rgba(*col, glow_a)
        c.set_line_width(max(1.0, CAM.px(bil(q, u, v), size_m * 0.12))); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke(); c.restore()
    trace(); c.set_source_rgba(*col, alpha); c.fill()


# ------------------------------------------------------------------ dehors : la ville qui défile (vraie perspective à travers les vitres)
LOOP = 160.0
VCITY = 24.0              # m/s apparents (le bus roule, en accéléré)
RNG = random.Random(14)


def make_side(side, seed):
    r = random.Random(seed)
    blocks, z = [], 0.0
    while z < LOOP:
        w = r.uniform(7, 15)
        col = r.choice([(0.16, 0.12, 0.24), (0.20, 0.15, 0.22), (0.13, 0.13, 0.22), (0.24, 0.17, 0.20), (0.18, 0.16, 0.26)])
        shop = r.choice(["vitrine", "rideau", "rideau", "kebab", "pharma", "rideau", "laverie", "rideau"])
        floors = r.randint(4, 7)
        lit_ = [[r.random() < 0.42 for _ in range(int(w / 1.7))] for _ in range(floors)]
        warm = [[r.choice([(1, 0.78, 0.45), (1, 0.66, 0.35), (0.85, 0.85, 1.0), (1, 0.85, 0.6)]) for _ in range(int(w / 1.7))] for _ in range(floors)]
        blocks.append(dict(z=z, w=w, col=col, shop=shop, floors=floors, lit=lit_, warm=warm, gap=r.random() < 0.18))
        z += w + (r.uniform(4, 9) if r.random() < 0.15 else 0.15)
    return blocks


CITY = {-1: make_side(-1, 3), 1: make_side(1, 8)}
SHOPCOL = {"vitrine": (1.0, 0.72, 0.40), "kebab": (1.0, 0.50, 0.20), "pharma": (0.2, 0.95, 0.5), "laverie": (0.45, 0.75, 1.0), "rideau": (0.26, 0.24, 0.31)}


def outside(c, t, side):
    """Tout ce qui est hors du bus, d'un côté : façades, vitrines, trottoir, lampadaires, voitures garées. Coordonnées du bus."""
    off = (t * VCITY) % LOOP
    xs = side
    yroad = -0.38
    # ciel de nuit
    top, bot = CAM.P((xs * 30, 40, 20)), CAM.P((xs * 30, yroad, 20))
    g = cairo.LinearGradient(0, min(top[1], bot[1]) - 400, 0, max(top[1], bot[1]))
    g.add_color_stop_rgb(0, 0.03, 0.03, 0.10); g.add_color_stop_rgb(0.7, 0.13, 0.08, 0.24); g.add_color_stop_rgb(1, 0.30, 0.14, 0.26)
    c.set_source(g); c.paint()
    xb = xs * (10.5 if side < 0 else 14.0)      # façades : proches à gauche (trottoir), plus loin à droite (2 voies + trottoir d'en face)
    xk = xs * (3.6 if side < 0 else 8.6)       # bord du trottoir
    # chaussée + trottoir
    for z0 in (-10.0,):
        poly(c, [(xs * 1.3, yroad, z0), (xk, yroad, z0), (xk, yroad, 90), (xs * 1.3, yroad, 90)], (0.07, 0.065, 0.10))
        poly(c, [(xk, yroad + 0.14, z0), (xb, yroad + 0.14, z0), (xb, yroad + 0.14, 90), (xk, yroad + 0.14, 90)], (0.15, 0.13, 0.19))
        poly(c, [(xk, yroad, z0), (xk, yroad + 0.14, z0), (xk, yroad + 0.14, 90), (xk, yroad, 90)], (0.30, 0.28, 0.34))
    if side > 0:                                  # marquage au sol (pointillés) qui file
        for k in range(14):
            zz = (k * 6.0 - off * 1.0) % 84 - 10
            poly(c, [(4.2, yroad, zz), (4.32, yroad, zz), (4.32, yroad, zz + 2.6), (4.2, yroad, zz + 2.6)], (0.75, 0.74, 0.70), 0.55)
    # façades : du plus loin au plus près
    items = []
    for b in CITY[side]:
        for rep in (0, -LOOP):
            z0 = b["z"] + rep + off - 30
            if z0 > 95 or z0 + b["w"] < -12:
                continue
            items.append((z0, b))
    items.sort(key=lambda it: -it[0])
    for z0, b in items:
        z1 = z0 + b["w"]
        hgt = 0.6 + 3.6 + b["floors"] * 2.9
        if b["gap"]:
            continue
        poly(c, [(xb, yroad, z0), (xb, yroad, z1), (xb, hgt, z1), (xb, hgt, z0)], b["col"])
        poly(c, [(xb, hgt, z0), (xb, hgt, z1), (xb, hgt + 0.35, z1), (xb, hgt + 0.35, z0)], mix(b["col"], (0, 0, 0), 0.35))   # corniche
        # étages : fenêtres
        n = len(b["lit"][0])
        for f in range(b["floors"]):
            y0 = 0.6 + 3.6 + f * 2.9 + 0.7
            for i in range(n):
                za = z0 + 0.5 + i * (b["w"] - 0.6) / n
                zb = za + (b["w"] - 0.6) / n - 0.6
                q = [(xb, y0, za), (xb, y0, zb), (xb, y0 + 1.5, zb), (xb, y0 + 1.5, za)]
                if b["lit"][f][i]:
                    poly(c, q, b["warm"][f][i], 0.85)
                    glow3(c, bil(q, 0.5, 0.5), 1.2, b["warm"][f][i], 0.12)
                else:
                    poly(c, q, (0.06, 0.05, 0.11))
        # rez-de-chaussée : commerce
        yb, yt = yroad + 0.14, yroad + 3.4
        q = [(xb - xs * 0.01, yb, z0 + 0.4), (xb - xs * 0.01, yb, z1 - 0.4), (xb - xs * 0.01, yt, z1 - 0.4), (xb - xs * 0.01, yt, z0 + 0.4)]
        col = SHOPCOL[b["shop"]]
        if b["shop"] == "rideau":
            poly(c, q, col)
            for k in range(14):
                v = k / 14
                a, bb = bil(q, 0, v), bil(q, 1, v)
                seg3(c, a, bb, (0.22, 0.2, 0.27), 0.03, cap=cairo.LINE_CAP_BUTT)
        else:
            poly(c, q, mix(col, (0.1, 0.06, 0.12), 0.25), 0.95)
            glow3(c, bil(q, 0.5, 0.4), 3.2, col, 0.28)
            # enseigne lumineuse (sans texte lisible : pas d'écrit parasite)
            qs = [bil(q, 0.15, 1.02), bil(q, 0.85, 1.02), bil(q, 0.85, 1.22), bil(q, 0.15, 1.22)]
            poly(c, qs, mix(col, (1, 1, 1), 0.3))
            glow3(c, bil(qs, 0.5, 0.5), 2.0, col, 0.35)
            # projection de la vitrine sur le trottoir
            ga = [(xb, yb + 0.01, z0 + 0.6), (xb, yb + 0.01, z1 - 0.6), (xb - xs * 3.0, yb + 0.01, z1 - 1.2), (xb - xs * 3.0, yb + 0.01, z0 + 1.2)]
            c.save(); c.set_operator(cairo.OPERATOR_ADD); poly(c, ga, col, 0.10); c.restore()
    # lampadaires (sodium) + voitures garées (côté trottoir)
    for k in range(9):
        zl = (k * 18.0 + off) % 162 - 30
        xl = xk - xs * 0.5
        top = (xl, 6.2, zl)
        seg3(c, (xl, yroad + 0.14, zl), top, (0.05, 0.05, 0.08), 0.14, cap=cairo.LINE_CAP_BUTT)
        arm = (xl + xs * -1.4, 6.3, zl)
        seg3(c, top, arm, (0.05, 0.05, 0.08), 0.1)
        c.save(); c.set_operator(cairo.OPERATOR_ADD)
        glow3(c, arm, 4.0, (1, 0.66, 0.32), 0.45)
        glow3(c, arm, 0.6, (1, 0.9, 0.7), 0.9)
        glow3(c, (xl + xs * -1.4, yroad + 0.02, zl), 4.0, (1, 0.6, 0.3), 0.22, sy=0.35)
        c.restore()
    if side < 0:
        rc = random.Random(5)
        for k in range(11):
            zc_ = (k * 13.5 + off + rc.uniform(-2, 2)) % 148 - 26
            if rc.random() < 0.3:
                continue
            col = rc.choice([(0.15, 0.16, 0.22), (0.35, 0.08, 0.12), (0.55, 0.56, 0.6), (0.08, 0.12, 0.25)])
            x0, x1 = -2.0, -3.5
            poly(c, [(x0, yroad + 0.25, zc_), (x0, yroad + 0.25, zc_ + 4.2), (x0, yroad + 1.0, zc_ + 4.2), (x0, yroad + 1.0, zc_)], col)
            poly(c, [(x0, yroad + 1.0, zc_ + 0.9), (x0, yroad + 1.0, zc_ + 3.3), (x0 - 0.15, yroad + 1.45, zc_ + 3.0), (x0 - 0.15, yroad + 1.45, zc_ + 1.2)], mix(col, (0.3, 0.4, 0.6), 0.5))
            for zw in (zc_ + 0.8, zc_ + 3.4):
                glow3(c, (x0 + 0.01, yroad + 0.3, zw), 0.33, (0.02, 0.02, 0.03), 1.0)
    else:                                         # voitures qui doublent / croisent (phares, feux)
        for k in range(3):
            zc_ = 60 - ((t * 31 + k * 41) % 90)
            col = [(0.6, 0.6, 0.65), (0.1, 0.1, 0.14), (0.4, 0.06, 0.08)][k]
            x0 = 2.6 + k % 2 * 3.0
            poly(c, [(x0, yroad + 0.25, zc_), (x0, yroad + 0.25, zc_ + 4.3), (x0, yroad + 1.2, zc_ + 4.3), (x0, yroad + 1.2, zc_)], col)
            c.save(); c.set_operator(cairo.OPERATOR_ADD)
            glow3(c, (x0, yroad + 0.6, zc_ + 4.3), 0.9, (1, 0.15, 0.15), 0.6)
            glow3(c, (x0, yroad + 0.6, zc_), 1.6, (1, 0.95, 0.8), 0.5)
            c.restore()


def outside_layer(t, side):
    """Rendu de la rue avec flou de bougé (plusieurs passes décalées dans le temps)."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    outside(c, t, side)
    s.flush()
    a = np.frombuffer(s.get_data(), np.uint8).reshape(H, s.get_stride() // 4, 4)[:, :W].astype(np.float32)
    k = BLUR_PX
    cs = np.cumsum(np.pad(a, ((0, 0), (k, k), (0, 0)), mode="edge"), axis=1)
    b = (cs[:, 2 * k:] - cs[:, :-2 * k]) / (2 * k)
    out = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    np.frombuffer(out.get_data(), np.uint8).reshape(H, out.get_stride() // 4, 4)[:, :W - 0] = np.clip(b[:, :W], 0, 255).astype(np.uint8)
    out.mark_dirty()
    return out


BLUR_PX = 14


# ------------------------------------------------------------------ coque du bus
def bays(side):
    """Baies vitrées le long d'un côté : (z0, z1) en m."""
    if side < 0:
        edges = [0.55, 2.05, 3.6, 5.15, 6.7, 8.25, 9.85, 11.1]
    else:
        edges = [0.55, 2.05, 3.6, DOOR[0] - 0.1, DOOR[1] + 0.1, 7.25, 8.6, 9.95, 11.1]
    out = []
    for a, b in zip(edges[:-1], edges[1:]):
        if side > 0 and a == DOOR[0] - 0.1:
            continue
        out.append((a + 0.06, b - 0.06))
    return out


def window_quad(side, z0, z1, y0=WY0, y1=WY1):
    x = side * XW
    return [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)]


def glass_paths(c):
    """Toutes les surfaces vitrées (pour découper la rue)."""
    for side in (-1, 1):
        for z0, z1 in bays(side):
            path3(c, window_quad(side, z0, z1))
    path3(c, door_glass(0)); path3(c, door_glass(1))
    path3(c, [(-0.95, 1.08, ZR), (0.95, 1.08, ZR), (0.95, 2.0, ZR), (-0.95, 2.0, ZR)])


def door_glass(leaf):
    za, zb = (DOOR[0] + 0.06, (DOOR[0] + DOOR[1]) / 2 - 0.05) if leaf == 0 else ((DOOR[0] + DOOR[1]) / 2 + 0.05, DOOR[1] - 0.06)
    x = XW - 0.01
    return [(x, 0.35, za), (x, 0.35, zb), (x, 1.95, zb), (x, 1.95, za)]


def shell(c, t):
    # plancher
    poly(c, [(-XW, 0, ZF), (XW, 0, ZF), (XW, 0, ZP), (-XW, 0, ZP)], sh(C_FLOOR, (0, 0, 4)))
    poly(c, [(-XW, YP, ZP), (XW, YP, ZP), (XW, YP, ZR), (-XW, YP, ZR)], sh(C_FLOOR, (0, YP, 10)))
    poly(c, [(-XW, 0, ZP), (XW, 0, ZP), (XW, YP, ZP), (-XW, YP, ZP)], sh((0.22, 0.23, 0.28), (0, 0.15, ZP)))
    seg3(c, (-XW, YP, ZP), (XW, YP, ZP), (0.98, 0.78, 0.15), 0.035, cap=cairo.LINE_CAP_BUTT)      # nez de marche jaune
    # grain du revêtement (moucheté) : petites taches fixes
    r = random.Random(2)
    for _ in range(900):
        x, z = r.uniform(-XW, XW), r.uniform(0.2, ZR)
        y = YP if z > ZP else 0.0
        if CAM.depth((x, y, z)) < 0.4:
            continue
        p = CAM.P((x, y, z)); rad = CAM.px((x, y, z), 0.012)
        if rad < 0.4:
            continue
        c.arc(p[0], p[1], rad, 0, 2 * math.pi)
        c.set_source_rgba(*((0.55, 0.56, 0.6) if r.random() < 0.6 else (0.12, 0.12, 0.16)), 0.35); c.fill()
    # bande podotactile jaune devant la porte du milieu
    poly(c, [(AISLE + 0.15, 0.002, DOOR[0]), (XW, 0.002, DOOR[0]), (XW, 0.002, DOOR[1]), (AISLE + 0.15, 0.002, DOOR[1])], sh((0.28, 0.30, 0.36), (0.9, 0, 5)))
    poly(c, [(XW - 0.18, 0.003, DOOR[0]), (XW, 0.003, DOOR[0]), (XW, 0.003, DOOR[1]), (XW - 0.18, 0.003, DOOR[1])], sh((0.95, 0.75, 0.15), (1.1, 0, 5)))
    # pictogramme fauteuil roulant (espace UFR)
    pc = (0.75, 0.2, DOOR[0] + 0.7)
    q = [(0.45, 0.003, 4.9), (1.05, 0.003, 4.9), (1.05, 0.003, 5.6), (0.45, 0.003, 5.6)]
    poly(c, q, sh((0.15, 0.35, 0.75), (0.75, 0, 5.2)))
    qi = [bil(q, 0.06, 0.06), bil(q, 0.94, 0.06), bil(q, 0.94, 0.94), bil(q, 0.06, 0.94)]
    for e in ((0, 1), (1, 2), (2, 3), (3, 0)):
        seg3(c, qi[e[0]], qi[e[1]], (0.85, 0.88, 0.95), 0.012, 0.7, cap=cairo.LINE_CAP_BUTT)

    for side in (-1, 1):
        x = side * XW
        # bas de caisse (sous les vitres), haut du mur, gorge, plafond
        poly(c, [(x, 0, ZF), (x, 0, ZR), (x, WY0, ZR), (x, WY0, ZF)], sh(C_WALL_LOW, (x, 0.5, 5)))
        poly(c, [(x, WY1, ZF), (x, WY1, ZR), (x, YWT, ZR), (x, YWT, ZF)], sh(C_WALL, (x, 2.0, 5)))
        poly(c, [(x, YWT, ZF), (x, YWT, ZR), (side * XC, YC, ZR), (side * XC, YC, ZF)], sh(C_WALL, (x, 2.2, 5), 1.05))
        # trumeaux entre les vitres
        edges = [ZF] + [e for zz in bays(side) for e in zz] + [ZR]
        for a, b in zip(edges[0::2], edges[1::2]):
            poly(c, [(x, WY0, a), (x, WY0, b), (x, WY1, b), (x, WY1, a)], sh((0.55, 0.58, 0.64), (x, 1.5, (a + b) / 2)))
        # main courante / plinthe chauffage sous les vitres
        poly(c, [(x - side * 0.06, 0.12, 0.5), (x - side * 0.06, 0.12, ZR), (x - side * 0.06, 0.28, ZR), (x - side * 0.06, 0.28, 0.5)], sh((0.12, 0.13, 0.17), (x, 0.2, 5)))
        poly(c, [(x, WY0 - 0.06, ZF), (x, WY0 - 0.06, ZR), (x - side * 0.07, WY0, ZR), (x - side * 0.07, WY0, ZF)], sh((0.42, 0.44, 0.5), (x, 1.0, 5), 1.1))   # tablette sous vitre

    # plafond plat, rampes LED, grilles d'aération
    poly(c, [(-XC, YC, ZF), (XC, YC, ZF), (XC, YC, ZR), (-XC, YC, ZR)], sh(C_CEIL, (0, YC, 5), 1.05))
    for z in np.arange(0.2, ZR, 1.4):                       # joints des panneaux de plafond
        seg3(c, (-XC, YC, z), (XC, YC, z), (0.5, 0.52, 0.58), 0.006, 0.6, cap=cairo.LINE_CAP_BUTT)
    for z in (2.9, 6.7, 9.9):                              # grilles de clim
        q = [(-0.18, YC - 0.002, z), (0.18, YC - 0.002, z), (0.18, YC - 0.002, z + 0.55), (-0.18, YC - 0.002, z + 0.55)]
        poly(c, q, sh((0.5, 0.52, 0.58), (0, YC, z)))
        for k in range(1, 9):
            seg3(c, bil(q, 0.05, k / 9), bil(q, 0.95, k / 9), (0.3, 0.32, 0.38), 0.008, cap=cairo.LINE_CAP_BUTT)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)                 # halo des rampes sur le plafond
    for xl in LEDX:
        for w_, a_ in ((0.55, 0.05), (0.32, 0.07), (0.18, 0.09)):
            seg3(c, (xl, YC - 0.004, 0.1), (xl, YC - 0.004, ZR - 0.3), (0.55, 0.65, 0.9), w_, a_, cap=cairo.LINE_CAP_BUTT)
    c.restore()
    for xl in LEDX:
        seg3(c, (xl, YC - 0.005, 0.1), (xl, YC - 0.005, ZR - 0.3), (0.95, 0.98, 1.0), 0.07, cap=cairo.LINE_CAP_BUTT)
        seg3(c, (xl, YC - 0.006, 0.1), (xl, YC - 0.006, ZR - 0.3), (1, 1, 1), 0.03, cap=cairo.LINE_CAP_BUTT)
    # mur du fond (au-dessus de la banquette) + lunette arrière
    poly(c, [(-XW, YP, ZR), (XW, YP, ZR), (XW, YWT, ZR), (-XW, YWT, ZR)], sh(C_WALL_LOW, (0, 1, ZR)))
    poly(c, [(-XW, YWT, ZR), (XW, YWT, ZR), (XC, YC, ZR), (-XC, YC, ZR)], sh(C_WALL, (0, 2.2, ZR)))


def frames(c, t):
    """Cadres noirs des vitres (joints caoutchouc), impostes basculantes, reflets du verre."""
    for side in (-1, 1):
        for i, (z0, z1) in enumerate(bays(side)):
            q = window_quad(side, z0, z1)
            if path3(c, q):
                c.set_source_rgba(0.06, 0.06, 0.12, 0.28); c.fill()       # teinte du verre
            # imposte du haut (fenêtre basculante) une baie sur deux
            if i % 2 == 0:
                a, b = (side * XW, WY1 - 0.26, z0), (side * XW, WY1 - 0.26, z1)
                seg3(c, a, b, C_FRAME, 0.035, cap=cairo.LINE_CAP_BUTT)
                for zz in (z0 + (z1 - z0) * 0.35, z0 + (z1 - z0) * 0.65):     # loquets
                    seg3(c, (side * XW, WY1 - 0.27, zz - 0.05), (side * XW, WY1 - 0.27, zz + 0.05), (0.45, 0.46, 0.5), 0.025)
            for e in ((0, 1), (1, 2), (2, 3), (3, 0)):
                seg3(c, q[e[0]], q[e[1]], C_FRAME, 0.045, cap=cairo.LINE_CAP_ROUND)
            # reflet des rampes LED et d'une bande claire sur la vitre
            c.save()
            if path3(c, q):
                c.clip()
                c.set_operator(cairo.OPERATOR_ADD)
                for xl in LEDX:
                    pa, pb = (side * XW, WY1 - 0.05, z0), (side * XW, WY1 - 0.05, z1)
                    seg3(c, pa, pb, (0.6, 0.7, 0.9), 0.02, 0.25, cap=cairo.LINE_CAP_BUTT)
                ga = bil(q, 0.2, 0.0); gb = bil(q, 0.45, 1.0)
                seg3(c, ga, gb, (0.7, 0.8, 1.0), 0.16, 0.05, cap=cairo.LINE_CAP_BUTT)
            c.restore()
    # lunette arrière
    q = [(-0.95, 1.08, ZR), (0.95, 1.08, ZR), (0.95, 2.0, ZR), (-0.95, 2.0, ZR)]
    if path3(c, q):
        c.set_source_rgba(0.06, 0.06, 0.12, 0.3); c.fill()
    for e in ((0, 1), (1, 2), (2, 3), (3, 0)):
        seg3(c, q[e[0]], q[e[1]], C_FRAME, 0.05)


def rear_view(c, t):
    """Par la lunette arrière : la rue derrière, phares d'une voiture qui suit, feux qui s'éloignent."""
    q = [(-0.95, 1.08, ZR), (0.95, 1.08, ZR), (0.95, 2.0, ZR), (-0.95, 2.0, ZR)]
    c.save()
    if not path3(c, q):
        c.restore(); return
    c.clip()
    vp = CAM.P((0, 1.3, ZR + 200))
    g = cairo.LinearGradient(0, vp[1] - 300, 0, vp[1] + 200)
    g.add_color_stop_rgb(0, 0.04, 0.03, 0.12); g.add_color_stop_rgb(0.6, 0.22, 0.10, 0.25); g.add_color_stop_rgb(1, 0.06, 0.05, 0.09)
    c.set_source(g); c.paint()
    yr = -0.38
    poly(c, [(-4, yr, ZR + 0.5), (4, yr, ZR + 0.5), (4, yr, ZR + 200), (-4, yr, ZR + 200)], (0.07, 0.065, 0.1))
    for k in range(10):
        zz = ZR + 2 + ((k * 8 + t * VCITY) % 80)
        poly(c, [(-0.06, yr, zz), (0.06, yr, zz), (0.06, yr, zz + 3), (-0.06, yr, zz + 3)], (0.7, 0.7, 0.66), 0.5)
    for sx in (-1, 1):
        for k in range(8):
            zz = ZR + 3 + ((k * 18 + t * VCITY) % 140)
            h = 5 + (k * 7 % 5) * 2.5
            poly(c, [(sx * 7, yr, zz), (sx * 7, yr, zz + 14), (sx * 7, h, zz + 14), (sx * 7, h, zz)], (0.14, 0.11, 0.22))
            c.save(); c.set_operator(cairo.OPERATOR_ADD); glow3(c, (sx * 5, 5.5, zz), 2.5, (1, 0.66, 0.32), 0.4); c.restore()
    zc_ = ZR + 9 + 2 * math.sin(t * 0.4)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    for sx in (-0.65, 0.65):
        glow3(c, (sx, 0.3, zc_), 1.4, (1, 0.95, 0.85), 0.55)
        glow3(c, (sx, 0.3, zc_), 0.25, (1, 1, 1), 1.0)
    c.restore()
    c.restore()


# ------------------------------------------------------------------ sièges
def fabric(c, q, seed, n=70, size=0.022):
    """Motif du tissu (confettis de couleur) posé sur le plan du coussin/dossier."""
    r = random.Random(seed)
    c.save()
    if not path3(c, q):
        c.restore(); return
    c.clip()
    for _ in range(n):
        u, v = r.uniform(-0.05, 1.05), r.uniform(-0.05, 1.05)
        col = r.choice(FAB_DOTS)
        a = bil(q, u, v)
        ang = r.uniform(0, math.pi)
        du = size * math.cos(ang) / max(0.1, math.dist(q[0], q[1]))
        dv = size * math.sin(ang) / max(0.1, math.dist(q[0], q[3]))
        b = bil(q, u + du, v + dv)
        seg3(c, a, b, sh(col, a, 0.85), 0.008, 0.7)
    c.restore()


def seat(c, x0, x1, z0, y0, seed, grab=None, single=False):
    """Une place : coussin (assise) + dossier, coque plastique. Regarde vers -z. x0 < x1."""
    ys, d = y0 + 0.45, 0.44
    # pied / support (coque accrochée au mur, un pied côté allée)
    xm = x1 - 0.06 if x1 <= 0 or x0 < -0.1 and not single else x0 + 0.06
    leg_x = x1 - 0.08 if x0 < 0 else x0 + 0.08
    seg3(c, (leg_x, y0, z0 + 0.25), (leg_x, ys - 0.06, z0 + 0.25), (0.16, 0.16, 0.2), 0.04, cap=cairo.LINE_CAP_BUTT)
    poly(c, [(leg_x - 0.12, y0 + 0.002, z0 + 0.15), (leg_x + 0.12, y0 + 0.002, z0 + 0.15), (leg_x + 0.12, y0 + 0.002, z0 + 0.38), (leg_x - 0.12, y0 + 0.002, z0 + 0.38)], (0.03, 0.03, 0.06), 0.0)
    # dossier (légèrement incliné vers l'arrière)
    bq = [(x0 + 0.02, ys + 0.02, z0 + d), (x1 - 0.02, ys + 0.02, z0 + d), (x1 - 0.03, y0 + 1.12, z0 + d + 0.12), (x0 + 0.03, y0 + 1.12, z0 + d + 0.12)]
    shell_q = [(x0, ys - 0.02, z0 + d + 0.03), (x1, ys - 0.02, z0 + d + 0.03), (x1 - 0.01, y0 + 1.18, z0 + d + 0.15), (x0 + 0.01, y0 + 1.18, z0 + d + 0.15)]
    poly(c, shell_q, sh(C_SHELL, bq[2]), line=1.4)
    poly(c, bq, sh(C_FAB, bil(bq, 0.5, 0.6), 1.05), line=1.0, la=0.4)
    fabric(c, bq, seed)
    # creux lombaire (ombre douce)
    q2 = [bil(bq, 0.06, 0.18), bil(bq, 0.94, 0.18), bil(bq, 0.94, 0.30), bil(bq, 0.06, 0.30)]
    poly(c, q2, (0, 0, 0), 0.12)
    # appui-tête plastique
    hq = [(x0 + 0.04, y0 + 1.12, z0 + d + 0.12), (x1 - 0.04, y0 + 1.12, z0 + d + 0.12), (x1 - 0.06, y0 + 1.2, z0 + d + 0.16), (x0 + 0.06, y0 + 1.2, z0 + d + 0.16)]
    poly(c, hq, sh((0.40, 0.42, 0.48), hq[2], 1.1), line=1.0, la=0.4)
    # assise : dessus (tissu) + nez arrondi
    tq = [(x0 + 0.02, ys, z0 + 0.02), (x1 - 0.02, ys, z0 + 0.02), (x1 - 0.02, ys + 0.03, z0 + d), (x0 + 0.02, ys + 0.03, z0 + d)]
    poly(c, tq, sh(C_FAB, bil(tq, 0.5, 0.5), 1.15, 0.05), line=1.0, la=0.4)
    fabric(c, tq, seed + 1, 40)
    fq = [(x0, ys - 0.1, z0), (x1, ys - 0.1, z0), (x1, ys, z0 + 0.01), (x0, ys, z0 + 0.01)]
    poly(c, fq, sh(C_SHELL, fq[0], 0.85), line=1.2)
    seg3(c, fq[3], fq[2], sh((0.55, 0.57, 0.64), fq[2]), 0.012, 0.8, cap=cairo.LINE_CAP_BUTT)       # arête de lumière sur le nez
    # ombre portée sous l'assise
    poly(c, [(x0, y0 + 0.002, z0 - 0.02), (x1, y0 + 0.002, z0 - 0.02), (x1, y0 + 0.002, z0 + d), (x0, y0 + 0.002, z0 + d)], (0.02, 0.02, 0.05), 0.16)
    # poignée sur le haut du dossier, côté allée
    if grab is not None:
        gx = grab
        a, b, m = (gx - 0.07, y0 + 1.19, z0 + d + 0.16), (gx + 0.07, y0 + 1.19, z0 + d + 0.16), (gx, y0 + 1.30, z0 + d + 0.17)
        pts = [(gx + 0.07 * math.cos(math.pi * k / 8), y0 + 1.19 + 0.08 * math.sin(math.pi * k / 8), z0 + d + 0.165) for k in range(9)]
        col = sh(C_POLE, pts[4], 1.05)
        for pa, pb in zip(pts[:-1], pts[1:]):
            seg3(c, pa, pb, col, 0.018)


HIDE = set()      # (côté, rangée) masquées pour un plan rapproché (la caméra est « dans » la rangée de devant)


def seat_pair(c, side, z0, y0=0.0, seed=0):
    if (side, z0) in HIDE:
        return
    xa, xb = (-XW + 0.12, -AISLE - 0.03) if side < 0 else (AISLE + 0.03, XW - 0.12)
    xm = (xa + xb) / 2
    # place côté vitre puis côté allée (la plus proche de l'allée par-dessus si besoin)
    if side < 0:
        seat(c, xa, xm - 0.01, z0, y0, seed)
        seat(c, xm + 0.01, xb, z0, y0, seed + 7, grab=xb - 0.1)
    else:
        seat(c, xm + 0.01, xb, z0, y0, seed)
        seat(c, xa, xm - 0.01, z0, y0, seed + 7, grab=xa + 0.1)


def bench(c):
    xs = np.linspace(-XW + 0.1, XW - 0.1, 6)
    for i in range(5):
        seat(c, xs[i] + 0.01, xs[i + 1] - 0.01, BENCH_Z, YP, 90 + i)


def wheel_box(c, side, z0, z1):
    """Coffre de passage de roue (sous les sièges surélevés)."""
    x0, x1 = (-XW, -AISLE - 0.02) if side < 0 else (AISLE + 0.02, XW)
    xi = x1 if side < 0 else x0
    poly(c, [(xi, YP, z0), (xi, YP, z1), (xi, YP + 0.2, z1), (xi, YP + 0.2, z0)], sh((0.24, 0.25, 0.3), (xi, 0.4, z0)))
    poly(c, [(x0, YP + 0.2, z0), (x1, YP + 0.2, z0), (x1, YP + 0.2, z1), (x0, YP + 0.2, z1)], sh((0.30, 0.31, 0.36), (xi, 0.5, z0)))
    poly(c, [(x0, YP, z0), (x1, YP, z0), (x1, YP + 0.2, z0), (x0, YP + 0.2, z0)], sh((0.20, 0.21, 0.26), (xi, 0.4, z0)), line=1.0)


# ------------------------------------------------------------------ porte du milieu
def door(c, t, open_k=0.0):
    x = XW - 0.005
    za, zb = DOOR
    zm = (za + zb) / 2
    poly(c, [(x, 0, za - 0.12), (x, 0, zb + 0.12), (x, 2.08, zb + 0.12), (x, 2.08, za - 0.12)], sh((0.38, 0.40, 0.46), (x, 1.2, zm)))      # encadrement
    for leaf in (0, 1):
        z0, z1 = (za, zm - 0.01) if leaf == 0 else (zm + 0.01, zb)
        q = [(x - 0.01, 0.02, z0), (x - 0.01, 0.02, z1), (x - 0.01, 2.0, z1), (x - 0.01, 2.0, z0)]
        c.save(); path3(c, q); path3(c, door_glass(leaf)); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        c.set_source_rgb(*sh((0.50, 0.53, 0.58), (x, 1.0, (z0 + z1) / 2))); c.fill(); c.restore()
        g = door_glass(leaf)
        if path3(c, g):
            c.set_source_rgba(0.06, 0.06, 0.12, 0.25); c.fill()
        for e in ((0, 1), (1, 2), (2, 3), (3, 0)):
            seg3(c, g[e[0]], g[e[1]], C_FRAME, 0.04)
        # poignée verticale de vantail
        zz = z1 - 0.12 if leaf == 0 else z0 + 0.12
        seg3(c, (x - 0.06, 0.8, zz), (x - 0.06, 1.5, zz), C_POLE, 0.03)
    seg3(c, (x - 0.012, 0.02, zm), (x - 0.012, 2.0, zm), (0.02, 0.02, 0.04), 0.035, cap=cairo.LINE_CAP_BUTT)     # joint central
    seg3(c, (x - 0.012, 0.02, za), (x - 0.012, 0.02, zb), (0.95, 0.75, 0.15), 0.03, cap=cairo.LINE_CAP_BUTT)    # seuil jaune
    # voyant au-dessus de la porte (vert/rouge)
    led = (x - 0.02, 2.12, zm)
    on = (int(t * 2) % 2 == 0)
    seg3(c, (x - 0.02, 2.12, zm - 0.18), (x - 0.02, 2.12, zm + 0.18), (0.08, 0.08, 0.1), 0.06, cap=cairo.LINE_CAP_BUTT)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow3(c, (x - 0.03, 2.12, zm - 0.08), 0.12, (1, 0.2, 0.15), 0.9 if on else 0.25)
    glow3(c, (x - 0.03, 2.12, zm + 0.08), 0.12, (0.2, 1, 0.4), 0.25 if on else 0.6)
    c.restore()
    # bouton d'ouverture
    bp = (x - 0.02, 1.15, za - 0.06)
    glow3(c, bp, 0.05, (0.3, 1, 0.5), 0.9)


# ------------------------------------------------------------------ barres, boutons, écran
def pole(c, x, z, idx, t):
    y0 = 0.0 if z < ZP else YP
    a, b = (x, y0, z), (x, YC, z)
    r = seg3(c, a, b, sh(C_POLE, (x, 1.2, z), 1.05), 0.034, cap=cairo.LINE_CAP_BUTT)
    if r:
        A, B, wa, wb = r                                   # reflet spéculaire du tube
        c.move_to(A[0] - wa * 0.18, A[1]); c.line_to(B[0] - wb * 0.18, B[1])
        c.set_source_rgba(1, 0.97, 0.8, 0.55); c.set_line_width(max(1, (wa + wb) * 0.09)); c.stroke()
        c.move_to(A[0] + wa * 0.28, A[1]); c.line_to(B[0] + wb * 0.28, B[1])
        c.set_source_rgba(0.45, 0.28, 0.0, 0.35); c.set_line_width(max(1, (wa + wb) * 0.1)); c.stroke()
    seg3(c, (x, y0, z), (x, y0 + 0.03, z), (0.2, 0.2, 0.24), 0.07, cap=cairo.LINE_CAP_BUTT)        # embase
    if idx in STOP_POLES:
        bp = (x, 1.32, z - 0.03)
        seg3(c, (x, 1.29, z - 0.02), (x, 1.37, z - 0.02), (0.78, 0.07, 0.1), 0.042, cap=cairo.LINE_CAP_ROUND)
        seg3(c, (x, 1.315, z - 0.035), (x, 1.345, z - 0.035), (1, 0.75, 0.72), 0.016, cap=cairo.LINE_CAP_ROUND)
        c.save(); c.set_operator(cairo.OPERATOR_ADD); glow3(c, bp, 0.05, (1, 0.25, 0.2), 0.25); c.restore()


def rails(c, za=0.2, zb=ZR - 0.6):
    """Mains courantes au plafond, de za à zb (dessinées en deux fois autour de l'écran suspendu)."""
    for x in (-AISLE - 0.06, AISLE + 0.06):
        seg3(c, (x, 2.0, za), (x, 2.0, zb), sh(C_POLE, (x, 2.0, 4)), 0.03)
        for z in np.arange(0.6, ZR - 0.6, 1.6):          # suspentes
            if za <= z < zb:
                seg3(c, (x, 2.0, z), (x, YC, z), sh((0.6, 0.6, 0.62), (x, 2.1, z)), 0.012, cap=cairo.LINE_CAP_BUTT)


def posters(c):
    """Cadres d'affichage dans la gorge au-dessus des vitres (affiches fictives, sans texte lisible)."""
    r = random.Random(4)
    for side in (-1, 1):
        for z0, z1 in bays(side)[:-1]:
            za, zb = z0 + 0.15, z1 - 0.15
            a0 = (side * XW, YWT + 0.01, za)
            q = [(side * (XW - 0.03), YWT + 0.02, za), (side * (XW - 0.03), YWT + 0.02, zb),
                 (side * (XC + 0.03), YC - 0.02, zb), (side * (XC + 0.03), YC - 0.02, za)]
            kind = r.choice(["concert", "plan", "prev", "concert"])
            col = {"concert": (0.55, 0.18, 0.6), "plan": (0.9, 0.9, 0.86), "prev": (0.15, 0.55, 0.6)}[kind]
            poly(c, q, sh(col, bil(q, 0.5, 0.5), 1.1), line=2.0, lcol=(0.82, 0.84, 0.88), la=0.9)       # cadre alu clair
            poly(c, [bil(q, 0, 0), bil(q, 1, 0), bil(q, 1, 0.38), bil(q, 0, 0.38)], (0, 0, 0), 0.22)        # dégradé : bas plus sombre
            qi = [bil(q, 0.03, 0.06), bil(q, 0.97, 0.06), bil(q, 0.97, 0.94), bil(q, 0.03, 0.94)]
            for e in ((0, 1), (1, 2), (2, 3), (3, 0)):
                seg3(c, qi[e[0]], qi[e[1]], (1, 1, 1), 0.004, 0.25, cap=cairo.LINE_CAP_BUTT)
            if kind == "plan":                             # plan de ligne : un trait + des pastilles
                seg3(c, bil(q, 0.08, 0.5), bil(q, 0.92, 0.5), (0.85, 0.3, 0.4), 0.01, cap=cairo.LINE_CAP_BUTT)
                for k in range(9):
                    p = bil(q, 0.08 + 0.84 * k / 8, 0.5)
                    glow3(c, p, 0.012, (0.85, 0.3, 0.4), 1.0)
            elif kind == "concert":
                glow3(c, bil(q, 0.3, 0.5), 0.08, (1, 0.8, 0.3), 0.8)
                seg3(c, bil(q, 0.5, 0.65), bil(q, 0.9, 0.65), (1, 1, 1), 0.012, 0.7, cap=cairo.LINE_CAP_BUTT)
                seg3(c, bil(q, 0.5, 0.4), bil(q, 0.8, 0.4), (1, 1, 1), 0.008, 0.5, cap=cairo.LINE_CAP_BUTT)
            else:
                seg3(c, bil(q, 0.1, 0.5), bil(q, 0.6, 0.5), (1, 1, 1), 0.014, 0.6, cap=cairo.LINE_CAP_BUTT)


SCREEN_Z = 4.25
SEATED = {}       # (côté, rangée) -> [fonction(c, t)] : persos assis, dessinés juste après leur siège (bus_persos.py les remplit)


def screen(c, t, stop=False):
    """Écran d'info suspendu (deux faces), lisible depuis l'avant : ligne, destination, prochain arrêt, heure. Noms fictifs."""
    z = SCREEN_Z
    for x in (-0.2, 0.2):
        seg3(c, (x, YC, z + 0.05), (x, 2.08, z + 0.05), (0.3, 0.3, 0.34), 0.015, cap=cairo.LINE_CAP_BUTT)
    box = [(-0.31, 1.84, z), (0.31, 1.84, z), (0.31, 2.08, z), (-0.31, 2.08, z)]
    poly(c, [(-0.33, 1.82, z + 0.06), (0.33, 1.82, z + 0.06), (0.33, 1.82, z), (-0.33, 1.82, z)], (0.08, 0.08, 0.1))
    poly(c, [(-0.33, 1.82, z - 0.002), (0.33, 1.82, z - 0.002), (0.33, 2.10, z - 0.002), (-0.33, 2.10, z - 0.002)], (0.10, 0.10, 0.12), line=1.4)
    poly(c, box, (0.02, 0.02, 0.04))
    amber = (1.0, 0.62, 0.15)
    # pastille de ligne
    pq = [bil(box, 0.03, 0.55), bil(box, 0.21, 0.55), bil(box, 0.21, 0.92), bil(box, 0.03, 0.92)]
    poly(c, pq, (0.1, 0.12, 0.35))
    quad_text(c, pq, "N14", (1, 1, 1), 0.04)
    quad_text(c, box, "VAL-FLEURI", amber, 0.046, 0.25, 0.74, "l", glow_a=0.12)
    quad_text(c, box, "02:14", amber, 0.038, 0.96, 0.74, "r", glow_a=0.12)
    msg = "ARRÊT DEMANDÉ" if stop else "Prochain arrêt : Les Tilleuls"
    quad_text(c, box, msg, (1, 0.3, 0.2) if stop else amber, 0.034, 0.5, 0.28, glow_a=0.12)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow3(c, bil(box, 0.5, 0.5), 0.55, amber, 0.06)
    c.restore()


# ------------------------------------------------------------------ lumière dynamique
def light_pools(c):
    """Flaques de lumière LED sur le sol de l'allée + reflet brillant des rampes dans le revêtement."""
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    for xl in LEDX:
        for w_, a_ in ((0.30, 0.025), (0.12, 0.04), (0.04, 0.05)):
            seg3(c, (xl * 0.5, 0.003, 0.4), (xl * 0.5, 0.003, ZP - 0.05), (0.7, 0.8, 1.0), w_, a_, cap=cairo.LINE_CAP_BUTT)
            seg3(c, (xl * 0.5, YP + 0.003, ZP + 0.1), (xl * 0.5, YP + 0.003, BENCH_Z - 0.1), (0.7, 0.8, 1.0), w_, a_ * 0.8, cap=cairo.LINE_CAP_BUTT)
    for z in np.arange(1.0, ZR - 0.5, 1.2):
        y = YP if z > ZP else 0.0
        glow3(c, (0, y + 0.002, z), 0.75, (0.75, 0.85, 1.0), 0.10, sy=0.35)
    c.restore()


def sweeps(c, t, k=1.0):
    """Lampadaires qui passent : bandes de lumière orangée qui balayent le bus de l'avant vers l'arrière."""
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    per = 18.0 / VCITY
    for j in range(3):
        u = ((t + j * per / 3) % per) / per
        z = -1 + u * 14
        for side in (-1, 1):
            a = 0.16 if side < 0 else 0.08
            glow3(c, (side * 0.9, 1.0, z), 1.3, (1, 0.62, 0.3), a * k)
            glow3(c, (side * 0.3, 0.0, z + 0.4), 1.1, (1, 0.6, 0.3), a * 0.6 * k, sy=0.4)
    # néon qui passe (vitrine) : éclat coloré bref
    ph = (t * 0.7) % 1.0
    if ph < 0.25:
        col = [(0.3, 1, 0.55), (1, 0.4, 0.7), (0.5, 0.7, 1)][int(t * 0.7) % 3]
        z = -1 + ph / 0.25 * 13
        glow3(c, (-0.9, 1.3, z), 1.0, col, 0.10 * k)
    c.restore()


# ------------------------------------------------------------------ monde complet pour une caméra
def interior(c, t, stop=False):
    """Tout l'intérieur, trié de loin à près (algorithme du peintre)."""
    shell(c, t)
    light_pools(c)
    frames(c, t)
    posters(c)
    door(c, t)
    items = []
    for z in LEFT_ROWS:
        y0 = YP + 0.2 if z > ZP else 0.0
        items.append(((-0.75, z + 0.3), lambda z=z, y0=y0: (seat_pair(c, -1, z, y0, int(z * 10)), [f(c, t) for f in SEATED.get((-1, z), [])])))
    for z in RIGHT_ROWS:
        y0 = YP + 0.2 if z > ZP else 0.0
        items.append(((0.75, z + 0.3), lambda z=z, y0=y0: (seat_pair(c, 1, z, y0, int(z * 10) + 3), [f(c, t) for f in SEATED.get((1, z), [])])))
    for side in (-1, 1):
        items.append(((side * 0.75, ZP + 1.9), lambda side=side: wheel_box(c, side, ZP + 0.1, ZP + 1.85)))
    items.append(((0.0, BENCH_Z + 0.3), lambda: bench(c)))
    # strapontin + appui fessier dans l'espace porte (côté gauche, face à la porte)
    for i, (x, z) in enumerate(POLES):
        items.append(((x, z), lambda x=x, z=z, i=i: pole(c, x, z, i, t)))
    items.append(((0.0, SCREEN_Z), lambda: screen(c, t, stop)))
    rails(c, SCREEN_Z + 0.1, ZR - 0.6)
    for key, f in sorted(items, key=lambda it: -CAM.depth((it[0][0], 1, it[0][1]))):
        f()
    rails(c, 0.2, SCREEN_Z + 0.1)


def render(c, t, cam, stop=False, sweep=1.0):
    global CAM
    CAM = cam
    # 1) la rue derrière les vitres (couche floutée, découpée par les vitres)
    for side in (-1, 1):
        lay = outside_layer(t, side)
        c.save()
        for z0, z1 in bays(side):
            path3(c, window_quad(side, z0, z1))
        if side > 0:
            path3(c, door_glass(0)); path3(c, door_glass(1))
        c.clip(); c.set_source_surface(lay, 0, 0); c.paint(); c.restore()
    rear_view(c, t)
    # 2) l'intérieur par-dessus (les vitres restent ouvertes car rien n'y est peint)
    c.push_group()
    interior(c, t, stop)
    c.pop_group_to_source(); c.paint()
    sweeps(c, t, sweep)


# ------------------------------------------------------------------ finitions (grain de papier, vignette)
def _paper():
    rg = np.random.default_rng(7)
    lo = rg.normal(0, 1, (H // 24 + 2, W // 24 + 2))
    lo = np.kron(lo, np.ones((24, 24)))[:H, :W]
    k = np.ones(25) / 25.0
    lo = np.apply_along_axis(lambda r: np.convolve(r, k, "same"), 1, lo)
    lo = np.apply_along_axis(lambda r: np.convolve(r, k, "same"), 0, lo)
    hi = rg.normal(0, 1, (H, W))
    v = 0.5 + 0.035 * lo / (lo.std() + 1e-6) + 0.03 * hi
    g = (np.clip(v, 0, 1) * 255).astype(np.uint8)
    a = np.empty((H, W, 4), np.uint8); a[..., 0] = a[..., 1] = a[..., 2] = g; a[..., 3] = 255
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    np.frombuffer(s.get_data(), np.uint8).reshape(H, s.get_stride() // 4, 4)[:, :W] = a
    s.mark_dirty()
    return s


PAPER = None


def finish(c, t):
    global PAPER
    if PAPER is None:
        PAPER = _paper()
    c.save(); c.set_operator(cairo.OPERATOR_SOFT_LIGHT); c.set_source_rgba(0.22, 0.16, 0.42, 0.35); c.paint(); c.restore()   # étalonnage nuit
    c.save(); c.set_operator(cairo.OPERATOR_OVERLAY); c.set_source_surface(PAPER, 0, 0); c.paint_with_alpha(0.4); c.restore()
    g = cairo.RadialGradient(W / 2, H / 2, 520, W / 2, H / 2, 1180)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.62)
    c.set_source(g); c.paint()


# ------------------------------------------------------------------ plans
def lerp_cam(a, b, u):
    return Cam(*[a[i] + (b[i] - a[i]) * u for i in range(6)])


SHOTDEF = {
    # (x, y, z, lacet, tangage, focale) début -> fin du travelling
    "W": ((0.12, 1.62, -0.15, -0.05, -0.02, 760), (0.08, 1.58, 0.35, -0.05, -0.02, 780)),     # l'allée, tout le bus
    "M": ((0.42, 1.32, 1.55, -0.62, -0.13, 860), (0.36, 1.30, 1.85, -0.62, -0.13, 880)),      # sa place, contre la vitre (de 3/4 face)
    "C": ((0.30, 1.38, 2.55, -1.22, -0.10, 800), (0.22, 1.38, 2.65, -1.24, -0.10, 840)),    # la vitre : la ville qui défile
    "D": ((-0.75, 1.52, 3.1, 0.72, -0.08, 760), (-0.75, 1.50, 3.35, 0.70, -0.08, 780)),      # la porte du milieu, ARRÊT DEMANDÉ
    "R": ((0.05, 1.55, 5.6, 0.0, -0.08, 760), (0.05, 1.53, 6.1, 0.0, -0.08, 780)),          # le fond : banquette + lunette arrière
    "S": ((0.05, 1.45, 3.0, 0.0, 0.18, 900), (0.05, 1.45, 3.25, 0.0, 0.2, 940)),            # l'écran suspendu
}


SHOT_HIDE = {}


def make_shot(name, stop=False):
    a, b = SHOTDEF[name]

    def f(c, t, u):
        cam = lerp_cam(a, b, u)
        HIDE.clear(); HIDE.update(SHOT_HIDE.get(name, ()))
        bump = 0.004 * math.sin(t * 9.1) * math.sin(t * 1.7) + 0.003 * math.sin(t * 23)         # vibration du bus
        c.translate(W / 2, H / 2); c.rotate(0.003 * math.sin(t * 0.8)); c.translate(-W / 2, -H / 2 + bump * 300)
        c.translate(W / 2, H / 2); c.scale(1.03, 1.03); c.translate(-W / 2, -H / 2)
        render(c, t, cam, stop)
    return f


SHOTS = {n: make_shot(n, n in ("D", "S")) for n in SHOTDEF}


def planche(out, t=3.0):
    names = ["W", "M", "C", "D", "R", "S"]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cols, rows = 3, 2
    S = cairo.ImageSurface(cairo.FORMAT_RGB24, cols * 540, rows * 960)
    sc = cairo.Context(S)
    pd = os.path.splitext(os.path.abspath(out))[0] + "_plans"
    os.makedirs(pd, exist_ok=True)
    for i, n in enumerate(names):
        c = cairo.Context(surf)
        c.set_source_rgb(0.04, 0.035, 0.07); c.paint()
        c.save(); SHOTS[n](c, t + i * 0.37, 0.5); c.restore()
        finish(c, t)
        surf.flush()
        surf.write_to_png(os.path.join(pd, f"{n}.png"))
        sc.save(); sc.translate((i % cols) * 540, (i // cols) * 960); sc.scale(0.5, 0.5); sc.set_source_surface(surf, 0, 0); sc.paint(); sc.restore()
    S.write_to_png(out)


if __name__ == "__main__":
    if "--planche" in sys.argv:
        i = sys.argv.index("--planche")
        out = sys.argv[i + 1]
        t = float(sys.argv[i + 2]) if len(sys.argv) > i + 2 else 3.0
        planche(out, t)
    else:
        print(__doc__)
