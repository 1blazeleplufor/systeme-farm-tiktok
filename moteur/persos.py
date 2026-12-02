"""Personnages « papier découpé » communs à tous les scénarios (parking, bus, toit, métro, laverie, snack, balcon).
Pieds en (0, 0), le haut est vers les y négatifs ; hauteur ≈ 620 unités.
"""
import cairo, math, random
import numpy as np

FPS = 30
try:
    _D = np.load("drive.npz")
    BEATS, ENV, BASS = _D["beats"], _D["env"], _D["bass"]
except Exception:
    BEATS, ENV, BASS = np.arange(0, 120, 0.5), np.zeros(4000), np.zeros(4000)

INK = (0.05, 0.03, 0.1)


def fv(arr, t):
    return float(arr[min(len(arr) - 1, max(0, int(t * FPS)))])


def beat_phase(t):
    i = int(np.searchsorted(BEATS, t)) - 1
    if i < 0:
        return 0.0, 0
    nxt = BEATS[i + 1] if i + 1 < len(BEATS) else BEATS[i] + 0.44
    return (t - BEATS[i]) / max(0.05, nxt - BEATS[i]), i


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def circle(c, x, y, r):
    c.new_sub_path(); c.arc(x, y, r, 0, 2 * math.pi)


def ell(c, x, y, rx, ry, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(rx, ry); c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()


def rrect(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2); c.close_path()


def piece(c, build, fill, ink=INK, lw=3.5, shadow=True):
    if shadow:
        c.save(); c.translate(6, 7); build(); c.set_source_rgba(0, 0, 0, 0.35); c.fill(); c.restore()
    build()
    if isinstance(fill, cairo.Pattern):
        c.set_source(fill)
    else:
        c.set_source_rgb(*fill)
    c.fill_preserve(); c.set_source_rgb(*ink); c.set_line_width(lw); c.stroke()


def limb(c, a, b, col, w, ink=INK):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for ww, cc in ((w + 7, ink), (w, col)):
        c.move_to(*a); c.line_to(*b); c.set_source_rgb(*cc); c.set_line_width(ww); c.stroke()


def limb2(c, a, m, b, col, w, ink=INK):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for ww, cc in ((w + 7, ink), (w, col)):
        c.move_to(*a); c.line_to(*m); c.line_to(*b); c.set_source_rgb(*cc); c.set_line_width(ww); c.stroke()


def glow(c, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()


def lit(col, f, add=0.0):
    return tuple(min(1.0, v * f + add) for v in col)


def ik(a, b, l1, l2, bend=1, side=None):
    """Coude d'un bras à deux segments qui va de a vers b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = max(1e-3, min(math.hypot(dx, dy), l1 + l2 - 1))
    ang = math.atan2(dy, dx)
    cosA = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)
    A = math.acos(max(-1, min(1, cosA)))
    e1, e2 = ang + A, ang - A
    p1 = (a[0] + l1 * math.cos(e1), a[1] + l1 * math.sin(e1)); p2 = (a[0] + l1 * math.cos(e2), a[1] + l1 * math.sin(e2))
    if side is None:
        side = 1 if a[0] >= 0 else -1
    ex, ey = p1 if side * p1[0] > side * p2[0] else p2      # coude toujours à l'extérieur, du côté de son bras
    # on recalcule la main pour respecter la longueur si trop loin
    return (ex, ey), (a[0] + dx * (d / max(1e-3, math.hypot(dx, dy))), a[1] + dy * (d / max(1e-3, math.hypot(dx, dy))))


SKINS = {"claire": (0.97, 0.82, 0.71), "doree": (0.95, 0.8, 0.63), "mate": (0.86, 0.66, 0.5), "metisse": (0.73, 0.5, 0.34),
         "foncee": (0.47, 0.3, 0.2), "ebene": (0.36, 0.22, 0.15)}


HAIRCOLS = {"brun": (0.16, 0.1, 0.07), "noir": (0.06, 0.045, 0.05), "chatain": (0.32, 0.19, 0.1), "blond": (0.74, 0.58, 0.33)}


RIM = {"l": (0.62, 0.42, 1.0), "r": (1.0, 0.72, 0.45), "k": 0.42}     # liseré de lumière (gauche froid, droite chaud), réglable par scénario


def head_path(c, hx, hy, R):
    """Tête en œuf : crâne rond, mâchoire marquée, menton."""
    c.new_sub_path()
    c.move_to(hx, hy - 1.04 * R)
    for sx in (1, -1):
        if sx == 1:
            c.curve_to(hx + 0.62 * R, hy - 1.04 * R, hx + 0.98 * R, hy - 0.6 * R, hx + 0.97 * R, hy - 0.05 * R)
            c.curve_to(hx + 0.96 * R, hy + 0.45 * R, hx + 0.74 * R, hy + 0.84 * R, hx + 0.34 * R, hy + 1.01 * R)
            c.curve_to(hx + 0.14 * R, hy + 1.09 * R, hx - 0.14 * R, hy + 1.09 * R, hx - 0.34 * R, hy + 1.01 * R)
        else:
            c.curve_to(hx - 0.74 * R, hy + 0.84 * R, hx - 0.96 * R, hy + 0.45 * R, hx - 0.97 * R, hy - 0.05 * R)
            c.curve_to(hx - 0.98 * R, hy - 0.6 * R, hx - 0.62 * R, hy - 1.04 * R, hx, hy - 1.04 * R)
    c.close_path()


def rim(c, path, x0, x1, k=1.0, frac=0.3):
    """Liseré de lumière sur les deux bords d'une forme (donne du volume, effet « clip »)."""
    w = x1 - x0
    c.save(); path(); c.clip(); c.set_operator(cairo.OPERATOR_ADD)
    for (xa, xb, col) in ((x0, x0 + frac * w, RIM["l"]), (x1, x1 - frac * w, RIM["r"])):
        g = cairo.LinearGradient(xa, 0, xb, 0)
        g.add_color_stop_rgba(0, *col, RIM["k"] * k); g.add_color_stop_rgba(0.35, *col, RIM["k"] * k * 0.35); g.add_color_stop_rgba(1, *col, 0)
        c.set_source(g); c.paint()
    c.restore()


def draw_hand(c, x, y, skin, sx=1, r=24):
    """Main en papier découpé : paume + pouce."""
    piece(c, lambda: ell(c, x - sx * r * 0.72, y - r * 0.25, r * 0.36, r * 0.55, -sx * 0.5), lit(skin, 0.95), lw=2.6, shadow=False)
    piece(c, lambda: ell(c, x, y, r * 0.88, r * 1.02), skin, lw=3, shadow=False)
    c.move_to(x - r * 0.35, y + r * 0.55); c.line_to(x - r * 0.35, y + r * 0.9); c.move_to(x + r * 0.05, y + r * 0.62); c.line_to(x + r * 0.05, y + r * 0.98)
    c.set_source_rgba(*lit(skin, 0.6), 0.8); c.set_line_width(2.2); c.stroke()


def _curly_mass(c, hx, hy, R):
    """Volume des boucles (taille d'un bonnet), descend sur les côtés jusque derrière les oreilles."""
    c.new_sub_path()
    c.move_to(hx - R * 1.02, hy + R * 0.42)
    c.curve_to(hx - R * 1.32, hy - R * 0.1, hx - R * 1.3, hy - R * 1.38, hx, hy - R * 1.44)
    c.curve_to(hx + R * 1.3, hy - R * 1.38, hx + R * 1.32, hy - R * 0.1, hx + R * 1.02, hy + R * 0.42)
    c.curve_to(hx + R * 0.9, hy + R * 0.1, hx - R * 0.9, hy + R * 0.1, hx - R * 1.02, hy + R * 0.42)
    c.close_path()


def _curl_strokes(c, pts, col, rr_, seed=3, a=0.38):
    """Boucles dessinées en spirales (pas en billes) sur une masse de cheveux."""
    r = random.Random(seed)
    for (x, y) in pts:
        rad = rr_ * r.uniform(0.8, 1.2)
        a0 = r.uniform(0, 6.28)
        c.new_sub_path()
        for k in range(0, 22):
            ang = a0 + k * 0.42
            rr2 = rad * (1 - k / 30)
            px, py = x + rr2 * math.cos(ang), y + rr2 * math.sin(ang) * 0.85
            c.line_to(px, py) if k else c.move_to(px, py)
        c.set_source_rgba(*lit(col, 1.0, 0.18), a); c.set_line_width(2.6); c.stroke()
        c.new_sub_path(); c.arc(x, y + rad * 0.15, rad * 0.9, 0.3, 2.6); c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(2.4); c.stroke()


def _scallop(c, path, edge_pts, col, rr_):
    """Masse de cheveux au contour ondulé : bosses sur le bord (avec contour), intérieur plein (sans couture)."""
    for (x, y) in edge_pts:
        circle(c, x, y, rr_)
    path()
    c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    for (x, y) in edge_pts:
        circle(c, x, y, rr_)
    path()
    c.set_source_rgb(*col); c.fill()


def _edge(hx, hy, R, rx, ry, a0, a1, n, cy=0.0):
    return [(hx + rx * R * math.cos(math.pi + a0 + (a1 - a0) * k / (n - 1)), hy + cy * R + ry * R * math.sin(math.pi + a0 + (a1 - a0) * k / (n - 1))) for k in range(n)]


def hair_back(c, p, hx, hy, R):
    h, col = p["hair"], p["hc"]
    if h == "boucles_mi" and p.get("hat") in ("casquette", "casquette_dos", "bonnet"):   # plaquées sous la casquette : quelques boucles autour des oreilles
        dark = lit(col, 0.9)
        for sx in (-1, 1):
            def tuft(sx=sx):
                c.new_sub_path(); c.move_to(hx + sx * R * 0.82, hy - R * 0.5)
                c.curve_to(hx + sx * R * 1.12, hy - R * 0.48, hx + sx * R * 1.18, hy - R * 0.05, hx + sx * R * 1.08, hy + R * 0.3)
                c.curve_to(hx + sx * R * 0.98, hy + R * 0.18, hx + sx * R * 0.9, hy - R * 0.1, hx + sx * R * 0.82, hy - R * 0.5); c.close_path()
            edge = [(hx + sx * R * (1.1 + 0.04 * math.sin(j)), hy + R * (-0.42 + 0.17 * j)) for j in range(5)]
            _scallop(c, tuft, edge, dark, R * 0.12)
            _curl_strokes(c, [(hx + sx * R * 1.08, hy + R * (-0.3 + 0.2 * j)) for j in range(3)], dark, R * 0.08, 7 + sx, 0.4)
        return
    if h == "boucles_mi":                                      # la masse arrière dépasse sur les côtés, derrière les oreilles
        dark = lit(col, 0.8)
        edge = [(hx + sx * R * 1.16, hy + R * (0.32 - 0.22 * j)) for sx in (-1, 1) for j in range(4)]
        _scallop(c, lambda: _curly_mass(c, hx, hy, R), edge, dark, R * 0.17)
        _curl_strokes(c, [(hx + sx * R * 1.1, hy + R * (0.25 - 0.25 * j)) for sx in (-1, 1) for j in range(3)], dark, R * 0.13, 5, 0.4)
        return
    if h == "afro":
        piece(c, lambda: ell(c, hx, hy - 18, R * 1.35, R * 1.3), col, lw=3, shadow=False)
    elif h == "hood":
        piece(c, lambda: ell(c, hx, hy - 4, R * 1.28, R * 1.22), p["fit"], lw=3.5, shadow=False)
    elif h == "tresses":
        for k in range(-3, 4):
            limb(c, (hx + k * R * 0.28, hy - R * 0.4), (hx + k * R * 0.36, hy + R * 1.5), col, 12)


def hair_front(c, p, hx, hy, R, t):
    h, col = p["hair"], p["hc"]
    if h == "boucles_mi":
        def top():                                             # calotte : du dessus de la tête jusqu'au front, dégage les oreilles
            c.new_sub_path(); c.move_to(hx - R * 1.06, hy - R * 0.12)
            c.curve_to(hx - R * 1.3, hy - R * 1.0, hx - R * 0.8, hy - R * 1.48, hx, hy - R * 1.46)
            c.curve_to(hx + R * 0.8, hy - R * 1.48, hx + R * 1.3, hy - R * 1.0, hx + R * 1.06, hy - R * 0.12)
            c.curve_to(hx + R * 0.9, hy - R * 0.36, hx + R * 0.55, hy - R * 0.56, hx, hy - R * 0.52)
            c.curve_to(hx - R * 0.55, hy - R * 0.56, hx - R * 0.9, hy - R * 0.36, hx - R * 1.06, hy - R * 0.12); c.close_path()
        edge = _edge(hx, hy, R, 1.18, 1.3, 0.08, math.pi - 0.08, 13, -0.14)
        _scallop(c, top, edge, col, R * 0.19)
        pts = []
        for j, (yy, n, span) in enumerate(((-1.25, 4, 0.6), (-1.0, 6, 0.95), (-0.76, 6, 1.0))):
            for k in range(n):
                xx = -span + 2 * span * k / max(1, n - 1)
                pts.append((hx + xx * R + (j % 2) * R * 0.1, hy + yy * R))
        _curl_strokes(c, pts, col, R * 0.15, 11)
        for (fx_, fy_) in ((hx - R * 0.3, hy - R * 0.56), (hx + R * 0.15, hy - R * 0.58)):       # deux mèches qui tombent sur le front
            piece(c, lambda fx_=fx_, fy_=fy_: (c.move_to(fx_ - R * 0.12, fy_ - R * 0.1), c.curve_to(fx_ - R * 0.2, fy_ + R * 0.1, fx_ + R * 0.05, fy_ + R * 0.16, fx_ + R * 0.12, fy_ + R * 0.02), c.curve_to(fx_ + R * 0.05, fy_ - R * 0.08, fx_, fy_ - R * 0.12, fx_ - R * 0.12, fy_ - R * 0.1), c.close_path()), col, lw=2.2, shadow=False)
        c.save(); top(); c.clip(); c.set_operator(cairo.OPERATOR_ADD)
        c.move_to(hx - R * 0.6, hy - R * 1.2); c.curve_to(hx - R * 0.2, hy - R * 1.36, hx + R * 0.3, hy - R * 1.32, hx + R * 0.6, hy - R * 1.15)
        c.set_source_rgba(0.35, 0.22, 0.12, 0.35); c.set_line_width(R * 0.14); c.stroke(); c.restore()
        return
    if h in ("buzz", "taper", "cap", "boucles", "bouclettes", "tresses", "afro"):
        def cap():
            c.new_sub_path(); c.arc(hx, hy - R * 0.02, R * 1.02, math.pi * 1.04, math.pi * 1.96); c.line_to(hx + R * 0.9, hy - R * 0.5 - (6 if h == "taper" else 0)); c.curve_to(hx + R * 0.4, hy - R * 0.72, hx - R * 0.4, hy - R * 0.72, hx - R * 0.9, hy - R * 0.5 - (6 if h == "taper" else 0)); c.close_path()
        if h == "cap":
            piece(c, cap, lit(p["fit"], 0.8), lw=3.5, shadow=False)
            piece(c, lambda: rrect(c, hx - R * 0.95, hy - R * 0.58, R * 1.9, R * 0.2, 8), lit(p["fit"], 0.62), lw=3, shadow=False)
            piece(c, lambda: ell(c, hx + R * 0.1, hy - R * 0.34, R * 1.1, R * 0.17), lit(p["fit"], 0.62), lw=3, shadow=False)
        else:
            vol = {"taper": 0.1, "buzz": 0.03, "boucles": 0.12, "bouclettes": 0.13, "tresses": 0.06, "afro": 0.05}.get(h, 0.06)
            def cap():
                c.save(); c.translate(hx, hy); c.scale(1 + vol * 0.4, 1 + vol); c.translate(-hx, -hy); head_path(c, hx, hy - R * vol * 0.3, R); c.restore()
            def line():                                                  # ligne d'implantation : tempes plus basses
                c.move_to(hx - R * 1.2, hy + R * 0.05); c.line_to(hx - R * 0.98, hy - R * 0.12)
                c.curve_to(hx - R * 0.82, hy - R * 0.55, hx - R * 0.4, hy - R * 0.6, hx, hy - R * 0.58)
                c.curve_to(hx + R * 0.4, hy - R * 0.6, hx + R * 0.82, hy - R * 0.55, hx + R * 0.98, hy - R * 0.12)
                c.line_to(hx + R * 1.2, hy + R * 0.05); c.line_to(hx + R * 1.2, hy - R * 1.6); c.line_to(hx - R * 1.2, hy - R * 1.6); c.close_path()
            c.save(); line(); c.clip()
            piece(c, cap, col, lw=3, shadow=False)
            c.restore()
            c.save(); line(); c.clip(); cap(); c.clip()                                    # reflet brillant dans les cheveux
            c.set_source_rgba(*lit(col, 1.0, 0.35), 0.35)
            c.move_to(hx - R * 0.5, hy - R * 0.9); c.curve_to(hx - R * 0.1, hy - R * 1.02, hx + R * 0.3, hy - R * 0.98, hx + R * 0.55, hy - R * 0.82)
            c.set_line_width(R * 0.12); c.stroke()
            for k in range(-5, 6):                                       # mèches (texture)
                c.move_to(hx + k * R * 0.16, hy - R * 0.62); c.line_to(hx + k * R * 0.19, hy - R * 0.95)
            c.set_source_rgba(*lit(col, 1.0, 0.18), 0.35); c.set_line_width(2.2); c.stroke()
            if h == "taper":                                             # dégradé sur les côtés
                for sx in (-1, 1):
                    g = cairo.LinearGradient(0, hy + R * 0.1, 0, hy - R * 0.5)
                    c.save(); c.rectangle(hx + (R * 0.55 if sx > 0 else -R * 1.3), hy - R * 0.6, R * 0.75, R * 0.8); c.clip()
                    g.add_color_stop_rgba(0, *p["skin"], 0.6); g.add_color_stop_rgba(1, *p["skin"], 0)
                    c.set_source(g); c.paint(); c.restore()
                    continue
                    c.set_source(g); c.paint()
            c.restore()
            if h == "bouclettes":                                       # petites bouclettes serrées sur toute la calotte
                c.save(); cap(); c.clip()
                rb = random.Random(7)
                for j in range(9):
                    for k in range(-7, 8):
                        bx_ = hx + k * R * 0.15 + (j % 2) * R * 0.075; by_ = hy - R * 1.12 + j * R * 0.1
                        c.new_sub_path(); c.arc(bx_, by_, R * 0.085, rb.uniform(0, 3), rb.uniform(3.5, 6.2))
                c.set_source_rgba(*lit(col, 1.0, 0.13), 0.6); c.set_line_width(2.2); c.stroke(); c.restore()
                for k in range(-6, 7):                                   # frange de petites boucles sur le front
                    cx_, cy_ = hx + k * R * 0.12, hy - R * 0.6 + abs(k) * R * 0.035 - (k % 2) * 3
                    circle(c, cx_, cy_, R * 0.08); c.set_source_rgb(*col); c.fill()
                    c.new_sub_path(); c.arc(cx_, cy_, R * 0.05, 0.5, 4.5); c.set_source_rgba(*lit(col, 1.0, 0.13), 0.6); c.set_line_width(1.8); c.stroke()
            if h == "boucles":
                for k in range(-4, 5):
                    piece(c, lambda k=k: circle(c, hx + k * R * 0.21, hy - R * 0.86 + abs(k) * 4, R * 0.26), col, lw=2.5, shadow=False)
    if h == "hood":
        def hole():
            ell(c, hx, hy + 2, R * 0.92, R * 0.95)
        c.save(); hole(); c.clip(); c.restore()


def face(c, p, hx, hy, R, mouth, eyes_open, gaze_x, gaze_y, brow, t, smile=0.0):
    skin, tu = p["skin"], p.get("turn", 0.0)
    for sx in (-1, 1):                                   # oreilles : celle du côté où il tourne la tête se cache
        vis = 1 - max(0.0, sx * tu) * 1.6
        if vis > 0.15:
            piece(c, lambda sx=sx, vis=vis: ell(c, hx + sx * R * (0.97 - 0.1 * abs(tu)), hy + R * 0.08, R * 0.16 * vis, R * 0.24), lit(skin, 0.9), lw=3, shadow=False)
    for sx in (-1, 1):                                    # creux de l'oreille
        vis = 1 - max(0.0, sx * tu) * 1.6
        if vis > 0.4:
            ell(c, hx + sx * R * (0.97 - 0.1 * abs(tu)), hy + R * 0.1, R * 0.07 * vis, R * 0.13); c.set_source_rgba(*lit(skin, 0.6), 0.8); c.fill()
    piece(c, lambda: head_path(c, hx, hy, R), skin, lw=3.5, shadow=False)
    c.save(); head_path(c, hx, hy, R); c.clip()
    fx = hx + tu * R * 0.34
    for sx in (-1, 1):                                    # joues
        ell(c, fx + sx * R * 0.5, hy + R * 0.32, R * 0.2, R * 0.12); c.set_source_rgba(0.85, 0.3, 0.3, 0.06); c.fill()
    beard = p.get("beard")
    if beard and beard != "bouc":                         # barbe courte / mal rasé
        c.move_to(hx - R, hy + R * 0.25); c.curve_to(hx - R * 0.6, hy + R * 0.42, hx - R * 0.25, hy + R * 0.38, hx, hy + R * 0.4)
        c.curve_to(hx + R * 0.25, hy + R * 0.38, hx + R * 0.6, hy + R * 0.42, hx + R, hy + R * 0.25); c.line_to(hx + R, hy + 1.3 * R); c.line_to(hx - R, hy + 1.3 * R); c.close_path()
        c.set_source_rgba(*p["hc"], 0.85 if beard == "courte" else 0.32); c.fill()
        ell(c, fx + tu * R * 0.06, hy + R * 0.56, R * 0.3, R * 0.11); c.set_source_rgb(*skin); c.fill()   # autour de la bouche
    c.restore()
    rim(c, lambda: head_path(c, hx, hy, R), hx - R, hx + R)
    # ombre douce du côté opposé à la lumière (lampadaire au-dessus) : bas du visage
    c.save(); head_path(c, hx, hy, R); c.clip()
    g = cairo.LinearGradient(0, hy - R, 0, hy + R)
    g.add_color_stop_rgba(0, 1, 0.9, 0.7, 0.10); g.add_color_stop_rgba(0.6, 0, 0, 0, 0.0); g.add_color_stop_rgba(1, 0.1, 0.0, 0.15, 0.22)
    c.set_source(g); c.paint(); c.restore()
    return skin


def face_details(c, p, hx, hy, R, mouth, eyes_open, gx, gy, brow, smile):
    tu = p.get("turn", 0.0)
    fx = hx + tu * R * 0.34                              # le visage glisse vers le côté où il regarde (3/4)
    lid = 0.42 if p["role"] == "listener" else 0.25       # paupières lourdes = air posé
    for sx in (-1, 1):
        far = max(0.0, sx * tu)                          # l'œil côté rotation est plus étroit
        ex, ey = fx + sx * R * 0.34 * (1 - 0.3 * abs(tu)), hy - R * 0.02
        rx, ry = R * 0.16 * (1 - 0.45 * far), R * 0.15
        if eyes_open > 0.25:
            ell(c, ex, ey, rx, ry); c.set_source_rgb(0.98, 0.97, 0.95); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()
            c.save(); ell(c, ex, ey, rx, ry); c.clip()
            px_, py_ = ex + (gx + tu * 0.8) * rx * 0.55, ey + gy * ry * 0.4 + ry * 0.12
            circle(c, px_, py_, R * 0.11); c.set_source_rgb(*p.get("iris", (0.36, 0.22, 0.12))); c.fill()
            circle(c, px_, py_, R * 0.06); c.set_source_rgb(0.05, 0.03, 0.03); c.fill()
            circle(c, ex + (gx + tu * 0.8) * rx * 0.55 - R * 0.03, ey + gy * ry * 0.4 - R * 0.0, R * 0.025); c.set_source_rgb(1, 1, 1); c.fill()
            c.rectangle(ex - rx * 1.2, ey - ry * 1.2, rx * 2.4, ry * 2.4 * lid); c.set_source_rgb(*lit(p["skin"], 0.88)); c.fill()   # paupière
            c.restore()
            c.move_to(ex - rx * 1.05, ey - ry * (1 - 2.4 * lid) - ry * 0.2); c.line_to(ex + rx * 1.05, ey - ry * (1 - 2.4 * lid) - ry * 0.2)
            c.set_source_rgb(*INK); c.set_line_width(3.2); c.stroke()
        else:
            c.move_to(ex - rx, ey); c.curve_to(ex - rx * 0.4, ey + ry * 0.7, ex + rx * 0.4, ey + ry * 0.7, ex + rx, ey)
            c.set_source_rgb(*INK); c.set_line_width(3.8); c.stroke()
        bx = ex
        c.move_to(bx - rx * 1.3, ey - R * 0.27 + sx * brow * 3); c.curve_to(bx - rx * 0.4, ey - R * 0.35 - brow * 7, bx + rx * 0.5, ey - R * 0.35 - brow * 7, bx + rx * 1.3, ey - R * 0.28 - sx * brow * 3)
        c.set_source_rgb(*lit(p["hc"], 1.0)); c.set_line_width(7.5); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    nx = fx + tu * R * 0.18                              # nez
    c.move_to(nx - R * 0.02 * (1 if tu >= 0 else -1), hy + R * 0.02); c.curve_to(nx + tu * R * 0.16, hy + R * 0.22, nx + tu * R * 0.1, hy + R * 0.3, nx - tu * R * 0.08, hy + R * 0.3)
    c.set_source_rgba(*lit(p["skin"], 0.55), 0.95); c.set_line_width(3.4); c.stroke()
    for sx in (-1, 1):                                    # narines
        ell(c, nx + sx * R * 0.09, hy + R * 0.3, R * 0.045, R * 0.025); c.set_source_rgba(*lit(p["skin"], 0.45), 0.8); c.fill()
    mx, my = fx + tu * R * 0.06, hy + R * 0.56
    mw = R * (0.2 + 0.1 * mouth + 0.05 * smile) * (1 - 0.25 * abs(tu))
    if mouth > 0.08:
        ell(c, mx, my, mw, R * (0.04 + 0.19 * mouth)); c.set_source_rgb(0.25, 0.06, 0.08); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()
        if mouth > 0.3:
            c.save(); ell(c, mx, my, mw, R * (0.04 + 0.19 * mouth)); c.clip()
            c.rectangle(mx - R * 0.4, my - R * 0.3, R * 0.8, R * 0.12 + 2); c.set_source_rgb(0.97, 0.97, 0.97); c.fill(); c.restore()
    else:
        c.move_to(mx - mw, my - smile * R * 0.05); c.curve_to(mx - mw * 0.4, my + R * (0.05 + 0.1 * smile), mx + mw * 0.4, my + R * (0.05 + 0.1 * smile), mx + mw, my - smile * R * 0.05)
        c.set_source_rgb(*INK); c.set_line_width(3.5); c.stroke()
        c.save(); ell(c, mx, my + R * 0.09, mw * 0.55, R * 0.05); c.set_source_rgba(*lit(p["skin"], 0.78), 0.9); c.fill(); c.restore()   # lèvre du bas
    if p.get("beard") == "bouc":                          # moustache + bouc
        hc_ = p["hc"]
        c.move_to(mx - R * 0.3, my - R * 0.06); c.curve_to(mx - R * 0.22, my - R * 0.2, mx - R * 0.06, my - R * 0.22, mx, my - R * 0.17)
        c.curve_to(mx + R * 0.06, my - R * 0.22, mx + R * 0.22, my - R * 0.2, mx + R * 0.3, my - R * 0.06)
        c.curve_to(mx + R * 0.2, my - R * 0.11, mx + R * 0.08, my - R * 0.12, mx, my - R * 0.1)
        c.curve_to(mx - R * 0.08, my - R * 0.12, mx - R * 0.2, my - R * 0.11, mx - R * 0.3, my - R * 0.06); c.close_path()
        c.set_source_rgba(*hc_, 0.92); c.fill()
        c.move_to(mx - R * 0.17, my + R * 0.16 + mouth * R * 0.12); c.curve_to(mx - R * 0.2, my + R * 0.36, mx - R * 0.1, my + R * 0.47, mx, my + R * 0.48)
        c.curve_to(mx + R * 0.1, my + R * 0.47, mx + R * 0.2, my + R * 0.36, mx + R * 0.17, my + R * 0.16 + mouth * R * 0.12)
        c.curve_to(mx + R * 0.08, my + R * 0.2, mx - R * 0.08, my + R * 0.2, mx - R * 0.17, my + R * 0.16 + mouth * R * 0.12); c.close_path()
        c.set_source_rgba(*hc_, 0.92); c.fill()


def talk_amount(t, seed):
    """Bouche qui parle (indépendante de la musique) : salves de syllabes."""
    n = math.floor((t + seed) / 1.7)
    on = random.Random(n * 17 + int(seed * 10)).random() < 0.72
    if not on:
        return 0.0
    return max(0.0, 0.5 + 0.5 * math.sin((t + seed) * 17)) * 0.8


def blink_on(t, seed, period=3.4):
    u = t + seed
    n = math.floor(u / period)
    bt = random.Random(n * 31 + int(seed * 100)).uniform(0.2, period - 0.3)
    return 0 <= (u - n * period) - bt < 0.13


def sneaker(c, x, y, sx, col):
    piece(c, lambda: (c.move_to(x - sx * 30, y - 22), c.curve_to(x - sx * 10, y - 34, x + sx * 30, y - 26, x + sx * 46, y - 6), c.line_to(x + sx * 46, y + 8), c.line_to(x - sx * 40, y + 8), c.curve_to(x - sx * 44, y - 4, x - sx * 40, y - 18, x - sx * 30, y - 22), c.close_path()), col, lw=3, shadow=False)
    c.rectangle(min(x - sx * 40, x + sx * 46), y + 1, 86, 8); c.set_source_rgb(0.96, 0.96, 0.95) if sum(col) < 1.5 else c.set_source_rgb(0.82, 0.82, 0.84); c.fill()
    acc = (0.95, 0.95, 0.95) if sum(col) < 1.5 else (0.15, 0.15, 0.18)
    c.move_to(x - sx * 18, y - 4); c.curve_to(x, y - 8, x + sx * 14, y - 16, x + sx * 30, y - 20); c.set_source_rgba(*acc, 0.85); c.set_line_width(4); c.stroke()


def vape_cloud(c, x, y, t, seed, k=1.0):
    """Nuage de vape déterministe (marche aussi pour les images fixes). (x, y) = bouche."""
    cyc = (t + seed * 2) % 9.0
    if cyc < 3.35:
        return
    u = cyc - 3.35
    for j in range(7):
        r = (18 + 20 * u + j * 5) * k
        a = max(0, 0.32 * (1 - u / 5.5) * (1 - j * 0.12))
        c.set_source_rgba(0.93, 0.95, 1, a); circle(c, x + (30 * u * (j % 3 - 1) + 14 * math.sin(t * 1.5 + j)) * k, y - (80 * u + j * 14) * k, r); c.fill()


# ======================================================================= CORPS (v2)
BLACKS = [(0.1, 0.1, 0.12), (0.13, 0.13, 0.15), (0.085, 0.085, 0.1), (0.12, 0.11, 0.12), (0.11, 0.12, 0.13)]
ACCENTS = {"rouge": (0.78, 0.12, 0.16), "blanc": (0.94, 0.94, 0.93), "beige": (0.8, 0.7, 0.55), "orange": (0.9, 0.45, 0.12),
           "vert": (0.16, 0.45, 0.3), "bleu": (0.2, 0.38, 0.78), "gris": (0.55, 0.55, 0.58), "creme": (0.9, 0.86, 0.76), "noir": (0.1, 0.1, 0.12)}


def seg_path(c, a, b, w1, w2):
    """Segment de membre effilé à bouts ronds."""
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    nx, ny = math.cos(ang + math.pi / 2), math.sin(ang + math.pi / 2)
    c.new_sub_path()
    c.move_to(a[0] + nx * w1 / 2, a[1] + ny * w1 / 2)
    c.line_to(b[0] + nx * w2 / 2, b[1] + ny * w2 / 2)
    c.arc_negative(b[0], b[1], w2 / 2, ang + math.pi / 2, ang - math.pi / 2)
    c.line_to(a[0] - nx * w1 / 2, a[1] - ny * w1 / 2)
    c.arc_negative(a[0], a[1], w1 / 2, ang - math.pi / 2, ang - 3 * math.pi / 2)
    c.close_path()


def chain(c, segs, col, lw=3.5, shadow=False):
    """Plusieurs segments soudés : contour d'un seul tenant, pas de couture aux articulations."""
    if shadow:
        c.save(); c.translate(5, 6)
        for s_ in segs:
            seg_path(c, *s_)
        c.set_source_rgba(0, 0, 0, 0.3); c.fill(); c.restore()
    for s_ in segs:
        seg_path(c, *s_)
    c.set_source_rgb(*INK); c.set_line_width(lw * 2); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    for s_ in segs:
        seg_path(c, *s_)
    if isinstance(col, cairo.Pattern):
        c.set_source(col)
    else:
        c.set_source_rgb(*col)
    c.fill()


def torso_path(c, bulk=0.0, hem=-262):
    """Buste : cou, trapèzes en pente, épaules étroites qui se fondent dans les bras."""
    b = bulk
    c.new_sub_path()
    c.move_to(-28, -488)
    c.curve_to(-48, -482 - b * 0.3, -72, -474 - b * 0.5, -94 - b, -460 - b * 0.4)
    c.curve_to(-106 - b, -452, -110 - b, -440, -110 - b, -426)
    c.curve_to(-108 - b, -385, -100 - b * 0.6, -330, -97 - b * 0.5, -300)
    c.curve_to(-96 - b * 0.4, -285, -97 - b * 0.4, -272, -98 - b * 0.4, hem)
    c.line_to(98 + b * 0.4, hem)
    c.curve_to(97 + b * 0.4, -272, 96 + b * 0.4, -285, 97 + b * 0.5, -300)
    c.curve_to(100 + b * 0.6, -330, 108 + b, -385, 110 + b, -426)
    c.curve_to(110 + b, -440, 106 + b, -452, 94 + b, -460 - b * 0.4)
    c.curve_to(72, -474 - b * 0.5, 48, -482 - b * 0.3, 28, -488)
    c.curve_to(10, -480, -10, -480, -28, -488)
    c.close_path()


def union(c, builders, col, lw=3.5):
    """Plusieurs formes fusionnées : un seul contour extérieur (buste + bras = épaules naturelles)."""
    for bld in builders:
        bld()
    c.set_source_rgb(*INK); c.set_line_width(lw * 2); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    for bld in builders:
        bld()
    c.set_source_rgb(*col) if not isinstance(col, cairo.Pattern) else c.set_source(col)
    c.fill()


def folds(c, pts, col, a=0.18, w=3):
    for (p1, p2, p3) in pts:
        c.move_to(*p1); c.curve_to(p2[0], p2[1], p2[0], p2[1], *p3)
    c.set_source_rgba(*col, a); c.set_line_width(w); c.stroke()


def headwear(c, p, hx, hy, R, front):
    hw, col = p.get("hat"), ACCENTS.get(p.get("hatcol", "noir"), (0.1, 0.1, 0.12))
    if not hw:
        return
    if hw == "bonnet" and front:
        def dome():
            c.new_sub_path(); c.move_to(hx - R * 1.04, hy - R * 0.28)
            c.curve_to(hx - R * 1.1, hy - R * 1.35, hx + R * 1.1, hy - R * 1.35, hx + R * 1.04, hy - R * 0.28); c.close_path()
        piece(c, dome, col, lw=3.5, shadow=False)
        c.save(); dome(); c.clip()
        for k in range(-6, 7):
            c.move_to(hx + k * R * 0.16, hy - R * 0.3); c.line_to(hx + k * R * 0.13, hy - R * 1.3)
        c.set_source_rgba(0, 0, 0, 0.18); c.set_line_width(2.5); c.stroke(); c.restore()
        piece(c, lambda: rrect(c, hx - R * 1.08, hy - R * 0.55, R * 2.16, R * 0.34, R * 0.14), lit(col, 0.88), lw=3, shadow=False)
        rim(c, dome, hx - R * 1.1, hx + R * 1.1, 0.8)
    elif hw in ("casquette", "casquette_dos") and front:
        def crown():
            c.new_sub_path(); c.move_to(hx - R * 0.98, hy - R * 0.38)
            c.curve_to(hx - R * 1.0, hy - R * 1.28, hx + R * 1.0, hy - R * 1.28, hx + R * 0.98, hy - R * 0.38); c.close_path()
        piece(c, crown, col, lw=3.5, shadow=False)
        c.move_to(hx, hy - R * 1.08); c.line_to(hx, hy - R * 0.4); c.set_source_rgba(0, 0, 0, 0.2); c.set_line_width(3); c.stroke()
        if hw == "casquette":
            tu = p.get("turn", 0.0)
            piece(c, lambda: ell(c, hx + tu * R * 0.3, hy - R * 0.4, R * 1.12, R * 0.2), lit(col, 0.8), lw=3, shadow=False)
            c.save(); ell(c, hx + tu * R * 0.3, hy - R * 0.3, R * 1.0, R * 0.12); c.set_source_rgba(0, 0, 0, 0.25); c.fill(); c.restore()
        else:
            c.save(); c.set_operator(cairo.OPERATOR_DEST_OVER)                 # visière dans le dos : un bout dépasse derrière la calotte
            piece(c, lambda: ell(c, hx, hy - R * 1.05, R * 0.72, R * 0.14), lit(col, 0.7), lw=3, shadow=False); c.restore()
            c.save(); crown(); c.clip()
            c.rectangle(hx - R * 0.34, hy - R * 0.62, R * 0.68, R * 0.24); c.set_source_rgb(*lit(col, 0.55)); c.fill()      # ouverture de réglage
            for k in range(5):
                circle(c, hx - R * 0.24 + k * R * 0.12, hy - R * 0.5, R * 0.035); c.set_source_rgb(*lit(col, 1.2, 0.1)); c.fill()
            c.restore()
            c.move_to(hx - R * 0.34, hy - R * 0.62); c.line_to(hx + R * 0.34, hy - R * 0.62); c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()
        circle(c, hx, hy - R * 1.12, 6); c.set_source_rgb(*lit(col, 0.7)); c.fill()
        rim(c, crown, hx - R, hx + R, 0.8)
    elif hw == "capuche":
        def outer():
            c.new_sub_path(); c.move_to(hx - R * 1.08, hy + R * 0.95)
            c.curve_to(hx - R * 1.3, hy + R * 0.1, hx - R * 1.25, hy - R * 1.12, hx + R * 0.04, hy - R * 1.3)
            c.curve_to(hx + R * 1.25, hy - R * 1.16, hx + R * 1.3, hy + R * 0.1, hx + R * 1.08, hy + R * 0.95)
            c.curve_to(hx + R * 0.5, hy + R * 1.12, hx - R * 0.5, hy + R * 1.12, hx - R * 1.08, hy + R * 0.95); c.close_path()
        def hole():
            c.save(); c.translate(hx, hy + R * 0.24); c.scale(R * 0.78, R * 0.86); c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        if front:
            hc_ = lit(p["fit"], 1.35, 0.02)
            c.save(); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); outer(); hole()
            c.set_source_rgb(*hc_); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3.5); c.stroke(); c.restore()
            c.save(); hole(); c.clip()                                                             # ombre de la capuche sur le front
            g = cairo.LinearGradient(0, hy - R * 0.65, 0, hy); g.add_color_stop_rgba(0, 0, 0, 0, 0.6); g.add_color_stop_rgba(1, 0, 0, 0, 0)
            c.set_source(g); c.paint(); c.restore()
            hole(); c.set_source_rgb(*lit(p["fit"], 2.4, 0.07)); c.set_line_width(8); c.stroke()          # ourlet
            hole(); c.set_source_rgb(*INK); c.set_line_width(2.8); c.stroke()
            c.move_to(hx + R * 0.04, hy - R * 1.3); c.curve_to(hx + R * 0.02, hy - R * 1.0, hx, hy - R * 0.85, hx, hy - R * 0.64)
            c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(3); c.stroke()                      # couture centrale
            for k in (-1, 1):
                c.move_to(hx + k * R * 0.9, hy - R * 0.5); c.curve_to(hx + k * R * 1.08, hy - R * 0.1, hx + k * R * 1.06, hy + R * 0.4, hx + k * R * 0.96, hy + R * 0.8)
            c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(3); c.stroke()                      # plis
            for k in (-1, 1):                                                                      # cordons
                c.move_to(hx + k * R * 0.42, hy + R * 1.0); c.curve_to(hx + k * R * 0.45, hy + R * 1.3, hx + k * R * 0.42, hy + R * 1.5, hx + k * R * 0.46, hy + R * 1.75)
            c.set_source_rgba(0.88, 0.88, 0.9, 0.9); c.set_line_width(3.5); c.stroke()
            rim(c, outer, hx - R * 1.3, hx + R * 1.3, 1.1, 0.16)
        else:
            piece(c, outer, lit(p["fit"], 1.35, 0.02), lw=3.5, shadow=False)


OUTFITS = ("sweat", "doudoune", "survet", "coupevent")


def pose(p, t):
    """Calcule la pose : cibles des mains, jambes, tête. Renvoie un dict."""
    role, seed = p["role"], p["seed"]
    ph, idx = beat_phase(t)
    q = dict(arms={-1: ("poche", None), 1: ("poche", None)}, bounce=0.0, lean=0.0, tilt=0.0, mouth=0.0, eyes=1.0, gx=0.0, gy=0.0, brow=0.0, smile=0.0,
             kick=0.0, ball=None, prop=None)
    if role == "listener":
        nod = math.exp(-ph * 5) * (1.0 if idx % 2 == 0 else 0.55)
        q.update(bounce=3 * nod, tilt=0.025 * math.sin(t * 0.9) + 0.03 * nod, gx=0.2 * math.sin(t * 0.5), gy=0.1, smile=0.3,
                 mouth=min(0.55, fv(ENV, t) * 0.5))
        q["eyes"] = 0.0 if ((int(t / 3.1) % 3 == 1 and (t % 3.1) < 2.2) or blink_on(t, seed)) else 1.0
        if p.get("armrest"):
            q["arms"] = {-1: ("accoudoir", None), 1: ("accoudoir", None)}
            q["tilt"] += 0.07
            if p.get("phone_hand"):                               # téléphone posé dans la main gauche, sur la cuisse
                q["arms"][-1] = ("tient", (-46, -326))
            if p.get("smoke"):                                   # sa roulée : main de l'accoudoir à la bouche, de temps en temps
                cyc = (t + seed * 2) % 8.0
                up = ease((cyc - 1.0) / 0.55) - ease((cyc - 3.0) / 0.6)
                q["arms"][1] = ("tient", (150 + (44 - 150) * up, -296 + (-528 + 296) * up))
                q["prop"] = "roulee"; q["up"] = up
                if up > 0.85:
                    q["eyes"] = 0.0; q["mouth"] = 0.08
                elif 3.1 < cyc < 3.5:
                    q["mouth"] = 0.6
    elif role == "talker":
        a = t * 3.6 + seed
        q.update(tilt=0.06 * math.sin(t * 2.1 + seed), mouth=talk_amount(t, seed), brow=0.5 * math.sin(t * 3 + seed))
        q["arms"] = {-1: ("poche", None), 1: ("libre", (96 + 30 * math.sin(a), -330 + 40 * math.sin(a * 0.7 + 1)))}
    elif role == "listen2":                                     # celui qui écoute son pote, petits hochements
        q.update(tilt=0.04 * math.sin(t * 1.3 + seed), mouth=0.0 if talk_amount(t, seed + 5) < 0.3 else 0.3, smile=0.4)
        q["arms"] = {-1: ("poche", None), 1: ("poche", None)}
    elif role in ("vaper", "clope", "balcon"):
        cyc = (t + seed * 2) % 9.0
        up = ease((cyc - 1.0) / 0.5) - ease((cyc - 3.3) / 0.6)
        rest = (120, -290) if role == "clope" else (60, -330) if role != "balcon" else (70, -330)
        mouth_pt = (44, -528)
        q["arms"] = {-1: ("poche", None) if role != "balcon" else ("libre", (-74, -332)),
                     1: ("tient", (rest[0] + (mouth_pt[0] - rest[0]) * up, rest[1] + (mouth_pt[1] - rest[1]) * up))}
        q["up"] = up
        q.update(tilt=-0.05 * up, eyes=0.0 if up > 0.9 else 1.0, mouth=0.7 if 3.4 < cyc < 3.6 else 0.15 * up, prop="clope" if role == "clope" else "vape")
    elif role == "phone":
        q.update(tilt=0.1, gy=0.9, smile=0.3, mouth=0.0 if (t // 4) % 2 else 0.4 * max(0, math.sin(t * 9)))
        q["arms"] = {-1: ("tel", (-30, -400)), 1: ("tel", (30, -398 + 3 * math.sin(t * 5)))}
        q["prop"] = "tel"
    elif role == "appel":
        q.update(mouth=talk_amount(t, seed), tilt=-0.08, gx=-0.4)
        q["arms"] = {-1: ("poche", None), 1: ("tient", (82, -560))}
        q["prop"] = "tel_oreille"
    elif role == "foot":                                        # la brésilienne (coup du sombrero par derrière)
        per = 2.6
        u = ((t + seed) % per) / per
        q["kick"] = math.sin(min(1.0, u / 0.3) * math.pi) if u < 0.3 else 0.0
        q["arms"] = {-1: ("pend", None), 1: ("libre", (128, -300 - 30 * q["kick"]))}
        if u < 0.22:
            bx, by = 70 + 40 * u / 0.22, -40 - 200 * (u / 0.22) ** 2
        elif u < 0.7:
            v = (u - 0.22) / 0.48
            bx, by = 110 - 130 * v, -240 - 700 * math.sin(v * math.pi) + 170 * v
        else:
            v = (u - 0.7) / 0.3
            bx, by = -20 + 80 * v, -70 - 150 * abs(math.sin(v * math.pi * 2)) * (1 - 0.6 * v)       # jongles devant les pieds
        q["ball"] = (bx, by, u < 0.45)
        q.update(gy=-0.6 if 0.3 < u < 0.7 else 0.5, tilt=-0.1 * math.sin(u * math.pi), mouth=0.2)
    elif role == "foot2":                                     # le partenaire : prêt, suit le ballon des yeux
        q.update(gy=-0.3 + 0.6 * math.sin(t * 2.4 + seed), gx=0.6, smile=0.5, mouth=talk_amount(t, seed) * 0.5, bounce=4 * math.exp(-ph * 5))
    elif role == "cook":
        q.update(gy=0.7, mouth=talk_amount(t, seed) * 0.4, tilt=0.06)
        q["arms"] = {-1: ("libre", (-118, -350)), 1: ("libre", (140 + 45 * math.sin(t * 7), -352 + 10 * math.sin(t * 14)))}
        q["prop"] = "couteau"
    elif role == "laugher":
        burst = max(0.0, math.sin((t + seed) * 0.75)) ** 2
        shake = math.sin((t + seed) * 26) * burst
        q.update(bounce=9 * abs(shake), lean=0.05 * shake, tilt=-0.12 * burst + 0.04 * shake, mouth=0.55 + 0.45 * burst,
                 eyes=0.0 if burst > 0.35 else 1.0, smile=1.0)
        q["arms"] = {-1: ("libre", (-30, -345)), 1: ("libre", (120, -280))}
    return q


def person(c, p, t, shade=1.0, legs=True):
    """Personnage debout de face (ou de dos si p['back']). (p['x'], p['y']) = pieds, p['s'] = échelle."""
    q = pose(p, t)
    s = p.get("s", 1.0)
    c.save(); c.translate(p.get("x", 0), p.get("y", 0)); c.scale(s, s)
    if p.get("view") == "profil":
        c.restore()
        return person_profile(c, p, t, shade)
    if p.get("view") == "3/4":
        c.scale(0.87, 1)
    outfit = p.get("outfit", "sweat")
    back = p.get("back", False)
    fit = lit(p["fit"], shade); pants = lit(p["pants"], shade * 1.12, 0.012); skin = p["skin"]
    sleeve = fit
    bulk = {"doudoune": 18, "coupevent": 6}.get(outfit, 0)
    sw = {"doudoune": (66, 58, 50), "coupevent": (58, 50, 44)}.get(outfit, (54, 48, 42))
    if legs:
        c.save(); c.scale(1, 0.18); glow(c, 0, 0, 150, (0, 0, 0), 0.55); c.restore()
    # ---------- jambes
    if legs:
        st = p.get("stance", 1.0)
        order = (1, -1) if q["kick"] > 0 else (-1, 1)          # la jambe qui frappe passe derrière l'autre
        for sx in order:
            hip, knee, ank = (sx * 38, -262), (sx * (44 + 6 * st), -140), (sx * (44 + 10 * st), -44)
            if sx == 1 and q["kick"] > 0:                    # jambe qui part derrière pour la brésilienne
                k_ = q["kick"]
                knee = (sx * 52, -140 - 30 * k_); ank = (sx * (60 + 60 * k_), -44 - 210 * k_)
            chain(c, [(hip, knee, 66, 58), (knee, ank, 58, 50)], pants)
            if p.get("stripe"):
                c.move_to(sx * 66, -258); c.line_to(knee[0] + sx * 26, knee[1]); c.line_to(ank[0] + sx * 22, ank[1] - 10)
                c.set_source_rgba(*ACCENTS.get(p["stripe"], (1, 1, 1)), 0.9); c.set_line_width(5); c.stroke()
            folds(c, [((sx * 20, -150), (sx * 40, -130), (sx * 62, -140)), ((sx * 22, -80), (sx * 44, -64), (sx * 64, -76))], (0, 0, 0), 0.3, 3)
            chain(c, [((ank[0], ank[1] - 6), (ank[0], ank[1] + 4), 60, 60)], lit(pants, 0.85), 3)       # bas resserré
            if sx == 1 and q["kick"] > 0.25:                 # talon relevé : on voit le dessous de la basket
                piece(c, lambda: rrect(c, ank[0] - 26, ank[1] - 4, 52, 92, 22), lit(p["shoes"], 0.9), lw=3, shadow=False)
                piece(c, lambda: rrect(c, ank[0] - 21, ank[1] + 6, 42, 78, 18), (0.86, 0.86, 0.84), lw=2.5, shadow=False)
                for yy in range(14, 80, 12):
                    c.move_to(ank[0] - 15, ank[1] + yy); c.line_to(ank[0] + 15, ank[1] + yy)
                c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3); c.stroke()
            else:
                sneaker(c, ank[0] + sx * 2, ank[1] + 32, sx, p["shoes"])
    # ---------- buste
    c.save(); c.translate(0, -262 + q["bounce"]); c.rotate(q["lean"]); c.translate(0, 262 - q["bounce"] * 0.5)
    SH = {-1: (-94 - bulk * 0.8, -440), 1: (94 + bulk * 0.8, -440)}
    L1, L2 = 114, 108
    front_fore, hands, outer_segs, uppers = [], {}, [], []
    for sx in (-1, 1):
        mode, tg = q["arms"][sx]
        if mode == "poche":
            el, hd = (sx * (114 + bulk), -350), (sx * 62, -300)
        elif mode == "croise":
            el, hd = (sx * (112 + bulk), -352), (-sx * 64, -372 + sx * 14)
        elif mode == "accoudoir":
            el, hd = (sx * (122 + bulk), -352), (sx * 150, -296)
        elif mode == "pend":
            el, hd = (sx * (114 + bulk), -348), (sx * (108 + bulk), -252)
        else:
            el, hd = ik(SH[sx], tg, L1, L2, side=sx)
            if el[1] < SH[sx][1] + 70:                     # coude trop haut (aile) : on le pose dehors et bas, l'avant-bras remonte
                el = (sx * (122 + bulk), -362)
        upper = (SH[sx], el, sw[0], sw[1])
        fore = (el, hd, sw[1], sw[2])
        uppers.append(upper)
        inside = abs(hd[0]) < 98 + bulk and hd[1] > -480
        if mode in ("poche", "croise") or inside:
            front_fore.append((sx, mode, fore, hd))
        else:
            outer_segs.append(fore)
            front_fore.append((sx, mode, None, hd))
    if outfit != "doudoune":                                 # capuche posée sur les épaules
        if p.get("hat") != "capuche":
            piece(c, lambda: ell(c, 0, -474, 76, 24), lit(fit, 0.85), lw=3, shadow=False)
    piece(c, lambda: rrect(c, -23, -540, 46, 70, 14), lit(skin, 0.86), lw=3, shadow=False)          # cou
    ell(c, 0, -524, 24, 9); c.set_source_rgba(0, 0, 0, 0.3); c.fill()
    tp = lambda: torso_path(c, bulk)
    c.save(); c.translate(5, 6); tp(); c.set_source_rgba(0, 0, 0, 0.3); c.fill(); c.restore()
    segs_all = uppers + outer_segs
    arms_path = lambda: [seg_path(c, *sg) for sg in segs_all]
    union(c, [tp, arms_path], fit)                            # un seul contour : buste + bras
    c.save(); tp(); c.clip()
    g = cairo.LinearGradient(-110, 0, 110, 0)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.3); g.add_color_stop_rgba(0.3, 0, 0, 0, 0); g.add_color_stop_rgba(0.72, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.25)
    c.set_source(g); c.paint()
    hi = lit(fit, 1.0, 0.25)
    if outfit == "doudoune":                                 # matelassage
        for k, yy in enumerate(range(-452, -262, 40)):
            c.move_to(-140, yy + 8); c.curve_to(-60, yy + 20, 60, yy + 20, 140, yy + 8)
            c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(4); c.stroke()
            c.move_to(-80, yy + 22); c.curve_to(-30, yy + 28, 30, yy + 28, 80, yy + 22); c.set_source_rgba(*hi, 0.35); c.set_line_width(6); c.stroke()
        c.move_to(0, -478); c.line_to(0, -262); c.set_source_rgba(0, 0, 0, 0.5); c.set_line_width(3); c.stroke()
    elif outfit == "survet":
        c.move_to(0, -478); c.line_to(0, -262); c.set_source_rgba(*hi, 0.5); c.set_line_width(3); c.stroke()   # zip
        for sx in (-1, 1):
            c.move_to(sx * 107, -420); c.curve_to(sx * 105, -370, sx * 98, -320, sx * 96, -262)
            c.set_source_rgba(*ACCENTS.get(p.get("stripe") or "blanc"), 0.9); c.set_line_width(5); c.stroke()
    elif outfit == "coupevent":
        folds(c, [((-80, -440), (-40, -400), (-70, -330)), ((70, -430), (30, -380), (60, -300)), ((-20, -360), (10, -340), (40, -360))], hi, 0.4, 4)
        c.move_to(0, -478); c.line_to(0, -262); c.set_source_rgba(0, 0, 0, 0.5); c.set_line_width(3); c.stroke()
    else:
        folds(c, [((-70, -420), (-40, -400), (-20, -420)), ((40, -380), (60, -360), (86, -370))], hi, 0.3, 3)
    c.restore()
    for clipper in ("dehors", "bas"):                         # manches : partout sauf sur le haut du buste (pas d'épaulettes)
        c.save()
        if clipper == "dehors":
            c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.rectangle(-600, -900, 1200, 1400); tp(); c.clip(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
        else:
            c.rectangle(-600, -425, 1200, 900); c.clip()
        arms_path(); c.set_source_rgb(*sleeve); c.fill()
        c.restore()
    c.save(); c.rectangle(-600, -418, 1200, 900); c.clip()
    arms_path(); c.set_source_rgba(*INK, 0.8); c.set_line_width(3); c.stroke(); c.restore()
    xs = [x for sg in segs_all for x in (sg[0][0], sg[1][0])] + [-110 - bulk, 110 + bulk]
    rim(c, lambda: (tp(), arms_path()), min(xs) - 25, max(xs) + 25, 1.3, 0.12)       # liseré sur toute la silhouette
    if back:
        c.move_to(0, -478); c.line_to(0, -300); c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(3); c.stroke()    # couture du dos
        if outfit != "doudoune":
            piece(c, lambda: ell(c, 0, -470, 70, 34), lit(fit, 1.1), lw=3, shadow=False)                        # capuche rabattue dans le dos
    if outfit == "doudoune":                                 # col montant
        piece(c, lambda: (c.move_to(-50, -470), c.curve_to(-54, -512, 54, -512, 50, -470), c.curve_to(26, -460, -26, -460, -50, -470), c.close_path()), lit(fit, 1.15), lw=3, shadow=False)
    elif outfit == "survet":
        piece(c, lambda: (c.move_to(-40, -478), c.line_to(-34, -502), c.line_to(34, -502), c.line_to(40, -478), c.curve_to(18, -470, -18, -470, -40, -478), c.close_path()), lit(fit, 1.1), lw=3, shadow=False)
    elif not back:
        c.move_to(-34, -482); c.curve_to(-22, -452, 22, -452, 34, -482); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
        if outfit == "sweat":
            for sx in (-1, 1):
                c.move_to(sx * 15, -462); c.line_to(sx * 19, -404); c.set_source_rgba(*lit(fit, 1.0, 0.5), 0.9); c.set_line_width(4); c.stroke()
    pocket = lambda: (c.move_to(-58, -338), c.curve_to(-30, -344, 30, -344, 58, -338), c.curve_to(70, -314, 80, -292, 86, -270), c.line_to(-86, -270), c.curve_to(-80, -292, -70, -314, -58, -338), c.close_path())
    back = p.get("back", False)
    if outfit == "sweat" and not back:
        piece(c, pocket, lit(fit, 0.95), lw=2.6, shadow=False)
    # avant-bras devant le buste + mains
    for (sx, mode, fore, hd) in front_fore:
        if back and mode == "poche":
            continue
        if fore is not None:
            chain(c, [fore], sleeve)
        if mode == "poche":
            if outfit == "sweat":
                continue
            ell(c, hd[0], hd[1] + 6, 26, 14); c.set_source_rgba(0, 0, 0, 0.5); c.fill()           # main dans la poche du blouson
            continue
        if mode == "croise":
            continue
        draw_hand(c, hd[0], hd[1], skin, sx)
        hands[sx] = hd
    if outfit == "sweat" and not back and any(m == "poche" for (_, m, _, _) in front_fore):
        piece(c, pocket, lit(fit, 0.95), lw=2.6, shadow=False)
        for sx in (-1, 1):
            c.move_to(sx * 58, -338); c.curve_to(sx * 70, -314, sx * 80, -292, sx * 86, -270); c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(7); c.stroke()
    if any(m == "croise" for (_, m, _, _) in front_fore):     # bras croisés : manches qui se chevauchent
        for sx in (-1, 1):
            chain(c, [((sx * 116, -352), (-sx * 64, -372 + sx * 14), sw[1], sw[2])], lit(fit, 1.1 if sx > 0 else 1.0))
    if outfit != "doudoune":
        piece(c, lambda: rrect(c, -100, -286, 200, 28, 10), lit(fit, 0.8), lw=2.6, shadow=False)
    if p.get("apron"):
        piece(c, lambda: (c.move_to(-62, -440), c.line_to(62, -440), c.line_to(80, -150), c.line_to(-80, -150), c.close_path()), (0.95, 0.95, 0.93), lw=3, shadow=False)
    # accessoires tenus
    pr = q["prop"]
    if pr == "tel" and len(hands) == 2:
        h = ((hands[-1][0] + hands[1][0]) / 2, (hands[-1][1] + hands[1][1]) / 2 - 14)
        piece(c, lambda: rrect(c, h[0] - 24, h[1] - 50, 48, 84, 9), (0.08, 0.08, 0.1), lw=3, shadow=False)
        c.rectangle(h[0] - 19, h[1] - 44, 38, 72); c.set_source_rgb(0.6, 0.82, 1); c.fill()
        for sx in (-1, 1):
            draw_hand(c, h[0] + sx * 20, h[1] + 22, skin, sx, 21)
    elif pr in ("vape", "clope", "roulee") and 1 in hands and hands[1][1] > -455:
        h = hands[1]
        if pr == "vape":
            piece(c, lambda: rrect(c, h[0] - 10, h[1] - 62, 20, 62, 9), (0.15, 0.15, 0.2), lw=3, shadow=False)
            glow(c, h[0], h[1] - 62, 18, (0.5, 0.9, 1), 0.5)
        else:
            _cig(c, (h[0] - 2, h[1] - 6), (h[0] + 52, h[1] - 22), t, leaf=(pr == "roulee"))
        draw_hand(c, h[0], h[1], skin, 1)                      # les doigts par-dessus : tenue, pas transpercée
    elif pr == "tel_oreille" and 1 in hands:
        piece(c, lambda: rrect(c, hands[1][0] - 22, hands[1][1] - 40, 30, 70, 8), (0.08, 0.08, 0.1), lw=2.5, shadow=False)
        draw_hand(c, hands[1][0], hands[1][1], skin, 1)
    elif pr == "couteau" and 1 in hands:
        h = hands[1]
        piece(c, lambda: (c.move_to(h[0], h[1] - 10), c.line_to(h[0] + 90, h[1] - 30), c.line_to(h[0] + 92, h[1] - 14), c.line_to(h[0], h[1] + 6), c.close_path()), (0.82, 0.84, 0.88), lw=2.5, shadow=False)
        draw_hand(c, h[0], h[1], skin, 1)
    # ---------- tête
    ball = q["ball"]
    if ball and ball[2]:
        _ball(c, ball[0], ball[1], t)
    R, hx, hy = 64, 0, -566
    c.save(); c.translate(hx, hy + 40); c.rotate(q["tilt"] + p.get("head_lean", 0.0)); c.translate(-hx, -(hy + 40))
    headwear(c, p, hx, hy, R, False)
    if p.get("back"):
        for sx in (-1, 1):
            piece(c, lambda sx=sx: ell(c, hx + sx * R * 0.97, hy + R * 0.08, R * 0.15, R * 0.24), lit(skin, 0.85), lw=3, shadow=False)
        piece(c, lambda: head_path(c, hx, hy, R), lit(skin, 0.85), lw=3.5, shadow=False)
        c.save(); head_path(c, hx, hy, R); c.clip()
        c.move_to(hx - 2 * R, hy - 2 * R); c.line_to(hx + 2 * R, hy - 2 * R); c.line_to(hx + 2 * R, hy + R * 0.6)
        c.curve_to(hx + R * 0.5, hy + R * 0.95, hx - R * 0.5, hy + R * 0.95, hx - 2 * R, hy + R * 0.6); c.close_path()
        c.set_source_rgb(*p["hc"]); c.fill()
        for k in range(-5, 6):                                                     # texture de la coupe
            c.move_to(hx + k * R * 0.17, hy - R * 0.9); c.line_to(hx + k * R * 0.19, hy + R * 0.7)
        c.set_source_rgba(*lit(p["hc"], 1.0, 0.15), 0.3); c.set_line_width(2.5); c.stroke()
        c.restore()
        rim(c, lambda: head_path(c, hx, hy, R), hx - R, hx + R)
        if p.get("hat") == "capuche":
            headwear(c, p, hx, hy, R, False)
            c.move_to(hx, hy - R * 1.42); c.line_to(hx, hy + R * 0.9); c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(4); c.stroke()
        elif p.get("hat") in ("bonnet", "casquette", "casquette_dos"):
            headwear(c, p, hx, hy, R, True)
        if p["role"] == "listener":
            for sx in (-1, 1):
                c.move_to(hx + sx * R * 0.98, hy + R * 0.3); c.curve_to(hx + sx * R * 1.05, hy + R * 1.4, hx + sx * 40, -440, hx + sx * 30, -380)
                c.set_source_rgb(0.97, 0.97, 1); c.set_line_width(3); c.stroke()
    else:
        if p.get("hat") not in ("capuche",):
            hair_back(c, p, hx, hy, R)
        face(c, p, hx, hy, R, q["mouth"], q["eyes"], q["gx"], q["gy"], q["brow"], t, q["smile"])
        face_details(c, p, hx, hy, R, q["mouth"], q["eyes"], q["gx"], q["gy"], q["brow"], q["smile"])
        if p.get("hat") is None:
            hair_front(c, p, hx, hy, R, t)
        elif p.get("hat") in ("casquette", "casquette_dos") and p["hair"] != "boucles_mi":
            hair_front(c, dict(p, hair="buzz"), hx, hy, R, t)
        headwear(c, p, hx, hy, R, True)
        if q["prop"] == "tel":
            glow(c, hx, hy + 20, 100, (0.5, 0.78, 1), 0.25)
        if p["role"] == "listener":                          # écouteurs filaires
            for sx in (-1, 1):
                piece(c, lambda sx=sx: ell(c, hx + sx * R * 0.98, hy + R * 0.16, 11, 14), (0.98, 0.98, 1), lw=2.5, shadow=False)
                if p.get("phone_hand"):
                    continue
                c.move_to(hx + sx * R * 0.98, hy + R * 0.3)
                c.curve_to(hx + sx * R * 1.05, hy + R * 1.5, hx + sx * 36, -440, hx + sx * 28, -380)
                c.set_source_rgba(*INK, 0.8); c.set_line_width(5); c.stroke_preserve(); c.set_source_rgb(0.97, 0.97, 1); c.set_line_width(2.6); c.stroke()
    c.restore()
    if pr in ("vape", "clope", "roulee") and 1 in hands and hands[1][1] <= -455:     # main à la bouche : devant le visage
        h = hands[1]
        if pr == "vape":
            piece(c, lambda: rrect(c, 8, -540, h[0] - 4, 18, 8), (0.15, 0.15, 0.2), lw=3, shadow=False)
        else:
            _cig(c, (14, -530), (h[0] + 36, h[1] - 8), t, leaf=(pr == "roulee"))
        draw_hand(c, h[0], h[1], skin, 1)
    if p.get("phone_hand") and -1 in hands and not p.get("back"):
        ph_ = hands[-1]
        tilt_ = q["tilt"] + p.get("head_lean", 0.0)
        def ear(sx):                                          # position réelle de l'écouteur (tête inclinée autour du cou)
            px_, py_ = sx * R * 0.98, -566 + R * 0.3 - (-526)
            ca, sa = math.cos(tilt_), math.sin(tilt_)
            return (px_ * ca - py_ * sa, -526 + px_ * sa + py_ * ca)
        y_split = (ph_[0] * 0.5 + 6, -420)
        for sx in (-1, 1):                                    # les deux fils descendent du cou jusqu'au séparateur
            e = ear(sx)
            c.move_to(*e); c.curve_to(e[0] + sx * 6, e[1] + 60, sx * 22, -470, y_split[0], y_split[1])
            c.set_source_rgba(*INK, 0.8); c.set_line_width(5); c.stroke_preserve(); c.set_source_rgb(0.97, 0.97, 1); c.set_line_width(2.6); c.stroke()
        c.move_to(*y_split); c.curve_to(y_split[0] - 10, -360, ph_[0] + 30, ph_[1] - 90, ph_[0] + 4, ph_[1] - 40)     # un seul fil jusqu'au téléphone
        c.set_source_rgba(*INK, 0.8); c.set_line_width(5); c.stroke_preserve(); c.set_source_rgb(0.97, 0.97, 1); c.set_line_width(2.6); c.stroke()
        circle(c, y_split[0], y_split[1], 5); c.set_source_rgb(0.95, 0.95, 0.97); c.fill()
        c.save(); c.set_operator(cairo.OPERATOR_ADD)                    # halo de l'écran (tourné vers lui)
        glow(c, ph_[0] + 4, ph_[1] - 30, 120, (0.55, 0.6, 1.0), 0.32)
        glow(c, 0, -520, 150, (0.5, 0.55, 1.0), 0.16)                    # la lumière remonte sur son visage
        c.restore()
        c.save(); c.translate(ph_[0], ph_[1] - 14); c.rotate(-0.25)
        piece(c, lambda: rrect(c, -22, -40, 44, 80, 9), (0.1, 0.1, 0.12), lw=3, shadow=False)   # dos du téléphone
        c.save(); rrect(c, -22, -40, 44, 80, 9); c.clip()
        g = cairo.LinearGradient(-22, 0, 22, 0); g.add_color_stop_rgba(0, 1, 1, 1, 0.12); g.add_color_stop_rgba(0.5, 1, 1, 1, 0); c.set_source(g); c.paint()
        c.restore()
        piece(c, lambda: rrect(c, -16, -34, 20, 24, 6), (0.16, 0.16, 0.19), lw=2, shadow=False)   # bloc photo
        for (lx, ly) in ((-10, -27), (-10, -17), (-1, -22)):
            circle(c, lx, ly, 3.6); c.set_source_rgb(0.04, 0.04, 0.06); c.fill()
        c.set_operator(cairo.OPERATOR_ADD)                                # liseré de lumière qui déborde autour de l'écran
        rrect(c, -23, -41, 46, 82, 10); c.set_source_rgba(0.55, 0.6, 1, 0.55); c.set_line_width(3); c.stroke()
        c.restore()
        draw_hand(c, ph_[0] + 4, ph_[1] + 14, skin, -1)
        piece(c, lambda: ell(c, ph_[0] + 22, ph_[1] - 4, 8, 15, -0.3), lit(skin, 0.95), lw=2.4, shadow=False)      # pouce sur le bord
    if ball and not ball[2]:
        _ball(c, ball[0], ball[1], t)
    c.restore(); c.restore()
    if q["prop"] in ("vape", "clope") and p["role"] in ("vaper", "balcon"):
        vape_cloud(c, p.get("x", 0) + 10 * s, p.get("y", 0) - 535 * s, t, p["seed"], s)


def _cig(c, a, b, t, leaf=False):
    """Cigarette tenue entre les doigts : filtre côté a, bout incandescent côté b, fumée qui monte.
    leaf=True : roulée dans une feuille de tabac (brune, plus épaisse, nervures)."""
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    L = math.hypot(b[0] - a[0], b[1] - a[1]) * (1.15 if leaf else 1.0)
    b = (a[0] + L * math.cos(ang), a[1] + L * math.sin(ang))
    c.save(); c.translate(*a); c.rotate(ang)
    if leaf:
        piece(c, lambda: (c.move_to(0, -6), c.line_to(L, -9), c.line_to(L, 9), c.line_to(0, 6), c.close_path()), (0.42, 0.27, 0.14), lw=2.4, shadow=False)
        for k in range(1, 6):                                                     # feuille enroulée en spirale
            x0 = L * k / 6
            c.move_to(x0 - 8, -8); c.line_to(x0 + 6, 8)
        c.set_source_rgba(0.22, 0.12, 0.05, 0.7); c.set_line_width(2); c.stroke()
        c.move_to(4, -2); c.line_to(L - 4, -4); c.set_source_rgba(0.75, 0.55, 0.3, 0.45); c.set_line_width(2); c.stroke()
        c.rectangle(L - 7, -9, 7, 18); c.set_source_rgb(0.35, 0.33, 0.32); c.fill()                # cendre
        c.rectangle(L - 3, -8, 3, 16); c.set_source_rgb(1, 0.42, 0.1); c.fill()
    else:
        piece(c, lambda: rrect(c, 0, -6, L, 12, 4), (0.97, 0.96, 0.93), lw=2.2, shadow=False)
        c.rectangle(0, -5, 14, 10); c.set_source_rgb(0.85, 0.6, 0.35); c.fill()
        c.rectangle(L - 6, -5, 6, 10); c.set_source_rgb(1, 0.45, 0.12); c.fill()
    c.restore()
    glow(c, b[0], b[1], 18, (1, 0.45, 0.1), 0.8)
    c.move_to(*b)
    for k in range(1, 16):
        c.line_to(b[0] + 10 * math.sin(t * 2.2 + k * 0.55) * (k / 15) ** 0.8, b[1] - k * 13)
    c.set_source_rgba(0.9, 0.9, 0.95, 0.35); c.set_line_width(4); c.stroke()


def _ball(c, x, y, t, r=40):
    """Ballon de foot : pentagone noir au centre, coutures vers les pentagones du bord, ombrage, reflet."""
    c.save(); c.translate(x, y); c.rotate(t * 7)
    c.save(); c.translate(6, 7); circle(c, 0, 0, r); c.set_source_rgba(0, 0, 0, 0.3); c.fill(); c.restore()
    circle(c, 0, 0, r); c.set_source_rgb(0.97, 0.97, 0.96); c.fill()
    c.save(); circle(c, 0, 0, r); c.clip()
    def pent(cx, cy, rr_, rot):
        c.move_to(cx + rr_ * math.cos(rot), cy + rr_ * math.sin(rot))
        for k in range(1, 5):
            c.line_to(cx + rr_ * math.cos(rot + k * 2 * math.pi / 5), cy + rr_ * math.sin(rot + k * 2 * math.pi / 5))
        c.close_path()
    pent(0, 0, r * 0.3, -math.pi / 2); c.set_source_rgb(0.1, 0.1, 0.12); c.fill()
    for k in range(5):
        a_ = -math.pi / 2 + k * 2 * math.pi / 5
        px, py = r * 0.3 * math.cos(a_), r * 0.3 * math.sin(a_)
        ox, oy = r * 0.72 * math.cos(a_), r * 0.72 * math.sin(a_)
        c.move_to(px, py); c.line_to(ox, oy); c.set_source_rgb(0.25, 0.25, 0.28); c.set_line_width(r * 0.05); c.stroke()
        b_ = a_ + math.pi / 5
        pent(r * 1.02 * math.cos(b_), r * 1.02 * math.sin(b_), r * 0.32, b_ + math.pi); c.set_source_rgb(0.1, 0.1, 0.12); c.fill()
        c.move_to(ox, oy); c.line_to(r * 0.78 * math.cos(b_ - 0.25), r * 0.78 * math.sin(b_ - 0.25)); c.move_to(ox, oy); c.line_to(r * 0.78 * math.cos(a_ - math.pi / 5 + 0.25), r * 0.78 * math.sin(a_ - math.pi / 5 + 0.25))
        c.set_line_width(r * 0.04); c.stroke()
    c.restore()
    c.restore()
    c.save(); circle(c, x, y, r); c.clip()                    # volume : ombre en bas, reflet en haut à gauche
    g = cairo.RadialGradient(x - r * 0.35, y - r * 0.4, r * 0.1, x, y, r * 1.05)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.55); g.add_color_stop_rgba(0.45, 1, 1, 1, 0); g.add_color_stop_rgba(1, 0.1, 0.05, 0.2, 0.45)
    c.set_source(g); c.paint(); c.restore()
    circle(c, x, y, r); c.set_source_rgb(*INK); c.set_line_width(3.5); c.stroke()


def seated(c, p, t, shade=1.0, legs="avant", bag=False):
    """Assis, de face. Origine = milieu de l'assise (y=0)."""
    c.save(); c.translate(0, 262)
    person(c, dict(p, x=0, y=0, s=1.0), t, shade, legs=False)
    c.restore()
    if p.get("back"):
        return
    pants = lit(p["pants"], shade)
    if legs == "avant":                                       # posé, détendu : genoux ouverts, une jambe allongée devant
        for sx in (-1, 1):
            if sx == -1:
                knee, foot = (-74, 14), (-104, 168)            # jambe repliée, pied à plat écarté
            else:
                knee, foot = (70, 22), (122, 150)              # jambe allongée vers l'avant (raccourcie par la perspective)
            chain(c, [(knee, foot, 60, 50)], lit(pants, 0.95))
            piece(c, lambda knee=knee: ell(c, knee[0], knee[1] - 8, 46, 30), lit(pants, 1.08, 0.006), lw=3, shadow=False)
            sneaker(c, foot[0] + sx * 4, foot[1] + 26, sx, p["shoes"])
    elif legs == "vide":
        sw = 0.12 * math.sin(t * 1.6)
        for sx in (-1, 1):
            a = sw * sx
            kx, ky = sx * 50, 34
            fx, fy = kx + math.sin(a) * 210, ky + math.cos(a) * 210
            chain(c, [((sx * 40, -6), (kx, ky), 70, 64), ((kx, ky), (fx, fy), 58, 50)], pants)
            sneaker(c, fx, fy + 24, sx, p["shoes"])
    if bag:
        piece(c, lambda: rrect(c, -118, -20, 236, 170, 44), (0.13, 0.14, 0.18), lw=3.5)
        piece(c, lambda: rrect(c, -80, 40, 160, 80, 24), (0.17, 0.18, 0.23), lw=2.5, shadow=False)
        c.move_to(-60, -18); c.curve_to(-60, -50, 60, -50, 60, -18); c.set_source_rgb(*INK); c.set_line_width(12); c.stroke()
        for sx in (-1, 1):
            draw_hand(c, sx * 52, -12, p["skin"], sx)


def camping_chair(c, back, col=(0.14, 0.3, 0.26)):
    """Chaise de pêche / camping pliante (cadre en X, toile, accoudoirs, porte-gobelet). back=True : dossier (à dessiner avant le perso)."""
    frame_c = (0.12, 0.12, 0.14)
    if back:
        piece(c, lambda: (c.move_to(-130, 10), c.line_to(-140, -330), c.curve_to(-60, -350, 60, -350, 140, -330), c.line_to(130, 10), c.close_path()), col, lw=3.5)
        c.save(); c.move_to(-130, 10); c.line_to(-140, -330); c.curve_to(-60, -350, 60, -350, 140, -330); c.line_to(130, 10); c.close_path(); c.clip()
        c.rectangle(-150, -250, 300, 18); c.set_source_rgba(0, 0, 0, 0.25); c.fill(); c.restore()
        for sx in (-1, 1):
            K_ = (sx * 140, -338)
            c.move_to(*K_); c.line_to(sx * 132, 10); c.set_source_rgb(*frame_c); c.set_line_width(12); c.stroke()
        return
    for sx in (-1, 1):                                        # pieds en X (assise basse, chaise de pêche)
        c.move_to(sx * 150, -10); c.line_to(sx * 40, 185)
        c.move_to(sx * 60, -10); c.line_to(sx * 170, 185)
    c.set_source_rgb(*INK); c.set_line_width(16); c.stroke()
    for sx in (-1, 1):
        c.move_to(sx * 150, -10); c.line_to(sx * 40, 185)
        c.move_to(sx * 60, -10); c.line_to(sx * 170, 185)
    c.set_source_rgb(*frame_c); c.set_line_width(9); c.stroke()
    piece(c, lambda: (c.move_to(-150, -24), c.curve_to(-60, 8, 60, 8, 150, -24), c.line_to(150, -6), c.curve_to(60, 28, -60, 28, -150, -6), c.close_path()), lit(col, 0.85), lw=3, shadow=False)
    for sx in (-1, 1):                                        # accoudoirs + porte-gobelet
        piece(c, lambda sx=sx: rrect(c, sx * 150 - 26, -60, 52, 18, 8), lit(col, 0.8), lw=3, shadow=False)
        c.move_to(sx * 150, -50); c.line_to(sx * 150, -10); c.set_source_rgb(*frame_c); c.set_line_width(8); c.stroke()
    piece(c, lambda: (c.move_to(146, -70), c.line_to(196, -70), c.line_to(190, -30), c.line_to(152, -30), c.close_path()), lit(col, 0.7), lw=2.5, shadow=False)


# ======================================================================= PROFIL
def sneaker_side(c, x, y, col, ink=INK):
    """Basket de profil, pointe vers +x. (x, y) = sous la cheville."""
    piece(c, lambda: (c.move_to(x - 44, y - 6), c.curve_to(x - 46, y - 34, x - 20, y - 46, x + 4, y - 42), c.curve_to(x + 30, y - 32, x + 66, y - 24, x + 80, y - 8),
                      c.line_to(x + 80, y + 10), c.line_to(x - 44, y + 10), c.close_path()), col, lw=3, shadow=False)
    c.rectangle(x - 44, y + 1, 124, 9); c.set_source_rgb(*((0.95, 0.95, 0.94) if sum(col) < 1.5 else (0.8, 0.8, 0.82))); c.fill()
    acc = (0.95, 0.95, 0.95) if sum(col) < 1.5 else (0.15, 0.15, 0.18)
    c.move_to(x - 10, y - 4); c.curve_to(x + 10, y - 18, x + 30, y - 22, x + 52, y - 16); c.set_source_rgba(*acc, 0.85); c.set_line_width(4.5); c.stroke()


def head_profile_path(c):
    """Tête de profil, regard vers +x. Centre du crâne vers (-4, -566)."""
    c.new_sub_path()
    c.move_to(-30, -500)
    c.curve_to(-62, -508, -72, -560, -62, -598)
    c.curve_to(-50, -640, 10, -646, 40, -618)
    c.curve_to(52, -604, 58, -590, 58, -578)
    c.curve_to(62, -570, 74, -558, 78, -548)                                  # nez
    c.curve_to(80, -541, 70, -538, 62, -538)
    c.curve_to(66, -532, 64, -527, 61, -524)                                  # lèvres
    c.curve_to(64, -518, 62, -512, 58, -508)
    c.curve_to(58, -496, 46, -488, 30, -490)                                  # menton
    c.curve_to(8, -492, -10, -496, -30, -500)
    c.close_path()


def person_profile(c, p, t, shade=1.0):
    """Personnage vu de profil (p['facing'] = +1 regarde à droite, -1 à gauche)."""
    q = pose(p, t)
    s = p.get("s", 1.0)
    role = p["role"]
    c.save(); c.translate(p.get("x", 0), p.get("y", 0)); c.scale(s * p.get("facing", 1), s)
    fit = lit(p["fit"], shade); pants = lit(p["pants"], shade * 1.12, 0.012); skin = p["skin"]
    far = lit(fit, 0.7)
    c.save(); c.scale(1, 0.18); glow(c, 0, 0, 140, (0, 0, 0), 0.55); c.restore()
    ph, idx = beat_phase(t)
    bob = q["bounce"]
    # ---------- jambes : jambe du fond puis jambe proche, petit écart
    ready = role == "foot2"
    for k, (hx_, kx, fx, col) in enumerate(((-6, -2, -22, lit(pants, 0.72)), (8, 24, 26, pants))):
        relax = 10 if (k == 1 and not ready) else 0                 # genou de la jambe proche un peu plié : posé, pas raide
        hip, knee, ank = (hx_, -262), (kx + relax + (14 if ready else 0), -140 + (6 if ready else 0)), (fx, -44)
        chain(c, [(hip, knee, 70, 60), (knee, ank, 60, 50)], col)
        chain(c, [((ank[0], ank[1] - 6), (ank[0], ank[1] + 4), 62, 62)], lit(col, 0.85), 3)
        sneaker_side(c, ank[0] + 6, ank[1] + 34, lit(p["shoes"], 0.75 if k == 0 else 1.0))
        if p.get("stripe") and k == 1:
            c.move_to(hip[0] - 2, hip[1]); c.line_to(knee[0], knee[1]); c.line_to(ank[0], ank[1] - 8)
            c.set_source_rgba(*ACCENTS.get(p["stripe"], (1, 1, 1)), 0.9); c.set_line_width(5); c.stroke()
    c.save(); c.translate(0, -262 + bob); c.rotate(0.08 if ready else 0.035 + q["lean"] * 0.5); c.translate(0, 262 - bob)
    # ---------- bras du fond (derrière le buste)
    chain(c, [((-4, -440), (-12, -350), 50, 46), ((-12, -350), (8, -290), 46, 40)], far)
    # ---------- buste de profil
    outfit = p.get("outfit", "sweat")
    bulk = 12 if outfit == "doudoune" else 0
    def tp():
        c.new_sub_path()
        c.move_to(-26, -492); c.curve_to(-50 - bulk, -486, -62 - bulk, -456, -60 - bulk, -420)
        c.curve_to(-58 - bulk, -370, -56 - bulk * 0.6, -310, -54, -262); c.line_to(58 + bulk * 0.3, -262)
        c.curve_to(62 + bulk, -320, 66 + bulk, -400, 56 + bulk, -452); c.curve_to(48, -476, 34, -490, 22, -494); c.close_path()
    if outfit != "doudoune" and p.get("hat") != "capuche":
        piece(c, lambda: ell(c, -40, -472, 30, 30), lit(fit, 0.85), lw=3, shadow=False)     # capuche rabattue
    piece(c, lambda: rrect(c, -18, -536, 40, 60, 12), lit(skin, 0.86), lw=3, shadow=False)
    piece(c, tp, fit, lw=3.5)
    c.save(); tp(); c.clip()
    g = cairo.LinearGradient(-60, 0, 66, 0)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.25); g.add_color_stop_rgba(0.5, 0, 0, 0, 0); g.add_color_stop_rgba(1, 1, 1, 1, 0.05)
    c.set_source(g); c.paint()
    if outfit == "doudoune":
        for yy in range(-452, -262, 40):
            c.move_to(-80, yy + 12); c.curve_to(-20, yy + 22, 40, yy + 22, 80, yy + 12); c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(4); c.stroke()
    elif outfit == "survet":
        c.move_to(54, -478); c.line_to(56, -262); c.set_source_rgba(1, 1, 1, 0.25); c.set_line_width(3); c.stroke()
    elif outfit == "sweat":
        c.move_to(30, -330); c.curve_to(44, -330, 58, -300, 60, -270); c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(5); c.stroke()   # poche ventrale
    c.restore()
    rim(c, tp, -62 - bulk, 66 + bulk, 1.3, 0.16)
    piece(c, lambda: rrect(c, -56, -286, 116, 26, 10), lit(fit, 0.8), lw=2.6, shadow=False)
    # ---------- bras proche
    SHp = (2, -444)
    if role in ("clope", "vaper"):
        up = q.get("up", 0.0)
        rest_h = (34, -300); mouth_h = (52, -522)
        hd = (rest_h[0] + (mouth_h[0] - rest_h[0]) * up, rest_h[1] + (mouth_h[1] - rest_h[1]) * up)
        el = (20 - 8 * up, -352 + 10 * up)
    elif role == "phone":
        el, hd = (24, -360), (64, -410)
    elif role == "talker":
        a = t * 3.6 + p["seed"]
        el, hd = (22, -356), (92 + 22 * math.sin(a), -380 + 30 * math.sin(a * 0.7 + 1))
    elif ready:
        el, hd = (12, -350), (40, -282)
    else:                                                    # main dans la poche ventrale
        el, hd = (14, -352), (36, -300)
    hand_at_mouth = role in ("clope", "vaper") and q.get("up", 0.0) > 0.6
    union(c, [lambda: seg_path(c, SHp, el, 52, 48), lambda: seg_path(c, el, hd, 48, 42)], lit(fit, 1.05))
    rim(c, lambda: (seg_path(c, SHp, el, 52, 48), seg_path(c, el, hd, 48, 42)), -30, 100, 1.1, 0.2)
    if role in ("clope", "vaper") and not hand_at_mouth:
        _cig(c, (hd[0] + 4, hd[1] - 8), (hd[0] + 60, hd[1] - 20), t)
    if role == "phone":                                      # téléphone d'abord, la main l'entoure par-dessus
        piece(c, lambda: rrect(c, hd[0] - 4, hd[1] - 52, 22, 70, 6), (0.08, 0.08, 0.1), lw=2.5, shadow=False)
        glow(c, 40, -540, 90, (0.5, 0.78, 1), 0.2)
    if role not in ("listen2", "laugher", "listener") and not hand_at_mouth:
        draw_hand(c, hd[0], hd[1], skin, 1)
    c.restore()
    # ---------- tête de profil
    c.save(); c.translate(0, -500 + bob); c.rotate(q["tilt"] * 0.6 + (0.18 if role == "phone" else 0)); c.scale(0.85, 0.85); c.translate(0, 500 - bob)
    hat = p.get("hat")
    piece(c, lambda: head_profile_path(c), skin, lw=3.5, shadow=False)
    c.save(); head_profile_path(c); c.clip()
    ell(c, 30, -540, 22, 12); c.set_source_rgba(0.85, 0.3, 0.3, 0.06); c.fill()
    if p.get("beard"):
        c.move_to(-20, -560); c.curve_to(0, -540, 30, -540, 60, -530); c.line_to(80, -480); c.line_to(-40, -480); c.close_path()
        c.set_source_rgba(*p["hc"], 0.85 if p["beard"] == "courte" else 0.32); c.fill()
        ell(c, 60, -526, 12, 7); c.set_source_rgb(*skin); c.fill()
    # cheveux : tout l'arrière du crâne jusqu'à la nuque, devant : ligne du front, pattes devant l'oreille
    c.move_to(-90, -500); c.line_to(-46, -506); c.curve_to(-38, -530, -36, -548, -34, -560)
    c.curve_to(-30, -580, -8, -590, 4, -584); c.line_to(6, -560); c.line_to(16, -560); c.curve_to(18, -590, 30, -604, 48, -602)
    c.line_to(60, -680); c.line_to(-100, -680); c.close_path()
    c.set_source_rgb(*p["hc"]); c.fill()
    c.restore()
    rim(c, lambda: head_profile_path(c), -72, 80, 1.1, 0.18)
    piece(c, lambda: ell(c, -20, -558, 13, 21), lit(skin, 0.9), lw=3, shadow=False)            # oreille
    ell(c, -20, -556, 5, 10); c.set_source_rgba(*lit(skin, 0.6), 0.8); c.fill()
    # œil + sourcil
    ex, ey = 34, -574
    eyes = q["eyes"]
    if eyes > 0.25:
        c.move_to(ex - 10, ey); c.curve_to(ex - 4, ey - 9, ex + 8, ey - 8, ex + 12, ey - 2); c.curve_to(ex + 6, ey + 6, ex - 4, ey + 6, ex - 10, ey); c.close_path()
        c.set_source_rgb(0.98, 0.97, 0.95); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(2.2); c.stroke()
        circle(c, ex + 6 + 3 * q["gx"], ey - 1 + 2 * q["gy"], 5); c.set_source_rgb(0.1, 0.06, 0.05); c.fill()
        c.move_to(ex - 11, ey - 3); c.curve_to(ex - 3, ey - 11, ex + 8, ey - 10, ex + 13, ey - 3); c.set_source_rgb(*INK); c.set_line_width(3.2); c.stroke()
    else:
        c.move_to(ex - 10, ey); c.curve_to(ex - 2, ey + 5, ex + 6, ey + 5, ex + 12, ey); c.set_source_rgb(*INK); c.set_line_width(3.2); c.stroke()
    c.move_to(ex - 12, ey - 16 - 4 * q["brow"]); c.curve_to(ex, ey - 22 - 4 * q["brow"], ex + 10, ey - 20, ex + 18, ey - 14)
    c.set_source_rgb(*lit(p["hc"], 1.0)); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    if q["mouth"] > 0.15:                                     # bouche ouverte
        ell(c, 58, -528, 7, 3 + 6 * q["mouth"]); c.set_source_rgb(0.25, 0.06, 0.08); c.fill()
    # couvre-chef
    hc = ACCENTS.get(p.get("hatcol", "noir"), (0.1, 0.1, 0.12))
    if hat == "bonnet":
        def dome():
            c.new_sub_path(); c.move_to(-70, -568); c.curve_to(-80, -660, 50, -680, 58, -594); c.close_path()
        piece(c, dome, hc, lw=3.5, shadow=False)
        c.save(); dome(); c.clip()
        for k in range(-5, 6):
            c.move_to(-6 + k * 12, -580); c.line_to(-6 + k * 10, -670)
        c.set_source_rgba(0, 0, 0, 0.18); c.set_line_width(2.5); c.stroke(); c.restore()
        piece(c, lambda: (c.move_to(-74, -570), c.line_to(60, -596), c.line_to(62, -572), c.line_to(-72, -546), c.close_path()), lit(hc, 0.88), lw=3, shadow=False)
    elif hat in ("casquette", "casquette_dos"):
        def crown():
            c.new_sub_path(); c.move_to(-66, -578); c.curve_to(-70, -650, 40, -664, 52, -596); c.close_path()
        piece(c, crown, hc, lw=3.5, shadow=False)
        if hat == "casquette":
            piece(c, lambda: (c.move_to(44, -600), c.curve_to(80, -606, 104, -598, 112, -590), c.line_to(48, -584), c.close_path()), lit(hc, 0.8), lw=3, shadow=False)
        else:
            piece(c, lambda: (c.move_to(-60, -590), c.curve_to(-96, -592, -118, -584, -124, -576), c.line_to(-62, -572), c.close_path()), lit(hc, 0.8), lw=3, shadow=False)
    if hand_at_mouth:
        _cig(c, (60, -526), (104, -540), t)
    c.restore()
    if hand_at_mouth:                                         # la main par-dessus la clope et le visage
        draw_hand(c, hd[0] * 0.98 + 4, hd[1], skin, 1)
    c.restore()
