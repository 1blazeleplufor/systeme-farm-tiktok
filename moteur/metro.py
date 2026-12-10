"""Scénario « métro » : quai d'une station de métro parisien à voûte elliptique, 2h14, un gars assis sur un banc, écouteurs, potes autour.
La rame arrive du tunnel. Décor en perspective (caméra sur le quai, regard oblique vers le tunnel), pré-rendu une fois.

Même entrées/sorties que parking.py / solo.py :
  python metro.py video.mp4 <durée> [--shots | --still t1,t2 | --plan]
  python metro.py x.mp4 20 --planche sortie.png [t_train]      (grille W/M/L/C/R/F pour validation, sans vidéo)
Ne dépend que de parking.py / persos.py / solo.py (aucune modif).
"""
import os, sys, math, random
os.environ.setdefault("LOOK_SEED", "metro")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cairo
import numpy as np
import solo
import parking as K
import persos as PS
from parking import W, H, INK, fv, beat_phase, ease, piece, ell, rrect, circle, glow, lit, limb

FONT = "Archivo Black"
PS.RIM.update({"l": (1.0, 0.6, 0.55), "r": (0.62, 0.8, 1.0), "k": 0.42})      # liseré : à gauche la lueur chaude des affiches du mur, à droite le néon froid de la voûte (au-dessus des voies) et les phares
WW, WH = 2200, 2400

# ------------------------------------------------------------------ géométrie (mètres)
XL, XR = -6.0, 6.0            # murs
HS, VA, VB = 1.9, 6.0, 3.2    # naissance de la voûte, demi-axes de l'ellipse
PEL, PER = -2.6, 2.6          # bords de quai
PIT = -1.1                    # fond de fosse
ZN, ZE = 1.0, 36.0            # début visible, mur du fond (bouche du tunnel)
TUN_A, TUN_B, TUN_H = 2.9, 3.0, 1.2     # tunnel : demi-largeur, hauteur de l'ellipse, naissance
RAILS = [-1.7175, -0.2825, 0.2825, 1.7175]
TRAIN_X0, TRAIN_X1 = -2.2, 0.2

# ------------------------------------------------------------------ caméra
F = 1400.0
PSI = 0.40
CP, SP = math.cos(PSI), math.sin(PSI)
CAMX, CAMH = -4.9, 1.5
HY = 1010.0
VPX = 780.0
CXI = VPX + F * math.tan(PSI)


def zc(x, z):
    return (x - CAMX) * SP + z * CP


def P(x, y, z):
    dx = x - CAMX
    xc = dx * CP - z * SP
    zz = max(0.25, dx * SP + z * CP)
    return (CXI + F * xc / zz, HY - F * (y - CAMH) / zz)


def at(x, z):
    """Position écran des pieds + échelle d'un personnage (640 unités = 1,75 m) debout en (x, z) sur le quai."""
    px, py = P(x, 0, z)
    return px, py, F / zc(x, z) * 1.75 / 640


def mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


FOG = (0.07, 0.06, 0.17)
LAMPZ = [2.0, 7.0, 12.0, 17.0, 22.0, 27.0, 32.0]


def light(z):
    return 0.58 + 0.42 * max(math.exp(-((z - zl - 1.1) / 2.1) ** 2) for zl in LAMPZ)


def shade(base, z, k=1.0, fogk=0.62):
    f = min(fogk, 1 - math.exp(-(z - 1) / 40.0))
    l = light(z) * k
    return mix(tuple(min(1, v * l) for v in base), FOG, f)


def poly(c, pts3, col, alpha=1.0, seam=0.7, line=None):
    pp = [P(*q) for q in pts3]
    c.move_to(*pp[0])
    for q in pp[1:]:
        c.line_to(*q)
    c.close_path()
    c.set_source_rgba(*col, alpha)
    if seam and line is None:
        c.fill_preserve(); c.set_line_width(seam); c.stroke()
    else:
        c.fill_preserve() if line else c.fill()
        if line:
            c.set_source_rgba(*line[0], line[2] if len(line) > 2 else 1); c.set_line_width(line[1]); c.stroke()


def seg(c, a, b, col, w, alpha=1.0, cap=cairo.LINE_CAP_BUTT):
    c.set_line_cap(cap)
    c.move_to(*P(*a)); c.line_to(*P(*b)); c.set_source_rgba(*col, alpha); c.set_line_width(w); c.stroke()


def glow3(c, x, y, z, r_m, col, a):
    px, py = P(x, y, z)
    s = F / zc(x, z)
    glow(c, px, py, r_m * s, col, a)


def zs_list(z0, z1, ratio=1.07):
    zs, z = [], z0
    while z < z1:
        zs.append(z); z *= ratio
    zs.append(z1)
    return zs


# ------------------------------------------------------------------ profils de la voûte
def station_profile(n=16):
    pts = [(XL, 0.0), (XL, HS)]
    for i in range(1, n):
        phi = math.pi - math.pi * i / n
        pts.append((VA * math.cos(phi), HS + VB * math.sin(phi)))
    pts += [(XR, HS), (XR, 0.0)]
    return pts


def tunnel_profile(n=12):
    pts = [(-TUN_A, PIT), (-TUN_A, TUN_H)]
    for i in range(1, n):
        phi = math.pi - math.pi * i / n
        pts.append((TUN_A * math.cos(phi), TUN_H + TUN_B * math.sin(phi)))
    pts += [(TUN_A, TUN_H), (TUN_A, PIT)]
    return pts


STP = station_profile()
TNP = tunnel_profile()


def vault_k(x, y):
    """Luminosité de la voûte selon la position (proche des tubes néon = plus claire)."""
    if y < HS:
        return 0.86
    phi = math.atan2((y - HS) / VB, x / VA)
    d = abs(abs(math.cos(phi)) - 0.3)
    return 0.5 + 0.5 * math.exp(-(d / 0.28) ** 2)


# ------------------------------------------------------------------ textures (affiches, plaques, panneau)
def font(c, size, bold=True):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)


def center_text(c, txt, x, y, size, col, maxw=None):
    font(c, size)
    e = c.text_extents(txt)
    if maxw and e.x_advance > maxw:
        size *= maxw / e.x_advance; font(c, size); e = c.text_extents(txt)
    c.set_source_rgba(*col); c.move_to(x - e.x_advance / 2, y); c.show_text(txt)


def tex_poster(kind):
    w, h = 240, 320
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    if kind == 0:            # concert
        g = cairo.LinearGradient(0, 0, 0, h); g.add_color_stop_rgb(0, 0.25, 0.05, 0.45); g.add_color_stop_rgb(1, 0.95, 0.3, 0.45)
        c.set_source(g); c.paint()
        glow(c, 120, 150, 120, (1, 0.8, 0.4), 0.9); circle(c, 120, 150, 62); c.set_source_rgb(1, 0.86, 0.5); c.fill()
        c.set_source_rgb(0.1, 0.03, 0.2)
        rr = random.Random(4)
        for i in range(18):
            x = 6 + i * 13.5; hh = rr.uniform(26, 52)
            circle(c, x, h - 66 - hh + 8, 9); c.fill(); c.rectangle(x - 9, h - 66 - hh + 14, 18, hh + 60); c.fill()
        center_text(c, "LIVE", 120, 54, 40, (1, 1, 1, 1)); center_text(c, "21 DÉC. · SOIR", 120, 80, 17, (1, 0.9, 0.6, 1))
        center_text(c, "NUIT ÉLECTRIQUE", 120, h - 22, 19, (1, 1, 1, 1))
    elif kind == 1:          # voyage
        g = cairo.LinearGradient(0, 0, 0, h); g.add_color_stop_rgb(0, 0.1, 0.55, 0.7); g.add_color_stop_rgb(0.6, 0.55, 0.85, 0.8); g.add_color_stop_rgb(1, 0.98, 0.85, 0.55)
        c.set_source(g); c.paint()
        circle(c, 170, 90, 34); c.set_source_rgb(1, 0.95, 0.65); c.fill()
        c.set_source_rgb(0.05, 0.3, 0.3); c.move_to(0, 250); c.curve_to(60, 215, 120, 240, 240, 205); c.line_to(240, h); c.line_to(0, h); c.close_path(); c.fill()
        c.set_source_rgb(0.1, 0.12, 0.1); c.set_line_width(7); c.move_to(70, 240); c.curve_to(72, 200, 80, 160, 96, 130); c.stroke()
        for a in (-0.9, -0.3, 0.3, 0.8, 1.4):
            c.move_to(96, 130); c.curve_to(96 + 30 * math.cos(a - 1.6), 130 + 20 * math.sin(a - 1.6) - 18, 96 + 50 * math.cos(a - 1.6), 130 + 38 * math.sin(a - 1.6), 96 + 58 * math.cos(a - 1.6), 130 + 46 * math.sin(a - 1.6) + 20)
            c.set_line_width(6); c.stroke()
        center_text(c, "ESCAPADE", 120, 44, 34, (1, 1, 1, 1)); center_text(c, "dès 49 €", 120, 296, 28, (0.1, 0.25, 0.3, 1))
    elif kind == 2:          # baskets
        g = cairo.LinearGradient(0, 0, 0, h); g.add_color_stop_rgb(0, 0.98, 0.5, 0.15); g.add_color_stop_rgb(1, 0.85, 0.2, 0.1)
        c.set_source(g); c.paint()
        c.save(); c.translate(120, 170); c.rotate(-0.25)
        c.move_to(-90, 20); c.curve_to(-92, -30, -50, -50, -10, -44); c.curve_to(30, -34, 70, -20, 98, 6); c.line_to(98, 34); c.line_to(-90, 34); c.close_path()
        c.set_source_rgb(0.97, 0.97, 0.95); c.fill_preserve(); c.set_source_rgb(0.1, 0.05, 0.1); c.set_line_width(5); c.stroke()
        c.rectangle(-90, 24, 188, 12); c.set_source_rgb(0.1, 0.05, 0.1); c.fill()
        c.move_to(-60, 10); c.curve_to(-20, -20, 20, -22, 70, 0); c.set_line_width(9); c.set_source_rgb(0.98, 0.5, 0.15); c.stroke()
        c.restore()
        center_text(c, "NOUVELLE", 120, 52, 30, (1, 1, 1, 1)); center_text(c, "COLLECTION", 120, 86, 30, (1, 1, 1, 1))
        center_text(c, "-30 %", 120, 288, 44, (1, 0.95, 0.6, 1))
    elif kind == 3:          # série
        c.set_source_rgb(0.04, 0.05, 0.1); c.paint()
        g = cairo.LinearGradient(0, 0, w, 0); g.add_color_stop_rgba(0, 0.9, 0.1, 0.2, 0.6); g.add_color_stop_rgba(1, 0.1, 0.4, 0.95, 0.6)
        c.set_source(g); c.rectangle(0, 0, w, h); c.fill()
        c.set_source_rgb(0.03, 0.03, 0.07); c.move_to(120, 80); c.curve_to(170, 80, 175, 150, 150, 185); c.line_to(210, 230); c.line_to(210, h); c.line_to(30, h); c.line_to(30, 230); c.line_to(90, 185); c.curve_to(65, 150, 70, 80, 120, 80); c.fill()
        center_text(c, "SAISON 2", 120, 52, 32, (1, 1, 1, 1)); center_text(c, "DÈS CE SOIR", 120, h - 22, 19, (1, 1, 1, 0.9))
    else:                    # parfum / minuit
        g = cairo.LinearGradient(0, 0, 0, h); g.add_color_stop_rgb(0, 0.05, 0.1, 0.25); g.add_color_stop_rgb(1, 0.3, 0.2, 0.5)
        c.set_source(g); c.paint()
        glow(c, 120, 170, 110, (0.7, 0.8, 1), 0.7)
        c.rectangle(88, 120, 64, 90); c.set_source_rgba(0.85, 0.92, 1, 0.9); c.fill()
        c.rectangle(108, 98, 24, 24); c.set_source_rgb(0.9, 0.8, 0.5); c.fill()
        center_text(c, "MINUIT", 120, 52, 40, (1, 1, 1, 1)); center_text(c, "l'eau de nuit", 120, h - 24, 20, (0.85, 0.9, 1, 1))
    return s


def tex_plaque(name="PORTE VERTE", wm=6.0, hm=1.0):
    w, h = int(wm * 100), int(hm * 100)
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    c.set_source_rgb(0.05, 0.2, 0.5); rrect(c, 0, 0, w, h, 10); c.fill()
    c.set_source_rgb(0.96, 0.97, 1); rrect(c, 6, 6, w - 12, h - 12, 7); c.set_line_width(3); c.stroke()
    center_text(c, name, w / 2, h * 0.66, h * 0.52, (1, 1, 1, 1), w - 50)
    return s


TERMINUS = "VAL-FLEURI"          # terminus fictif (la station, elle, s'appelle PORTE VERTE)


def tex_board(mode="normal"):
    """v17 : le panneau suit la rame : « 1 min » (tunnel vide), « 0 min » (elle arrive), « à quai » (portes ouvertes). Plus de « AUCUN TRAIN » (perdait le spectateur)."""
    w, h = 400, 150
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    c.set_source_rgb(0.03, 0.03, 0.04); rrect(c, 0, 0, w, h, 10); c.fill()
    am = (1, 0.65, 0.1)
    if mode == "quai":                       # v17 : rame à quai = « à quai » (cohérent avec la rame portes ouvertes)
        center_text(c, TERMINUS, 130, 70, 34, (*am, 1), 230); center_text(c, "à quai", 335, 70, 32, (*am, 1))      # v18 : une seule ligne, un seul état
    elif mode == "approche":                 # v17 : rame qui arrive du tunnel = « 0 min »
        center_text(c, TERMINUS, 130, 70, 34, (*am, 1), 230); center_text(c, "0 min", 335, 70, 34, (*am, 1))      # v18 : une seule ligne
    elif mode == "glitch":
        r_ = random.Random(3)
        for yy, a_ in ((70, 1.0),):
            center_text(c, "".join(r_.choice("VAL-FEURI#0179") for _ in range(10)), 130 + r_.uniform(-14, 14), yy, 30, (*am, a_), 230)
            center_text(c, f"{r_.randint(0, 9)} m?n", 335, yy, 30, (*am, a_))
    else:
        center_text(c, TERMINUS, 130, 70, 34, (*am, 1), 230); center_text(c, "1 min", 335, 70, 34, (*am, 1))
    center_text(c, "02:14", 200, 138, 22, (1, 1, 1, 0.9))
    for yy in range(8, h, 4):                 # trame de points
        c.move_to(0, yy); c.line_to(w, yy)
    c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(1.6); c.stroke()
    return s


def tex_sign_glissant():
    w, h = 120, 170
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); c = cairo.Context(s)
    c.set_source_rgb(0.97, 0.8, 0.1); c.move_to(60, 8); c.line_to(112, 160); c.line_to(8, 160); c.close_path(); c.fill()
    c.set_source_rgb(0.1, 0.08, 0.1); c.set_line_width(5); c.move_to(60, 8); c.line_to(112, 160); c.line_to(8, 160); c.close_path(); c.stroke()
    circle(c, 56, 62, 9); c.fill(); c.set_line_width(7); c.move_to(56, 74); c.line_to(48, 104); c.line_to(32, 130); c.move_to(48, 104); c.line_to(68, 126); c.move_to(56, 82); c.line_to(76, 98); c.stroke()
    return s


def tex_on_wall(c, tex, A, B, y0, y1, alpha=1.0, strip=3):
    """Plaque une texture sur un plan vertical de (xA, zA) à (xB, zB), hauteur y0..y1 (bas..haut). Perspective par bandes verticales."""
    tw, th = tex.get_width(), tex.get_height()
    n = max(2, tw // strip)
    sw = tw / n
    for i in range(n):
        u0, u1 = i / n, (i + 1) / n
        xa, za = A[0] + (B[0] - A[0]) * u0, A[1] + (B[1] - A[1]) * u0
        xb, zb = A[0] + (B[0] - A[0]) * u1, A[1] + (B[1] - A[1]) * u1
        ta, ba, tb = P(xa, y1, za), P(xa, y0, za), P(xb, y1, zb)
        wpx = tb[0] - ta[0]
        if abs(wpx) < 1e-4:
            continue
        c.save()
        c.transform(cairo.Matrix(wpx / sw, (tb[1] - ta[1]) / sw, 0, (ba[1] - ta[1]) / th, ta[0], ta[1]))
        c.rectangle(0, 0, sw + 0.35, th); c.clip()
        c.set_source_surface(tex, -i * sw, 0)
        c.get_source().set_filter(cairo.FILTER_BILINEAR)
        c.paint_with_alpha(alpha)
        c.restore()


# ------------------------------------------------------------------ décor fixe
def box(c, x0, x1, y0, y1, z0, z1, col, k=(1.0, 0.8, 0.62), line=True, alpha=1.0):
    """Boîte vue de la caméra : dessine les faces visibles (dessus, face x, face z)."""
    ll = INK
    faces = []
    if CAMH < y1:
        pass
    else:
        faces.append(("top", [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], k[0]))
    if CAMX > x1:
        faces.append(("px", [(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], k[1]))
    elif CAMX < x0:
        faces.append(("mx", [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], k[1]))
    faces.append(("pz", [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], k[2]))
    for _, pts, kk in faces:
        poly(c, pts, tuple(min(1, v * kk) for v in col), alpha, line=(ll, 1.8, 0.9) if line else None, seam=0)


def build_world():
    BG = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW, WH)
    c = cairo.Context(BG)
    c.set_source_rgb(0.05, 0.04, 0.09); c.paint()
    rr = random.Random(7)
    # ---------- mur du fond (bouche du tunnel)
    ring = [(x, y, ZE) for (x, y) in STP]
    poly(c, [(XL, PIT, ZE)] + ring + [(XR, PIT, ZE)], shade((0.7, 0.74, 0.77), ZE, 0.9))
    c.save()                                       # trou du tunnel
    pts = [P(x, y, ZE) for (x, y) in TNP]
    c.move_to(*pts[0])
    for q in pts[1:]:
        c.line_to(*q)
    c.close_path(); c.set_source_rgb(0.02, 0.015, 0.04); c.fill_preserve(); c.clip()
    zt = zs_list(ZE, 160, 1.12)
    for a, b in zip(TNP[:-1], TNP[1:]):             # tunnel : anneaux de plus en plus sombres
        for za, zb in zip(zt[:-1], zt[1:]):
            f = min(1, (za - ZE) / 70.0)
            col = mix((0.22, 0.19, 0.3), (0.01, 0.01, 0.03), f)
            poly(c, [(a[0], a[1], za), (b[0], b[1], za), (b[0], b[1], zb), (a[0], a[1], zb)], col)
    # sol du tunnel + rails qui s'enfoncent
    for zz in zt[:-1]:
        zb = zt[zt.index(zz) + 1]
        f = min(1, (zz - ZE) / 70.0)
        poly(c, [(-TUN_A, PIT, zz), (TUN_A, PIT, zz), (TUN_A, PIT, zb), (-TUN_A, PIT, zb)], mix((0.12, 0.11, 0.16), (0.01, 0.01, 0.03), f))
    for x in RAILS:
        poly(c, [(x - 0.04, PIT + 0.16, ZE), (x + 0.04, PIT + 0.16, ZE), (x + 0.04, PIT + 0.16, 130), (x - 0.04, PIT + 0.16, 130)], (0.42, 0.45, 0.6), 0.55)
    for k in range(0, 9):                           # lampes de service du tunnel
        z = ZE + 3 + k * 9
        f = max(0, 1 - (z - ZE) / 80)
        for sx in (-1, 1):
            glow3(c, sx * (TUN_A - 0.15), 2.3, z, 0.9, (1, 0.7, 0.35), 0.55 * f)
            px, py = P(sx * (TUN_A - 0.1), 2.3, z); s = F / zc(sx * TUN_A, z)
            c.rectangle(px - 0.07 * s, py - 0.04 * s, 0.14 * s, 0.08 * s); c.set_source_rgba(1, 0.92, 0.7, 0.9 * f); c.fill()
    c.restore()
    c.set_source_rgba(0, 0, 0, 0.9)                 # liseré sombre autour de la bouche
    c.move_to(*pts[0])
    for q in pts[1:]:
        c.line_to(*q)
    c.close_path(); c.set_line_width(5); c.stroke()
    # ---------- voûte et piédroits (anneaux)
    zs = zs_list(ZN, ZE, 1.06)
    for i, (a, b) in enumerate(zip(STP[:-1], STP[1:])):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        k = vault_k(mx, my)
        base = (0.80, 0.84, 0.86)
        for za, zb in zip(zs[:-1], zs[1:]):
            poly(c, [(a[0], a[1], za), (b[0], b[1], za), (b[0], b[1], zb), (a[0], a[1], zb)], shade(base, (za + zb) / 2, k))
    # ---------- quais, fosse, voies
    zf = zs_list(ZN, ZE, 1.05)
    for za, zb in zip(zf[:-1], zf[1:]):
        z = (za + zb) / 2
        poly(c, [(PEL, PIT, za), (PER, PIT, za), (PER, PIT, zb), (PEL, PIT, zb)], shade((0.2, 0.19, 0.25), z, 0.9))          # fond de fosse
        poly(c, [(PER, PIT, za), (PER, 0, za), (PER, 0, zb), (PER, PIT, zb)], shade((0.3, 0.29, 0.34), z, 0.95))             # tranche du quai d'en face
        poly(c, [(PER, 0, za), (XR, 0, za), (XR, 0, zb), (PER, 0, zb)], shade((0.3, 0.28, 0.34), z, 1.0))                     # quai d'en face
        poly(c, [(XL, 0, za), (PEL, 0, za), (PEL, 0, zb), (XL, 0, zb)], shade((0.3, 0.28, 0.34), z, 1.0))                     # notre quai
    for k in range(int(ZN / 0.7), int(ZE / 0.7)):   # traverses
        z = k * 0.7
        poly(c, [(PEL, PIT + 0.02, z), (PER, PIT + 0.02, z), (PER, PIT + 0.02, z + 0.22), (PEL, PIT + 0.02, z + 0.22)], shade((0.3, 0.28, 0.34), z, 0.9), 0.8)
    for x in RAILS:
        for za, zb in zip(zf[:-1], zf[1:]):
            z = (za + zb) / 2
            poly(c, [(x - 0.04, PIT + 0.17, za), (x + 0.04, PIT + 0.17, za), (x + 0.04, PIT + 0.17, zb), (x - 0.04, PIT + 0.17, zb)], shade((0.55, 0.58, 0.72), z, 1.1, 0.6))
    # bande d'éveil (plots) au bord du quai + ligne
    for xs_, xe_ in ((PEL - 0.45, PEL), (PER, PER + 0.45)):
        for za, zb in zip(zf[:-1], zf[1:]):
            z = (za + zb) / 2
            poly(c, [(xs_, 0, za), (xe_, 0, za), (xe_, 0, zb), (xs_, 0, zb)], shade((0.9, 0.86, 0.66), z, 1.05))
    for xs_, sgn in ((PEL - 0.45, 1), (PER, 1)):
        for k in range(int(ZN / 0.18), int(18 / 0.18)):
            for j in range(3):
                z = k * 0.18 + 0.05
                px, py = P(xs_ + 0.08 + j * 0.14, 0, z); s = F / zc(xs_, z)
                ell(c, px, py, 0.035 * s, 0.014 * s); c.set_source_rgba(0.4, 0.36, 0.25, 0.8); c.fill()
    # dalles du quai (joints discrets)
    for xs_, xe_ in ((XL, PEL - 0.45), (PER + 0.45, XR)):
        x_ = xs_ + 0.6
        while x_ < xe_:
            c.move_to(*P(x_, 0, ZN)); c.line_to(*P(x_, 0, 26)); x_ += 0.9
        z_ = 1.5
        while z_ < 26:
            c.move_to(*P(xs_, 0, z_)); c.line_to(*P(xe_, 0, z_)); z_ += 0.9
        c.set_source_rgba(1, 1, 1, 0.045); c.set_line_width(1.6); c.stroke()
    # ---------- carrelage biseauté (piédroits) : 15 x 7,5 cm, joints sombres, biseau clair en haut/gauche, ombre en bas/droite
    def wall_tiles(xw, z0, z1, kk):
        TH, TWD = 0.075, 0.15
        rows = int(HS / TH)
        r2 = random.Random(int(xw) + 3)
        for row in range(rows):
            y0, y1 = row * TH, (row + 1) * TH
            off = (row % 2) * TWD / 2
            z = z0 - off
            while z < z1:
                za, zb = max(z, z0), min(z + TWD, z1)
                z += TWD
                if zb - za < 0.02:
                    continue
                zm = (za + zb) / 2
                v = r2.uniform(0.96, 1.04)
                col = shade((0.82 * v, 0.86 * v, 0.88 * v), zm, kk, 0.75)
                gy_, gz_ = 0.011, 0.02
                pts = [(xw, y0 + gy_, za + gz_), (xw, y0 + gy_, zb - gz_), (xw, y1 - gy_, zb - gz_), (xw, y1 - gy_, za + gz_)]
                poly(c, pts, col, 1.0, seam=0)
                if zm < 14:
                    a = P(xw, y1 - gy_, za + gz_); b = P(xw, y1 - gy_, zb - gz_); d = P(xw, y0 + gy_, za + gz_); e = P(xw, y0 + gy_, zb - gz_)
                    c.set_line_width(max(0.8, 0.012 * F / zc(xw, zm) * 0.8))
                    c.move_to(*d); c.line_to(*a); c.line_to(*b); c.set_source_rgba(1, 1, 1, 0.38); c.stroke()
                    c.move_to(*d); c.line_to(*e); c.line_to(*b); c.set_source_rgba(0.05, 0.05, 0.15, 0.32); c.stroke()
    # fond de joints sombres (sous les carreaux)
    for xw in (XL, XR):
        for za, zb in zip(zs[:-1], zs[1:]):
            poly(c, [(xw, 0, za), (xw, HS, za), (xw, HS, zb), (xw, 0, zb)], shade((0.18, 0.2, 0.24), (za + zb) / 2, 0.9))
    wall_tiles(XL, 1.0, 17.0, 0.86)
    wall_tiles(XR, 12.0, 36.0, 0.8)
    # plinthe sombre
    for xw in (XL, XR):
        for za, zb in zip(zs[:-1], zs[1:]):
            poly(c, [(xw, 0, za), (xw, 0.16, za), (xw, 0.16, zb), (xw, 0, zb)], shade((0.16, 0.15, 0.2), (za + zb) / 2, 0.9))
    # nervures de la voûte (joints d'anneaux)
    for z in [1.5 + 0.6 * k for k in range(0, 60)]:
        if z > 28:
            break
        pts = [P(x, y, z) for (x, y) in STP[1:-1]]
        c.move_to(*pts[0])
        for q in pts[1:]:
            c.line_to(*q)
        c.set_source_rgba(0.05, 0.05, 0.15, 0.16 * (1 - z / 30)); c.set_line_width(1.4); c.stroke()
    # étalonnage nuit : voûte plus sombre en haut, teinte bleu-violet (les lumières sont dessinées après)
    c.save(); c.set_operator(cairo.OPERATOR_MULTIPLY)
    g = cairo.LinearGradient(0, 0, 0, WH)
    g.add_color_stop_rgb(0.0, 0.42, 0.44, 0.62); g.add_color_stop_rgb(HY / WH * 0.85, 0.78, 0.8, 1.0); g.add_color_stop_rgb(HY / WH, 0.95, 0.95, 1.0); g.add_color_stop_rgb(1.0, 0.78, 0.76, 0.95)
    c.set_source(g); c.paint(); c.restore()
    # joints longitudinaux de la voûte (carreaux)
    fine = station_profile(60)[2:-2]
    for z0_, z1_, al in ((1.0, 10.0, 0.13), (10.0, 20.0, 0.08)):
        for (x, y) in fine[::2]:
            c.move_to(*P(x, y, z0_)); c.line_to(*P(x, y, z1_))
        c.set_source_rgba(0.05, 0.05, 0.15, al); c.set_line_width(1.0); c.stroke()
    # ---------- tubes néon de la voûte
    for zl in LAMPZ:
        for sx in (-1, 1):
            x0_, x1_ = 1.5, 1.95
            for xx in (x0_, x1_):
                pass
            pts3 = []
            for xx, zz in ((x0_, zl), (x1_, zl), (x1_, zl + 2.3), (x0_, zl + 2.3)):
                yy = HS + VB * math.sqrt(max(0, 1 - (xx / VA) ** 2)) - 0.04
                pts3.append((sx * xx, yy, zz))
            poly(c, pts3, (0.96, 0.98, 1.0), 1.0, line=((0.4, 0.45, 0.6), 1.2, 0.8), seam=0)
            xm = sx * 1.72; ym = HS + VB * math.sqrt(1 - (1.72 / VA) ** 2)
            glow3(c, xm, ym - 0.3, zl + 1.15, 4.2, (0.7, 0.85, 1.0), 0.30)
            glow3(c, xm, ym - 1.6, zl + 1.15, 3.0, (0.85, 0.92, 1.0), 0.05)
    # reflets des néons sur les quais et les rails
    for zl in LAMPZ:
        for xm in (-4.3, 4.3):
            px, py = P(xm, 0, zl + 1.2); s = F / zc(xm, zl + 1.2)
            c.save(); c.translate(px, py); c.scale(1, 0.3); glow(c, 0, 0, 1.7 * s, (0.8, 0.88, 1.0), 0.16); c.restore()
        for x in RAILS:
            glow3(c, x, PIT + 0.17, zl + 1.2, 0.6, (0.8, 0.88, 1.0), 0.25)
    # ---------- plaque de nom de station (quai d'en face) + plaque de notre côté, petites flèches
    tp = tex_plaque()
    tex_on_wall(c, tp, (XR, 26.5), (XR, 20.5), 1.25, 2.1)
    tex_on_wall(c, tp, (XR, 35.0), (XR, 31.0), 1.25, 1.85, 0.9)
    # ---------- affiches rétro-éclairées (cadre alu + verre + halo)
    def poster_frame(x, zc_, kind, wm=1.2, hm=1.6, y0=0.55, side=-1):
        za, zb = zc_ - wm / 2, zc_ + wm / 2
        poly(c, [(x, y0 - 0.07, za - 0.07), (x, y0 - 0.07, zb + 0.07), (x, y0 + hm + 0.07, zb + 0.07), (x, y0 + hm + 0.07, za - 0.07)], (0.16, 0.16, 0.2), line=(INK, 2, 0.9), seam=0)
        pz = zc_
        glow3(c, x, y0 + hm / 2, pz, 1.9, (1, 0.85, 0.65), 0.12)
        tex_on_wall(c, tex_poster(kind), (x, za), (x, zb), y0, y0 + hm) if x < 0 else tex_on_wall(c, tex_poster(kind), (x, zb), (x, za), y0, y0 + hm)
        gl = cairo.LinearGradient(*P(x, y0 + hm, za), *P(x, y0, zb))
        gl.add_color_stop_rgba(0, 1, 1, 1, 0.14); gl.add_color_stop_rgba(0.5, 1, 1, 1, 0.0); gl.add_color_stop_rgba(1, 1, 1, 1, 0.05)
        c.set_source(gl)
        c.move_to(*P(x, y0 + hm, za)); c.line_to(*P(x, y0 + hm, zb)); c.line_to(*P(x, y0, zb)); c.line_to(*P(x, y0, za)); c.close_path(); c.fill()
    for zc_, kind in ((3.3, 2), (5.9, 0), (11.6, 1), (14.2, 3)):                   # notre mur
        poster_frame(XL + 0.02, zc_, kind)
    for zc_, kind in ((14.0, 3), (17.2, 4), (29.0, 0)):                  # mur d'en face
        poster_frame(XR - 0.02, zc_, kind)
    for zc_, col_ in ((3.3, (1, 0.55, 0.25)), (5.9, (0.9, 0.35, 0.8)), (11.6, (0.3, 0.8, 0.8)), (14.2, (0.9, 0.3, 0.4))):
        px, py = P(XL + 0.9, 0, zc_); s_ = F / zc(XL + 0.9, zc_)
        c.save(); c.translate(px, py); c.scale(1, 0.3); glow(c, 0, 0, 1.8 * s_, col_, 0.16); c.restore()
    # ---------- panneau voyageurs suspendu (perpendiculaire au quai, face à la caméra)
    bx = -2.45                                     # au-dessus du bord du quai (hors du cadre M, entier dans W, L et F)
    for sx_ in (-0.5, 0.5):
        xr_ = bx + sx_ * 1.0
        seg(c, (xr_, 3.7, 13.0), (xr_, HS + VB * math.sqrt(1 - (xr_ / VA) ** 2) - 0.03, 13.0), (0.15, 0.15, 0.2), 4)
    poly(c, [(bx - 1.2, 3.0, 13.0), (bx + 1.2, 3.0, 13.0), (bx + 1.2, 3.75, 13.0), (bx - 1.2, 3.75, 13.0)], (0.08, 0.08, 0.1), line=(INK, 3, 1), seam=0)
    tex_on_wall(c, tex_board(), (bx - 1.13, 13.0), (bx + 1.13, 13.0), 3.06, 3.69)
    glow3(c, bx, 3.4, 13.0, 1.8, (1, 0.7, 0.2), 0.12)
    # ---------- bancs coque (3 sièges par groupe) contre notre mur
    def bench(bz0, n=3):
        poly(c, [(XL + 0.01, 0, bz0), (XL + 0.01, 0.52, bz0), (XL + 0.01, 0.52, bz0 + n * 1.28), (XL + 0.01, 0, bz0 + n * 1.28)], (0.02, 0.02, 0.06), 0.62, seam=0)
        for z in (bz0 + 0.3, bz0 + 1.21 + 0.64, bz0 + n * 1.28 - 0.3):      # v9 : pieds dessinés AVANT la coque, du dessous de l'assise au sol, avec ombre
            wpx = 0.06 * F / zc(XL + 0.5, z)
            fx_, fy_ = P(XL + 0.5, 0.0, z)
            c.save(); c.translate(fx_, fy_); c.scale(1, 0.3); circle(c, 0, 0, wpx * 2.2); c.set_source_rgba(0, 0, 0, 0.35); c.fill(); c.restore()
            seg(c, (XL + 0.5, 0.0, z), (XL + 0.5, 0.47, z), (0.05, 0.05, 0.08), wpx + 3)
            seg(c, (XL + 0.5, 0.0, z), (XL + 0.5, 0.47, z), (0.24, 0.24, 0.3), wpx)
        seg(c, (XL + 0.5, 0.12, bz0 + 0.3), (XL + 0.5, 0.12, bz0 + n * 1.28 - 0.3), (0.24, 0.24, 0.3), 0.05 * F / zc(XL + 0.5, bz0 + 2))
        for k in range(n):
            z0, z1 = bz0 + k * 1.28, bz0 + k * 1.28 + 1.14
            poly(c, [(XL + 0.03, 0.5, z0), (XL + 0.03, 0.5, z1), (XL + 0.03, 1.1, z1), (XL + 0.03, 1.1, z0)], shade((0.1, 0.4, 0.4), z0, 1.1, 0.4), line=(INK, 2, 1), seam=0)           # dossier
            poly(c, [(XL + 0.03, 0.5, z0), (XL + 0.03, 0.5, z1), (XL + 0.62, 0.46, z1), (XL + 0.62, 0.46, z0)], shade((0.16, 0.5, 0.48), z0, 1.15, 0.4), line=(INK, 2, 1), seam=0)       # assise
            poly(c, [(XL + 0.62, 0.46, z0), (XL + 0.62, 0.46, z1), (XL + 0.62, 0.34, z1), (XL + 0.62, 0.34, z0)], shade((0.08, 0.3, 0.3), z0, 1.0, 0.4), line=(INK, 2, 1), seam=0)       # tranche
    bench(3.7)
    bench(10.2)
    # ---------- panneau « sol glissant » + poubelle
    tex_on_wall(c, tex_sign_glissant(), (-3.35, 6.6), (-3.35 + 0.18, 6.6 + 0.0), 0.0, 0.62) if False else None
    # poubelle à sac transparent contre le mur
    # (la poubelle est maintenant un accessoire dessiné avec les persos : voir draw_bin)
    # voile atmosphérique : brume lointaine violette
    g = cairo.LinearGradient(*P(-1, 2, 12), *P(-1, 2, 36))
    return BG


BG = build_world()


def blurred(src, k):
    small = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(src.get_width() / k), int(src.get_height() / k))
    cc = cairo.Context(small); cc.scale(1 / k, 1 / k); cc.set_source_surface(src, 0, 0); cc.get_source().set_filter(cairo.FILTER_GOOD); cc.paint()
    return small


BG_B = blurred(BG, 5)

# ------------------------------------------------------------------ rame
T_CYCLE = 26.0
ZSTOP = 5.0                    # v15 : la rame s'arrête en tête de quai (près de nous) : ses portes se voient moins en fuite


def train_front(t):
    """z du nez de la rame : arrive du tunnel en freinant, s'arrête, repart."""
    u = t % T_CYCLE
    if u < 11:
        return 150 - (150 - ZSTOP) * (1 - (1 - u / 11) ** 2.2)
    if u < 19:
        return ZSTOP
    return ZSTOP + 0.9 * (u - 19) ** 2


def draw_train(c, t, zf):
    if zf > 150 or zf < -1:
        return
    LT = 52.0
    x0 = TRAIN_X0
    zend = zf + LT
    # ----- face latérale (vue depuis le quai)
    zs_ = zs_list(max(zf, ZN), min(zend, 150), 1.03)
    for za, zb in zip(zs_[:-1], zs_[1:]):
        zm = (za + zb) / 2
        rel = (zm - zf) % 16.0
        door = (rel > 1.6 and rel < 3.0) or (rel > 6.6 and rel < 8.0) or (rel > 11.4 and rel < 12.8)
        inside = max(0.0, 1 - max(0, zm - ZE) / 12.0)           # la rame est encore dans le tunnel
        fg = lambda col, k=1.0: mix(tuple(min(1, v * k * (0.55 + 0.45 * inside)) for v in col), FOG, min(0.7, 1 - math.exp(-(zm - 1) / 55.0)))
        body = (0.16, 0.43, 0.4)
        poly(c, [(x0, 0.55, za), (x0, 3.4, za), (x0, 3.4, zb), (x0, 0.55, zb)], fg(body))
        poly(c, [(x0, 0.55, za), (x0, 0.95, za), (x0, 0.95, zb), (x0, 0.55, zb)], fg((0.07, 0.1, 0.12)))                       # jupe
        poly(c, [(x0, 2.62, za), (x0, 2.9, za), (x0, 2.9, zb), (x0, 2.62, zb)], fg((0.82, 0.86, 0.86)))                          # bandeau clair
        if door:                                                  # v14 : vantaux de porte (vitre haute seulement) : l'ouverture se voit
            poly(c, [(x0, 0.7, za), (x0, 2.62, za), (x0, 2.62, zb), (x0, 0.7, zb)], fg((0.22, 0.52, 0.48)))
        y0, y1 = (1.5, 2.45) if door else (1.35, 2.5)
        glass = (0.75, 0.62, 0.4) if door else (0.95, 0.8, 0.5)
        poly(c, [(x0, y0 + 0.2 * (0 if door else 0), za), (x0, y1, za), (x0, y1, zb), (x0, y0, zb)], fg(glass, 1.0))
        if not door and int(zm * 3) % 7 == 0:        # montants de fenêtre
            poly(c, [(x0, y0, za), (x0, y1, za), (x0, y1, zb), (x0, y0, zb)], fg((0.12, 0.2, 0.2)))
        if door and abs(rel - 2.3) < 0.08 or abs(rel - 7.3) < 0.08 or abs(rel - 12.1) < 0.08:
            poly(c, [(x0, 0.7, za), (x0, 2.62, za), (x0, 2.62, zb), (x0, 0.7, zb)], fg((0.1, 0.18, 0.18)))                      # joint des portes
    # ----- sièges aperçus dans les vitres (dossiers sombres) + barre
    for k in range(int(max(zf, 0) / 1.5), int((min(zend, 60)) / 1.5)):
        z = k * 1.5 + 0.2
        if z < zf + 0.6 or z > ZE + 30:
            continue
        if ((z - zf) % 16.0 > 1.4 and (z - zf) % 16.0 < 3.2) or ((z - zf) % 16.0 > 6.4 and (z - zf) % 16.0 < 8.2) or ((z - zf) % 16.0 > 11.2 and (z - zf) % 16.0 < 13.0):
            continue
        poly(c, [(x0 - 0.01, 1.45, z), (x0 - 0.01, 1.8, z), (x0 - 0.01, 1.8, z + 0.55), (x0 - 0.01, 1.45, z + 0.55)], mix((0.55, 0.3, 0.2), FOG, 0.3), 0.9, seam=0)
    # ----- v14 : les portes s'ouvrent quand la rame est à quai (intérieur éclairé, lumière qui se répand sur le quai)
    ou = t % T_CYCLE
    dk = ease((ou - 12.0) / 0.8) * (1 - ease((ou - 17.8) / 0.8))
    if dk > 0.01:
        for base in range(0, 52, 16):
            for dc in (2.3, 7.3, 12.1):
                zc_ = zf + base + dc
                if zc_ < ZN + 0.3 or zc_ > ZE + 12 or zc_ > zend - 1:
                    continue
                fo = min(0.7, 1 - math.exp(-(zc_ - 1) / 55.0)); w = 0.72 * dk; vis = 1 - fo
                ink = (INK, max(1.2, 0.012 * F / zc(x0, zc_)), 0.9)
                # v15 : lumière qui sort du passage et se pose sur le quai (grande nappe, lisible même quand la rame est vue en fuite)
                c.save(); c.set_operator(cairo.OPERATOR_ADD)
                fl = [P(x0, 0.0, zc_ - w), P(x0, 0.0, zc_ + w), P(x0 - 1.9, 0.0, zc_ + w * 1.9), P(x0 - 1.9, 0.0, zc_ - w * 1.3)]
                g = cairo.LinearGradient(*P(x0, 0.0, zc_), *P(x0 - 1.9, 0.0, zc_))
                g.add_color_stop_rgba(0, 1.0, 0.88, 0.62, 0.55 * dk * vis); g.add_color_stop_rgba(1, 1.0, 0.88, 0.62, 0.0)
                c.move_to(*fl[0]); [c.line_to(*q) for q in fl[1:]]; c.close_path(); c.set_source(g); c.fill()
                c.restore()
                # passage : intérieur éclairé (fond chaud, plancher, barre, siège et vitre du côté opposé)
                poly(c, [(x0, 0.72, zc_ - w), (x0, 2.58, zc_ - w), (x0, 2.58, zc_ + w), (x0, 0.72, zc_ + w)], mix((0.93, 0.55, 0.26), FOG, fo * 0.4), seam=0)   # v16 : intérieur chaud (ambre)
                poly(c, [(x0, 1.5, zc_ - w * 0.7), (x0, 2.3, zc_ - w * 0.7), (x0, 2.3, zc_ + w * 0.5), (x0, 1.5, zc_ + w * 0.5)], mix((0.25, 0.3, 0.42), FOG, fo), seam=0)   # vitre d'en face (tunnel sombre)
                poly(c, [(x0, 0.72, zc_ - w), (x0, 0.95, zc_ - w), (x0, 0.95, zc_ + w), (x0, 0.72, zc_ + w)], mix((0.45, 0.4, 0.36), FOG, fo), seam=0)   # plancher
                poly(c, [(x0, 0.95, zc_ - w * 0.95), (x0, 1.42, zc_ - w * 0.95), (x0, 1.42, zc_ - w * 0.35), (x0, 0.95, zc_ - w * 0.35)], mix((0.62, 0.3, 0.16), FOG, fo), seam=0)   # v16 : strapontin d'en face
                poly(c, [(x0, 2.44, zc_ - w), (x0, 2.58, zc_ - w), (x0, 2.58, zc_ + w), (x0, 2.44, zc_ + w)], mix((1.0, 0.97, 0.85), FOG, fo * 0.4), seam=0)   # v16 : rampe lumineuse du plafond
                seg(c, (x0, 0.95, zc_ + 0.1 * w), (x0, 2.55, zc_ + 0.1 * w), mix((0.82, 0.82, 0.86), FOG, fo), max(1.5, 0.05 * F / zc(x0, zc_)))  # barre
                c.save(); c.set_operator(cairo.OPERATOR_ADD); glow3(c, x0 - 0.05, 1.7, zc_, 0.8 + 0.3 * dk, (1, 0.75, 0.45), 0.18 * dk * vis); c.restore()
                # deux vantaux écartés : ils glissent sur la caisse, chacun avec sa vitre et son liseré
                for sg in (-1, 1):
                    za_, zb_ = (zc_ - 0.7 - w, zc_ - w) if sg < 0 else (zc_ + w, zc_ + 0.7 + w)
                    poly(c, [(x0 - 0.02, 0.72, za_), (x0 - 0.02, 2.62, za_), (x0 - 0.02, 2.62, zb_), (x0 - 0.02, 0.72, zb_)], mix((0.3, 0.62, 0.57), FOG, fo), line=ink)
                    m_ = 0.09
                    poly(c, [(x0 - 0.025, 1.55, za_ + m_), (x0 - 0.025, 2.45, za_ + m_), (x0 - 0.025, 2.45, zb_ - m_), (x0 - 0.025, 1.55, zb_ - m_)], mix((0.85, 0.75, 0.55), FOG, fo), line=ink)
                    ze_ = zc_ + sg * w                                  # chant du vantail (bord qui s'écarte), bien sombre
                    poly(c, [(x0 - 0.02, 0.72, ze_ - 0.03), (x0 - 0.02, 2.62, ze_ - 0.03), (x0 - 0.02, 2.62, ze_ + 0.03), (x0 - 0.02, 0.72, ze_ + 0.03)], (0.05, 0.08, 0.08))
                if False:                                                 # v16 : pictogramme du voyageur retiré (style différent des persos)     # silhouette d'un voyageur à contre-jour dans la porte la plus proche
                    bx, by = P(x0 - 0.12, 0.72, zc_); ss = F / zc(x0 - 0.12, zc_) / 365.0
                    a_ = min(1.0, (dk - 0.3) / 0.4)
                    c.save(); c.translate(bx, by); c.scale(ss, ss)
                    c.scale(0.6, 0.6)                                   # v15 : à l'échelle de la porte (1,75 m)
                    c.move_to(-38, 0); c.line_to(-30, -150); c.line_to(-4, -255); c.line_to(4, -255); c.line_to(26, -150); c.line_to(44, -4); c.line_to(20, 0)   # jambes en marche
                    c.line_to(8, -140); c.line_to(0, -200); c.line_to(-10, -140); c.line_to(-16, 0); c.close_path()
                    c.move_to(-44, -250); c.curve_to(-58, -330, -60, -430, -46, -470); c.curve_to(-26, -496, 26, -496, 46, -470)
                    c.curve_to(64, -430, 70, -330, 76, -270); c.line_to(60, -264); c.curve_to(52, -320, 48, -360, 44, -380); c.line_to(42, -250); c.close_path()   # buste, bras qui se balance
                    c.move_to(-16, -486); c.line_to(16, -486); c.line_to(14, -508); c.line_to(-14, -508); c.close_path()
                    circle(c, 2, -548, 42)
                    c.set_source_rgba(0.04, 0.03, 0.06, 0.92 * a_); c.fill_preserve(); c.set_source_rgba(1, 0.82, 0.55, 0.6 * a_); c.set_line_width(4); c.stroke()
                    c.restore()
    # ----- nez de la rame
    z = zf
    xa, xb = TRAIN_X0, TRAIN_X1
    inside = max(0.0, 1 - max(0, zf - ZE) / 12.0)
    fk = 0.55 + 0.45 * inside
    def F3(pts, col, **kw):
        poly(c, [(p[0], p[1], z) for p in pts], tuple(min(1, v * fk) for v in col), **kw)
    F3([(xa, 0.55), (xb, 0.55), (xb, 3.4), (xa, 3.4)], (0.14, 0.38, 0.36), line=(INK, 3, 1), seam=0)
    F3([(xa + 0.1, 1.55), (xb - 0.1, 1.55), (xb - 0.2, 3.05), (xa + 0.2, 3.05)], (0.05, 0.07, 0.11), line=(INK, 2.5, 1), seam=0)               # pare-brise
    F3([(xa + 0.1, 1.55), (xb - 0.1, 1.55), (xb - 0.1, 1.7), (xa + 0.1, 1.7)], (0.1, 0.14, 0.2), seam=0)
    F3([(xa, 0.55), (xb, 0.55), (xb, 0.95), (xa, 0.95)], (0.06, 0.08, 0.1), seam=0)                                                         # pare-chocs
    F3([(xa + 0.25, 3.12), (xb - 0.25, 3.12), (xb - 0.25, 3.32), (xa + 0.25, 3.32)], (0.05, 0.05, 0.06), line=(INK, 1.5, 1), seam=0)        # girouette
    px, py = P((xa + xb) / 2, 3.22, z); s = F / zc((xa + xb) / 2, z)
    font(c, max(6, 0.15 * s)); e = c.text_extents(TERMINUS)
    c.set_source_rgba(1, 0.68, 0.15, 0.95); c.move_to(px - e.x_advance / 2, py + 0.05 * s); c.show_text(TERMINUS)
    for hx in (xa + 0.35, xb - 0.35):                 # phares
        glow3(c, hx, 1.0, z, 1.5, (1, 0.95, 0.8), 0.45)
        glow3(c, hx, 1.0, z, 0.55, (1, 1, 1), 0.9)
        px, py = P(hx, 1.0, z); circle(c, px, py, 0.13 * s); c.set_source_rgb(1, 1, 0.95); c.fill()
    for hx in (xa + 0.25, xb - 0.25):                 # feux rouges / blancs hauts
        px, py = P(hx, 1.4, z); circle(c, px, py, 0.035 * s); c.set_source_rgb(0.75, 0.78, 0.8); c.fill()     # v18 : feux de position blancs discrets (le point rouge collait à l'oreille de l'homme de dos)
    # halo du tunnel et lumière sur la voie : projetés sur les murs
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    for xx, yy, rad, a in ((-1.0, 1.4, 4.0, 0.10), (-1.0, -0.8, 4.5, 0.16), (-3.5, 2.5, 6.0, 0.06)):
        glow3(c, xx, yy, max(z - 2, 1.0), rad, (1, 0.93, 0.8), a * (0.5 + 0.5 * min(1, (ZE + 40 - z) / 50)) if z > 13 else a)
    c.restore()


# ------------------------------------------------------------------ persos : copies locales (persos.py n'est pas modifié)
from persos import (pose, chain, ik, seg_path, torso_path, union, folds, rim, headwear, hair_back, hair_front, face, face_details,
                    draw_hand, sneaker, sneaker_side, ACCENTS, _ball, _cig, vape_cloud, person_profile, rrect, head_path, piece, ell, circle, glow, lit, head_profile_path)
_cig_orig = _cig


def _cig(c, a, b, t, leaf=False):
    """v18 : braise plus vive (lisible dans les plans larges) ; enveloppe locale, persos.py intact."""
    _cig_orig(c, a, b, t, leaf)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    pulse = 0.75 + 0.25 * math.sin(t * 2.3 + a[0] * 0.05)
    glow(c, b[0], b[1], 46, (1, 0.42, 0.08), 0.55 * pulse); glow(c, b[0], b[1], 12, (1, 0.85, 0.5), 0.9 * pulse)
    c.restore()


PS._cig = _cig
draw_hand = lambda *a, **k: draw_hand_m(*a, **k)               # 9 déc. : plus de moufle persos.draw_hand (persos.py intact, remplacé ici)
PS.draw_hand = draw_hand
RIM_K = 1.0                     # liseré moins fort qu'avant (1,3) : plus d'écart brutal entre haut du bras et avant-bras


def forearm_m(c, fore, uppers, sleeve, xs_rim):
    """Avant-bras devant le buste : rempli de la couleur de la manche, contour SAUF là où il recouvre le haut du bras
    (plus de cercle dessiné au coude), puis le même liseré que la silhouette (lumière continue du haut du bras à la main)."""
    fp = lambda: seg_path(c, *fore)
    up = [u for u in uppers if math.hypot(u[1][0] - fore[0][0], u[1][1] - fore[0][1]) < 1][:1]
    fp(); c.set_source_rgb(*sleeve); c.fill()
    c.save()
    if up:
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.rectangle(-900, -1200, 1800, 2400); seg_path(c, *up[0]); c.clip(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
    fp(); c.set_source_rgb(*INK); c.set_line_width(3.5); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    c.restore()
    rim(c, fp, xs_rim[0], xs_rim[1], RIM_K, 0.12)
    c.save(); fp(); c.clip()                                  # léger ombrage du dessous (comme le buste), sans saut de teinte
    g = cairo.LinearGradient(0, fore[0][1], 0, fore[1][1] + 30); g.add_color_stop_rgba(0, 0, 0, 0, 0.0); g.add_color_stop_rgba(1, 0, 0, 0, 0.12)
    c.set_source(g); c.paint(); c.restore()


def person_m(c, p, t, shade=1.0, legs=True):
    """Copie locale de persos.person (métro) : avant-bras devant le buste sans anneau au coude, même liseré que le haut du bras."""
    """Personnage debout de face (ou de dos si p['back']). (p['x'], p['y']) = pieds, p['s'] = échelle."""
    q = pose(p, t)
    if p.get("back"):                                        # v9 : de dos, bras le long du corps, coudes écartés, mains visibles (plus de moignons)
        q["arms"] = {-1: ("pend", None), 1: ("pend", None)}
        q["lean"] = q.get("lean", 0.0) + 0.03 * math.sin(t * 0.7)                    # v14 : il change d'appui en attendant           # v13 : bras le long du corps, mains visibles (plus de moignons aux coudes) ; v11 : mains dans les poches (plus de figurine bras écartés)
    if p.get("arm_l"):                                       # bras gauche imposé (ex. main posée sur l'assise, coude dehors)
        q["arms"][-1] = p["arm_l"](t) if callable(p["arm_l"]) else p["arm_l"]
    s = p.get("s", 1.0)
    c.save(); c.translate(p.get("x", 0), p.get("y", 0)); c.scale(s, s)
    if p.get("view") == "profil":
        c.restore()
        return person_profile_m(c, p, t, shade)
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
    elbows = {}
    for sx in (-1, 1):
        mode, tg = q["arms"][sx]
        if mode == "poche":
            el, hd = (sx * (114 + bulk), -350), (sx * 62, -300)
        elif mode == "croise":
            el, hd = (sx * (112 + bulk), -352), (-sx * 64, -372 + sx * 14)
        elif mode == "accoudoir":
            el, hd = (sx * (122 + bulk), -352), (sx * 150, -296)
        elif mode == "pend":
            el, hd = (sx * (124 + bulk), -348), (sx * (116 + bulk), -252)
        else:
            el, hd = ik(SH[sx], tg, L1, L2, side=sx)
            if el[1] < SH[sx][1] + 70:                     # coude trop haut (aile) : on le pose dehors et bas, l'avant-bras remonte
                el = (sx * (122 + bulk), -362)
        elbows[sx] = el
        upper = (SH[sx], el, sw[0], sw[1])
        fore = (el, hd, sw[1], sw[2])
        uppers.append(upper)
        inside = abs(hd[0]) < 98 + bulk and hd[1] > -480
        if mode in ("poche", "croise") or inside:
            front_fore.append((sx, mode, fore, hd))
        else:
            outer_segs.append(fore)
            front_fore.append((sx, mode, None, hd))
    # v9 : plus aucune capuche rabattue (interdite) : col simple seulement
    piece(c, lambda: rrect(c, -23, -540, 46, 70, 14), lit(skin, 0.86), lw=3, shadow=False)          # cou
    ell(c, 0, -524, 24, 9); c.set_source_rgba(0, 0, 0, 0.3); c.fill()
    tp = lambda: torso_path(c, bulk)
    c.save(); c.translate(5, 6); tp(); c.set_source_rgba(0, 0, 0, 0.3); c.fill(); c.restore()
    segs_all = uppers + outer_segs
    arms_path = lambda: [seg_path(c, *sg) for sg in segs_all]
    union(c, [tp, arms_path], fit)                            # un seul contour : buste + bras
    c.save(); tp(); c.clip()
    hi = lit(fit, 1.0, 0.25)
    if back:                                                 # dos de veste : pas de fermeture ni de poitrine, juste l'empiècement et des plis
        c.move_to(-128 - bulk * 0.5, -420); c.curve_to(-60, -404, 60, -404, 128 + bulk * 0.5, -420)
        c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(3); c.stroke()
        c.move_to(-120, -416); c.curve_to(-60, -400, 60, -400, 120, -416); c.set_source_rgba(*hi, 0.22); c.set_line_width(3); c.stroke()
        folds(c, [((-70, -380), (-58, -330), (-66, -290)), ((66, -384), (56, -334), (64, -292))], hi, 0.22, 3)
        if outfit == "doudoune":
            for yy in range(-372, -262, 40):
                c.move_to(-140, yy + 8); c.curve_to(-60, yy + 20, 60, yy + 20, 140, yy + 8); c.set_source_rgba(0, 0, 0, 0.4); c.set_line_width(4); c.stroke()
    elif outfit == "doudoune":                                 # matelassage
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
    c.save()                                                 # ombrage doux des flancs, sur buste ET manches d'un coup (plus de bande à bord droit)
    c.set_fill_rule(cairo.FILL_RULE_WINDING); tp(); arms_path(); c.clip()
    g = cairo.LinearGradient(-200 - bulk, 0, 200 + bulk, 0)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.26); g.add_color_stop_rgba(0.38, 0, 0, 0, 0); g.add_color_stop_rgba(0.66, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.2)
    c.set_source(g); c.paint()
    c.restore()
    for i_, sg in enumerate(segs_all):                     # contour des manches SANS les cercles internes au coude (anneau)
        c.save(); c.rectangle(-600, -418, 1200, 900); c.clip()
        for j_, og in enumerate(segs_all):
            if j_ != i_ and (math.hypot(og[0][0] - sg[1][0], og[0][1] - sg[1][1]) < 1 or math.hypot(og[1][0] - sg[0][0], og[1][1] - sg[0][1]) < 1):
                c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.rectangle(-900, -1200, 1800, 2400); seg_path(c, *og); c.clip(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
        seg_path(c, *sg); c.set_source_rgba(*INK, 0.8); c.set_line_width(3); c.stroke(); c.restore()
    xs = [x for sg in segs_all + [f[2] for f in front_fore if f[2]] for x in (sg[0][0], sg[1][0])] + [-110 - bulk, 110 + bulk]
    xs_rim = (min(xs) - 25, max(xs) + 25)
    rim(c, lambda: (tp(), arms_path()), xs_rim[0], xs_rim[1], RIM_K, 0.12)       # liseré sur toute la silhouette (même dégradé que les avant-bras)
    if back:
        if outfit != "doudoune":
            piece(c, lambda: (c.move_to(-46, -486), c.curve_to(-20, -474, 20, -474, 46, -486), c.line_to(44, -470), c.curve_to(20, -460, -20, -460, -44, -470), c.close_path()), lit(fit, 1.05), lw=3, shadow=False)   # col rond (v9, plus de capuche)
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
            forearm_m(c, fore, uppers, sleeve, xs_rim)
        if mode == "poche":
            if outfit == "sweat":
                continue
            # main dans la poche : la manche rentre dans une poche passepoilée bien visible (plus de rond noir)
            px_, py_ = hd[0] + sx * 6, hd[1] + 4
            c.move_to(px_ - sx * 30, py_ - 30); c.line_to(px_ + sx * 14, py_ + 28)
            c.set_source_rgba(0, 0, 0, 0.55); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
            c.move_to(px_ - sx * 24, py_ - 34); c.line_to(px_ + sx * 20, py_ + 22)
            c.set_source_rgba(*lit(fit, 1.0, 0.22), 0.7); c.set_line_width(3); c.stroke()
            c.set_line_cap(cairo.LINE_CAP_BUTT)
            continue
        if mode == "croise":
            continue
        a_f = math.atan2(hd[1] - elbows[sx][1], hd[0] - elbows[sx][0])
        if back and mode == "pend":                              # 9 déc. : main détendue de mains.py (vue de dos, pouce côté corps), dans l'axe de l'avant-bras
            MN.main_relax(c, (hd[0] - 4 * math.cos(a_f), hd[1] - 4 * math.sin(a_f)), a_f, HAND_SZ, skin, mirror=(sx < 0), curl=0.35)
        else:
            draw_hand(c, hd[0], hd[1], skin, sx, ang=a_f)
        hands[sx] = hd
    if outfit == "sweat" and not back and any(m == "poche" for (_, m, _, _) in front_fore):
        piece(c, pocket, lit(fit, 0.95), lw=2.6, shadow=False)
        for sx in (-1, 1):
            c.move_to(sx * 58, -338); c.curve_to(sx * 70, -314, sx * 80, -292, sx * 86, -270); c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(7); c.stroke()
    if any(m == "croise" for (_, m, _, _) in front_fore):     # bras croisés : manches qui se chevauchent
        for sx in (-1, 1):
            chain(c, [((sx * 116, -352), (-sx * 64, -372 + sx * 14), sw[1], sw[2])], lit(fit, 1.1 if sx > 0 else 1.0))
    if outfit != "doudoune":
        piece(c, lambda: rrect(c, -100, -286, 200, 28, 10), lit(fit, 1.08, 0.02), lw=2.6, shadow=False)     # bas de veste (plus de bande noire)
    if p.get("apron"):
        piece(c, lambda: (c.move_to(-62, -440), c.line_to(62, -440), c.line_to(80, -150), c.line_to(-80, -150), c.close_path()), (0.95, 0.95, 0.93), lw=3, shadow=False)
    # accessoires tenus
    pr = q["prop"]
    if pr == "tel" and len(hands) == 2:                      # on voit le DOS du téléphone, l'écran est tourné vers lui
        h = ((hands[-1][0] + hands[1][0]) / 2, (hands[-1][1] + hands[1][1]) / 2 - 14)
        c.save(); c.set_operator(cairo.OPERATOR_ADD)
        glow(c, h[0], h[1] - 60, 110, (0.5, 0.62, 1.0), 0.24); glow(c, 0, -540, 110, (0.5, 0.6, 1.0), 0.1)    # lueur de l'écran qui remonte sur son visage
        c.restore()
        piece(c, lambda: rrect(c, h[0] - 24, h[1] - 50, 48, 84, 9), (0.1, 0.1, 0.12), lw=3, shadow=False)
        piece(c, lambda: rrect(c, h[0] - 18, h[1] - 44, 20, 24, 6), (0.17, 0.17, 0.2), lw=2, shadow=False)          # bloc photo
        for (lx, ly) in ((-12, -37), (-12, -27), (-3, -32)):
            circle(c, h[0] + lx, h[1] + ly, 3.4); c.set_source_rgb(0.03, 0.03, 0.05); c.fill()
        c.save(); c.set_operator(cairo.OPERATOR_ADD)
        rrect(c, h[0] - 25, h[1] - 51, 50, 86, 10); c.set_source_rgba(0.55, 0.62, 1, 0.5); c.set_line_width(3); c.stroke(); c.restore()
        for sx in (-1, 1):
            draw_hand(c, h[0] + sx * 20, h[1] + 22, skin, sx, 21)                                 # mains SOUS le téléphone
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
        c.move_to(hx - 2 * R, hy - 2 * R); c.line_to(hx + 2 * R, hy - 2 * R); c.line_to(hx + 2 * R, hy + R * 0.72)             # v18 : cheveux courts sur toute la nuque ; v14 : cheveux ras qui s'arrêtent à la nuque (plus de tête-masque)
        c.curve_to(hx + R * 0.5, hy + R * 1.1, hx - R * 0.5, hy + R * 1.1, hx - 2 * R, hy + R * 0.72); c.close_path()
        c.set_source_rgba(*p["hc"], 1.0); c.fill()
        for k_ in range(-6, 7):                                # v15 : cheveux ras en hachures (plus d'aplat noir), nuque de peau en dessous
            x_ = hx + k_ * R * 0.13
            c.move_to(x_, hy + R * 0.6); c.line_to(x_ + 2, hy + R * (0.78 + 0.18 * (1 - abs(k_) / 6.0)))     # v18 : bord de la coupe en bas de la nuque
        c.set_source_rgba(*p["hc"], 0.55); c.set_line_width(3); c.stroke()
        c.arc(hx - R * 0.3, hy - R * 0.45, R * 0.5, 0, 2 * math.pi); c.set_source_rgba(*lit(p["hc"], 1.0, 0.2), 0.25); c.fill()   # reflet doux, sans rayures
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
        draw_hand(c, ph_[0] + 4, ph_[1] + 14, skin, -1)                                         # 10 déc. : plus de doigts en ellipses sur le dos du tél
    if ball and not ball[2]:
        _ball(c, ball[0], ball[1], t)
    c.restore(); c.restore()
    if q["prop"] in ("vape", "clope") and p["role"] in ("vaper", "balcon"):
        vape_cloud(c, p.get("x", 0) + 10 * s, p.get("y", 0) - 535 * s, t, p["seed"], s)

PS.person = person_m                                     # seated() de persos utilise aussi la copie locale


# ------------------------------------------------------------------ v10 : copies locales (baskets, profil debout, assis de profil)
def sneaker_m(c, x, y, sx, col):
    """Basket de face SANS virgule ni barre oblique (logo interdit) : empeigne, semelle, une couture droite le long de la semelle."""
    piece(c, lambda: (c.move_to(x - sx * 30, y - 22), c.curve_to(x - sx * 10, y - 34, x + sx * 30, y - 26, x + sx * 46, y - 6), c.line_to(x + sx * 46, y + 8),
                      c.line_to(x - sx * 40, y + 8), c.curve_to(x - sx * 44, y - 4, x - sx * 40, y - 18, x - sx * 30, y - 22), c.close_path()), col, lw=3, shadow=False)
    c.rectangle(min(x - sx * 40, x + sx * 46), y + 1, 86, 8); c.set_source_rgb(*((0.07, 0.07, 0.08) if sum(col) < 1.5 else (0.82, 0.82, 0.84))); c.fill()   # v16 : semelle noire (tout en noir)
    c.move_to(x - sx * 36, y - 3); c.line_to(x + sx * 42, y - 3); c.set_source_rgba(0, 0, 0, 0.22); c.set_line_width(2); c.stroke()


def sneaker_side_m(c, x, y, col, ink=INK, k=0.8):
    """Basket de profil (pointe vers +x), plus petite (k) et SANS virgule : semelle + couture droite. (x, y) = sous la cheville."""
    c.save(); c.translate(x, y); c.scale(k, k * 0.86)
    piece(c, lambda: (c.move_to(-44, -6), c.curve_to(-46, -34, -22, -44, 0, -40), c.curve_to(26, -32, 62, -24, 78, -8),
                      c.line_to(80, 10), c.line_to(-44, 10), c.close_path()), col, lw=3.4, shadow=False)
    c.rectangle(-44, 1, 124, 9); c.set_source_rgb(*((0.07, 0.07, 0.08) if sum(col) < 1.5 else (0.8, 0.8, 0.82))); c.fill()   # v16 : semelle noire
    c.move_to(-40, -3); c.line_to(76, -3); c.set_source_rgba(0, 0, 0, 0.22); c.set_line_width(2.4); c.stroke()
    c.restore()


sneaker = sneaker_m                                      # person_m (de face / de dos) : plus aucune virgule
PS.sneaker, PS.sneaker_side = sneaker_m, sneaker_side_m


def cig_m(c, a, b, t, smoke=True):
    """v11 : cigarette plus lisible (plus épaisse, braise et filet de fumée nets)."""
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); L_ = 46                       # v14 : cigarette à l'échelle de la main (plus fine, plus courte)
    c.save(); c.translate(*a); c.rotate(ang)
    piece(c, lambda: rrect(c, 0, -5, L_, 10, 3), (0.98, 0.97, 0.94), lw=2.0, shadow=False)
    c.rectangle(0, -4, 13, 8); c.set_source_rgb(0.86, 0.58, 0.3); c.fill()
    c.rectangle(L_ - 6, -4, 6, 8); c.set_source_rgb(1, 0.42, 0.1); c.fill()
    c.restore()
    e = (a[0] + L_ * math.cos(ang), a[1] + L_ * math.sin(ang))
    c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, e[0], e[1], 18, (1, 0.45, 0.1), 0.85); c.restore()
    if not smoke:
        return
    c.move_to(*e)
    for k in range(1, 18):
        c.line_to(e[0] + 12 * math.sin(t * 2.0 + k * 0.5) * (k / 17) ** 0.8, e[1] - k * 14)
    c.set_source_rgba(0.92, 0.92, 0.97, 0.5); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke(); c.set_line_cap(cairo.LINE_CAP_BUTT)


# 10 déc. : anciennes mains à doigts en capsules (_caps, hand_cig_m, hand_flat_m, hand_relax_m) supprimées (charte de Noë)


# ------------------------------------------------------------------ 9 déc. : mains refaites avec la bibliothèque commune mains.py
import mains as MN
THIGH_BEND = 0.12               # 10 déc. : main sur la cuisse : léger pli du poignet vers le genou
HAND_SZ = 68.0                  # longueur poignet -> bout du majeur, en unités perso (640 = 1,75 m : main ~19 cm)


def smoke_m(c, e, t):
    """Braise + filet de fumée (même rendu que cig_m) à partir de la braise renvoyée par mains.main_clope."""
    c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, e[0], e[1], 18, (1, 0.45, 0.1), 0.85); c.restore()
    c.move_to(*e)
    for k in range(1, 18):
        c.line_to(e[0] + 12 * math.sin(t * 2.0 + k * 0.5) * (k / 17) ** 0.8, e[1] - k * 14)
    c.set_source_rgba(0.92, 0.92, 0.97, 0.5); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke(); c.set_line_cap(cairo.LINE_CAP_BUTT)


def draw_hand_m(c, x, y, skin, sx=1, r=24, ang=math.pi / 2, curl=0.4):
    """Remplace persos.draw_hand (moufle) : (x, y) = centre de paume, r = rayon -> main détendue vue de dos (mains.main_relax).
    ang = direction poignet -> doigts (par défaut : bras qui pend). Pouce côté intérieur."""
    size = r * 2.9
    wr = (x - math.cos(ang) * size * 0.32, y - math.sin(ang) * size * 0.32)
    MN.main_relax(c, wr, ang, size, skin, mirror=(sx > 0), curl=curl)


CLOPE_SZ = 64.0
CLOPE_MIR, CLOPE_PENTE = True, 0.35
CLOPE_ANG_MOUTH = -1.42          # doigts vers le haut devant la bouche, paume tournée vers le visage
TEL_SZ, TEL_TILT = 76.0, -0.3       # héros : prise du tél
APPEL_SZ, APPEL_MIR, APPEL_AIM, APPEL_CURL = 64.0, True, 0.4, 0.55     # pote au tél à l'oreille
CLOPE_BEND = -0.3                # au repos : poignet relevé par rapport à l'avant-bras


def clope_wrist_for(lips, ang, size=CLOPE_SZ, mirror=CLOPE_MIR):
    """Poignet tel que le filtre (point (70, 7) du repère de main_clope) soit sur les lèvres."""
    s = size / 100.0
    x, y = 70 * s, (-7 if mirror else 7) * s
    ca, sa = math.cos(ang), math.sin(ang)
    return (lips[0] - (x * ca - y * sa), lips[1] - (x * sa + y * ca))


def smooth(c, pts, closed=True):
    """Contour lisse (Catmull-Rom) passant par pts : un seul trait continu par membre."""
    n = len(pts)
    c.new_sub_path(); c.move_to(*pts[0])
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        if not closed:
            p0 = pts[max(i - 1, 0)]; p3 = pts[min(i + 2, n - 1)]
        c.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2)
    if closed:
        c.close_path()


# jambe debout de profil (unités perso, pointe vers +x) : bassin/fesse, cuisse, genou, mollet, cheville fine
LEG_STAND = [(36, -292), (37, -232), (33, -170), (31, -140), (27, -100), (22, -60), (22, -36), (23, -18), (4, -13), (-15, -10), (-15, -40), (-16, -64),
             (-22, -100), (-23, -130), (-24, -165), (-32, -210), (-42, -252), (-44, -292)]      # v12 : l'ourlet descend SUR la basket (plus de jour)


def leg_profile(c, pts, col, dx=0.0, knee=0.0):
    """Jambe de profil : contour continu, léger pli du genou (knee) en avançant les points du genou."""
    q_ = []
    for (x, y) in pts:
        bend = knee * math.exp(-((y + 140) / 40.0) ** 2)
        q_.append((x + dx + bend, y))
    piece(c, lambda: smooth(c, q_), col, lw=3.4, shadow=False)
    c.save(); smooth(c, q_); c.clip()
    g = cairo.LinearGradient(-40 + dx, 0, 44 + dx, 0)                     # volume : arrière dans l'ombre, devant au néon
    g.add_color_stop_rgba(0, 0, 0, 0, 0.28); g.add_color_stop_rgba(0.55, 0, 0, 0, 0); g.add_color_stop_rgba(1, *PS.RIM["r"], 0.1)
    c.set_source(g); c.paint()
    c.restore()


def person_profile_m(c, p, t, shade=1.0, seated=None):
    """Copie locale de persos.person_profile : jambes à contour continu (bassin, genou, mollet, cheville), baskets plus petites sans logo,
    pas de capuche rabattue, bras proche éclairé comme le buste. seated = dict(hip=(x, y), tilt) : buste seul, posé sur le bassin (assis)."""
    q = pose(p, t)
    s = p.get("s", 1.0)
    role = p["role"]
    c.save(); c.translate(p.get("x", 0), p.get("y", 0)); c.scale(s * p.get("facing", 1), s)
    fit = lit(p["fit"], shade); pants = lit(p["pants"], shade * 1.12, 0.012); skin = p["skin"]
    far = lit(fit, 0.72)
    bob = q["bounce"]
    if not seated:
        c.save(); c.scale(1, 0.14); glow(c, 0, 0, 120, (0, 0, 0), 0.5); c.restore()       # ombre de contact, petite et douce
        for k, (dx, fdx, col) in enumerate(((-12, -16, lit(pants, 0.72)), (8, 10, pants))):
            sneaker_side_m(c, -14 + dx + fdx + 44 * 0.8 - 6, 0, lit(p["shoes"], 0.72 if k == 0 else 1.0))
            leg_profile(c, [(x + (fdx if y > -120 else fdx * max(0, (y + 262) / 142.0)), y) for (x, y) in LEG_STAND], col, dx, knee=(9.0 if k == 0 else 0.0))   # v14 : jambe du fond relâchée
            if p.get("stripe") and k == 1:
                c.move_to(dx - 4, -262); c.line_to(dx + 4, -140); c.line_to(dx + fdx, -50)
                c.set_source_rgba(*ACCENTS.get(p["stripe"], (1, 1, 1)), 0.9); c.set_line_width(5); c.stroke()
            c.move_to(-13 + dx + fdx, -22); c.curve_to(-2 + dx + fdx, -26, 10 + dx + fdx, -28, 20 + dx + fdx, -30); c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(3); c.stroke()   # pli de l'ourlet
    c.save()
    if seated:
        c.translate(0, -262); c.rotate(seated.get("tilt", -0.05)); c.translate(0, 262)
    else:
        sw_ = 0.025 * math.sin(t * 0.9 + p.get("wx", 0) * 3.0)                  # v14 : balancement lent (plus de figurine figée)
        c.translate(0, -262 + bob); c.rotate(0.035 + q["lean"] * 0.5 + sw_); c.translate(0, 262 - bob)
    outfit = p.get("outfit", "sweat")
    bulk = 12 if outfit == "doudoune" else 0
    arm = seated.get("arm") if seated else None              # ((coude), (main)) imposés pour l'assis
    farm = seated.get("farm") if seated else None
    # ---------- bras du fond (derrière le buste)
    if farm:
        chain(c, [((-4, -440), farm[0], 50, 46), (farm[0], farm[1], 46, 40)], far)
        a_ff = math.atan2(farm[1][1] - farm[0][1], farm[1][0] - farm[0][0])
        if seated.get("flat"):
            # 10 déc. (Noë : « la main sur sa cuisse est bizarre ») : main OUVERTE détendue posée sur la cuisse (mains.main_relax),
            # dans l'axe de l'avant-bras, doigts serrés qui retombent vers le genou, pouce à part (en haut) ; plus d'écrasement
            MN.main_relax(c, (farm[1][0] - 3 * math.cos(a_ff), farm[1][1] - 3 * math.sin(a_ff)), a_ff + THIGH_BEND, HAND_SZ, lit(skin, 0.82),
                          mirror=False, curl=0.6)
        else:                                                 # 10 déc. : main du fond détendue (plus d'ovale-moufle)
            MN.main_relax(c, (farm[1][0] - 3 * math.cos(a_ff), farm[1][1] - 3 * math.sin(a_ff)), a_ff, HAND_SZ * 0.95, lit(skin, 0.75),
                          mirror=False, curl=0.5)
    else:
        chain(c, [((-4, -440), (-12, -350), 50, 46), ((-12, -350), (8, -290), 46, 40)], far)
    hem_b, hem_f = (-222, -290) if seated else (-262, -262)
    def tp():
        c.new_sub_path()
        c.move_to(-26, -492); c.curve_to(-50 - bulk, -486, -62 - bulk, -456, -60 - bulk, -420)
        c.curve_to(-58 - bulk, -370, -60 - bulk * 0.6, -300, -56, hem_b)
        if seated:                                            # bas de veste posé sur le bassin et le haut des cuisses
            c.curve_to(-24, hem_b + 4, -12, hem_f + 4, 20, hem_f); c.line_to(62 + bulk * 0.5, hem_f - 2)
        else:
            c.line_to(58 + bulk * 0.3, hem_f)
        c.curve_to(64 + bulk, -320, 66 + bulk, -400, 56 + bulk, -452); c.curve_to(48, -476, 34, -490, 22, -494); c.close_path()
    piece(c, lambda: rrect(c, -18, -536, 40, 60, 12), lit(skin, 0.86), lw=3, shadow=False)
    piece(c, tp, fit, lw=3.5)
    c.save(); tp(); c.clip()
    g = cairo.LinearGradient(-60, 0, 66, 0)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.25); g.add_color_stop_rgba(0.5, 0, 0, 0, 0); g.add_color_stop_rgba(1, 1, 1, 1, 0.05)
    c.set_source(g); c.paint()
    if outfit == "doudoune":
        for yy in range(-452, -262, 40):
            c.move_to(-80, yy + 12); c.curve_to(-20, yy + 22, 40, yy + 22, 80, yy + 12); c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(4); c.stroke()
    elif outfit in ("survet", "coupevent"):
        if not seated:                                        # v12 : pas de zip sur les assis (lisait comme un liseré gris vertical)
            c.move_to(56, -478); c.line_to(60, -262); c.set_source_rgba(1, 1, 1, 0.22); c.set_line_width(3); c.stroke()      # zip
        if outfit == "coupevent":
            folds(c, [((-30, -420), (0, -400), (30, -410)), ((-20, -330), (10, -310), (40, -320))], lit(fit, 1.0, 0.25), 0.35, 4)
    c.restore()
    rim(c, tp, -62 - bulk, 66 + bulk, 1.0, 0.14)
    if outfit == "doudoune":                                  # col montant
        piece(c, lambda: (c.move_to(-34, -478), c.curve_to(-36, -512, 30, -516, 36, -482), c.curve_to(10, -470, -14, -470, -34, -478), c.close_path()), lit(fit, 1.12), lw=3, shadow=False)
    elif outfit == "survet":
        piece(c, lambda: (c.move_to(-30, -480), c.line_to(-26, -504), c.line_to(34, -504), c.line_to(38, -482), c.curve_to(10, -474, -14, -474, -30, -480), c.close_path()), lit(fit, 1.08), lw=3, shadow=False)
    if not seated:
        piece(c, lambda: rrect(c, -56, -286, 116, 26, 10), lit(fit, 0.9), lw=2.6, shadow=False)
    # ---------- bras proche (même lumière que le buste : pas de saut de teinte au coude)
    SHp = (2, -444)
    if arm:
        el, hd = arm
    elif role in ("clope", "vaper"):
        up = q.get("up", 0.0)
        # 9 déc. : le poignet « à la bouche » est calculé pour que le FILTRE (tenu entre index et majeur) soit sur les lèvres
        ht0 = q["tilt"] * 0.6
        lips = head_pt(64, -524, ht0, bob)
        mouth_h = clope_wrist_for(lips, CLOPE_ANG_MOUTH)
        rest_h = (64, -392)                                           # v11 : au repos, main à hauteur de poitrine
        hd = (rest_h[0] + (mouth_h[0] - rest_h[0]) * up, rest_h[1] + (mouth_h[1] - rest_h[1]) * up)
        el = (30 - 8 * up, -334 + 6 * up)
    else:
        el, hd = (14, -352), (36, -300)
    hand_at_mouth = role in ("clope", "vaper") and q.get("up", 0.0) > 0.6 and not seated
    up_p = lambda: seg_path(c, SHp, el, 52, 48)
    fo_p = lambda: seg_path(c, el, hd, 48, 42)
    if seated and seated.get("fore_later"):                   # 10 déc. : bras au tél : manche à la taille du bras (plus d'« attelle »),
        up_p = lambda: seg_path(c, SHp, el, 50, 44)           # avant-bras dessiné plus tard, devant la mâchoire (seated_bench)
        fo_p = lambda: None
    sh_p = lambda: None                                       # v13 : plus de cercle d'épaule (il se lisait cerné, effet pantin)
    union(c, [sh_p, up_p, fo_p], fit)
    c.save(); up_p(); fo_p(); c.clip()
    g = cairo.LinearGradient(0, -450, 0, max(el[1], hd[1]) + 30); g.add_color_stop_rgba(0, 0, 0, 0, 0.0); g.add_color_stop_rgba(1, 0, 0, 0, 0.12)
    c.set_source(g); c.paint(); c.restore()
    ax_ = [SHp[0], el[0], hd[0]]
    rim(c, lambda: (up_p(), fo_p()), min(ax_) - 50, max(ax_) + 50, 0.8, 0.14)     # liseré borné au bras (plus de bras entier éclairci)
    if role in ("clope", "vaper") and not hand_at_mouth and not seated:
        # 9 déc. : clope coincée entre index et majeur près du filtre (mains.main_clope), poignet relevé, braise devant
        up = q.get("up", 0.0)
        a_f = math.atan2(hd[1] - el[1], hd[0] - el[0])
        a_ = (a_f + CLOPE_BEND) * (1 - up) + CLOPE_ANG_MOUTH * up
        e_ = MN.main_clope(c, (hd[0] - 4 * math.cos(a_f), hd[1] - 4 * math.sin(a_f)), a_, CLOPE_SZ, skin, mirror=CLOPE_MIR, t=t, pente=CLOPE_PENTE)
        smoke_m(c, e_, t)
    elif not hand_at_mouth and not (seated and seated.get("hand_later")):
        draw_hand(c, hd[0], hd[1], skin, 1, ang=math.atan2(hd[1] - el[1], hd[0] - el[0]))
    c.restore()
    # ---------- tête de profil
    htilt = q["tilt"] * 0.6 + (seated.get("head", 0.0) if seated else 0.0)
    c.save(); c.translate(0, -500 + bob); c.rotate(htilt); c.scale(0.85, 0.85); c.translate(0, 500 - bob)
    hat = p.get("hat")
    piece(c, lambda: head_profile_path(c), skin, lw=3.5, shadow=False)
    c.save(); head_profile_path(c); c.clip()
    if p.get("beard"):
        c.move_to(-20, -560); c.curve_to(0, -540, 30, -540, 60, -530); c.line_to(80, -480); c.line_to(-40, -480); c.close_path()
        c.set_source_rgba(*p["hc"], 0.85 if p["beard"] == "courte" else 0.32); c.fill()
        # v14 : lèvres de profil prises dans le contour du visage (plus d'ovale collé sur la barbe), un ton plus foncé que la peau
        smooth(c, [(66, -537), (68, -530), (63, -525), (67, -518), (62, -509), (50, -512), (46, -524), (52, -535)]); c.set_source_rgb(*lit(skin, 1.0, 0.02)); c.fill()   # v15 : peau dégagée autour
        smooth(c, [(64, -535), (66, -530), (62, -526), (65, -520), (61, -514), (55, -516), (54, -524), (57, -532)]); c.set_source_rgb(*mix(skin, (0.62, 0.3, 0.28), 0.45)); c.fill()  # lèvres
        c.move_to(63, -525.5); c.curve_to(59, -525, 55, -524, 50, -522); c.set_source_rgb(*INK); c.set_line_width(2.8); c.stroke()
        c.move_to(56, -517); c.curve_to(59, -515, 62, -516, 63, -518); c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(1.6); c.stroke()     # reflet lèvre inf.      # fente de la bouche
    c.move_to(-90, -500); c.line_to(-46, -506); c.curve_to(-38, -530, -36, -548, -34, -560)
    c.curve_to(-30, -580, -8, -590, 0, -584); c.curve_to(2, -572, 3, -562, 5, -556); c.curve_to(9, -566, 12, -590, 22, -606)   # v15 : favori effilé (plus de bloc au front)
    c.curve_to(30, -614, 42, -616, 50, -614); c.line_to(60, -680); c.line_to(-100, -680); c.close_path()
    c.set_source_rgb(*p["hc"]); c.fill()
    c.restore()
    if p.get("hair") == "boucles" and not hat:                # boucles : masse arrondie sur le crâne
        for (bx, by, br) in ((-50, -600, 20), (-30, -626, 22), (-2, -638, 22), (26, -630, 20), (-56, -572, 16), (44, -612, 15)):
            piece(c, lambda bx=bx, by=by, br=br: circle(c, bx, by, br), p["hc"], lw=2.6, shadow=False)
        for (bx, by) in ((-30, -630), (0, -640), (-50, -604)):
            c.arc(bx - 4, by - 6, 8, math.pi, 1.8 * math.pi); c.set_source_rgba(1, 1, 1, 0.16); c.set_line_width(3); c.stroke()
    rim(c, lambda: head_profile_path(c), -72, 80, 1.0, 0.18)
    piece(c, lambda: ell(c, -20, -558, 13, 21), lit(skin, 0.9), lw=3, shadow=False)            # oreille
    ell(c, -20, -556, 5, 10); c.set_source_rgba(*lit(skin, 0.6), 0.8); c.fill()
    ex, ey = 38, -574
    eyes = q["eyes"] if not (seated and seated.get("eyes") is not None) else seated["eyes"]
    gx_, gy_ = seated["gaze"] if (seated and seated.get("gaze")) else (q["gx"], q["gy"])
    if eyes > 0.25:                                           # v14 : œil DE PROFIL (en coin ouvert vers l'avant, iris étroit au bord), plus d'œil de face
        top = ey - 8 + 4 * max(0.0, gy_)                      # la paupière descend quand il regarde le téléphone
        def eyep():
            c.new_sub_path(); c.move_to(ex - 9, ey); c.curve_to(ex - 3, top - 1, ex + 7, top - 1, ex + 13, top + 3)
            c.curve_to(ex + 13, ey + 1, ex + 12, ey + 4, ex + 11, ey + 5); c.curve_to(ex + 5, ey + 6, ex - 3, ey + 4, ex - 9, ey); c.close_path()
        eyep(); c.set_source_rgb(0.93, 0.91, 0.88); c.fill()
        c.save(); eyep(); c.clip()
        ix, iy = ex + 8 + 2.5 * gx_, ey - 1 + 2.5 * gy_
        ell(c, ix, iy, 4.2, 6.6); c.set_source_rgb(0.2, 0.11, 0.07); c.fill()
        ell(c, ix + 0.8, iy, 2.4, 3.8); c.set_source_rgb(0.05, 0.03, 0.03); c.fill()
        circle(c, ix + 1.6, iy - 2.6, 1.4); c.set_source_rgba(1, 1, 1, 0.85); c.fill()
        c.move_to(ex - 9, top - 4); c.line_to(ex + 14, top - 4); c.line_to(ex + 14, top + 2); c.line_to(ex - 9, ey - 2); c.close_path(); c.set_source_rgba(0, 0, 0, 0.18); c.fill()   # ombre de la paupière
        c.restore()
        c.move_to(ex - 10, ey - 1); c.curve_to(ex - 3, top - 2, ex + 7, top - 2, ex + 14, top + 2); c.set_source_rgb(*INK); c.set_line_width(3.4); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        c.move_to(ex - 7, ey + 2); c.curve_to(ex - 1, ey + 5, ex + 6, ey + 6, ex + 11, ey + 5); c.set_source_rgba(*INK, 0.55); c.set_line_width(1.6); c.stroke()
        c.move_to(ex + 13, top + 2); c.line_to(ex + 17, top - 1); c.set_source_rgb(*INK); c.set_line_width(2.2); c.stroke(); c.set_line_cap(cairo.LINE_CAP_BUTT)   # cils
    else:
        c.move_to(ex - 10, ey); c.curve_to(ex - 2, ey + 5, ex + 6, ey + 5, ex + 12, ey); c.set_source_rgb(*INK); c.set_line_width(3.2); c.stroke()
    c.move_to(ex - 12, ey - 16 - 4 * q["brow"]); c.curve_to(ex, ey - 22 - 4 * q["brow"], ex + 10, ey - 20, ex + 18, ey - 14)
    c.set_source_rgb(*lit(p["hc"], 1.0)); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke(); c.set_line_cap(cairo.LINE_CAP_BUTT)
    hc = ACCENTS.get(p.get("hatcol", "noir"), (0.1, 0.1, 0.12))
    up_b = 24 if (hat == "bonnet" and seated and not p.get("hero")) else 0    # v19 : bonnet du gars au téléphone remonté : on voit son œil (visage lisible)
    if up_b:
        c.save(); c.translate(0, -up_b)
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
        piece(c, lambda: (c.move_to(44, -602), c.curve_to(80, -610, 106, -600, 114, -588), c.curve_to(96, -576, 70, -574, 46, -580), c.close_path()), lit(hc, 0.8), lw=3, shadow=False)
    if up_b:
        c.restore()
    c.restore()
    if hand_at_mouth:                                          # 9 déc. : main devant la bouche, filtre aux lèvres, la clope sort du dos de la main
        e_ = MN.main_clope(c, clope_wrist_for(head_pt(64, -524, htilt, bob), CLOPE_ANG_MOUTH), CLOPE_ANG_MOUTH, CLOPE_SZ, skin,
                           mirror=CLOPE_MIR, t=t, pente=CLOPE_PENTE)
        smoke_m(c, e_, t)
    c.restore()
    return dict(htilt=htilt, bob=bob, el=el, hd=hd)


def head_pt(x, y, htilt, bob=0.0):
    """Point de la tête (repère tête avant inclinaison) -> repère du buste."""
    x, y = x * 0.85, (y + 500 - bob) * 0.85
    ca, sa = math.cos(htilt), math.sin(htilt)
    return (x * ca - y * sa, -500 + bob + x * sa + y * ca)


# ------------------------------------------------------------------ personnages
CAST = []
SHOE_N = (0.19, 0.19, 0.23)                              # v14 : baskets noires (un ton au-dessus du pantalon pour lire le pied posé)
rr_ = K.rr


def mk(role, x, z, **kw):
    px, py, s = at(x, z)
    p = K.mk(role, kw.pop("kind", "debout"), px, py, s, kw.pop("turn", 0.0), **kw)
    p["wx"], p["wz"] = x, z
    p["hat"] = None if p.get("hat") == "capuche" else p.get("hat")
    return p


def make_cast():
    hero = mk("listener", -5.80, 5.6, kind="banc", turn=0.0, outfit="coupevent", fit=(0.05, 0.05, 0.052), pants=(0.045, 0.045, 0.05), hat=None, hair="boucles",
              hc=K.HAIRCOLS["noir"], skin=K.SKINS["metisse"], beard="courte", shoes=SHOE_N, stripe=None, hero=True, armrest=True, phone_hand=True)
    cast = [
        # banc d'à côté (plan R) : le pote au bonnet rouge au téléphone, main gauche posée à plat sur l'assise voisine, coude dehors
        mk("appel", -5.80, 10.77, kind="banc", turn=-0.3, outfit="survet", stripe=None, hat="bonnet", hatcol="noir", shoes=SHOE_N, skin=K.SKINS["foncee"], beard=None, hair="buzz",
           s_mul=1.0, arm_l=("libre", (-132, -252))),
        # celui qui regarde la rame arriver (plan L), bien en retrait de la bande d'éveil
        mk("listen2", -3.2, 9.8, back=True, hat=None, shoes=SHOE_N, hair="buzz", skin=K.SKINS["mate"], hc=K.HAIRCOLS["brun"], outfit="coupevent"),   # v17 : nuque et cheveux courts (le bonnet noir + cheveux noirs se lisaient comme un masque)
        # les deux qui discutent (plan F), juste au bout du banc du hero
        mk("clope", -4.7, 8.0, view="profil", facing=1, outfit="doudoune", shoes=SHOE_N, hat=None, beard="courte", skin=K.SKINS["mate"]),
        mk("clope", -4.12, 7.85, view="profil", facing=-1, outfit="doudoune", shoes=SHOE_N, hat="casquette", hatcol="noir", skin=K.SKINS["ebene"]),
    ]
    for p_, l_ in zip(cast[1:], (0.05, -0.06, 0.065)):                        # v19 : chacun sa façon de se tenir (plus de figurines au garde-à-vous)
        p_["lean0"] = l_
    return hero, cast


HERO, OTHERS = make_cast()
N_B, T_B = 8, 8                                               # v17 : accroche plus courte : N = 8 temps (le visage), puis la rame (T) sur le temps
T_OPEN = float(K.BEATS[min(len(K.BEATS) - 1, N_B + T_B + 1)])  # les yeux s'ouvrent au début du plan O (après N puis T)
T_LOOK = 8.6                                            # v14 : la rame débouche du tunnel : il relève la tête et la suit des yeux


def hero_look(t):
    u = t % T_CYCLE
    return ease((u - T_LOOK) / 0.7) * (1 - ease((u - 20.0) / 1.2))     # v13 : 1er temps du plan O (après le plan T de la rame), les yeux du héros s'ouvrent


def buzz_k(t):
    """v18 : accroche : avant l'ouverture des yeux, le téléphone vibre sur les temps (1 temps sur 2), puis s'arrête quand il ouvre les yeux."""
    if t >= T_OPEN:
        return 0.0
    ph_, i_ = beat_phase(t)
    return (1.0 if i_ % 2 == 0 else 0.55) * math.exp(-ph_ * 3.5)


def open_k(t):
    """0 avant l'ouverture des yeux, 1 après (montée courte sur le temps)."""
    return ease((t - T_OPEN) / 0.3)
def _prop(role, x, z, k, seed=1):
    px, py, ss = at(x, z)
    OTHERS.append(dict(kind="prop", x=px, y=py, s=ss * k, wx=x, wz=z, seed=seed, role=role))


# v20 : petit sac sous le banc retiré (Nora : confus à la lecture)          # son sac, posé contre le pied du banc, à côté de ses baskets
_prop("sign", -5.2, 15.0, 0.95)
_prop("bin", -3.15, 5.3, 1.0)              # poubelle à sac transparent sur pied, au premier plan du quai


SIGN_TEX = tex_sign_glissant()


def draw_sign(c, p, t):
    """Panneau « sol glissant » (chevalet en A) : posé sur le quai, dessiné avec les persos (profondeur)."""
    s = p["s"]
    c.save(); c.translate(p["x"], p["y"]); c.scale(s, s)
    c.save(); c.scale(1, 0.2); glow(c, 0, 0, 120, (0, 0, 0), 0.6); c.restore()
    piece(c, lambda: (c.move_to(-60, -214), c.line_to(54, -214), c.line_to(46, -250), c.line_to(-52, -250), c.close_path()), (0.78, 0.6, 0.05), lw=3, shadow=False)     # dos du chevalet (dépasse en haut)
    piece(c, lambda: (c.move_to(-72, -4), c.line_to(72, -4), c.line_to(52, -226), c.line_to(-52, -226), c.close_path()), (0.97, 0.8, 0.1), lw=4, shadow=False)
    c.save(); c.translate(-46, -214); c.scale(92 / 120.0, 200 / 170.0); c.set_source_surface(SIGN_TEX, 0, 0); c.paint(); c.restore()
    piece(c, lambda: rrect(c, -76, -10, 152, 12, 4), (0.62, 0.48, 0.05), lw=3, shadow=False)
    c.restore()


def draw_bag(c, p, t):
    """Sac de sport noir posé au sol (à lui, aux pieds du banc)."""
    s = p["s"]
    c.save(); c.translate(p["x"], p["y"]); c.scale(s, s)
    c.save(); c.scale(1, 0.2); glow(c, 0, 0, 140, (0, 0, 0), 0.6); c.restore()
    c.save(); c.scale(1, 0.16); circle(c, 0, 0, 112); c.set_source_rgba(0, 0, 0, 0.55); c.fill(); c.restore()     # v11 : posé (contact)
    c.move_to(-40, -104); c.curve_to(-30, -150, 30, -150, 40, -104); c.set_source_rgb(*INK); c.set_line_width(14); c.stroke()
    c.move_to(-40, -104); c.curve_to(-30, -146, 30, -146, 40, -104); c.set_source_rgb(0.25, 0.25, 0.3); c.set_line_width(7); c.stroke()
    piece(c, lambda: rrect(c, -105, -112, 210, 112, 38), (0.1, 0.1, 0.13), lw=3.5, shadow=False)
    piece(c, lambda: rrect(c, -78, -64, 156, 50, 18), (0.15, 0.15, 0.19), lw=2.5, shadow=False)
    c.move_to(-98, -94); c.line_to(98, -94); c.set_source_rgba(0.9, 0.9, 0.95, 0.8); c.set_line_width(4); c.stroke()
    circle(c, 0, -94, 6); c.set_source_rgb(0.9, 0.9, 0.95); c.fill()
    c.restore()


def draw_bin(c, p, t):
    """Poubelle de quai : cerceau métal sur pied, sac TRANSPARENT (on voit les déchets dedans)."""
    s = p["s"]
    c.save(); c.translate(p["x"], p["y"]); c.scale(s, s)
    c.save(); c.scale(1, 0.2); glow(c, 0, 0, 120, (0, 0, 0), 0.6); c.restore()
    for xx in (-46, 46):                                                                              # pied
        piece(c, lambda xx=xx: rrect(c, xx - 6, -300, 12, 300, 4), (0.32, 0.34, 0.4), lw=2.5, shadow=False)
    sack = lambda: (c.move_to(-62, -300), c.curve_to(-70, -200, -66, -70, -40, -40), c.curve_to(-14, -26, 14, -26, 40, -40),
                    c.curve_to(66, -70, 70, -200, 62, -300), c.close_path())
    c.save(); sack(); c.clip()
    c.set_source_rgba(0.75, 0.85, 1.0, 0.12); c.paint()
    for (x_, y_, w_, h_, col) in ((-30, -110, 40, 30, (0.85, 0.3, 0.2)), (6, -90, 34, 46, (0.9, 0.9, 0.85)), (-12, -150, 30, 22, (0.2, 0.5, 0.8)),
                                  (16, -138, 26, 26, (0.9, 0.75, 0.2)), (-36, -70, 50, 26, (0.4, 0.3, 0.25))):
        rrect(c, x_, y_, w_, h_, 6); c.set_source_rgba(*col, 0.75); c.fill()
    c.restore()
    sack(); c.set_source_rgba(0.85, 0.92, 1, 0.55); c.set_line_width(3); c.stroke()
    for (a, b) in (((-40, -280), (-30, -120)), ((30, -270), (36, -150))):                         # plis brillants du plastique
        c.move_to(*a); c.line_to(*b); c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(4); c.stroke()
    piece(c, lambda: ell(c, 0, -300, 66, 14), (0.4, 0.42, 0.5), lw=3, shadow=False)                  # cerceau
    ell(c, 0, -300, 54, 8); c.set_source_rgb(0.06, 0.06, 0.1); c.fill()
    c.restore()


def lamp_shade(z):
    return 0.82 + 0.18 * max(math.exp(-((z - zl - 1.1) / 3.0) ** 2) for zl in LAMPZ)


_SEAT_PASS = "body"

FARM_APPEL = ((12, -338), (92, -292))     # 10 déc. : avant-bras du fond posé sur la cuisse
APPEL_SHOULDER, APPEL_L1, APPEL_L2 = (2, -444), 108.0, 100.0


def appel_geom(htilt, bob):
    """10 déc. : géométrie du perso au tél (repère du buste) : tél de l'oreille vers la bouche, poignet sous le bord bas du tél,
    coude par IK depuis l'épaule (longueurs normales : plus de bras replié en bloc)."""
    ph = head_pt(-14, -552, htilt, bob)
    mo = head_pt(40, -506, htilt, bob)
    ang = math.atan2(mo[1] - ph[1], mo[0] - ph[0]); ln = math.hypot(mo[0] - ph[0], mo[1] - ph[1]) + 30
    o = (ph[0] - 10 * math.cos(ang), ph[1] - 10 * math.sin(ang))
    ca, sa = math.cos(ang), math.sin(ang)
    loc = lambda x, y: (o[0] + x * ca - y * sa, o[1] + x * sa + y * ca)
    ha = ang - math.pi / 2 - APPEL_HTILT                    # doigts vers le haut, un peu vers l'oreille
    wr = loc(ln * APPEL_AIM, 13 + APPEL_WR)
    # coude devant et bas : le haut du bras part vers l'avant (raccourci, il vient vers nous), l'avant-bras remonte presque vertical
    # le long du cou jusqu'au poignet (sous l'oreille), sans barrer la bouche
    el = (wr[0] + APPEL_EL[0], wr[1] + APPEL_EL[1])
    return dict(ph=ph, o=o, ang=ang, ln=ln, wr=wr, ha=ha, el=el)


def appel_forearm(c, el, wr, fit):
    """10 déc. (Noë : « la manche est immense, genre attelle ») : avant-bras de veste à la largeur d'un bras (42 -> 32),
    son propre contour par-dessus le haut du bras (on lit le pli du coude), poignet qui se resserre dans un bord-côte."""
    ang = math.atan2(wr[1] - el[1], wr[0] - el[0]); L = math.hypot(wr[0] - el[0], wr[1] - el[1])
    ca, sa = math.cos(ang), math.sin(ang)
    P_ = lambda u, v: (el[0] + u * ca - v * sa, el[1] + u * sa + v * ca)
    end = P_(L - 4, 0)
    fp = lambda: seg_path(c, el, end, 42, 31)
    union(c, [fp], fit)
    c.save(); fp(); c.clip()
    g = cairo.LinearGradient(*P_(0, -22), *P_(0, 22)); g.add_color_stop_rgba(0, 1, 1, 1, 0.05); g.add_color_stop_rgba(1, 0, 0, 0, 0.18)
    c.set_source(g); c.paint()
    q0, q1 = P_(L - 20, -17), P_(L - 20, 17)                 # bord-côte du poignet, un ton plus clair, couture nette
    c.move_to(*P_(L - 20, -20)); c.line_to(*P_(L + 4, -20)); c.line_to(*P_(L + 4, 20)); c.line_to(*P_(L - 20, 20)); c.close_path()
    c.set_source_rgb(*lit(fit, 1.3, 0.015)); c.fill()
    c.move_to(*q0); c.line_to(*q1); c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(2.4); c.stroke()
    c.restore()
    for (u, v0, v1) in ((16, -6, 12), (30, 2, 16)):          # plis du coude (côté intérieur du pli)
        c.move_to(*P_(u, v0)); c.curve_to(*P_(u + 6, (v0 + v1) / 2 - 3), *P_(u + 8, v1 - 2), *P_(u + 10, v1))
        c.set_source_rgba(0, 0, 0, 0.32); c.set_line_width(2.6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke(); c.set_line_cap(cairo.LINE_CAP_BUTT)
    rim(c, fp, min(el[0], wr[0]) - 40, max(el[0], wr[0]) + 40, 0.8, 0.14)


def hand_ear_m(c, wrist, ang, size, skin, ink=INK):
    """10 déc. : main qui tient le tél à l'oreille, vue de DOS, sur le principe de mains.py : UNE silhouette (paume + quatre doigts
    serrés), contour commun, 3 plis doux entre les doigts vers le bout, pli des jointures ; pas de pouce visible (il est côté écran,
    contre la joue, caché par le tél). Les bouts des doigts sont coupés par le bord haut du tél (clip posé par l'appelant)."""
    lw = MN._lw(size)
    MN._frame(c, wrist, ang, size, False)
    fingers = []
    for (by, L, w, fan) in MN.FINGERS:
        by *= 0.84
        k = (44 + L * 0.45, by + L * 0.45 * fan)
        tip = (k[0] + L * 0.45, k[1] + L * 0.45 * (fan + 0.08))
        fingers.append(([(36, by), k, tip], w + 1.4))
    def palm():
        MN._smooth(c, [(0, -14), (28, -20), (50, -19), (54, 0), (50, 19), (28, 20), (0, 14)])
    parts = [('cap', pts, w, skin) for pts, w in fingers] + [('path', palm, skin)]
    MN._hand(c, parts, skin, ink, lw)
    c.save(); palm(); c.clip()
    g = cairo.LinearGradient(0, -22, 0, 22); g.add_color_stop_rgba(0, *lit(skin, 1.08), 0.35); g.add_color_stop_rgba(1, *lit(skin, 0.84), 0.7)
    c.set_source(g); c.paint(); c.restore()
    for a_, b_ in zip(fingers[:-1], fingers[1:]):
        (p0, p1, p2), (q0, q1, q2) = a_[0], b_[0]
        m1 = ((p1[0] + q1[0]) / 2, (p1[1] + q1[1]) / 2); m2 = ((p2[0] + q2[0]) / 2, (p2[1] + q2[1]) / 2)
        MN._crease(c, [m1, m2], skin, lw, 0.7, 0.62)
    MN._crease(c, [(50, -15), (53, -2), (50, 14)], skin, lw, 0.35, 0.72)       # jointures, très doux
    c.restore()


APPEL_HTILT, APPEL_WR, APPEL_EL = 0.05, 18.0, (42.0, 104.0)


def seated_bench(c, p, t, sh):
    """v10 : assis de PROFIL sur un siège coque (le siège regarde la voie, +x, et se voit presque de face par la caméra).
    Tout est orienté pareil : dos contre le dossier, bassin posé sur la coque (ombre de contact), cuisse sur l'assise,
    genou juste au-delà du bord, tibia presque vertical, pied à plat. Jambe du fond décalée, un ton plus sombre.
    Les jambes sont décrites en mètres (u = distance au mur, v = hauteur) et projetées : elles collent au vrai banc."""
    X, Y, s = p["x"], p["y"], p["s"]
    oy = Y - 190 * s
    def L(x, y, z):
        a = P(x, y, z)
        return ((a[0] - X) / s, (a[1] - oy) / s)
    wz = p["wz"]
    pants = lit(p["pants"], sh * 1.1, 0.01)
    hero = p.get("hero")
    U = lambda u, v, z: L(XL + u, v, z)
    # contour d'une jambe assise (u, v en mètres), sens horaire depuis le haut de la cuisse
    # v12 : genou rond, tibia droit devant, mollet bombé derrière (haut) qui s'affine à la cheville, ourlet cassé SUR la basket
    # v14 : anatomie (posture_assise_profil.md) : fesse posée près du dossier, cuisse ~43 cm qui s'affine (16 -> 12 cm), genou rond
    # nettement AU-DELÀ de la tranche de l'assise (u = 0,62), tibia presque vertical dont le mollet passe DEVANT la tranche (rien ne traverse le banc),
    # cheville au-dessus de l'arrière du pied, pied à plat ~26 cm
    LEG = [(0.13, 0.672), (0.30, 0.655), (0.48, 0.632), (0.64, 0.606), (0.735, 0.588), (0.785, 0.556), (0.796, 0.512), (0.784, 0.468),
           (0.776, 0.38), (0.772, 0.27), (0.768, 0.16), (0.770, 0.068), (0.722, 0.056), (0.672, 0.046), (0.676, 0.12), (0.668, 0.22),
           (0.656, 0.31), (0.660, 0.39), (0.672, 0.438), (0.648, 0.459), (0.50, 0.466), (0.32, 0.474), (0.17, 0.486), (0.118, 0.52), (0.110, 0.60)]
    def leg(z, du, col, dark):
        pts = [U(u + du * min(1.0, max(0.0, (u - 0.1) / 0.5)), v, z) for (u, v) in LEG]
        # pied à plat : talon sous l'arrière de la cheville, pointe vers la voie
        heel, toe = U(0.665 + du, 0.0, z), U(0.665 + du + 0.27, 0.0, z)
        if _SEAT_PASS == "shadow":                                         # v17 : ombre de contact UNIQUE et douce (plus d'anneaux), hors découpe papier
            m_ = ((heel[0] + toe[0]) / 2, (heel[1] + toe[1]) / 2 + 3); rx_ = (toe[0] - heel[0]) * 0.75
            c.save(); c.set_operator(cairo.OPERATOR_MULTIPLY); c.translate(*m_); c.scale(1, 0.18); glow(c, 0, 0, rx_, (0.14, 0.12, 0.2), 0.7); c.restore()
            return
        k_ = (toe[0] - heel[0]) / 124.0
        sneaker_side_m(c, heel[0] + 44 * k_, heel[1] - 10 * k_, lit(p["shoes"], dark), k=k_)
        piece(c, lambda: smooth(c, pts), col, lw=3.4, shadow=False)
        c.save(); smooth(c, pts); c.clip()
        top, bot = U(0.4, 0.68, z), U(0.4, 0.47, z)
        g = cairo.LinearGradient(0, top[1], 0, bot[1])                     # dessus de cuisse au néon, dessous dans l'ombre
        g.add_color_stop_rgba(0, *PS.RIM["r"], 0.12); g.add_color_stop_rgba(0.6, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.25)
        c.set_source(g); c.paint()
        fr, bk = U(0.775, 0.3, z), U(0.655, 0.3, z)                          # tibia : devant éclairé, mollet dans l'ombre
        g = cairo.LinearGradient(bk[0], 0, fr[0], 0); g.add_color_stop_rgba(0, 0, 0, 0, 0.22); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.rectangle(-2000, U(0.66, 0.5, z)[1], 4000, 2000); c.set_source(g); c.fill()
        a1, a2, a3 = U(0.62, 0.49, z), U(0.69, 0.47, z), U(0.70, 0.43, z)   # pli du creux du genou
        c.move_to(*a1); c.curve_to(*a2, *a2, *a3); c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(3); c.stroke()
        c.set_source_rgba(0.02, 0.02, 0.05, 0.34); c.paint()               # v17 : l'ombre des genoux (sortie du groupe) reste sur la jambe : pantalon noir franc
        h1, h2 = U(0.674, 0.08, z), U(0.766, 0.095, z)                      # pli de l'ourlet cassé sur la basket
        c.move_to(*h1); c.line_to(*h2); c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(3); c.stroke()
        c.restore()
    # ombres : sous l'assise (néons au-dessus), sous les pieds
    shadow_pass = _SEAT_PASS == "shadow"
    c.save(); c.set_operator(cairo.OPERATOR_MULTIPLY)
    if not shadow_pass:
        c.new_path()
    for (uu, rx, a) in (((0.35, 0.5, 0.45), (0.80, 0.32, 0.6)) if shadow_pass else ()):
        cx_, cy_ = U(uu, 0, wz); r_ = abs(U(uu + rx, 0, wz)[0] - cx_) + 20
        c.save(); c.translate(cx_, cy_); c.scale(1, 0.2); glow(c, 0, 0, r_, (0.25, 0.22, 0.35), a); c.restore()
    c.restore()
    zf_, zn_ = wz + 0.1, wz - 0.1                                            # jambe du fond, jambe proche
    # bras du fond / buste / bras proche / tête : profil local, hanche posée au-dessus de l'assise
    hip = U(0.21, 0.60, wz)
    if hero:
        lk = hero_look(t)                                                    # v14 : il lève la tête vers la rame qui arrive
        ph_, _ = beat_phase(t); nod = math.exp(-ph_ * 5.0) * open_k(t)          # hoche la tête sur le temps
        sp = dict(tilt=-0.06 + 0.02 * lk, head=0.12 - 0.2 * lk + 0.045 * nod, eyes=(0.0 if t < T_OPEN else 1.0 if t < T_OPEN + 6.0 else None),
                  gaze=(0.4 + 0.6 * lk, 1.0 - 1.4 * lk), arm=((34, -334), (136, -352)), farm=((14, -336), (118, -360)), hand_later=True, earbud=True)
    else:                                                                    # au téléphone : main à l'oreille, coude devant ; l'autre main posée sur la cuisse
        sp = dict(tilt=-0.04, head=-0.04, eyes=None, gaze=(-1.3, 0.25), arm=((62, -376), (22, -468)), farm=FARM_APPEL, hand_later=True, flat=True)   # v19 : il regarde en coin vers le héros (c'est lui qui appelle)
        # 10 déc. : le poignet est calculé depuis le tél (main derrière le tél, sous l'oreille), le coude par IK (longueurs de bras normales)
        q_ = pose(dict(p, x=0, y=0, s=1.0, facing=1), t)
        g_ = appel_geom(q_["tilt"] * 0.6 + sp["head"], q_["bounce"])
        sp.update(arm=(g_["el"], g_["wr"]), fore_later=True)
    if shadow_pass:                                                          # v17 : toutes les ombres posées (sol, coque) hors du groupe découpé
        leg(zf_, 0.025, None, 0.72); leg(zn_, 0.0, None, 1.0)
        c.save(); c.set_operator(cairo.OPERATOR_MULTIPLY)
        for i_ in range(7):                                                  # contact du bassin sur la coque
            u_ = 0.08 + i_ * 0.085
            cx_, cy_ = U(u_, 0.478, zn_)
            c.save(); c.translate(cx_, cy_); c.scale(1, 0.32); glow(c, 0, 0, 46, (0.12, 0.1, 0.2), 0.75 - i_ * 0.05); c.restore()
        e_ = U(0.64, 0.40, wz)                                               # devant de la coque, sous les genoux
        c.save(); c.translate(*e_); c.scale(0.6, 1); glow(c, 0, 0, 60, (0.2, 0.18, 0.3), 0.5); c.restore()
        c.restore()
        return
    leg(zf_, 0.025, lit(pants, 0.72), 0.72)
    leg(zn_, 0.0, pants, 1.0)
    r = person_profile_m(c, dict(p, x=hip[0], y=hip[1] + 262, s=1.0, facing=1), t, sh, seated=sp)
    c.save(); c.translate(hip[0], hip[1] + 262)
    c.translate(0, -262); c.rotate(sp["tilt"]); c.translate(0, 262)
    skin = p["skin"]
    hd = r["hd"]
    if hero:                                  # téléphone tenu au-dessus des genoux, écran tourné vers lui (on voit la tranche et le dos)
        ear = head_pt(-13, -536, r["htilt"], r["bob"])                    # v14 : le câble part du bas de la tige de l'écouteur
        ang_ph = math.atan2(hd[1] - r["el"][1], hd[0] - r["el"][0]) + TEL_TILT    # 9 déc. : axe de l'avant-bras + tél penché vers le visage
        wr_ph = (hd[0] - 16, hd[1] + 2)
        ph = MN._to_world(wr_ph, ang_ph, TEL_SZ, False, (58, -18))       # centre du tél (lueur, traits de vibration)
        c.save(); c.set_operator(cairo.OPERATOR_ADD)
        ko_ = 0.25 + 0.75 * open_k(t)                                     # v12 : l'écran s'allume quand il ouvre les yeux
        glow(c, ph[0] - 20, ph[1] - 40, 110, (0.5, 0.6, 1.0), 0.28 * ko_); glow(c, 30, -540, 110, (0.5, 0.58, 1.0), 0.18 * ko_)
        c.restore()
        bot = MN._to_world(wr_ph, ang_ph, TEL_SZ, False, (58, 22))      # prise du téléphone (en bas)
        cab = lambda: (c.move_to(ear[0], ear[1] + 8), c.curve_to(ear[0] + 4, ear[1] + 50, 30, -440, 50, -400), c.curve_to(70, -360, bot[0] - 30, bot[1] + 30, bot[0], bot[1] + 2))
        cab(); c.set_source_rgba(*INK, 0.8); c.set_line_width(5); c.stroke()
        cab(); c.set_source_rgb(0.96, 0.96, 1); c.set_line_width(2.6); c.stroke()
        bz_ = buzz_k(t)                                                   # v18 : ACCROCHE : le téléphone vibre (appel à 02:14), il garde les yeux fermés
        if bz_ > 0.01 and _SEAT_PASS == "body":
            ph = (ph[0] + 4 * bz_ * math.sin(t * 157), ph[1] + 2 * bz_ * math.cos(t * 131))
            wr_ph = (wr_ph[0] + 4 * bz_ * math.sin(t * 157), wr_ph[1] + 2 * bz_ * math.cos(t * 131))
            c.save(); c.set_operator(cairo.OPERATOR_ADD)
            glow(c, ph[0] + 6, ph[1] - 20, 120, (1.0, 0.95, 0.9), 0.45 * bz_); glow(c, 40, -540, 120, (0.75, 0.8, 1.0), 0.22 * bz_)   # l'écran s'allume par à-coups, lumière froide sur son visage
            c.restore()
            for sx_ in (-1, 1):                                           # traits de vibration
                for k_ in (0, 1):
                    r_ = 44 + 12 * k_                                       # v19 : traits de vibration resserrés autour du téléphone
                    c.arc(ph[0], ph[1], r_, -math.pi / 2 + sx_ * 0.9 - 0.32, -math.pi / 2 + sx_ * 0.9 + 0.32) if sx_ > 0 else c.arc(ph[0], ph[1], r_, -math.pi / 2 + sx_ * 0.9 - 0.32, -math.pi / 2 + sx_ * 0.9 + 0.32)
                    c.new_sub_path()
            c.set_source_rgba(1, 1, 1, 0.85 * bz_); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke(); c.set_line_cap(cairo.LINE_CAP_BUTT)
        # 9 déc. : vraie prise de téléphone (mains.main_tel_dos) : paume contre le dos du tél, quatre doigts enroulés sur la coque,
        # pouce derrière côté écran ; le tél penche vers son visage, le câble entre par le bas (caché par les doigts)
        sk_ = lit(skin, 1.28, 0.03)
        MN.main_tel_dos(c, wr_ph, ang_ph, TEL_SZ, sk_, mirror=False, lueur=False)
        bud, stem = head_pt(-15, -557, r["htilt"], r["bob"]), head_pt(-13, -532, r["htilt"], r["bob"])   # v14 : écouteur DANS la conque, tige qui descend
        c.move_to(*bud); c.line_to(*stem); c.set_source_rgb(*INK); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        c.move_to(*bud); c.line_to(*stem); c.set_source_rgb(0.95, 0.95, 0.98); c.set_line_width(5.5); c.stroke(); c.set_line_cap(cairo.LINE_CAP_BUTT)
        piece(c, lambda: circle(c, bud[0], bud[1], 6.5), (0.97, 0.97, 1), lw=2.2, shadow=False)
        circle(c, bud[0] + 1.5, bud[1] - 1.5, 2); c.set_source_rgba(0.6, 0.65, 0.8, 0.8); c.fill()
    else:                                     # 10 déc. : téléphone à l'oreille, avant-bras devant la mâchoire, main DERRIÈRE/autour du tél
        g_ = appel_geom(r["htilt"], r["bob"])
        ph, o_, ang, ln = g_["ph"], g_["o"], g_["ang"], g_["ln"]
        if _SEAT_PASS == "body":
            p["_ph"] = c.user_to_device(*ph)                           # v19 : position de son écran (lumière sur son visage, posée dans draw_member)
        fit_ = lit(p["fit"], sh)
        appel_forearm(c, g_["el"], g_["wr"], fit_)
        def phone_path():
            rrect(c, 0, -13, ln, 26, 8)
        c.save(); c.translate(*o_); c.rotate(ang)
        piece(c, phone_path, (0.07, 0.07, 0.09), lw=2.8, shadow=False)
        c.restore()
        # main : vue de dos, paume sous le tél, doigts serrés sur la coque qui passent derrière le bord haut (rien sur la joue)
        m_ = c.get_matrix()
        c.save(); c.translate(*o_); c.rotate(ang); c.rectangle(-300, -13 + 1.2, 800, 600); c.set_matrix(m_); c.clip()
        hand_ear_m(c, g_["wr"], g_["ha"], APPEL_SZ, lit(skin, 1.1, 0.02))
        c.restore()
        c.save(); c.translate(*o_); c.rotate(ang)                                  # bord haut du tél repassé : les doigts s'enroulent derrière
        c.move_to(6, -13); c.line_to(ln - 6, -13); c.set_source_rgb(*INK); c.set_line_width(2.8 * 2); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        c.set_operator(cairo.OPERATOR_ADD); c.move_to(8, -12); c.line_to(ln - 8, -12); c.set_source_rgba(0.6, 0.65, 1, 0.35); c.set_line_width(2.5); c.stroke()
        c.set_line_cap(cairo.LINE_CAP_BUTT)
        c.restore()
    c.restore()


def train_k(zf):
    return max(0.0, min(1.0, (60 - zf) / 50.0))


def headlight(zf):
    return P(-1.0, 1.0, zf)


def draw_member(c, p, t):
    sh = lamp_shade(p["wz"]) * (1.06 if p.get("hero") else 1.0)
    if p["kind"] == "prop":
        {"bag": draw_bag, "bin": draw_bin}.get(p.get("role"), draw_sign)(c, p, t); return
    global _SEAT_PASS
    if p["kind"] == "banc":                                                         # v17 : ombres des assis d'abord, hors découpe (plus d'anneaux autour des chaussures)
        _SEAT_PASS = "shadow"
        c.save(); c.translate(p["x"], p["y"] - 190 * p["s"]); c.scale(p["s"], p["s"])
        seated_bench(c, p, t, sh)
        c.restore(); _SEAT_PASS = "body"
    c.push_group()
    if p["kind"] == "banc":
        c.save(); c.translate(p["x"], p["y"] - 190 * p["s"]); c.scale(p["s"], p["s"])
        seated_bench(c, p, t, sh)
        c.restore()
    else:
        ln_ = p.get("lean0", 0.0) + 0.022 * math.sin(t * 0.8 + 3.1 * p["wz"]) + 0.008 * math.sin(t * 2.3 + p["wz"])     # v20 : balancement plus vivant      # v19 : figurants moins raides : appui sur une jambe, léger balancement (pivot aux pieds)
        c.save(); c.translate(p["x"], p["y"]); c.rotate(ln_); c.translate(-p["x"], -p["y"])
        PS.person(c, p, t, sh)
        c.restore()
    pat = c.pop_group()
    s_ = p["s"]                                                                    # v15 : papier découpé : bord clair de découpe + ombre portée décalée
    c.save(); c.translate(4 * s_, 6 * s_); c.set_source_rgba(0.02, 0.01, 0.05, 0.32); c.mask(pat); c.restore()     # v18 : ombre portée plus courte (moins de contour doublé)
    for (dx_, dy_) in ((-3, 0), (0, -3)):                                           # v20 : bord de découpe réduit (halo de contour visible en zoom)
        c.save(); c.translate(dx_ * s_ * 0.4, dy_ * s_ * 0.4); c.set_source_rgba(0.93, 0.9, 0.84, 0.05); c.mask(pat); c.restore()
    c.set_source(pat); c.paint()
    if p.get("role") == "clope":                                                   # v18 : fumeurs lisibles même petits : braise vive + liseré froid sur la silhouette
        s0 = p["s"]
        c.save(); c.set_operator(cairo.OPERATOR_ADD)
        g = cairo.LinearGradient(0, p["y"] - 700 * s0, 0, p["y"] - 250 * s0)
        g.add_color_stop_rgba(0, 0.7, 0.8, 1.0, 0.16); g.add_color_stop_rgba(1, 0.7, 0.8, 1.0, 0.0)
        c.set_source(g); c.mask(pat)
        c.restore()
    # ---- lumière reçue (masquée par la silhouette du perso) : les persos ne sont plus des autocollants noirs
    s = p["s"]; hgt = 640 * s * (0.8 if p["kind"] == "banc" else 1.0)
    cx_, cy_ = p["x"], p["y"] - hgt * 0.55
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    g = cairo.LinearGradient(0, p["y"] - hgt * 1.05, 0, p["y"])                   # néons de la voûte : le haut (tête, épaules) prend la lumière froide
    g.add_color_stop_rgba(0, 0.62, 0.74, 1.0, 0.13); g.add_color_stop_rgba(0.45, 0.62, 0.74, 1.0, 0.04); g.add_color_stop_rgba(1, 0.62, 0.74, 1.0, 0.0)
    c.set_source(g); c.mask(pat)
    zf = train_front(t); k = train_k(zf)
    if k > 0 and zf > p["wz"]:                                                     # phares de la rame : côté tourné vers la rame éclairé en chaud
        lx, ly = headlight(zf)
        dx, dy = lx - cx_, ly - cy_; d = math.hypot(dx, dy) or 1.0
        ux, uy = dx / d, dy / d
        R_ = 210 * s
        a = 0.16 * k * math.exp(-max(0.0, zf - p["wz"]) / 18.0)          # v16 : moins fort (le noir ne vire plus au brun)
        if p["kind"] == "banc":
            a *= 0.4                                                               # v17 : assis, jambes tournées vers la rame : le pantalon restait brun en M
        g = cairo.LinearGradient(cx_ + ux * R_, cy_ + uy * R_, cx_ - ux * R_ * 0.4, cy_ - uy * R_ * 0.4)
        g.add_color_stop_rgba(0, 1.0, 0.9, 0.72, a); g.add_color_stop_rgba(0.5, 1.0, 0.9, 0.72, a * 0.3); g.add_color_stop_rgba(1, 1.0, 0.9, 0.72, 0)
        c.set_source(g); c.mask(pat)
    ok_ = 0.35 + 0.65 * open_k(t)
    if p.get("hero"):                                                              # v12 : lumière chaude plus serrée (moins délavée), qui monte quand il ouvre les yeux
        g = cairo.RadialGradient(cx_ - 20 * s, cy_ - 170 * s, 10 * s, cx_ - 20 * s, cy_ - 170 * s, 380 * s)     # v13 : centrée plus bas (visage moins brûlé, main éclairée)
        g.add_color_stop_rgba(0, 1.0, 0.66, 0.36, 0.1 * ok_); g.add_color_stop_rgba(1, 1.0, 0.66, 0.36, 0.0)
        c.set_source(g); c.mask(pat)
        g = cairo.LinearGradient(cx_ - 220 * s, 0, cx_ - 20 * s, 0)               # lueur rose de l'affiche LIVE : seulement sur le dos
        g.add_color_stop_rgba(0, 1.0, 0.45, 0.85, 0.07 * ok_); g.add_color_stop_rgba(1, 1.0, 0.45, 0.85, 0.0)
        c.set_source(g); c.mask(pat)
    if p.get("role") == "appel" and "_ph" in p:                                    # v19 : l'écran de son téléphone éclaire son visage (lisible) ; il pulse en même temps que celui du héros
        fx_, fy_ = c.device_to_user(*p["_ph"])
        pul = 0.75 + 0.25 * math.exp(-beat_phase(t)[0] * 3.5)
        g = cairo.RadialGradient(fx_ + 30 * s, fy_ + 10 * s, 5 * s, fx_ + 30 * s, fy_ + 10 * s, 190 * s)
        g.add_color_stop_rgba(0, 0.5, 0.6, 0.95, 0.24 * pul); g.add_color_stop_rgba(0.5, 0.5, 0.6, 0.95, 0.1 * pul); g.add_color_stop_rgba(1, 0.72, 0.82, 1.0, 0.0)
        c.set_source(g); c.mask(pat)
        g = cairo.RadialGradient(cx_, cy_ - 60 * s, 10 * s, cx_, cy_ - 60 * s, 420 * s)   # douche de néon un peu plus forte sur lui (son coin de quai était trop sombre)
        g.add_color_stop_rgba(0, 0.85, 0.8, 1.0, 0.07); g.add_color_stop_rgba(1, 0.85, 0.8, 1.0, 0.0)
        c.set_source(g); c.mask(pat)
        glow(c, fx_ + 10 * s, fy_, 90 * s, (0.6, 0.72, 1.0), 0.12 * pul)
    c.restore()
    if p.get("hero"):                                                              # v12 : contraste, bas du corps dans l'ombre (plus d'aplat clair)
        c.save(); c.set_operator(cairo.OPERATOR_MULTIPLY)
        g = cairo.LinearGradient(0, p["y"] - hgt * 0.4, 0, p["y"])
        g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(1, 0.55, 0.52, 0.66, 0.6 + 0.2 * (1 - ok_))
        c.set_source(g); c.mask(pat)
        c.restore()


def ground_shadows(c, t, zf, hide=()):
    """Ombres au sol : contact sous chaque perso (néons au-dessus) + longue ombre douce poussée vers nous par les phares de la rame."""
    k = train_k(zf)
    for p in [HERO] + OTHERS:
        if p.get("role") in hide:
            continue
        x, z = p["wx"], p["wz"]
        if p["kind"] == "banc":
            x = XL + 0.75
        w = 0.24 if p["kind"] != "prop" else 0.2
        if k > 0.02 and zf > z and p["kind"] != "banc":      # (assis : pas de longue ombre qui passerait sous le banc)
            dx, dz = x - (-1.0), z - zf
            d = math.hypot(dx, dz); ux, uz = dx / d, dz / d
            L = (1.2 + 1.8 * k) * min(1.0, 14.0 / max(1.0, zf - z))
            nx, nz = -uz, ux
            a_ = [(x + nx * w, z + nz * w), (x - nx * w, z - nz * w), (x + ux * L - nx * w * 1.8, z + uz * L - nz * w * 1.8), (x + ux * L + nx * w * 1.8, z + uz * L + nz * w * 1.8)]
            pp = [P(q[0], 0, q[1]) for q in a_]
            a0 = 0.5 * k * (1.0 if p["kind"] != "banc" else 0.6)
            for i_ in range(5):                               # v10 : bords adoucis (5 passes de plus en plus larges), part du contact au sol
                f_ = 0.55 + 0.35 * i_
                a_ = [(x + nx * w * f_ * 0.7, z + nz * w * f_ * 0.7), (x - nx * w * f_ * 0.7, z - nz * w * f_ * 0.7),
                      (x + ux * L - nx * w * 1.8 * f_, z + uz * L - nz * w * 1.8 * f_), (x + ux * L + nx * w * 1.8 * f_, z + uz * L + nz * w * 1.8 * f_)]
                pp = [P(q[0], 0, q[1]) for q in a_]
                g = cairo.LinearGradient(*P(x, 0, z), *P(x + ux * L, 0, z + uz * L))
                g.add_color_stop_rgba(0, 0.03, 0.02, 0.08, a0 / 3.2); g.add_color_stop_rgba(1, 0.03, 0.02, 0.08, 0)
                c.move_to(*pp[0])
                for q in pp[1:]:
                    c.line_to(*q)
                c.close_path(); c.set_source(g); c.fill()
        px, py = P(x, 0, z); s_ = F / zc(x, z)
        c.save(); c.translate(px, py); c.scale(1, 0.3); glow(c, 0, 0, 0.55 * s_, (0.02, 0.01, 0.06), 0.55); c.restore()


def dim_flicker(c, t):
    """Un néon grésille (zone du plafond assombrie par à-coups)."""
    on = 1.0 if (math.sin(t * 19) > -0.2 and int(t * 1.7) % 6) else 0.0
    if on:
        return
    zl = LAMPZ[2]
    pts3 = []
    for xx, zz in ((1.5, zl), (1.95, zl), (1.95, zl + 2.3), (1.5, zl + 2.3)):
        yy = HS + VB * math.sqrt(max(0, 1 - (xx / VA) ** 2)) - 0.04
        pts3.append((xx, yy, zz))
    poly(c, pts3, (0.42, 0.47, 0.6), 0.85, seam=0)


# ------------------------------------------------------------------ v10 : « PARIS · 02:14 » plus lisible (surcharge locale de la légende)
def caption_m(c, t):
    """Comme parking.caption, mais la ligne ville · heure est plus grande, sur une pastille sombre."""
    a = min(1, t / 0.4)
    c.select_font_face(K.FONT_TITLE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL if sys.platform != "win32" else cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(40)                                     # v13 : bandeau discret (ne fait plus maquette)
    line = f"{K.ARTISTE} – {K.MORCEAU}"
    placeholder = K.ARTISTE.strip().lower() in ("", "artiste") or K.MORCEAU.strip().lower() in ("", "titre")   # v14 : jamais de titre de remplacement à l'écran
    e = c.text_extents(line)
    if e.x_advance > W - 220:
        c.set_font_size(40 * (W - 220) / e.x_advance); e = c.text_extents(line)
    note_w = 56
    tw = e.x_advance + note_w
    x, y = (W - tw) / 2, 300
    c.save()
    if placeholder:
        c.set_font_size(36); sub = f"{K.VILLE.upper().replace(chr(95), chr(32))} · {K.HEURE}"
        e2 = c.text_extents(sub); x2 = (W - e2.x_advance) / 2
        c.set_source_rgba(0.03, 0.02, 0.08, 0.55 * a); rrect(c, x2 - 22, y - 40, e2.x_advance + 44, 54, 18); c.fill()   # v17 : pastille : aucun reflet de plafonnier ne mange le « 4 »
        c.move_to(x2, y); c.set_source_rgba(1, 1, 1, 0.92 * a); c.show_text(sub)
        c.restore(); return
    c.set_source_rgba(0.04, 0.03, 0.1, 0.32 * a)
    rrect(c, x - 26, y - 52, tw + 52, 72, 22); c.fill()
    ph, _ = beat_phase(t)
    ny = y - 22 - 8 * math.exp(-ph * 5)
    c.set_source_rgba(0.85, 0.75, 1.0, 0.8 * a)
    c.save(); c.translate(x + 18, ny + 12); c.scale(1.2, 0.9); c.arc(0, 0, 13, 0, 2 * math.pi); c.restore(); c.fill()
    c.rectangle(x + 30, ny - 40, 7, 52); c.fill()
    c.move_to(x + 37, ny - 40); c.curve_to(x + 55, ny - 30, x + 60, ny - 20, x + 52, ny - 8); c.set_line_width(6); c.stroke()
    c.move_to(x + note_w, y); c.set_source_rgba(1, 1, 1, 0.82 * a); c.show_text(line)
    c.set_font_size(36)
    sub = f"{K.VILLE.upper().replace(chr(95), chr(32))} · {K.HEURE}"
    e2 = c.text_extents(sub)
    sx_ = (W - e2.x_advance) / 2
    c.set_source_rgba(0.03, 0.02, 0.08, 0.55 * a); rrect(c, sx_ - 22, y + 30, e2.x_advance + 44, 54, 18); c.fill()
    c.move_to(sx_, y + 70); c.set_source_rgba(1, 1, 1, 0.92 * a); c.show_text(sub)
    c.restore()


solo.caption = caption_m


def cuts_for_m(pattern, durb):
    """v17 : comme solo.cuts_for, mais le 1er plan (N) dure durb['N'] temps au lieu de 14 (accroche plus serrée)."""
    cuts, b = [], 0
    for i in range(400):
        b += durb[pattern[i % len(pattern)]]
        if b >= len(K.BEATS) - 6:
            break
        cuts.append(float(K.BEATS[b]))
    return cuts, [pattern[i % len(pattern)] for i in range(len(cuts) + 1)]


solo.cuts_for = cuts_for_m


# ------------------------------------------------------------------ v16 : panneau voyageurs animé (détail inquiétant qui lance l'histoire)
BOARD_TEX = {m: tex_board(m) for m in ("normal", "glitch", "approche", "quai")}


def board_mode(t):
    """v17 : cohérent avec la rame (train_front) : tunnel vide -> 1 min, rame visible qui arrive -> 0 min, arrêtée -> à quai."""
    u = t % T_CYCLE
    if 10.8 < u < 11.2:                                # bref grésillement au passage à « à quai »
        return "glitch"
    if 11.0 <= u < 19.8:
        return "quai"
    if train_front(t) < 60:
        return "approche"
    return "normal"


def draw_board(c, t):
    bx = -2.45
    for sx_ in (-0.5, 0.5):
        xr_ = bx + sx_ * 1.0
        seg(c, (xr_, 3.7, 13.0), (xr_, HS + VB * math.sqrt(1 - (xr_ / VA) ** 2) - 0.03, 13.0), (0.15, 0.15, 0.2), 4)
    poly(c, [(bx - 1.2, 3.0, 13.0), (bx + 1.2, 3.0, 13.0), (bx + 1.2, 3.75, 13.0), (bx - 1.2, 3.75, 13.0)], (0.08, 0.08, 0.1), line=(INK, 3, 1), seam=0)
    m = board_mode(t)
    tex_on_wall(c, BOARD_TEX[m], (bx - 1.13, 13.0), (bx + 1.13, 13.0), 3.06, 3.69)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow3(c, bx, 3.4, 13.0, 1.8, (1, 0.7, 0.2), 0.12)
    c.restore()


# ------------------------------------------------------------------ plans
def world(c, t, cx, cy, z, blur, bag=True, hide=()):
    """Dessine le monde dans le repère écran (la caméra est déjà appliquée par l'appelant)."""
    zf = train_front(t)
    back = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cb = cairo.Context(back)
    cb.save(); solo.camera(cb, cx, cy, z, t, 0.7)
    cb.set_source_surface(BG, 0, 0); cb.paint()
    dim_flicker(cb, t)
    if "train" not in hide:
        draw_train(cb, t, zf)
    draw_board(cb, t)                                  # v16 : panneau redessiné DEVANT la rame (il pend au-dessus du quai) et animé
    cb.restore()
    if blur:
        k = {0.5: 2, 1: 3}.get(blur, 6)
        small = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // k, H // k)
        sc = cairo.Context(small); sc.scale(1 / k, 1 / k); sc.set_source_surface(back, 0, 0); sc.get_source().set_filter(cairo.FILTER_GOOD); sc.paint()
        c.save(); c.scale(k, k); c.set_source_surface(small, 0, 0); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.paint(); c.restore()
    else:
        c.set_source_surface(back, 0, 0); c.paint()
    c.save(); solo.camera(c, cx, cy, z, t, 0.7)
    hide = tuple(hide) + (() if bag else ("bag",))
    fx_back(c, t, zf)
    ground_shadows(c, t, zf, hide)
    for p in sorted([HERO] + OTHERS, key=lambda q: -q["wz"]):
        if p.get("role") in hide or (p.get("hero") and "hero" in hide):
            continue
        draw_member(c, p, t)
    c.restore()
    paper_grain(c)


def _paper():
    """v15 : grain de papier (fibres basse fréquence + grain fin), gris centré sur 0,5, posé en « overlay »."""
    rg = np.random.default_rng(7)
    lo = rg.normal(0, 1, (H // 24 + 2, W // 24 + 2))
    lo = np.kron(lo, np.ones((24, 24)))[:H, :W]
    k = np.ones(25) / 25.0
    lo = np.apply_along_axis(lambda r: np.convolve(r, k, "same"), 1, lo)
    lo = np.apply_along_axis(lambda r: np.convolve(r, k, "same"), 0, lo)
    hi = rg.normal(0, 1, (H, W))
    fib = np.apply_along_axis(lambda r: np.convolve(r, np.ones(9) / 9.0, "same"), 1, rg.normal(0, 1, (H, W)))
    v = 0.5 + 0.035 * lo / (lo.std() + 1e-6) + 0.03 * hi + 0.03 * fib / (fib.std() + 1e-6)
    g = (np.clip(v, 0, 1) * 255).astype(np.uint8)
    a = np.empty((H, W, 4), np.uint8); a[..., 0] = a[..., 1] = a[..., 2] = g; a[..., 3] = 255
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    np.frombuffer(surf.get_data(), np.uint8).reshape(H, surf.get_stride() // 4, 4)[:, :W] = a
    surf.mark_dirty()
    return surf


PAPER = _paper()


def paper_grain(c, a=0.4):
    c.save(); c.set_operator(cairo.OPERATOR_OVERLAY); c.set_source_surface(PAPER, 0, 0); c.paint_with_alpha(a); c.restore()


def fx_back(c, t, zf):
    """Effets posés sur le quai (sous les persos) : lumière de la rame sur le sol, papiers poussés par le vent, bulle sonore du hero."""
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    k = max(0.0, min(1.0, (60 - zf) / 50.0))
    for z_ in (zf - 2.0, zf - 6.0, zf - 11.0):
        if z_ < ZN + 1:
            continue
        px, py = P(-3.6, 0, z_); s_ = F / zc(-3.6, z_)
        c.save(); c.translate(px, py); c.scale(1, 0.28); glow(c, 0, 0, 2.4 * s_, (1, 0.92, 0.78), 0.20 * k); c.restore()
    bass = fv(K.BASS, t)
    hx, hy, hs = HERO["x"], HERO["y"], HERO["s"]
    glow(c, hx, hy - 330 * hs, 380 * hs, (0.6, 0.45, 1.0), 0.08 + 0.16 * bass)
    glow(c, hx - 40 * hs, hy - 460 * hs, 330 * hs, (1.0, 0.68, 0.38), 0.05 + 0.08 * open_k(t))          # halo chaud derrière lui
    c.restore()
    r = random.Random(11)
    for i in range(0):                                   # papiers qui glissent sur le quai quand la rame arrive
        z0 = 4 + i * 3.1; ph = r.uniform(0, 6)
        z_ = z0 + 1.2 * math.sin(t * 0.9 + ph) + 3.0 * k * ease((t % T_CYCLE) / 11.0)
        x_ = -3.2 + 0.5 * math.sin(t * 1.3 + ph) - 0.2 * i
        px, py, s_ = at(x_, z_)
        c.save(); c.translate(px, py - 4 * s_ * abs(math.sin(t * 2.2 + ph)) * 8); c.rotate(math.sin(t * 2 + ph) * 0.6); c.scale(1, 0.55)
        c.rectangle(-16 * s_ * 1.6, -11 * s_ * 1.6, 32 * s_ * 1.6, 22 * s_ * 1.6); c.set_source_rgba(0.93, 0.92, 0.86, 0.9); c.fill_preserve(); c.set_source_rgba(*INK, 0.7); c.set_line_width(2); c.stroke()
        c.restore()


def shot(cx, cy, z0, z1, blur=0, pan=0.0, bag=True, hide=(), roll=0.0):
    """v20 : roll = inclinaison de caméra (degrés) qui se redresse pendant le plan : moins de plans « posés »."""
    def f(c, t, u):
        z = z0 + (z1 - z0) * ease(u)
        if roll:
            a = math.radians(roll) * (1.0 - 0.6 * ease(u))
            c.translate(W / 2, H / 2); c.rotate(a); c.scale(1.0 + abs(a) * 2.0, 1.0 + abs(a) * 2.0); c.translate(-W / 2, -H / 2)
        world(c, t, cx + pan * (ease(u) - 0.5), cy, z, blur, bag, hide)
    return f


HX, HYY, _s = at(-5.80, 5.6)
T_LEAD = 6.0 - float(K.BEATS[N_B])                     # v16 : T vient en 2e (après N) mais montre la même arrivée ; v13 : le plan T montre la rame avec 6 s d'avance : elle surgit du tunnel dès la 1re seconde


def shot_train(c, t, u):
    """v13 : OUVERTURE. Gros plan sur la bouche du tunnel : la rame surgit phares allumés, éblouit, puis la caméra recule."""
    tt = t + T_LEAD
    cx, cy, z = 1030, 1075, 3.3 + (1.6 - 3.3) * ease(u)          # v14 : décalé pour ne plus couper « 1 min »
    world(c, tt, cx, cy, z, 0, hide=("clope", "listen2", "sign", "bin", "hero", "appel", "bag"))
    zf = train_front(tt)
    c.save(); solo.camera(c, cx, cy, z, tt, 0.7); c.set_operator(cairo.OPERATOR_ADD)
    for dx_ in (-0.55, 0.55):                                                     # deux phares, halo qui grossit en approchant
        hx_, hy_ = P(-1.0 + dx_, 0.75, zf)
        glow(c, hx_, hy_, (24 + 600 / max(6.0, zf)) * (1 + 0.25 * fv(K.BASS, t)), (1.0, 0.95, 0.82), 0.42)     # v17 : les phares cognent sur les basses
    hx_, hy_ = P(-1.0, 0.9, zf)
    glow(c, hx_, hy_, 80 + 1500 / max(6.0, zf), (1.0, 0.9, 0.75), min(0.22, 4.0 / max(6.0, zf)))   # v15 : plus d'arc de halo fantôme
    c.restore()

def shot_noir(c, t, u):
    """v16/v17 : OUVERTURE. Gros plan C du héros, yeux fermés, écouteurs, visage net et éclairé dès la 1re image ; autour, le noir.
    Les phares de la rame montent dans son dos et cognent sur les temps (la rame arrive en rythme) ; cut sur T au temps suivant."""
    N_SHOT(c, t, u)
    a = 0.82 * (1 - ease((u - 0.8) / 0.2))
    if a > 0.01:
        g = cairo.RadialGradient(NOIR_C[0], NOIR_C[1], 230, NOIR_C[0], NOIR_C[1], 720)
        g.add_color_stop_rgba(0, 0.01, 0.01, 0.03, 0.0); g.add_color_stop_rgba(0.5, 0.01, 0.01, 0.03, a * 0.6); g.add_color_stop_rgba(1, 0.01, 0.01, 0.03, a)
        c.set_source(g); c.paint()
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, NOIR_C[0] + 20, NOIR_C[1] - 20, 210, (1.0, 0.72, 0.5), 0.10)                        # lumière douce sur le visage (lisible tout de suite)
    ph_, _ = beat_phase(t); hit = math.exp(-ph_ * 6.0)
    k = ease((u - 0.1) / 0.6)                                                                   # phares qui approchent (droite = côté tunnel)
    glow(c, W + 40, NOIR_C[1] - 60, 260 + 380 * k, (1.0, 0.93, 0.8), (0.12 + 0.3 * hit) * k)
    c.restore()


NOIR_C = (515, 950)
N_SHOT = shot(528, 1050, 3.05, 3.6, 2, 0, hide=("phone",), roll=-1.2)     # v19 : comme C, mais on garde au fond le gars du banc d'à côté, téléphone à l'oreille (c'est lui qui appelle)

SHOTS = {
    "N": shot_noir,
    "T": shot_train,
    "O": shot(555, 1077, 6.2, 3.6, 2, 0, hide=("appel", "phone")),         # v16 : recadré, la main ne frôle plus le bord         # v12 : ouverture, très gros plan, les yeux s'ouvrent sur le temps puis on recule
    "W": shot(800, 1000, 1.18, 1.42, 0, 60, roll=1.6),                     # v20 : travellings plus amples + inclinaison qui se redresse
    "M": shot(640, 1150, 1.8, 2.1, 1, 40, hide=("clope", "listen2", "sign", "train"), roll=-1.4),       # v13 : plus de bout de rame coupé net
    "L": shot(1170, 1000, 2.1, 2.45, 0, -60, False, hide=("talker", "clope", "bin"), roll=2.0),
    "C": shot(528, 1050, 3.2, 3.5, 2, 0, hide=("appel", "phone")),
    "R": shot(688, 1068, 3.1, 3.6, 0.5, 30, False, hide=("hero", "clope", "listen2", "sign", "train"), roll=-1.8),
    "F": shot(965, 1000, 2.05, 2.45, 1, 40, False, hide=("bin", "appel", "phone"), roll=1.4),
}
_CYC = ["W", "M", "L", "C", "R", "F", "W", "C", "L", "M", "R", "C"]
PATTERN = ["N", "T", "O"] + _CYC * 6                     # v16 : ouverture sur le gros plan du héros dans le noir (N), une seule fois
DURB = {"N": N_B, "T": T_B, "O": 10, "W": 12, "M": 10, "L": 8, "C": 10, "R": 8, "F": 6}


def planche(out, t_train=None):
    """Grille 4x2 : T (ouverture : la rame surgit) O (yeux qui s'ouvrent) W M / L C R F."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    names = ["N", "T", "O", "W", "M", "L", "C", "R", "F"]
    ts = {"N": 3.06, "T": float(K.BEATS[N_B]) + 0.8, "O": T_OPEN + 0.5, "W": 11.8, "M": 12.4, "L": 13.4, "C": 14.2, "R": 15.0, "F": 16.0}     # v18 : temps croissants : la rame arrive (T, O) puis reste à quai     # v14 : W et L montrent les portes ouvertes, C le regard levé
    us = {"T": 0.12, "O": 0.08, "N": 0.55}
    cols, rows = 3, 3
    S = cairo.ImageSurface(cairo.FORMAT_RGB24, cols * 540, rows * 960)
    sc = cairo.Context(S)
    for i, n in enumerate(names):
        t = ts[n] if (t_train is None or n in ("N", "T", "O")) else t_train
        c = cairo.Context(surf)
        c.set_source_rgb(0.04, 0.035, 0.07); c.paint()
        c.save(); SHOTS[n[0]](c, t, us.get(n, 0.5)); c.restore()
        c.save(); c.set_operator(cairo.OPERATOR_ADD)
        glow(c, W * 0.5, H * 0.55, 700, (0.6, 0.3, 1), 0.03 + 0.07 * fv(K.BASS, t)); c.restore()
        solo.caption(c, t)
        g = cairo.RadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1150)
        g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.55)
        c.set_source(g); c.paint()
        surf.flush()
        pd = os.path.splitext(os.path.abspath(out))[0] + "_plans"
        os.makedirs(pd, exist_ok=True)
        surf.write_to_png(os.path.join(pd, f"{n}.png"))
        sc.save(); sc.translate((i % cols) * 540, (i // cols) * 960); sc.scale(0.5, 0.5); sc.set_source_surface(surf, 0, 0); sc.paint(); sc.restore()
    S.write_to_png(out)


if __name__ == "__main__":
    if "--planche" in sys.argv:
        i = sys.argv.index("--planche")
        planche(sys.argv[i + 1], float(sys.argv[i + 2]) if len(sys.argv) > i + 2 and not sys.argv[i + 2].startswith("--") else None)
    else:
        solo.run("metro", SHOTS, PATTERN, DURB, tint=(0.55, 0.7, 1.0))
