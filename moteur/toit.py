"""Scénario « toit » : un toit-terrasse parisien la nuit (2h14), un gars en écouteurs assis sur le muret, ses potes autour.

Même principe que parking.py (papier découpé, cairo), base commune : solo.py.
Usage :
  python toit.py video.mp4 <durée>                 -> vidéo (non utilisé en phase planches)
  python toit.py x.mp4 60 --planche NOM            -> planche (6 plans W M L C R F) dans le dossier courant : NOM.png + NOM_<plan>.png
Nécessite drive.npz dans le dossier courant (comme les autres scénarios).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
PLANCHE = None
if "--planche" in sys.argv:                           # mode planche : on fabrique les images des 6 plans puis on les assemble
    i = sys.argv.index("--planche")
    PLANCHE = sys.argv[i + 1]
    sys.argv = [sys.argv[0], "toit.mp4", "60", "--shots"]
os.environ.setdefault("LOOK_SEED", "toit")
os.environ.setdefault("VILLE", "paris")

import math, random, glob
import cairo
import solo as S
import parking as K
import persos as PS
import mains as MN                                      # 9 déc. : mains communes (poses : relax, poing, tél, clope)
from parking import W, H, INK, piece, circle, ell, rrect, limb, glow, lit, fv, BASS, ease

WW, WH = 2400, 2700
PAR_TOP, PAR_BASE = 1560, 1880            # haut du muret (assise du hero) / pied du muret (sol du toit)
VP = (1250, 880)                           # point de fuite des joints de zinc du sol
EIF = (1640, 1400, 760)                    # x, pied, hauteur de la tour Eiffel
CHIM_X, CHIM_TOP, CHIM_BASE = 80, 1110, 1950
DOOR_X = 2070
LAMP = (2092, 1440)                                     # v11 : lampe cage, sur le mur à gauche de la porte

ZINC = (0.2, 0.24, 0.36)
BRICK = (0.34, 0.17, 0.17)


# ============================================================================ petits éléments de décor
def antenna(c, x, y, h, seed=0, col=(0.05, 0.04, 0.1), dish=False, lw=3.0):
    """Antenne TV « râteau » : mât, traverses de longueurs décroissantes, haubans."""
    r = random.Random(seed)
    c.set_source_rgb(*col); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x, y); c.line_to(x, y - h); c.stroke()
    n = 5
    for k in range(n):
        yy = y - h + 8 + k * h * 0.075
        L = (0.42 - 0.07 * k) * h * 0.55 + 6
        c.move_to(x - L, yy); c.line_to(x + L, yy); c.stroke()
        c.move_to(x - L, yy - 5); c.line_to(x - L, yy + 5); c.move_to(x + L, yy - 5); c.line_to(x + L, yy + 5); c.stroke()
    c.move_to(x, y - h * 0.62); c.line_to(x + h * 0.14, y - h * 0.5); c.set_line_width(lw * 0.8); c.stroke()
    if dish:
        c.save(); c.translate(x + h * 0.26, y - h * 0.4); c.rotate(-0.3)
        piece(c, lambda: ell(c, 0, 0, h * 0.13, h * 0.1), (0.62, 0.62, 0.68), lw=2.4, shadow=False)
        c.set_source_rgba(0.1, 0.1, 0.18, 0.55); ell(c, -h * 0.02, h * 0.005, h * 0.1, h * 0.075); c.fill()
        c.move_to(0, 0); c.line_to(-h * 0.1, h * 0.12); c.set_source_rgb(*col); c.set_line_width(lw); c.stroke()
        piece(c, lambda: circle(c, -h * 0.1, h * 0.12, 5), (0.7, 0.7, 0.75), lw=2, shadow=False)
        c.restore()
        c.move_to(x, y - h * 0.38); c.line_to(x + h * 0.26, y - h * 0.4); c.set_source_rgb(*col); c.set_line_width(lw); c.stroke()


def chimney(c, x, yb, w, h, pots=2, brick=BRICK, seed=0, cap=ZINC, outline=3.0, seams=True):
    """Souche de cheminée en brique : fût, lisse de couronnement en zinc, mitrons (pots)."""
    r = random.Random(seed)
    piece(c, lambda: c.rectangle(x, yb - h, w, h), brick, lw=outline, shadow=False)
    if seams:
        c.save(); c.rectangle(x, yb - h, w, h); c.clip()
        rows = max(2, int(h // 16))
        for j in range(rows):
            yy = yb - h + j * 16
            c.move_to(x, yy); c.line_to(x + w, yy)
        c.set_source_rgba(0, 0, 0, 0.22); c.set_line_width(1.6); c.stroke()
        for j in range(rows):
            off = 0 if j % 2 else 14
            xx = x + off
            while xx < x + w:
                c.move_to(xx, yb - h + j * 16); c.line_to(xx, yb - h + j * 16 + 16); xx += 28
        c.set_source_rgba(0, 0, 0, 0.14); c.set_line_width(1.4); c.stroke()
        g = cairo.LinearGradient(x, 0, x + w, 0)
        g.add_color_stop_rgba(0, 0.7, 0.6, 1, 0.16); g.add_color_stop_rgba(0.3, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0.1, 0.4)
        c.set_source(g); c.paint(); c.restore()
    piece(c, lambda: rrect(c, x - w * 0.08, yb - h - w * 0.12, w * 1.16, w * 0.14, 3), lit(cap, 1.25), lw=outline, shadow=False)      # couronnement zinc
    pw = w / (pots + 0.6)
    for k in range(pots):
        px = x + (k + 0.8) * w / (pots + 0.6) - pw * 0.5 + pw * 0.1
        ph = w * (0.34 + 0.08 * r.random())
        def pot():
            c.move_to(px, yb - h - w * 0.12); c.line_to(px + pw * 0.8, yb - h - w * 0.12)
            c.line_to(px + pw * 0.72, yb - h - w * 0.12 - ph); c.line_to(px + pw * 0.08, yb - h - w * 0.12 - ph); c.close_path()
        piece(c, pot, (0.5, 0.27, 0.2), lw=outline * 0.8, shadow=False)
        piece(c, lambda: rrect(c, px - pw * 0.04, yb - h - w * 0.12 - ph - 7, pw * 0.88, 9, 3), (0.58, 0.32, 0.23), lw=outline * 0.7, shadow=False)


def zinc_roof_slope(c, pts, col=ZINC, seam_dx=18, seed=0, lw=3.0):
    """Pan de toit en zinc : forme + joints debout + reflet de lune."""
    def path():
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.close_path()
    piece(c, path, col, lw=lw, shadow=False)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    c.save(); path(); c.clip()
    x = min(xs)
    while x < max(xs):
        c.move_to(x, min(ys) - 4); c.line_to(x, max(ys) + 4); x += seam_dx
    c.set_source_rgba(0.04, 0.04, 0.12, 0.35); c.set_line_width(1.6); c.stroke()
    g = cairo.LinearGradient(0, min(ys), 0, max(ys))
    g.add_color_stop_rgba(0, 0.75, 0.8, 1, 0.22); g.add_color_stop_rgba(0.5, 0.75, 0.8, 1, 0.04); g.add_color_stop_rgba(1, 0, 0, 0.1, 0.3)
    c.set_source(g); c.paint(); c.restore()


def dormer(c, x, yb, w, h, lit_on, col=ZINC, seed=0, lw=2.6):
    """Lucarne (chien-assis) : petite façade, fenêtre, toit de zinc à deux pans."""
    piece(c, lambda: c.rectangle(x, yb - h, w, h), lit(col, 0.7), lw=lw, shadow=False)
    wx, wy, ww, wh = x + w * 0.2, yb - h * 0.86, w * 0.6, h * 0.72
    if lit_on:
        g = cairo.LinearGradient(0, wy, 0, wy + wh)
        g.add_color_stop_rgb(0, 1, 0.82, 0.45); g.add_color_stop_rgb(1, 1, 0.64, 0.28)
        piece(c, lambda: c.rectangle(wx, wy, ww, wh), g, lw=lw * 0.8, shadow=False)
        c.move_to(wx + ww / 2, wy); c.line_to(wx + ww / 2, wy + wh); c.move_to(wx, wy + wh * 0.42); c.line_to(wx + ww, wy + wh * 0.42)
        c.set_source_rgba(0.2, 0.1, 0.05, 0.8); c.set_line_width(2); c.stroke()
    else:
        piece(c, lambda: c.rectangle(wx, wy, ww, wh), (0.09, 0.09, 0.2), lw=lw * 0.8, shadow=False)
        c.move_to(wx + ww / 2, wy); c.line_to(wx + ww / 2, wy + wh); c.set_source_rgba(0.5, 0.55, 0.8, 0.3); c.set_line_width(2); c.stroke()
    piece(c, lambda: (c.move_to(x - 5, yb - h), c.line_to(x + w / 2, yb - h - w * 0.32), c.line_to(x + w + 5, yb - h), c.close_path()), lit(col, 1.15), lw=lw, shadow=False)


def mansard(c, x, w, ye, rh, face_col, seed, rows=True, win_p=0.4, col=ZINC, lw=3.0, out=None, bottom=1900, chim=True, ants=True, dorm=True):
    """Immeuble haussmannien vu de loin : façade sombre en bas, toit mansardé en zinc, lucarnes, souches, antennes."""
    r = random.Random(seed)
    piece(c, lambda: c.rectangle(x, ye, w, bottom - ye), face_col, lw=lw, shadow=False)
    if rows:
        for j in range(int((bottom - ye) // 58) + 1):
            yy = ye + 22 + j * 58
            if yy > bottom - 40:
                break
            for i in range(int(w // 46)):
                xx = x + 14 + i * 46
                on = r.random() < win_p
                if on:
                    c.rectangle(xx, yy, 20, 32); c.set_source_rgb(*lit((1, 0.78, 0.4), r.uniform(0.65, 1.0))); c.fill()
                    if out is not None:
                        out.append((xx, yy, 20, 32))
                else:
                    c.rectangle(xx, yy, 20, 32); c.set_source_rgb(*lit(face_col, 0.55)); c.fill()
        piece(c, lambda: c.rectangle(x - 4, ye - 2, w + 8, 12), lit(face_col, 1.5, 0.03), lw=lw * 0.8, shadow=False)           # corniche
    ins = min(w * 0.18, 50)
    zinc_roof_slope(c, [(x - 4, ye - 2), (x + ins, ye - rh), (x + w - ins, ye - rh), (x + w + 4, ye - 2)], col, 16, seed, lw)
    zinc_roof_slope(c, [(x + ins, ye - rh), (x + ins + 14, ye - rh - rh * 0.22), (x + w - ins - 14, ye - rh - rh * 0.22), (x + w - ins, ye - rh)], lit(col, 0.9), 16, seed, lw)
    top = ye - rh - rh * 0.22
    if dorm:
        n = max(1, int(w // 100))
        for k in range(n):
            dx = x + ins * 0.6 + (k + 0.5) * (w - ins * 1.2) / n - 17
            dormer(c, dx, ye - 6 - (dx - x) * 0 , 34, 34 * 1.2, r.random() < 0.5, col, seed + k)
            if out is not None and False:
                out.append((dx, ye - 40, 34, 40))
    if chim:
        for k in range(r.choice([1, 1, 2])):
            cx = x + w * r.uniform(0.2, 0.75)
            chimney(c, cx, top + 10, 30, r.uniform(40, 80), pots=r.choice([1, 2, 2, 3]), seed=seed + k, outline=2.4, seams=False)
    if ants and r.random() < 0.55:
        antenna(c, x + w * r.uniform(0.3, 0.8), top + 6, r.uniform(70, 105), seed, dish=r.random() < 0.18, lw=2.4)
    return top


# ============================================================================ tour Eiffel, repères
def eiffel(c, x, base, Ht, lit_on=True):
    hw0 = 150 * Ht / 760.0
    hwf = lambda u: 3 + hw0 * math.exp(-3.3 * u)
    ya = lambda u: base - u * Ht
    ua = 0.12

    def sil():
        c.new_sub_path()
        c.move_to(x, ya(1.1))
        for i in range(0, 41):
            u = 1 - i / 40 * 1.0
            if u > 1:
                continue
            c.line_to(x + hwf(u) * (0.2 if u > 0.98 else 1), ya(u)) if i else None
        c.line_to(x + hw0 + 3, base)
        c.line_to(x + hw0 * 0.55, base)
        c.curve_to(x + hw0 * 0.5, ya(ua * 1.55), x - hw0 * 0.5, ya(ua * 1.55), x - hw0 * 0.55, base)
        c.line_to(x - hw0 - 3, base)
        for i in range(0, 41):
            u = i / 40
            c.line_to(x - hwf(u) * (0.2 if u > 0.98 else 1), ya(u))
        c.close_path()

    # v10 : tour DORÉE et brillante (inspiration paris.py / vidéo INO) : corps doré en dégradé, treillis brun, étages lumineux
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, x, ya(0.42), Ht * 0.85, (1, 0.66, 0.28), 0.22)
    glow(c, x, ya(0.3), Ht * 0.45, (1, 0.75, 0.4), 0.18)
    c.restore()
    c.move_to(x, ya(1.0)); c.line_to(x, ya(1.09)); c.set_source_rgb(0.95, 0.8, 0.5); c.set_line_width(5); c.stroke()
    g = cairo.LinearGradient(x - hw0, 0, x + hw0, 0)
    g.add_color_stop_rgb(0, 0.86, 0.52, 0.18); g.add_color_stop_rgb(0.5, 1.0, 0.8, 0.42); g.add_color_stop_rgb(1, 0.84, 0.5, 0.16)
    piece(c, sil, g, lw=3.0, shadow=False)
    c.save(); sil(); c.clip()
    gv = cairo.LinearGradient(0, ya(1.0), 0, base)                       # sommet plus pâle, pied plus chaud (éclairage doré de la tour)
    gv.add_color_stop_rgba(0, 1, 0.95, 0.75, 0.25); gv.add_color_stop_rgba(0.6, 1, 0.9, 0.6, 0.0); gv.add_color_stop_rgba(1, 0.9, 0.45, 0.1, 0.25)
    c.set_source(gv); c.paint()
    secs = [0.0, ua, 0.19, 0.37, 0.56, 0.78, 1.0]
    for (u1, u2) in zip(secs[:-1], secs[1:]):                            # croisillons du treillis (brun doré)
        n = max(2, int((u2 - u1) * Ht / 26))
        for k in range(n):
            ua_, ub_ = u1 + (u2 - u1) * k / n, u1 + (u2 - u1) * (k + 1) / n
            c.move_to(x - hwf(ua_), ya(ua_)); c.line_to(x + hwf(ub_), ya(ub_))
            c.move_to(x + hwf(ua_), ya(ua_)); c.line_to(x - hwf(ub_), ya(ub_))
    c.set_source_rgba(0.42, 0.2, 0.06, 0.7); c.set_line_width(2.0); c.stroke()
    for i in range(1, 26):                                                # traverses
        u = i / 26 * 0.97
        c.move_to(x - hwf(u), ya(u)); c.line_to(x + hwf(u), ya(u))
    c.set_source_rgba(0.42, 0.2, 0.06, 0.45); c.set_line_width(1.6); c.stroke()
    for sgn in (-1, 1):                                                   # arêtes très claires (les montants qui brillent)
        c.move_to(x + sgn * hwf(0), base)
        for i in range(0, 31):
            u = i / 30
            c.line_to(x + sgn * hwf(u), ya(u))
        c.set_source_rgba(1, 0.95, 0.75, 0.9); c.set_line_width(3.2); c.stroke()
    c.restore()
    for (u, ext, th) in ((0.19, 1.14, 13), (0.37, 1.1, 11), (0.78, 1.5, 9)):   # étages : bandes lumineuses
        w_ = hwf(u) * ext + 4
        c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, x, ya(u), w_ * 1.6, (1, 0.75, 0.4), 0.3); c.restore()
        piece(c, lambda: c.rectangle(x - w_, ya(u) - th / 2, 2 * w_, th), (1, 0.84, 0.52), lw=2.6, shadow=False)
    piece(c, lambda: c.rectangle(x - hwf(0.985) - 5, ya(0.99) - 5, 2 * hwf(0.985) + 10, 11), (1, 0.88, 0.6), lw=2.4, shadow=False)


def eiffel_dyn(c, t):
    x, base, Ht = EIF
    top = (x, base - Ht * 1.09)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    r = random.Random(77)
    hw0 = 150 * Ht / 760.0
    for i in range(150):                                 # v10 : scintillement permanent (choix assumé, même à 2h14) : éclats blancs dorés
        u = r.uniform(0.03, 0.97); side = r.uniform(-0.95, 0.95)
        px = x + side * (3 + hw0 * math.exp(-3.3 * u)); py = base - u * Ht
        cyc = (t * 2.2 + i * 0.137 + r.random()) % 1.4
        if cyc < 0.22:
            a = math.sin(cyc / 0.22 * math.pi)
            glow(c, px, py, 16, (1, 0.92, 0.7), 0.7 * a)
            circle(c, px, py, 3.0); c.set_source_rgba(1, 1, 1, a); c.fill()
    # phare : deux faisceaux qui tournent
    ang = t * 0.9
    for k in (0, 1):
        a = ang + k * math.pi
        ca = math.cos(a)
        L = 380 * ca
        alpha = 0.32 * abs(ca) ** 0.9
        if alpha > 0.03:
            gx = top[0] + L
            g = cairo.LinearGradient(top[0], top[1], gx, top[1] - 26)
            g.add_color_stop_rgba(0, 1, 0.97, 0.85, alpha); g.add_color_stop_rgba(1, 1, 0.97, 0.85, 0)
            c.move_to(top[0], top[1] - 2); c.line_to(gx, top[1] - 26 - 16 * abs(ca)); c.line_to(gx, top[1] - 26 + 16 * abs(ca)); c.line_to(top[0], top[1] + 2); c.close_path()
            c.set_source(g); c.fill()
    glow(c, top[0], top[1], 60, (1, 0.95, 0.8), 0.6)                    # v23 : phare constant (la tour a la même lumière dans tous les plans)
    c.restore()


def sacre_coeur(c, x, base):
    """Dômes de la basilique, éclairés en blanc-lilas, sur la butte."""
    cream = (0.8, 0.76, 0.9)
    piece(c, lambda: ell(c, x, base + 20, 230, 70), (0.2, 0.15, 0.3), lw=3, shadow=False)
    piece(c, lambda: c.rectangle(x - 80, base - 60, 160, 70), lit(cream, 0.85), lw=3, shadow=False)
    for (dx, r_, hh) in ((-62, 20, 40), (62, 20, 40), (0, 26, 56)):
        piece(c, lambda: (c.move_to(x + dx - r_, base - 58), c.curve_to(x + dx - r_, base - 58 - hh * 1.6, x + dx + r_, base - 58 - hh * 1.6, x + dx + r_, base - 58), c.close_path()), cream, lw=3, shadow=False)
    piece(c, lambda: (c.move_to(x - 36, base - 60), c.curve_to(x - 36, base - 60 - 150, x + 36, base - 60 - 150, x + 36, base - 60), c.close_path()), lit(cream, 1.08), lw=3, shadow=False)
    piece(c, lambda: c.rectangle(x - 14, base - 118, 28, 60), lit(cream, 0.95), lw=3, shadow=False)
    piece(c, lambda: (c.move_to(x - 16, base - 118), c.curve_to(x - 16, base - 190, x + 16, base - 190, x + 16, base - 118), c.close_path()), lit(cream, 1.1), lw=3, shadow=False)
    c.move_to(x, base - 175); c.line_to(x, base - 205); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    for k in range(5):
        c.rectangle(x - 70 + k * 30, base - 40, 10, 26); c.set_source_rgba(0.2, 0.15, 0.3, 0.6); c.fill()
    glow(c, x, base - 100, 200, (0.9, 0.85, 1), 0.12)


def montparnasse(c, x, base):
    piece(c, lambda: rrect(c, x - 28, base - 330, 56, 340, 18), (0.12, 0.1, 0.22), lw=3, shadow=False)
    r = random.Random(3)
    for j in range(24):
        for i in range(3):
            if r.random() < 0.45:
                c.rectangle(x - 22 + i * 15, base - 316 + j * 13, 8, 6); c.set_source_rgba(1, 0.8, 0.45, 0.8); c.fill()
    c.move_to(x, base - 330); c.line_to(x, base - 372); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()


def invalides(c, x, base):
    gold = (0.9, 0.7, 0.3)
    piece(c, lambda: c.rectangle(x - 54, base - 40, 108, 48), (0.18, 0.14, 0.26), lw=3, shadow=False)
    piece(c, lambda: c.rectangle(x - 34, base - 78, 68, 40), (0.2, 0.16, 0.28), lw=3, shadow=False)
    piece(c, lambda: (c.move_to(x - 32, base - 78), c.curve_to(x - 34, base - 150, x + 34, base - 150, x + 32, base - 78), c.close_path()), gold, lw=3, shadow=False)
    c.save(); c.translate(x, base - 120); c.scale(1, 1)
    for k in range(-3, 4):
        c.move_to(0, -20); c.curve_to(k * 8, -10, k * 10, 5, k * 11, 38)
    c.set_source_rgba(0.5, 0.3, 0.1, 0.5); c.set_line_width(1.5); c.stroke(); c.restore()
    piece(c, lambda: c.rectangle(x - 7, base - 140, 14, 18), gold, lw=2.5, shadow=False)
    c.move_to(x, base - 140); c.line_to(x, base - 176); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    glow(c, x, base - 110, 130, (1, 0.8, 0.4), 0.12)


# ============================================================================ décor lointain (FAR)
TWINK = []                                               # fenêtres qui s'allument / s'éteignent (x, y, w, h)
FARW = 2400


def moon(f):
    glow(f, 780, 700, 300, (0.95, 0.9, 1), 0.2)
    piece(f, lambda: circle(f, 780, 700, 64), (0.97, 0.95, 0.86), lw=3, shadow=False)
    for (dx, dy, rx, ry) in ((-20, -14, 14, 11), (18, 10, 18, 13), (-6, 26, 9, 7), (22, -26, 7, 6)):
        f.set_source_rgba(0.72, 0.7, 0.66, 0.45); ell(f, 780 + dx, 700 + dy, rx, ry); f.fill()


def build_far(surf, surf_tower=None, surf_front=None):
    f = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, 1800)
    g.add_color_stop_rgb(0.0, 0.02, 0.025, 0.085); g.add_color_stop_rgb(0.3, 0.07, 0.06, 0.2); g.add_color_stop_rgb(0.52, 0.2, 0.12, 0.33)
    g.add_color_stop_rgb(0.68, 0.5, 0.26, 0.4); g.add_color_stop_rgb(0.78, 0.8, 0.45, 0.42); g.add_color_stop_rgb(1.0, 0.45, 0.22, 0.33)
    f.set_source(g); f.rectangle(-50, -50, WW + 100, 2300); f.fill()
    r = random.Random(11)
    for _ in range(150):
        y = r.uniform(0, 1150)
        f.set_source_rgba(1, 1, 1, r.uniform(0.1, 0.65) * (1 - y / 1250)); circle(f, r.uniform(0, WW), y, r.uniform(1.0, 2.5)); f.fill()
    # voile de nuages de papier lavés par la lueur de la ville
    for (cx_, cy_, w_, h_, a_) in ((560, 880, 700, 36, 0.12), (1500, 760, 900, 30, 0.1), (1950, 980, 640, 28, 0.13), (300, 1060, 520, 24, 0.12)):
        f.set_source_rgba(0.85, 0.6, 0.85, a_); ell(f, cx_, cy_, w_ / 2, h_); f.fill()
        f.set_source_rgba(0.9, 0.7, 0.9, a_ * 0.8); ell(f, cx_ + w_ * 0.22, cy_ - h_ * 0.6, w_ * 0.28, h_ * 0.7); f.fill()
    # lune : v11, dessinée nette dans far() (elle était pixelisée une fois floutée)
    # --- couche 3 : tout au loin (brume violette)
    far_col = (0.23, 0.15, 0.36)
    x = -40
    r = random.Random(5)
    pts = [(-60, 1260)]                                  # v18 : ligne d'horizon lointaine continue (toits en pente douce), plus de créneaux
    while x < WW + 60:
        w_ = r.uniform(160, 280); h_ = r.uniform(70, 110)
        pts += [(x + w_ * 0.15, 1330 - h_ - 22), (x + w_ * 0.85, 1330 - h_ - 22)]
        x += w_
    f.move_to(*pts[0])
    for i in range(1, len(pts)):
        (ax, ay), (bx, by) = pts[i - 1], pts[i]
        f.curve_to(ax + (bx - ax) * 0.5, ay, ax + (bx - ax) * 0.5, by, bx, by)
    f.line_to(WW + 60, 2300); f.line_to(-60, 2300); f.close_path()
    f.set_source_rgb(*lit(far_col, 1.06, 0.005)); f.fill()
    sacre_coeur(f, 980, 1316)                            # v11 : déplacés pour qu'on les voie dans le plan large W
    montparnasse(f, 1420, 1380)
    invalides(f, 1960, 1385)
    f.set_source_rgb(*far_col)
    # brume entre les plans
    def haze(y0, y1, a, col=(0.62, 0.32, 0.45)):
        g_ = cairo.LinearGradient(0, y0, 0, y1)
        g_.add_color_stop_rgba(0, *col, 0); g_.add_color_stop_rgba(1, *col, a)
        f.set_source(g_); f.rectangle(-50, y0, WW + 100, y1 - y0); f.fill()
    haze(1130, 1420, 0.5)
    # --- tour Eiffel (devant la brume lointaine) : sur sa propre couche (v10), moins floutée que le reste pour rester brillante
    eiffel(cairo.Context(surf_tower) if surf_tower is not None else f, *EIF)
    if surf_front is not None:
        f = cairo.Context(surf_front)
    haze(1250, 1420, 0.22, (0.55, 0.28, 0.42))
    # --- couche 2 : immeubles moyens
    r = random.Random(21)
    x = -60
    while x < WW + 60:
        w_ = r.uniform(190, 300)
        mansard(f, x, w_, r.uniform(1410, 1460), r.uniform(50, 78), (0.14, 0.11, 0.25), r.randint(0, 99999), True, 0.35, (0.17, 0.2, 0.34), 3.0, TWINK, 1900)
        x += w_ - 2
    haze(1380, 1560, 0.3, (0.4, 0.2, 0.36))
    # --- couche 1 : toits les plus proches (plus grands, plus sombres)
    r = random.Random(31)
    x = -90
    while x < WW + 100:
        w_ = r.uniform(280, 420)
        mansard(f, x, w_, r.uniform(1500, 1540), r.uniform(70, 100), (0.1, 0.085, 0.2), r.randint(0, 99999), True, 0.3, (0.16, 0.19, 0.31), 3.4, TWINK, 2300, True, True)
        x += w_ - 3
    g = cairo.LinearGradient(0, 1500, 0, 2200)
    g.add_color_stop_rgb(0, 0.09, 0.075, 0.17); g.add_color_stop_rgb(1, 0.04, 0.03, 0.09)
    f.set_source(g); f.rectangle(-50, 1560, WW + 100, 800); f.fill()


# ============================================================================ décor proche (NEAR)
def stone_wall(c, x0, x1, y0, y1, col, seed=1):
    piece(c, lambda: c.rectangle(x0, y0, x1 - x0, y1 - y0), col, lw=3, shadow=False)
    r = random.Random(seed)
    c.save(); c.rectangle(x0, y0, x1 - x0, y1 - y0); c.clip()
    row_h = 66
    j = 0
    y = y0
    while y < y1:
        c.move_to(x0, y); c.line_to(x1, y)
        y += row_h
    c.set_source_rgba(0.03, 0.02, 0.1, 0.5); c.set_line_width(2.6); c.stroke()
    y = y0; j = 0
    while y < y1:
        xx = x0 + (0 if j % 2 else 90) + r.uniform(0, 30)
        while xx < x1:
            c.move_to(xx, y); c.line_to(xx, y + row_h); xx += r.uniform(150, 230)
        y += row_h; j += 1
    c.set_source_rgba(0.03, 0.02, 0.1, 0.4); c.set_line_width(2.2); c.stroke()
    for _ in range(120):                                               # grain de la pierre
        c.set_source_rgba(*(0.9, 0.85, 1.0), r.uniform(0.02, 0.06)); ell(c, r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(6, 22), r.uniform(3, 8)); c.fill()
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgba(0, 0.8, 0.7, 1, 0.1); g.add_color_stop_rgba(1, 0, 0, 0.08, 0.5)
    c.set_source(g); c.paint(); c.restore()


def planter(c, x, y, w, seed=0):
    """Bac à plantes en zinc, buissons."""
    r = random.Random(seed)
    for k in range(9):
        c.set_source_rgb(*lit((0.1, 0.26, 0.18), r.uniform(0.7, 1.2))); ell(c, x + r.uniform(0.05, 0.95) * w, y - 62 - r.uniform(0, 36), r.uniform(26, 44), r.uniform(26, 40)); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(2.4); c.stroke()
    for k in range(7):
        c.set_source_rgba(0.4, 0.8, 0.5, 0.25); ell(c, x + r.uniform(0.1, 0.9) * w, y - 90 - r.uniform(0, 30), 10, 14, r.uniform(-1, 1)); c.fill()
    piece(c, lambda: (c.move_to(x - 4, y - 50), c.line_to(x + w + 4, y - 50), c.line_to(x + w - 8, y + 36), c.line_to(x + 8, y + 36), c.close_path()), (0.33, 0.37, 0.48), lw=3.2)
    c.move_to(x + 6, y - 40); c.line_to(x + w - 6, y - 40); c.set_source_rgba(0.85, 0.9, 1, 0.5); c.set_line_width(3); c.stroke()
    for k in range(1, 6):
        c.move_to(x + w * k / 6, y - 48); c.line_to(x + w * k / 6 + (3 - k) * 2, y + 34)
    c.set_source_rgba(0.05, 0.05, 0.15, 0.35); c.set_line_width(1.8); c.stroke()


def build_near(surf):
    c = cairo.Context(surf)
    # muret : pierre de taille + couvertine zinc
    chimney(c, 430, PAR_TOP - 40, 210, 200, pots=3, seed=9, outline=3.4)     # v11 : grande souche en brique de notre immeuble (brief, détail 7), derrière le muret, à gauche
    stone_wall(c, -50, WW + 50, PAR_TOP + 16, PAR_BASE, (0.27, 0.23, 0.33), 4)
    piece(c, lambda: (c.move_to(-50, PAR_TOP - 54), c.line_to(WW + 50, PAR_TOP - 54), c.line_to(WW + 50, PAR_TOP - 6), c.line_to(-50, PAR_TOP - 6), c.close_path()), (0.5, 0.55, 0.69), lw=3.2, shadow=False)   # dessus de la couvertine (profondeur du muret)
    for k in range(0, 40):
        c.move_to(k * 62 - 20, PAR_TOP - 54); c.line_to(k * 62 - 20, PAR_TOP - 6)
    c.set_source_rgba(0.1, 0.1, 0.25, 0.25); c.set_line_width(2); c.stroke()
    piece(c, lambda: (c.move_to(-50, PAR_TOP - 6), c.line_to(WW + 50, PAR_TOP - 6), c.line_to(WW + 50, PAR_TOP + 22), c.line_to(-50, PAR_TOP + 22), c.close_path()), (0.4, 0.44, 0.57), lw=3.2, shadow=False)
    c.move_to(-50, PAR_TOP - 51); c.line_to(WW + 50, PAR_TOP - 51); c.set_source_rgba(0.95, 0.96, 1, 0.5); c.set_line_width(3); c.stroke()
    c.rectangle(-50, PAR_TOP + 22, WW + 100, 14); c.set_source_rgba(0, 0, 0, 0.35); c.fill()                 # ombre sous la couvertine
    # sol : zinc à joints qui fuient vers l'horizon, flaques
    g = cairo.LinearGradient(0, PAR_BASE, 0, WH)
    g.add_color_stop_rgb(0, 0.26, 0.25, 0.37); g.add_color_stop_rgb(0.4, 0.19, 0.17, 0.29); g.add_color_stop_rgb(1, 0.09, 0.07, 0.16)
    c.set_source(g); c.rectangle(-50, PAR_BASE, WW + 100, WH - PAR_BASE); c.fill()
    c.save(); c.rectangle(-50, PAR_BASE, WW + 100, WH - PAR_BASE); c.clip()
    for xb in range(-3600, 6400, 160):
        xe = VP[0] + (xb - VP[0]) * (WH - VP[1]) / (PAR_BASE - VP[1])
        c.move_to(xb, PAR_BASE); c.line_to(xe, WH)
    c.set_source_rgba(0.55, 0.6, 0.85, 0.18); c.set_line_width(3); c.stroke()
    for xb in range(-3600 + 80, 6400, 160):                                    # reflet clair le long de chaque joint
        xe = VP[0] + (xb - VP[0]) * (WH - VP[1]) / (PAR_BASE - VP[1])
        c.move_to(xb + 3, PAR_BASE); c.line_to(xe + 4, WH)
    c.set_source_rgba(0.04, 0.04, 0.1, 0.35); c.set_line_width(2.5); c.stroke()
    yv = PAR_BASE + 70
    while yv < WH:                                                              # about des bacs : traits horizontaux de plus en plus espacés
        c.move_to(-50, yv); c.line_to(WW + 50, yv); yv += 70 + (yv - PAR_BASE) * 0.28
    c.set_source_rgba(0.04, 0.04, 0.1, 0.3); c.set_line_width(2.2); c.stroke()
    r = random.Random(8)
    for _ in range(10):                                                         # v18 : zinc mouillé : taches d'humidité à bords doux (plus d'ellipses cerclées)
        px, py = r.uniform(80, WW - 80), r.uniform(PAR_BASE + 120, WH - 150)
        sc = 0.5 + (py - PAR_BASE) / 900
        rx, ry = r.uniform(90, 200) * sc, r.uniform(12, 22) * sc
        c.save(); c.translate(px, py); c.scale(1, ry / rx)
        g_ = cairo.RadialGradient(0, 0, 0, 0, 0, rx)
        g_.add_color_stop_rgba(0, 0.3, 0.22, 0.45, 0.32); g_.add_color_stop_rgba(0.55, 0.28, 0.2, 0.42, 0.18); g_.add_color_stop_rgba(1, 0.28, 0.2, 0.42, 0.0)
        circle(c, 0, 0, rx); c.set_source(g_); c.fill()
        c.restore()
        if r.random() < 0.6:                                                    # reflet chaud d'une ampoule, flou
            bx = px + r.uniform(-0.3, 0.3) * rx
            c.save(); c.translate(bx, py); c.scale(0.35, 1); glow(c, 0, 0, ry * 2.0, (1, 0.8, 0.48), 0.3); c.restore()
    c.restore()
    # tapis (kilim) sous le coin des potes : trapèze en perspective, motifs losanges
    def vpx(xt, y):
        return VP[0] + (xt - VP[0]) * (y - VP[1]) / (2050 - VP[1])
    tl, tr, br, bl = (1020, 2050), (1840, 2050), (vpx(1840, 2470), 2470), (vpx(1020, 2470), 2470)
    def rug(inset=0.0):
        c.move_to(tl[0] + (bl[0] - tl[0]) * inset + 14 * inset * 6, tl[1] + (bl[1] - tl[1]) * inset); c.line_to(tr[0] - (tr[0] - br[0]) * inset - 14 * inset * 6, tr[1] + (br[1] - tr[1]) * inset)
        c.line_to(br[0] - (br[0] - tr[0]) * 0 - 30 * inset - 0, br[1] - (br[1] - tr[1]) * 0 - (br[1] - tr[1]) * inset); c.line_to(bl[0] + 30 * inset, bl[1] - (bl[1] - tl[1]) * inset); c.close_path()
    piece(c, lambda: rug(0.0), (0.36, 0.13, 0.17), lw=3.2)
    piece(c, lambda: rug(0.07), (0.2, 0.1, 0.2), lw=2.4, shadow=False)
    piece(c, lambda: rug(0.13), (0.52, 0.3, 0.2), lw=2.2, shadow=False)
    c.save(); rug(0.2); c.clip()
    c.set_source_rgb(0.16, 0.08, 0.17); c.paint()
    for j in range(6):
        for i in range(9):
            u0, v0 = (i + 0.5) / 9, (j + 0.5) / 6
            yy = 2050 + v0 * 420
            xl = tl[0] + (bl[0] - tl[0]) * v0; xr = tr[0] + (br[0] - tr[0]) * v0
            xx = xl + (xr - xl) * u0; sc = 0.7 + 0.5 * v0
            c.move_to(xx, yy - 22 * sc); c.line_to(xx + 34 * sc, yy); c.line_to(xx, yy + 22 * sc); c.line_to(xx - 34 * sc, yy); c.close_path()
            c.set_source_rgb(*((0.62, 0.43, 0.22) if (i + j) % 2 == 0 else (0.42, 0.17, 0.2))); c.fill()
    g = cairo.LinearGradient(0, 2050, 0, 2470); g.add_color_stop_rgba(0, 0, 0, 0.1, 0.45); g.add_color_stop_rgba(1, 0, 0, 0.1, 0.0)
    c.set_source(g); c.paint(); c.restore()
    # rallonge électrique qui sort de la porte jusqu'à la table (bricolage de soirée)
    # v19 : supprimée (lue comme un fil sombre qui barre le sol en R/F)
    # base du muret : bande de relevé en zinc
    piece(c, lambda: c.rectangle(-50, PAR_BASE - 22, WW + 100, 24), (0.3, 0.34, 0.46), lw=3, shadow=False)
    # bac à plantes en zinc le long du muret (droite)
    planter(c, 1760, PAR_BASE + 4, 230, 3)
    planter(c, 560, PAR_BASE + 4, 0, 4) if False else None
    # grande souche de cheminée à gauche (sur notre toit)
    cw = 280
    chimney(c, CHIM_X, CHIM_BASE, cw, CHIM_BASE - CHIM_TOP, pots=3, seed=2, outline=3.6)
    piece(c, lambda: c.rectangle(CHIM_X - 14, CHIM_BASE - 30, cw + 28, 34), (0.3, 0.34, 0.46), lw=3.2, shadow=False)        # solin zinc au pied
    # joint de zinc + échelle de toit (crinoline) sur la souche
    for k in range(7):
        c.move_to(CHIM_X + cw - 36, CHIM_TOP + 120 + k * 90); c.line_to(CHIM_X + cw + 30, CHIM_TOP + 120 + k * 90)
    c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    for k in range(7):
        c.move_to(CHIM_X + cw - 36, CHIM_TOP + 120 + k * 90); c.line_to(CHIM_X + cw + 30, CHIM_TOP + 120 + k * 90)
    c.set_source_rgb(0.42, 0.45, 0.55); c.set_line_width(3); c.stroke()
    # ---- sortie d'escalier (à droite)
    dx0 = DOOR_X
    box_top = 1290
    piece(c, lambda: c.rectangle(dx0, box_top, WW - dx0 + 100, 1960 - box_top), (0.26, 0.23, 0.33), lw=3.4, shadow=False)
    c.save(); c.rectangle(dx0, box_top, WW - dx0 + 100, 1960 - box_top); c.clip()
    for k in range(0, 30):
        c.move_to(dx0, box_top + 40 + k * 28); c.line_to(WW + 100, box_top + 40 + k * 28)
    c.set_source_rgba(0, 0, 0.1, 0.16); c.set_line_width(2); c.stroke()
    g = cairo.LinearGradient(dx0, 0, WW, 0); g.add_color_stop_rgba(0, 1, 0.7, 0.4, 0.14); g.add_color_stop_rgba(1, 0, 0, 0, 0.2)
    c.set_source(g); c.paint(); c.restore()
    piece(c, lambda: c.rectangle(dx0 - 22, box_top - 22, WW - dx0 + 130, 28), (0.42, 0.47, 0.6), lw=3.2, shadow=False)           # débord de toiture zinc
    # porte ouverte : encadrement sombre + lumière chaude d'escalier
    dxw, dyt, dww, dhh = 2150, 1480, 190, 470
    piece(c, lambda: c.rectangle(dxw - 12, dyt - 12, dww + 24, dhh + 12), (0.1, 0.09, 0.15), lw=3, shadow=False)
    g = cairo.LinearGradient(0, dyt, 0, dyt + dhh)
    g.add_color_stop_rgb(0, 1, 0.8, 0.45); g.add_color_stop_rgb(1, 1, 0.62, 0.28)
    piece(c, lambda: c.rectangle(dxw, dyt, dww, dhh), g, lw=3, shadow=False)
    for k in range(5):                                                         # marches de l'escalier qu'on devine
        c.rectangle(dxw, dyt + dhh - 30 - k * 40, dww * (1 - 0.12 * k), 8); c.set_source_rgba(0.5, 0.25, 0.1, 0.55); c.fill()
    c.move_to(dxw + dww * 0.7, dyt + 40); c.line_to(dxw + dww * 0.7, dyt + 200); c.set_source_rgba(0.5, 0.25, 0.1, 0.5); c.set_line_width(3); c.stroke()
    # vantail ouvert (replié contre le mur, vu de biais)
    piece(c, lambda: (c.move_to(dxw - 12, dyt - 10), c.line_to(dxw - 92, dyt + 30), c.line_to(dxw - 92, dyt + dhh + 10), c.line_to(dxw - 12, dyt + dhh)), (0.22, 0.3, 0.3), lw=3, shadow=True)
    for k in range(5):
        c.move_to(dxw - 86, dyt + 60 + k * 74); c.line_to(dxw - 16, dyt + 40 + k * 74)
    c.set_source_rgba(0.04, 0.08, 0.1, 0.5); c.set_line_width(2.5); c.stroke()
    circle(c, dxw - 28, dyt + 250, 6); c.set_source_rgb(0.7, 0.72, 0.62); c.fill()
    # lampe cage au-dessus de la porte
    lx_, ly_ = LAMP                                                                   # v11 : à gauche de la porte (avant, la tête du gars au téléphone la cachait)
    piece(c, lambda: rrect(c, lx_ - 12, ly_ - 52, 24, 14, 4), (0.12, 0.12, 0.16), lw=2.6, shadow=False)             # platine murale
    piece(c, lambda: rrect(c, lx_ - 26, ly_ - 38, 52, 64, 14), (1, 0.92, 0.66), lw=3, shadow=False)                 # globe
    for k in range(-1, 2):
        c.move_to(lx_ + k * 13, ly_ - 38); c.line_to(lx_ + k * 13, ly_ + 26)
    c.move_to(lx_ - 26, ly_ - 6); c.line_to(lx_ + 26, ly_ - 6)
    c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    piece(c, lambda: rrect(c, lx_ - 18, ly_ + 22, 36, 10, 3), (0.12, 0.12, 0.16), lw=2.4, shadow=False)
    # marche + seuil
    piece(c, lambda: c.rectangle(dxw - 40, dyt + dhh, dww + 80, 34), (0.33, 0.33, 0.42), lw=3, shadow=False)
    # tuyau de descente en zinc + VMC sur le mur
    piece(c, lambda: c.rectangle(2370, box_top, 34, 640), (0.36, 0.4, 0.52), lw=3, shadow=False)
    for k in range(5):
        c.move_to(2370, box_top + 60 + k * 140); c.line_to(2404, box_top + 60 + k * 140)
    c.set_source_rgba(0.05, 0.05, 0.12, 0.6); c.set_line_width(4); c.stroke()
    # mât d'antenne sur le toit de la sortie
    antenna(c, 2250, box_top - 20, 340, 4, col=(0.05, 0.04, 0.1), dish=True, lw=5)
    antenna(c, 2150, box_top - 20, 200, 6, col=(0.05, 0.04, 0.1), lw=4)
    # extracteur d'air (chapeau chinois sur gaine zinc)
    piece(c, lambda: c.rectangle(2318, box_top - 70, 26, 50), (0.45, 0.5, 0.62), lw=3, shadow=False)
    piece(c, lambda: (c.move_to(2280, box_top - 66), c.line_to(2331, box_top - 112), c.line_to(2382, box_top - 66), c.close_path()), (0.55, 0.6, 0.72), lw=3.2, shadow=False)
    # coulures sur le mur de la sortie
    for k in range(9):
        xx = dx0 + 60 + k * 36
        c.rectangle(xx, box_top, 6 + (k % 3) * 4, 120 + (k * 53) % 260); c.set_source_rgba(0.05, 0.04, 0.12, 0.14); c.fill()


# ============================================================================ personnages
# v9 : le corps, les mains, les tenues et le profil sont redessinés ICI (copies locales adaptées de persos.py,
# branchées seulement pour ce scénario) : pas de capuche dans le dos, mains à doigts, tenues variées, bras levé
# lisible (un seul bras par épaule, coude dehors), téléphone vu de dos. persos.py n'est pas modifié.
from persos import (ik, chain, seg_path, torso_path, union, folds, rim, head_path, hair_back, hair_front, face, face_details,
                    headwear, sneaker, sneaker_side, head_profile_path, ACCENTS, BLACKS, beat_phase)

PS.RIM.update({"l": (0.55, 0.5, 1.0), "r": (1.0, 0.7, 0.4), "k": 0.5})          # v10 : lune froide à gauche, guirlande/porte chaudes à droite ; moins fort (visages plus « lavés »)

EVENT_T = 0.45                                         # le hero lance le son : tout le monde réagit
CAT_JUMPS = ()                                              # v11 : plus de bond (le chat « flottait » en plein ciel en W) : il reste assis sur le muret


def react(t):
    """Enveloppe de réaction du groupe après le lancement du son (0 -> 1 -> 0)."""
    u = t - EVENT_T - 0.25
    if u < 0:
        return 0.0
    return ease(u / 0.35) * (1 - ease((u - 2.6) / 0.8))


def nod_amt(t):
    ph, idx = beat_phase(t)
    return math.exp(-ph * 5) * (1.0 if idx % 2 == 0 else 0.55)


# ============================================================================ mains (9 déc. : bibliothèque commune mains.py)
# Plus de « moufles » : toutes les mains passent par mains.py (repère : poignet, +x vers les doigts, size = poignet -> bout du majeur).
# (x, y) donnés par persos / toit = bout de l'avant-bras (fin de manche) : on y met le poignet, et l'orientation vient du coude.
HAND_K = 3.5                                            # size de la main = r * HAND_K (r = 24 -> 84 : paume ~ largeur de la manche)


def _ang(a, b):
    return math.atan2(b[1] - a[1], b[0] - a[0])


def _mir(ang, want):
    """mirror à passer à mains.py pour que le pouce (côté -y local) parte vers la direction `want`."""
    tx, ty = math.sin(ang), -math.cos(ang)
    return tx * want[0] + ty * want[1] < 0


def _fwd(p, ang, d):
    return (p[0] + d * math.cos(ang), p[1] + d * math.sin(ang))


def draw_hand_t(c, x, y, skin, sx=1, r=24, curl=1.0, el=None, ang=None, thumb=None, pli=0.3):
    """Main détendue vue de dos (mains.main_relax). (x, y) = bout de la manche.
    el = coude (donne l'axe de l'avant-bras) ; sans coude ni ang : bras qui pend (doigts vers le bas).
    thumb = direction voulue du pouce (par défaut : vers le milieu du corps, -sx). pli = flexion des doigts (0 tendu, 1 poing)."""
    if ang is None:
        ang = _ang(el, (x, y)) if el is not None else math.pi / 2
    size = r * HAND_K
    MN.main_relax(c, _fwd((x, y), ang, -0.04 * size), ang, size, skin, _mir(ang, thumb or (-sx, 0)), curl=pli)


PS.draw_hand = draw_hand_t                              # les mains dessinées ailleurs dans persos (sac, etc.) prennent aussi la nouvelle main


def _vape_obj(c):
    """Vape « pod » dans le repère de main_poing (axe = y local, embout vers -y), même look que vape_pod."""
    L, Wd = 84.0, 22.0
    c.translate(58, -20)
    g = cairo.LinearGradient(-Wd / 2, 0, Wd / 2, 0)
    g.add_color_stop_rgb(0, 0.86, 0.88, 0.94); g.add_color_stop_rgb(0.45, 0.62, 0.65, 0.74); g.add_color_stop_rgb(1, 0.36, 0.38, 0.46)
    piece(c, lambda: rrect(c, -Wd / 2, -L / 2 + 16, Wd, L - 16, 8), g, lw=3, shadow=False)             # corps alu
    c.rectangle(-Wd / 2, -L / 2 + 30, Wd, 8); c.set_source_rgb(1, 0.5, 0.16); c.fill()                 # liseré orange
    piece(c, lambda: rrect(c, -7, -L / 2, 14, 20, 5), (0.1, 0.1, 0.13), lw=2.6, shadow=False)          # embout
    c.move_to(-Wd / 2 + 4, -L / 2 + 22); c.line_to(-Wd / 2 + 4, L / 2 - 8); c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(3); c.stroke()   # reflet
    c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, 0, -L / 2 + 44, 14, (0.4, 0.95, 1), 0.8); c.restore()
    circle(c, 0, -L / 2 + 44, 3.2); c.set_source_rgb(0.7, 1, 1); c.fill()                             # LED


VAPE_ANG, TEND_DANG = -2.15, 1.9                      # 10 déc. : main tendue OUVERTE vers la vape, par en dessous (plus de paume levée en moufle)


def vape_main(c, hd, ang, skin, size=84, mirror=False):
    """Vape serrée dans le poing (mains.main_poing) : doigts enroulés devant, embout qui dépasse en haut."""
    MN.main_poing(c, hd, ang, size, skin, mirror, objet=_vape_obj, ow=22)
    tip = MN._to_world(hd, ang, size, mirror, (58, -62))
    c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, tip[0], tip[1], 34, (0.4, 0.85, 1), 0.16); c.restore()


def clope_main(c, hd, ang, skin, t, size=84, mirror=True, drift=2.4, soft=True, smoke=True):
    """Clope coincée entre index et majeur près du filtre (mains.main_clope), braise + fumée de cig_t accrochées au bout."""
    b = MN.main_clope(c, hd, ang, size, skin, mirror, t, longueur=64, pente=-0.12)
    if smoke:
        braise_fumee(c, b, t, drift, soft)
    return b


def clope_wrist_for_mouth(mouth, ang, size=84, mirror=True):
    """Position du poignet pour que le filtre (bout côté paume, local (70, 7)) soit sur les lèvres."""
    o = MN._to_world((0, 0), ang, size, mirror, (72, 7))
    return (mouth[0] - o[0], mouth[1] - o[1])



def soft_vape_cloud(c, x, y, t, seed, k=1.0):
    """Nuage de vape doux (même principe que balcon.py) : plus de disques à bord dur."""
    cyc = (t + seed * 2) % 9.0
    if cyc < 3.35:
        return
    u = cyc - 3.35
    rr_ = random.Random(int(seed * 1000))
    for j in range(9):                                                   # bouffées : cœur dense, bord doux, qui dérivent vers le haut et sur le côté
        r = (26 + 22 * u + rr_.uniform(0, 18)) * k
        a = max(0.0, 0.42 * (1 - u / 5.5) * (1 - j * 0.06))
        px = x + (60 + 40 * u + rr_.uniform(-26, 26) + 14 * math.sin(t * 1.3 + j)) * k
        py = y - (40 + 60 * u + j * 18 * (0.4 + u * 0.3)) * k
        g = cairo.RadialGradient(px, py, 0, px, py, r)
        g.add_color_stop_rgba(0, 0.94, 0.95, 1, a); g.add_color_stop_rgba(0.6, 0.92, 0.93, 1, a * 0.75); g.add_color_stop_rgba(1, 0.9, 0.9, 1, 0)
        c.set_source(g); c.arc(px, py, r, 0, 2 * math.pi); c.fill()


PS.vape_cloud = soft_vape_cloud


def cig_t(c, a, b, t, leaf=False, drift=1.0, soft=False):
    """Cigarette plus grande et fumée plus lisible (ruban + volutes douces)."""
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    L = 64.0                                                                       # v23 : clope un peu plus longue et blanche (lisible à 480p)
    b = (a[0] + L * math.cos(ang), a[1] + L * math.sin(ang))
    c.save(); c.translate(*a); c.rotate(ang)
    piece(c, lambda: rrect(c, 0, -6.5, L, 13, 5), (1.0, 0.99, 0.96), lw=2.4, shadow=False)
    c.rectangle(0, -5.5, 16, 11); c.set_source_rgb(0.88, 0.62, 0.35); c.fill()
    c.rectangle(L - 8, -5.5, 8, 11); c.set_source_rgb(0.4, 0.38, 0.38); c.fill()
    c.rectangle(L - 4, -5.5, 4, 11); c.set_source_rgb(1, 0.5, 0.12); c.fill()
    c.restore()
    braise_fumee(c, b, t, drift, soft)


def braise_fumee(c, b, t, drift=1.0, soft=False):
    """Braise qui rougeoie + fumée (ruban + volutes) depuis le bout b (séparé de cig_t le 9 déc. pour main_clope)."""
    big = CUR_SHOT == "W"                                                          # v24 : plan large : braise plus grosse
    c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, b[0], b[1], 62 if big else 40, (1, 0.45, 0.1), 0.95 if big else 0.85); c.restore()   # v23 : braise qui rougeoie
    glow(c, b[0], b[1], 20 if big else 14, (1, 0.7, 0.3), 0.95)
    pts = [(b[0] + 30 * math.sin(t * 2.0 + k * 0.45) * (k / 18) ** 0.8 + 1.2 * drift * k * k / 8, b[1] - k * 13) for k in range(19)]   # v11 : ondule et dérive (v14 : drift < 0 = loin du visage)
    if soft:                                                                       # v22 : ruban qui s'élargit et s'efface en montant (plus de trait blanc dur)
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        for lw_, a_ in ((20, 0.14), (7, 0.5)):
            g = cairo.LinearGradient(*pts[0], *pts[-1])
            g.add_color_stop_rgba(0, 0.95, 0.93, 1.0, a_); g.add_color_stop_rgba(0.55, 0.95, 0.93, 1.0, a_ * 0.45); g.add_color_stop_rgba(1, 0.95, 0.93, 1.0, 0)
            _cr_path(c, pts); c.set_source(g); c.set_line_width(lw_); c.stroke()
    else:
        c.move_to(*pts[0])
        for p_ in pts[1:]:
            c.line_to(*p_)
        c.set_source_rgba(0.92, 0.92, 0.98, 0.42); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    for k, (px, py) in enumerate(pts[8::4]):                                       # volutes qui s'élargissent
        glow(c, px, py, 26 + k * 12, (0.92, 0.92, 1.0), 0.16)


def vape_pod(c, a, b, t):
    """v11 : vape « pod » lisible (avant : barre noire qu'on prenait pour un téléphone ou un bâton) :
    corps alu clair avec liseré orange (comme son bonnet), embout noir, petite LED cyan, reflet, et lueur sur le menton."""
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    L = min(84.0, math.hypot(b[0] - a[0], b[1] - a[1]))
    c.save(); c.translate(*a); c.rotate(ang)
    g = cairo.LinearGradient(0, -13, 0, 13)
    g.add_color_stop_rgb(0, 0.86, 0.88, 0.94); g.add_color_stop_rgb(0.45, 0.62, 0.65, 0.74); g.add_color_stop_rgb(1, 0.36, 0.38, 0.46)
    piece(c, lambda: rrect(c, -6, -13, L - 14, 26, 9), g, lw=3, shadow=False)                                # corps alu
    c.rectangle(L * 0.42, -13, 9, 26); c.set_source_rgb(1, 0.5, 0.16); c.fill()                                # liseré orange
    piece(c, lambda: rrect(c, L - 22, -8, 22, 16, 6), (0.1, 0.1, 0.13), lw=2.6, shadow=False)                  # embout
    c.move_to(2, -7); c.line_to(L * 0.38, -7); c.set_source_rgba(1, 1, 1, 0.75); c.set_line_width(3); c.stroke()   # reflet
    c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, 6, 0, 16, (0.4, 0.95, 1), 0.8); c.restore()
    circle(c, 6, 0, 3.4); c.set_source_rgb(0.7, 1, 1); c.fill()                                                # LED
    c.restore()
    c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, b[0], b[1] + 6, 34, (0.4, 0.85, 1), 0.16); c.restore()


def phone_back(c, h, skin, t):
    """Téléphone tenu à deux mains, vu de DOS (l'écran est tourné vers lui) : coque, bloc photo, fuite de lumière."""
    x, y = h
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, x, y - 30, 70, (0.5, 0.62, 1.0), 0.14)
    c.restore()
    piece(c, lambda: rrect(c, x - 28, y - 56, 56, 98, 12), (0.16, 0.16, 0.2), lw=3, shadow=False)
    c.save(); rrect(c, x - 28, y - 56, 56, 98, 12); c.clip()
    g = cairo.LinearGradient(x - 28, 0, x + 28, 0); g.add_color_stop_rgba(0, 1, 1, 1, 0.16); g.add_color_stop_rgba(0.45, 1, 1, 1, 0); c.set_source(g); c.paint()
    c.restore()
    piece(c, lambda: rrect(c, x - 22, y - 50, 26, 30, 7), (0.22, 0.22, 0.27), lw=2.2, shadow=False)          # bloc photo
    for (lx, ly) in ((x - 15, y - 42), (x - 15, y - 28), (x - 4, y - 35)):
        circle(c, lx, ly, 4.4); c.set_source_rgb(0.05, 0.05, 0.08); c.fill()
        circle(c, lx - 1.2, ly - 1.2, 1.3); c.set_source_rgba(1, 1, 1, 0.5); c.fill()
    c.save(); c.set_operator(cairo.OPERATOR_ADD)                                    # lumière de l'écran qui déborde sur la tranche du haut
    c.move_to(x - 22, y - 57); c.line_to(x + 22, y - 57); c.set_source_rgba(0.55, 0.7, 1, 0.7); c.set_line_width(3); c.stroke()
    c.restore()
    for sx in (-1, 1):                                                              # 9 déc. : une main de chaque côté, paume contre le dos, doigts posés sur la coque
        a_ = math.atan2(-0.35, -sx)
        MN.main_relax(c, (x + sx * 46, y + 34), a_, 64, skin, _mir(a_, (0, 1)), curl=0.2)


def bag_t(c, kind, fit):
    """Sac porté en bandoulière (banane ou sacoche), noir, sans logo."""
    col = lit(fit, 1.5, 0.02)
    if kind == "banane":
        c.move_to(-86, -450); c.curve_to(-40, -420, 30, -360, 96, -318)
        c.set_source_rgb(*INK); c.set_line_width(15); c.stroke_preserve(); c.set_source_rgb(*lit(col, 1.1)); c.set_line_width(9); c.stroke()
        c.save(); c.translate(-6, -392); c.rotate(0.5)
        piece(c, lambda: rrect(c, -64, -26, 128, 54, 24), col, lw=3, shadow=True)
        c.move_to(-52, -6); c.curve_to(-20, -14, 20, -14, 52, -6); c.set_source_rgba(0.75, 0.75, 0.8, 0.7); c.set_line_width(2.5); c.stroke()
        piece(c, lambda: rrect(c, 40, -14, 10, 16, 3), (0.6, 0.6, 0.65), lw=1.6, shadow=False)
        c.restore()
    else:                                                                            # sacoche à la hanche
        c.move_to(-80, -452); c.line_to(104, -318)
        c.set_source_rgb(*INK); c.set_line_width(10); c.stroke_preserve(); c.set_source_rgb(*lit(col, 1.1)); c.set_line_width(5); c.stroke()
        piece(c, lambda: rrect(c, 70, -330, 92, 100, 12), col, lw=3, shadow=True)
        piece(c, lambda: rrect(c, 70, -330, 92, 40, 12), lit(col, 1.15), lw=2.4, shadow=False)
        piece(c, lambda: rrect(c, 108, -296, 16, 12, 3), (0.6, 0.6, 0.65), lw=1.6, shadow=False)


def hat_bob(c, hx, hy, R, col):
    """Bob (chapeau cloche) de face."""
    def crown():
        c.new_sub_path(); c.move_to(hx - R * 0.95, hy - R * 0.5)
        c.curve_to(hx - R * 0.98, hy - R * 1.32, hx + R * 0.98, hy - R * 1.32, hx + R * 0.95, hy - R * 0.5); c.close_path()
    piece(c, crown, col, lw=3.5, shadow=False)
    piece(c, lambda: (c.move_to(hx - R * 0.98, hy - R * 0.58), c.curve_to(hx - R * 1.3, hy - R * 0.4, hx - R * 1.42, hy - R * 0.2, hx - R * 1.4, hy - R * 0.12),
                      c.curve_to(hx - R * 0.6, hy - R * 0.3, hx + R * 0.6, hy - R * 0.3, hx + R * 1.4, hy - R * 0.12),
                      c.curve_to(hx + R * 1.42, hy - R * 0.2, hx + R * 1.3, hy - R * 0.4, hx + R * 0.98, hy - R * 0.58), c.close_path()), lit(col, 0.85), lw=3, shadow=False)
    for k in range(1, 4):
        c.move_to(hx - R * 1.2, hy - R * (0.2 + 0.02 * k) - k * 3); c.curve_to(hx - R * 0.5, hy - R * 0.36 - k * 3, hx + R * 0.5, hy - R * 0.36 - k * 3, hx + R * 1.2, hy - R * (0.2 + 0.02 * k) - k * 3)
    c.set_source_rgba(0, 0, 0, 0.2); c.set_line_width(2); c.stroke()
    rim(c, crown, hx - R, hx + R, 0.8)


def body_light(c, path, dy=0.0):
    """v10 : UNE seule lumière pour tout le vêtement (buste, haut du bras, avant-bras) : la guirlande est au-dessus,
    donc le haut est réchauffé et le bas s'assombrit, avec le même dégradé partout (plus d'anneau au coude)."""
    c.save(); path(); c.clip()
    g = cairo.LinearGradient(0, -520 + dy, 0, -250 + dy)
    g.add_color_stop_rgba(0, 1, 0.7, 0.4, 0.22); g.add_color_stop_rgba(0.18, 1, 0.72, 0.42, 0.1); g.add_color_stop_rgba(0.5, 0, 0, 0, 0.0); g.add_color_stop_rgba(1, 0.02, 0, 0.06, 0.26)
    c.set_source(g); c.paint()
    if RIM_K > 1.0:                                                      # v23 : potes : reflet chaud des guirlandes sur les épaules / le haut du torse (plus de persos « plats »)
        g2 = cairo.RadialGradient(0, -560 + dy, 20, 0, -560 + dy, 260)
        g2.add_color_stop_rgba(0, 1, 0.74, 0.42, 0.2); g2.add_color_stop_rgba(1, 1, 0.74, 0.42, 0)
        c.save(); c.set_operator(cairo.OPERATOR_ADD); c.set_source(g2); c.paint(); c.restore()
    c.restore()                                                          # v11 : la guirlande réchauffe nettement le haut des épaules


def edge_light(c, path, col=(1.0, 0.74, 0.48), a=0.55, w=6.0, y_top=None, y_bot=None, sx=1):
    """v17 : LISERÉ net (bord intérieur du contour) pour détacher une silhouette noire du fond violet / d'une autre masse noire.
    Lumière chaude des guirlandes : plus forte en haut (y_top) qu'en bas (y_bot)."""
    # bord extérieur seulement (forme moins forme décalée) : aucun trait aux raccords internes (genou, coude)
    a, w = min(0.85, a * 1.35), w * 1.2                                          # v19 : liseré plus net (contraste noir / violet)
    k = RIM_K
    if k > 1.0:                                                                  # v22 : potes (pas le héros) : liseré chaud plus large et plus franc
        a, w = min(0.95, a * k), w * (1 + (k - 1) * 0.7)
        c.push_group()                                                           # + contre-jour froid (ciel violet) de l'autre côté : la silhouette ne se fond plus dans le sol sombre
        path(); c.set_source_rgb(1, 1, 1); c.fill()
        c.set_operator(cairo.OPERATOR_DEST_OUT)
        c.save(); c.translate(w * 0.7 * sx, -w * 0.25); path(); c.fill(); c.restore()
        m2 = c.pop_group()
        c.save(); c.set_operator(cairo.OPERATOR_ADD); c.set_source_rgba(0.42, 0.46, 0.95, min(0.6, a * 0.55)); c.mask(m2); c.restore()
    c.push_group()
    path(); c.set_source_rgb(1, 1, 1); c.fill()
    c.set_operator(cairo.OPERATOR_DEST_OUT)
    c.save(); c.translate(-w * sx, w * 0.8); path(); c.fill(); c.restore()           # lumière d'en haut, côté sx (guirlandes / porte)
    m = c.pop_group()
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    if y_top is not None:
        g = cairo.LinearGradient(0, y_top, 0, y_bot)
        g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *col, a * 0.3)
        c.set_source(g)
    else:
        c.set_source_rgba(*col, a)
    c.mask(m)
    c.restore()


def laugh_mouth(c, p, hx, hy, R, k):
    """v11 : bouche qui RIT (forme en « D », dents du haut, langue) au lieu d'un ovale qui faisait « cri » ou « o » figé."""
    tu = p.get("turn", 0.0)
    mx, my = hx + tu * R * 0.4, hy + R * 0.53
    w, h = R * (0.27 + 0.05 * k) * (1 - 0.25 * abs(tu)), R * (0.16 + 0.2 * k)
    def path():
        c.new_sub_path(); c.move_to(mx - w, my - h * 0.12)
        c.curve_to(mx - w * 0.4, my + h * 0.06, mx + w * 0.4, my + h * 0.06, mx + w, my - h * 0.12)
        c.curve_to(mx + w * 0.85, my + h * 0.9, mx - w * 0.85, my + h * 0.9, mx - w, my - h * 0.12); c.close_path()
    path(); c.set_source_rgb(0.3, 0.05, 0.08); c.fill()
    c.save(); path(); c.clip()
    c.rectangle(mx - w, my - h, 2 * w, h * 1.02 + h * 0.22); c.set_source_rgb(0.98, 0.97, 0.95); c.fill()          # dents du haut
    ell(c, mx + w * 0.1, my + h * 0.78, w * 0.55, h * 0.32); c.set_source_rgb(0.85, 0.35, 0.38); c.fill()          # langue
    c.restore()
    path(); c.set_source_rgb(*INK); c.set_line_width(2.8); c.stroke()
    for sx in (-1, 1):                                                                                           # fossettes de rire
        c.move_to(mx + sx * w * 1.1, my - h * 0.35); c.curve_to(mx + sx * w * 1.25, my - h * 0.1, mx + sx * w * 1.22, my + h * 0.2, mx + sx * w * 1.1, my + h * 0.35)
        c.set_source_rgba(*lit(p["skin"], 0.55), 0.8); c.set_line_width(2.4); c.stroke()


def warm_top_end(c, y0, y1, k=1.0):
    """v11 : touche chaude de la guirlande (au-dessus) sur le dessus de la tête, du bonnet, de la casquette.
    La tête a été dessinée dans un groupe (push_group) : on la peint, puis on ajoute la lumière masquée par sa silhouette exacte."""
    head = c.pop_group()
    c.set_source(head); c.paint()
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgba(0, 1, 0.7, 0.36, 0.2 * k); g.add_color_stop_rgba(1, 1, 0.7, 0.36, 0)
    c.set_source(g); c.mask(head); c.restore()


def person_t(c, p, t, shade=1.0, legs=True):
    """Personnage debout de face (ou de dos). Copie locale de persos.person, retouchée pour le toit (voir en-tête)."""
    q = PS.pose(p, t)
    s = p.get("s", 1.0)
    if p.get("view") == "profil":
        return person_profile_t(c, p, t, shade)
    c.save(); c.translate(p.get("x", 0), p.get("y", 0)); c.scale(s, s)
    outfit = p.get("outfit", "sweat")
    back = p.get("back", False)
    fit = lit(p["fit"], shade); pants = lit(p["pants"], shade * 1.12, 0.012); skin = p["skin"]
    sleeve = lit(fit, 1.38, 0.014) if outfit == "gilet" else lit(fit, 1.3, 0.012)        # v17 : manche un cran plus claire que le buste (bras lisible sur le torse)
    bulk = {"doudoune": 18, "coupevent": 6, "gilet": 14, "bomber": 9, "coach": 3, "polaire": 4}.get(outfit, 0)
    sw = {"doudoune": (66, 58, 50), "coupevent": (58, 50, 44), "bomber": (60, 52, 44)}.get(outfit, (54, 48, 42))
    if legs:
        c.save(); c.scale(1, 0.18); glow(c, 0, 0, 150, (0, 0, 0), 0.55); c.restore()
        st = p.get("stance", 1.0)
        rl = p.get("relax", 0)                                    # v11 : jambe relâchée (genou qui rentre, pied un peu tourné) : moins « poteau »
        for sx in (-1, 1):
            hip, knee, ank = (sx * 38, -262), (sx * (42 + 4 * st), -142), (sx * (46 + 6 * st), -46)   # v13 : hanche, genou, cheville presque alignés
            if sx == rl:
                knee, ank = (sx * 36, -144), (sx * (50 + 6 * st), -46)                           # jambe relâchée : flexion de repos de quelques degrés
            if p.get("legs_front") and sx in p["legs_front"]:                                   # v21 : appui asymétrique (moins « rang d'oignons »)
                knee, ank = p["legs_front"][sx]
            chain(c, [(hip, knee, 76, 58), (knee, ank, 58, 48)], pants)                           # v13 : contour continu cuisse > genou > cheville
            edge_light(c, lambda hip=hip, knee=knee, ank=ank: (seg_path(c, hip, knee, 76, 58), seg_path(c, knee, ank, 58, 48)), a=0.3, w=5)   # v17 : liseré (jambes détachées du sol)
            if p.get("stripe"):
                c.move_to(sx * 66, -258); c.line_to(knee[0] + sx * 26, knee[1]); c.line_to(ank[0] + sx * 22, ank[1] - 10)
                c.set_source_rgba(*ACCENTS.get(p["stripe"], (1, 1, 1)), 0.9); c.set_line_width(5); c.stroke()
            folds(c, [((knee[0] - sx * 16, knee[1] - 6), (knee[0], knee[1] + 6), (knee[0] + sx * 18, knee[1] - 4))], (0, 0, 0), 0.3, 3)   # un seul pli par genou
            folds(c, [((ank[0] - sx * 18, ank[1] - 6), (ank[0], ank[1]), (ank[0] + sx * 18, ank[1] - 6))], (0, 0, 0), 0.3, 3)          # ourlet qui casse
            sneaker(c, ank[0] + sx * 2, ank[1] + 32, sx, p["shoes"])
    # ---------- buste
    c.save(); c.translate(p.get("hipx", 0), -262 + q["bounce"]); c.rotate(q["lean"]); c.translate(0, 262 - q["bounce"] * 0.5)   # v23 : hipx = poids sur une jambe
    SH = {-1: (-94 - bulk * 0.8, -440), 1: (94 + bulk * 0.8, -440)}
    L1, L2 = 114, 108
    front_fore, hands, uppers, outer_segs = [], {}, [], []
    elbows = {}                                                  # 9 déc. : coude de chaque bras (axe de l'avant-bras -> orientation de la main)
    for sx in (-1, 1):
        mode, tg = q["arms"][sx]
        raised = False
        if mode == "poche":
            el, hd = (sx * (114 + bulk), -350), (sx * 62, -300)
            if not p.get("hero"):                              # v23 : main dans la poche, coude qui part DEHORS (posture détendue, plus « bras collés »)
                el, hd = (sx * (142 + bulk), -356), (sx * 70, -298)
        elif mode == "accoudoir":
            el, hd = (sx * (122 + bulk), -352), (sx * 150, -296)
        elif mode == "pend":
            el, hd = (sx * (114 + bulk), -348), (sx * (108 + bulk), -252)
        elif mode == "appui":                                    # main posée à plat à côté de lui (assis sur le muret)
            el, hd = (sx * (112 + bulk), -352), (sx * (122 + bulk), -272)            # v10 : bras plus serrés (le pote de dos n'est plus « en largeur »)
        elif tg is not None and tg[1] < -455:                    # main levée (bouche, oreille) : coude bas et DEHORS, avant-bras devant le buste
            hd = tg
            el = (sx * (132 + bulk), -372) if abs(tg[0]) < 70 else (sx * (136 + bulk), -410)
            raised = True
        elif mode == "tend":                                      # v17 : bras tendu vers un pote (main sur son épaule / geste) : coude DEHORS, sous l'épaule
            hd = tg
            el = q.get("elbow", {}).get(sx) or (sx * (150 + bulk), -392)
        else:
            el, hd = ik(SH[sx], tg, L1, L2, side=sx)
            if el[1] < SH[sx][1] + 70:
                el = (sx * (122 + bulk), -362)
        if p.get("skip_arm") == sx:                              # bras posé sur la cuisse (fini dans seated_ledge) : coude dehors fixe
            el = (sx * (122 + bulk), -362)
        uppers.append((SH[sx], el, sw[0], sw[1]))
        elbows[sx] = el
        fore = (el, hd, sw[1], sw[2])
        inside = abs(hd[0]) < 98 + bulk and hd[1] > -480
        if mode == "poche" or inside or raised:
            front_fore.append((sx, mode, fore, hd))
        else:
            outer_segs.append(fore)
            front_fore.append((sx, mode, None, hd))
        if p.get("skip_arm") == sx:                              # cet avant-bras est dessiné plus tard (par-dessus les cuisses)
            front_fore[-1] = (sx, "skip", None, hd)
            if fore in outer_segs:
                outer_segs.remove(fore)
    piece(c, lambda: rrect(c, -23, -540, 46, 70, 14), lit(skin, 0.86), lw=3, shadow=False)          # cou
    ell(c, 0, -524, 24, 9); c.set_source_rgba(0, 0, 0, 0.3); c.fill()
    tp = lambda: torso_path(c, bulk)
    c.save(); c.translate(5, 6); tp(); c.set_source_rgba(0, 0, 0, 0.3); c.fill(); c.restore()
    segs_all = uppers + outer_segs
    arms_path = lambda: [seg_path(c, *sg) for sg in segs_all]
    union(c, [tp, arms_path], fit)
    c.save(); tp(); c.clip()
    hi = lit(fit, 1.0, 0.25)
    if outfit in ("doudoune", "gilet"):                              # matelassage
        for k, yy in enumerate(range(-452, -262, 40 if outfit == "doudoune" else 32)):
            c.move_to(-140, yy + 8); c.curve_to(-60, yy + 20, 60, yy + 20, 140, yy + 8)
            c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(4); c.stroke()
            c.move_to(-80, yy + 22); c.curve_to(-30, yy + 28, 30, yy + 28, 80, yy + 22); c.set_source_rgba(*hi, 0.35); c.set_line_width(6); c.stroke()
        c.move_to(0, -478); c.line_to(0, -262); c.set_source_rgba(0, 0, 0, 0.5); c.set_line_width(3); c.stroke()
    elif outfit == "survet":
        c.move_to(0, -478); c.line_to(0, -262); c.set_source_rgba(*hi, 0.5); c.set_line_width(3); c.stroke()
        for sx in (-1, 1):
            c.move_to(sx * 107, -420); c.curve_to(sx * 105, -370, sx * 98, -320, sx * 96, -262)
            c.set_source_rgba(*ACCENTS.get(p.get("stripe") or "blanc"), 0.9); c.set_line_width(5); c.stroke()
    elif outfit == "coupevent":
        folds(c, [((-80, -440), (-40, -400), (-70, -330)), ((70, -430), (30, -380), (60, -300)), ((-20, -360), (10, -340), (40, -360))], hi, 0.4, 4)
        c.move_to(0, -478); c.line_to(0, -262); c.set_source_rgba(0, 0, 0, 0.5); c.set_line_width(3); c.stroke()
    elif outfit == "bomber":                                         # zip central + bande côtelée en bas
        c.move_to(0, -478); c.line_to(0, -290); c.set_source_rgba(*hi, 0.45); c.set_line_width(3); c.stroke()
        folds(c, [((-90, -420), (-60, -380), (-84, -320)), ((88, -420), (60, -380), (84, -320))], hi, 0.3, 4)
    elif outfit == "coach":                                          # boutons-pression + poches passepoilées
        for k in range(5):
            circle(c, 6, -460 + k * 42, 5); c.set_source_rgba(0.7, 0.7, 0.75, 0.9); c.fill()
        c.move_to(4, -478); c.line_to(4, -262); c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(3); c.stroke()
        for sx in (-1, 1):
            c.move_to(sx * 30, -320); c.line_to(sx * 76, -306); c.set_source_rgba(0, 0, 0, 0.6); c.set_line_width(5); c.stroke()
    elif outfit == "polaire":                                        # polaire demi-zip : grain, poche poitrine zippée
        rr_ = random.Random(int(p["seed"] * 100))
        for _ in range(140):
            c.set_source_rgba(0, 0, 0, 0.18); circle(c, rr_.uniform(-110, 110), rr_.uniform(-480, -262), rr_.uniform(1.5, 3.2)); c.fill()   # v11 : grain sombre (plus de paillettes blanches)
        c.move_to(0, -478); c.line_to(0, -404); c.set_source_rgba(*hi, 0.55); c.set_line_width(3); c.stroke()
        c.move_to(-82, -410); c.line_to(-36, -416); c.set_source_rgba(*hi, 0.5); c.set_line_width(3); c.stroke()
    else:
        folds(c, [((-70, -420), (-40, -400), (-20, -420)), ((40, -380), (60, -360), (86, -370))], hi, 0.3, 3)
    c.restore()
    for clipper in ("dehors", "bas"):
        c.save()
        if clipper == "dehors":
            c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.rectangle(-600, -900, 1200, 1400); tp(); c.clip(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
        else:
            c.rectangle(-600, -425, 1200, 900); c.clip()
        arms_path(); c.set_source_rgb(*sleeve); c.fill()
        c.restore()
    c.save(); c.rectangle(-600, -418, 1200, 900); c.clip()
    arms_path(); c.set_source_rgba(*INK, 0.8); c.set_line_width(3); c.stroke(); c.restore()
    body_light(c, lambda: (tp(), arms_path()))                         # même lumière sur le buste et les hauts de bras
    edge_light(c, lambda: (tp(), arms_path()), a=0.5, w=7, y_top=-500, y_bot=-260, sx=p.get("rim_side", 1))   # v17 : liseré chaud (silhouette détachée du violet)
    c.save(); c.rectangle(-600, -418, 1200, 900); c.clip()             # v17 : liseré propre au haut de bras (il se lit sur le buste)
    edge_light(c, arms_path, a=0.4, w=5, sx=p.get("rim_side", 1))
    c.restore()
    if outfit == "gilet":                                            # emmanchures du gilet
        for sx in (-1, 1):
            c.move_to(sx * (96 + bulk), -462); c.curve_to(sx * (118 + bulk), -430, sx * (112 + bulk), -380, sx * (100 + bulk), -360)
        c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    if outfit == "bomber" and not back:                              # poche zippée sur la manche
        (a_, b_, _, _) = uppers[0]
        mx_, my_ = (a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2
        piece(c, lambda: rrect(c, mx_ - 20, my_ - 18, 40, 30, 5), lit(fit, 1.3), lw=2.2, shadow=False)
        c.move_to(mx_ - 14, my_ - 10); c.line_to(mx_ + 14, my_ - 10); c.set_source_rgba(0.7, 0.7, 0.75, 0.8); c.set_line_width(2); c.stroke()
    xs = [x for sg in segs_all for x in (sg[0][0], sg[1][0])] + [-110 - bulk, 110 + bulk]
    rim(c, lambda: (tp(), arms_path()), min(xs) - 25, max(xs) + 25, 1.3, 0.12)
    if back:
        c.move_to(0, -478); c.line_to(0, -300); c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(3); c.stroke()
    # ---------- cols
    if outfit in ("doudoune", "gilet"):
        piece(c, lambda: (c.move_to(-50, -470), c.curve_to(-54, -512, 54, -512, 50, -470), c.curve_to(26, -460, -26, -460, -50, -470), c.close_path()), lit(fit, 1.15), lw=3, shadow=False)
    elif outfit in ("survet", "polaire"):
        piece(c, lambda: (c.move_to(-40, -478), c.line_to(-34, -506), c.line_to(34, -506), c.line_to(40, -478), c.curve_to(18, -470, -18, -470, -40, -478), c.close_path()), lit(fit, 1.12), lw=3, shadow=False)
    elif outfit == "bomber":
        piece(c, lambda: (c.move_to(-46, -480), c.curve_to(-40, -504, 40, -504, 46, -480), c.curve_to(20, -462, -20, -462, -46, -480), c.close_path()), lit(fit, 1.35), lw=3, shadow=False)
        for k in range(-4, 5):
            c.move_to(k * 9, -498 + abs(k) * 1.5); c.line_to(k * 9.5, -470 + abs(k) * 1.2)
        c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(1.6); c.stroke()
    elif outfit == "coach" and not back:
        for sx in (-1, 1):
            piece(c, lambda sx=sx: (c.move_to(sx * 8, -482), c.line_to(sx * 44, -492), c.line_to(sx * 50, -444), c.close_path()), lit(fit, 1.25), lw=2.8, shadow=False)
    elif not back:
        c.move_to(-34, -482); c.curve_to(-22, -452, 22, -452, 34, -482); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    pocket = lambda: (c.move_to(-58, -338), c.curve_to(-30, -344, 30, -344, 58, -338), c.curve_to(70, -314, 80, -292, 86, -270), c.line_to(-86, -270), c.curve_to(-80, -292, -70, -314, -58, -338), c.close_path())
    if outfit == "sweat" and not back:
        piece(c, pocket, lit(fit, 0.95), lw=2.6, shadow=False)
    if outfit not in ("doudoune", "gilet", "coach"):
        piece(c, lambda: rrect(c, -100, -286, 200, 28, 10), lit(fit, 0.8), lw=2.6, shadow=False)
        if outfit == "bomber":
            for k in range(-9, 10):
                c.move_to(k * 10.5, -284); c.line_to(k * 10.5, -260)
            c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(1.6); c.stroke()
    if p.get("bag") and not back:
        bag_t(c, p["bag"], fit)
    # ---------- avant-bras devant le buste + mains
    for (sx, mode, fore, hd) in front_fore:
        if mode == "skip":
            continue
        if back and mode == "poche":
            continue
        if fore is not None:
            chain(c, [fore], sleeve)
            body_light(c, lambda fore=fore: seg_path(c, *fore))              # avant-bras : même dégradé et même liseré que le haut du bras
            rim(c, lambda fore=fore: seg_path(c, *fore), min(xs) - 25, max(xs) + 25, 1.3, 0.12)
            edge_light(c, lambda fore=fore: seg_path(c, *fore), a=0.5, w=5, sx=p.get("rim_side", 1))   # v17 : avant-bras détaché du buste
        el_ = fore[0] if fore is not None else None
        if mode == "poche":
            if outfit == "sweat":
                continue
            # v17 : plus de bloc noir : le poignet entre dans une poche passepoilée (fente oblique), la main est cachée
            c.save(); c.rectangle(hd[0] - 60, hd[1] + 4, 120, 80); c.clip()
            tp(); c.set_source_rgb(*fit); c.fill()                                  # le tissu du buste repasse sur le bout de l'avant-bras
            c.restore()
            c.move_to(hd[0] - 30, hd[1] + 10 - sx * 6); c.line_to(hd[0] + 30, hd[1] + 10 + sx * 6)
            c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
            c.move_to(hd[0] - 28, hd[1] + 4 - sx * 6); c.line_to(hd[0] + 28, hd[1] + 4 + sx * 6)
            c.set_source_rgba(1, 0.78, 0.55, 0.35); c.set_line_width(2.5); c.stroke()
            continue
        if q["prop"] in ("vape", "clope", "roulee", "tel_oreille") and sx == 1:
            hands[sx] = hd
            continue                                                            # la main est dessinée par-dessus l'objet plus bas
        if q["prop"] == "tel":
            hands[sx] = hd
            continue
        if mode == "tend":                                                      # 9 déc. : main tendue vers la vape : ouverte, de côté, à côté du poing du pote (pas par-dessus)
            draw_hand_t(c, hd[0], hd[1], skin, sx, ang=_ang(elbows[sx], hd) + TEND_DANG * sx, thumb=(-sx, -0.3), pli=0.45)
        else:
            draw_hand_t(c, hd[0], hd[1], skin, sx, el=elbows[sx], pli=0.35)    # 9 déc. : main dans l'axe de l'avant-bras
        hands[sx] = hd
    if outfit == "sweat" and not back and any(m == "poche" for (_, m, _, _) in front_fore):
        piece(c, pocket, lit(fit, 0.95), lw=2.6, shadow=False)
        for sx in (-1, 1):
            c.move_to(sx * 58, -338); c.curve_to(sx * 70, -314, sx * 80, -292, sx * 86, -270); c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(7); c.stroke()
    # ---------- accessoires tenus
    pr = q["prop"]
    if pr == "tel" and len(hands) == 2:
        h = ((hands[-1][0] + hands[1][0]) / 2, (hands[-1][1] + hands[1][1]) / 2 - 14)
        phone_back(c, h, skin, t)
    elif pr in ("vape", "clope", "roulee") and 1 in hands and hands[1][1] > -455:
        h = hands[1]
        if pr == "vape":                                                        # 9 déc. : vape serrée dans le poing, doigts enroulés devant (plus de main posée à côté)
            vape_main(c, h, VAPE_ANG, skin, mirror=True)                       # poing au-dessus du poignet, embout tendu vers celui qui rit
        else:                                                                   # 9 déc. : clope entre index et majeur, qui dépasse du dos de la main
            clope_main(c, h, _ang(elbows[1], h) - 0.5, skin, t, mirror=False, drift=1.0, soft=False)
    elif pr == "tel_oreille" and 1 in hands:                                    # 9 déc. : tél plaqué contre l'oreille, main derrière, doigts sur le dos
        MN.main_relax(c, (hands[1][0] + 2, hands[1][1] + 58), -math.pi / 2 - 0.08, 74, skin, _mir(-math.pi / 2 - 0.08, (-1, 0)), curl=0.1)   # 10 déc. : main DERRIÈRE le tél
        piece(c, lambda: rrect(c, hands[1][0] - 20, hands[1][1] - 46, 40, 86, 9), (0.12, 0.12, 0.15), lw=2.5, shadow=False)
    # ---------- tête
    R, hx, hy = 64, 0, -566
    hk_ = p.get("head_k", 0.9)                                                 # v21 : tête un peu plus petite (Jade : grosse tête / torse)
    c.save(); c.translate(hx, hy + 40); c.rotate(q["tilt"] + p.get("head_lean", 0.0)); c.scale(hk_, hk_); c.translate(-hx, -(hy + 40))
    c.push_group()                                                              # v11 : tête dessinée en groupe (lumière chaude du dessus, voir warm_top_end)
    if p.get("hat") != "bob":
        headwear(c, p, hx, hy, R, False)
    if back:
        piece(c, lambda: rrect(c, hx - R * 0.42, hy + R * 0.5, R * 0.84, R * 0.75, R * 0.2), lit(skin, 0.72), lw=3, shadow=False)   # v14 : cou / nuque
        piece(c, lambda: head_path(c, hx, hy, R), lit(skin, 0.85), lw=3.5, shadow=False)
        c.save(); head_path(c, hx, hy, R); c.clip()
        c.move_to(hx - 2 * R, hy - 2 * R); c.line_to(hx + 2 * R, hy - 2 * R); c.line_to(hx + 2 * R, hy + R * 0.25)   # v14 : ligne de cheveux
        c.curve_to(hx + R * 0.7, hy + R * 0.3, hx + R * 0.3, hy + R * 0.52, hx, hy + R * 0.62)                      # qui descend en pointe sur la nuque
        c.curve_to(hx - R * 0.3, hy + R * 0.52, hx - R * 0.7, hy + R * 0.3, hx - 2 * R, hy + R * 0.25); c.close_path()
        c.set_source_rgb(*p["hc"]); c.fill()
        c.restore()
        c.move_to(hx, hy + R * 0.66); c.line_to(hx, hy + R * 0.95)                       # creux de la nuque (vertical : pas un sourire)
        c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3); c.stroke()
        for sx in (-1, 1):                                                       # v14 : oreilles bien visibles, vues de derrière
            piece(c, lambda sx=sx: ell(c, hx + sx * R * 0.98, hy + R * 0.1, R * 0.19, R * 0.3, sx * 0.25), lit(skin, 0.8), lw=3, shadow=False)
            c.move_to(hx + sx * R * 0.92, hy - R * 0.1); c.curve_to(hx + sx * R * 1.06, hy, hx + sx * R * 1.06, hy + R * 0.2, hx + sx * R * 0.94, hy + R * 0.3)
            c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(2.5); c.stroke()
        rim(c, lambda: head_path(c, hx, hy, R), hx - R, hx + R)
        if p.get("hat") in ("bonnet", "casquette", "casquette_dos"):
            headwear(c, p, hx, hy, R, True)
        piece(c, lambda: (c.move_to(hx - R * 0.95, hy + R * 1.18), c.curve_to(hx - R * 0.6, hy + R * 0.9, hx + R * 0.6, hy + R * 0.9, hx + R * 0.95, hy + R * 1.18),
                          c.line_to(hx + R * 1.05, hy + R * 1.45), c.line_to(hx - R * 1.05, hy + R * 1.45), c.close_path()), lit(fit, 1.25), lw=3, shadow=False)   # v14 : col arrière
        c.move_to(hx - R * 0.7, hy + R * 1.08); c.curve_to(hx - R * 0.3, hy + R * 0.98, hx + R * 0.3, hy + R * 0.98, hx + R * 0.7, hy + R * 1.08)
        c.set_source_rgba(1, 0.85, 0.7, 0.25); c.set_line_width(2.5); c.stroke()
        warm_top_end(c, hy - R * 1.45, hy - R * 0.4)
    else:
        hair_back(c, p, hx, hy, R)
        face(c, p, hx, hy, R, q["mouth"], q["eyes"], q["gx"], q["gy"], q["brow"], t, q["smile"])
        face_details(c, p, hx, hy, R, q["mouth"], q["eyes"], q["gx"], q["gy"], q["brow"], q["smile"])
        if p.get("hat") is None:
            hair_front(c, p, hx, hy, R, t)
        elif p.get("hat") in ("casquette", "casquette_dos"):
            hair_front(c, dict(p, hair="buzz"), hx, hy, R, t)
        if p.get("hat") == "bob":
            hat_bob(c, hx, hy, R, ACCENTS.get(p.get("hatcol", "noir")))
        else:
            headwear(c, p, hx, hy, R, True)
        if q.get("laugh", 0.0) > 0.05:
            laugh_mouth(c, p, hx, hy, R, q["laugh"])
        warm_top_end(c, hy - R * 1.45, hy - R * 0.55)
        if q["prop"] == "tel":                                                   # écran tourné vers lui : lumière bleue sur le bas du visage seulement
            c.save(); head_path(c, hx, hy, R); c.clip()
            gph = cairo.LinearGradient(0, hy + R, 0, hy - R * 0.3); gph.add_color_stop_rgba(0, 0.5, 0.7, 1, 0.3); gph.add_color_stop_rgba(1, 0.5, 0.7, 1, 0)
            c.set_source(gph); c.paint(); c.restore()
        if p["role"] == "listener":
            for sx in (-1, 1):
                piece(c, lambda sx=sx: ell(c, hx + sx * R * 0.98, hy + R * 0.16, 11, 14), (0.98, 0.98, 1), lw=2.5, shadow=False)
    c.restore()
    if pr in ("vape", "clope", "roulee") and 1 in hands and hands[1][1] <= -455:      # main à la bouche, devant le visage
        h = hands[1]
        if pr == "vape":                                                        # 9 déc. : vape dans le poing, embout au coin de la bouche
            a_ = _ang((16, -526), h) - math.pi / 2
            o_ = MN._to_world((0, 0), a_, 84, False, (58, -62))
            vape_main(c, (16 - o_[0], -526 - o_[1]), a_, skin)
        else:                                                                   # 9 déc. : filtre aux lèvres, clope entre index et majeur
            a_ = -1.75
            clope_main(c, clope_wrist_for_mouth((14, -530), a_), a_, skin, t, mirror=True, drift=1.0, soft=False)
    if p.get("phone_hand") and -1 in hands and not back:
        ph_ = hands[-1]
        tilt_ = q["tilt"] + p.get("head_lean", 0.0)
        def ear(sx):
            px_, py_ = sx * R * 0.98, -566 + R * 0.3 - (-526)
            ca, sa = math.cos(tilt_), math.sin(tilt_)
            return (px_ * ca - py_ * sa, -526 + px_ * sa + py_ * ca)
        y_split = (ph_[0] * 0.5 + 6, -420)
        for sx in (-1, 1):
            e = ear(sx)
            c.move_to(*e); c.curve_to(e[0] + sx * 6, e[1] + 60, sx * 22, -470, y_split[0], y_split[1])
            c.set_source_rgba(*INK, 0.8); c.set_line_width(5); c.stroke_preserve(); c.set_source_rgb(0.97, 0.97, 1); c.set_line_width(2.6); c.stroke()
        c.move_to(*y_split); c.curve_to(y_split[0] - 10, -360, ph_[0] + 30, ph_[1] - 90, ph_[0] + 4, ph_[1] - 40)
        c.set_source_rgba(*INK, 0.8); c.set_line_width(5); c.stroke_preserve(); c.set_source_rgb(0.97, 0.97, 1); c.set_line_width(2.6); c.stroke()
        circle(c, y_split[0], y_split[1], 5); c.set_source_rgb(0.95, 0.95, 0.97); c.fill()
        flash = max(0.0, 1 - abs(t - EVENT_T) / 0.35)                                 # il appuie sur « lecture » : flash de l'écran
        c.save(); c.set_operator(cairo.OPERATOR_ADD)
        glow(c, ph_[0] + 4, ph_[1] - 30, 60 + 80 * flash, (0.55, 0.6, 1.0), 0.18 + 0.5 * flash)      # v10 : lueur d'écran resserrée (plus de tache bleue sur le buste)
        c.save(); c.translate(0, -526); c.rotate(tilt_); c.translate(0, 526)
        head_path(c, 0, -566, 64); c.clip()                                                        # v11 : l'écran (en bas à gauche) éclaire le dessous du visage en bleu froid
        gph = cairo.LinearGradient(0, -502, 0, -592); gph.add_color_stop_rgba(0, 0.4, 0.55, 1.0, 0.3 + 0.2 * flash); gph.add_color_stop_rgba(0.45, 0.4, 0.55, 1.0, 0.1); gph.add_color_stop_rgba(1, 0.4, 0.55, 1.0, 0)
        c.set_source(gph); c.paint()
        glow(c, ph_[0] * 0.4, -470, 100, (0.45, 0.6, 1.0), 0.2 + 0.2 * flash)                       # source : l'écran, en bas à gauche, sous le menton
        c.restore()
        c.restore()
        c.save(); c.translate(ph_[0], ph_[1] - 14); c.rotate(-0.25)
        piece(c, lambda: rrect(c, -22, -40, 44, 80, 9), (0.12, 0.12, 0.15), lw=3, shadow=False)
        c.save(); rrect(c, -22, -40, 44, 80, 9); c.clip()
        g = cairo.LinearGradient(-22, 0, 22, 0); g.add_color_stop_rgba(0, 1, 1, 1, 0.12); g.add_color_stop_rgba(0.5, 1, 1, 1, 0); c.set_source(g); c.paint()
        c.restore()
        piece(c, lambda: rrect(c, -16, -34, 20, 24, 6), (0.18, 0.18, 0.21), lw=2, shadow=False)
        for (lx, ly) in ((-10, -27), (-10, -17), (-1, -22)):
            circle(c, lx, ly, 3.6); c.set_source_rgb(0.04, 0.04, 0.06); c.fill()
        c.set_operator(cairo.OPERATOR_ADD)
        rrect(c, -23, -41, 46, 82, 10); c.set_source_rgba(0.55, 0.6, 1, 0.55); c.set_line_width(3); c.stroke()
        c.restore()
        # 9 déc. : la main enserre le bas du tél (paume derrière, doigts enroulés devant, pouce côté écran)
        MN.main_poing(c, MN._to_world((ph_[0], ph_[1] - 14), -0.25, 100, False, (-58 * 0.76, 22)), -0.25, 76, skin, False, objet=None, ow=58)
    c.restore(); c.restore()
    if q["prop"] in ("vape", "clope") and p["role"] in ("vaper", "balcon"):
        soft_vape_cloud(c, p.get("x", 0) + 10 * s, p.get("y", 0) - 535 * s, t, p["seed"], s)


def person_profile_t(c, p, t, shade=1.0, legs=True):
    """Personnage de profil (copie locale de persos.person_profile) : sans capuche dans le dos, clope plus grande,
    casquette visière devant, bob possible, mains à doigts."""
    q = PS.pose(p, t)
    s = p.get("s", 1.0)
    role = p["role"]
    c.save(); c.translate(p.get("x", 0), p.get("y", 0)); c.scale(s * p.get("facing", 1), s)
    fit = lit(p["fit"], shade); pants = lit(p["pants"], shade * 1.12, 0.012); skin = p["skin"]
    far_ = lit(fit, 0.7)
    if legs:
        c.save(); c.scale(1, 0.18); glow(c, 0, 0, 140, (0, 0, 0), 0.55); c.restore()
    bob = q["bounce"]
    for k, (hip, knee, hem) in enumerate(() if not legs else p.get("prof_legs", (((-6, -262), (-16, -144), (-26, -26)), ((8, -262), (22, -146), (28, -26))))):
        # v14 : jambes d'un seul contour (fesse, cuisse, genou qui casse vers l'avant, mollet, cheville au-dessus du talon),
        # jambe arrière en retrait et plus sombre, baskets ~25 % plus petites
        side_shoe(c, hem[0], 0, p["shoes"], 0.75, far=(k == 0))
        draw_leg(c, hip, knee, hem, (84, 76, 54, 58, 42, 10), pants, far=(k == 0))
        if p.get("stripe") and k == 1:
            c.move_to(hip[0] - 4, hip[1] + 6); c.curve_to(knee[0] - 10, knee[1] - 40, knee[0] - 8, knee[1], knee[0] - 10, knee[1] + 10)
            c.curve_to(knee[0] - 14, knee[1] + 50, hem[0] - 18, hem[1] - 40, hem[0] - 16, hem[1] - 6)
            c.set_source_rgba(*ACCENTS.get(p["stripe"], (1, 1, 1)), 0.9); c.set_line_width(5); c.stroke()
    M_body = c.get_matrix()                                              # 9 déc. : repère du corps (pour retrouver la bouche depuis le bras)
    c.save(); c.translate(0, -262 + bob); c.rotate(0.035 + q["lean"] * 0.5 + p.get("prof_lean", 0.0)); c.translate(0, 262 - bob)
    M_torso = c.get_matrix()
    if p.get("prof_far"):                                                # v16 : bras arrière sur mesure (assis de profil), un ton plus sombre
        fel, fhd = p["prof_far"]
        fseg = [((-4, -440), fel, 50, 46), (fel, fhd, 46, 40)]
        chain(c, fseg, lit(fit, 0.95))
        body_light(c, lambda: [seg_path(c, *sg) for sg in fseg])
        edge_light(c, lambda: [seg_path(c, *sg) for sg in fseg], a=0.6, w=6, sx=1)       # v17 : liseré : le bras se détache du dos et du fond
        c.move_to(fel[0] + 16, fel[1] - 14); c.curve_to(fel[0] + 6, fel[1] - 2, fel[0] + 8, fel[1] + 8, fel[0] + 18, fel[1] + 16)   # pli du creux du coude
        c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(3); c.stroke()
        if p.get("prof_far_hand") == "knee":                             # v20 : main lointaine posée sur le genou (devant, pas dans le dos)
            draw_hand_t(c, fhd[0], fhd[1], lit(skin, 0.82), 1, 21, ang=_ang(fel, fhd) + 0.45, thumb=(0, -1), pli=0.45)   # 9 déc. : main posée sur le genou, doigts qui tombent devant
        elif p.get("prof_far_hand"):                                     # v17 : main posée À PLAT sur la couvertine (paume, doigts vers l'arrière)
            c.save(); c.translate(fhd[0] - 6, fhd[1] + 22); c.scale(1, 0.22); glow(c, 0, 0, 46, (0, 0, 0), 0.7); c.restore()
            hs = lit(skin, 0.8)
            x_, y_ = fhd

            MN.main_relax(c, (x_ + 16, y_ + 6), math.pi - 0.12, 74, hs, _mir(math.pi - 0.12, (0, 1)), curl=0.12)   # 9 déc. : main à plat (mains.py), doigts vers l'arrière
    else:
        chain(c, [((-4, -440), (-12, -350), 50, 46), ((-12, -350), (8, -290), 46, 40)], far_)
    outfit = p.get("outfit", "sweat")
    bulk = {"doudoune": 12, "bomber": 6, "gilet": 9}.get(outfit, 0)
    def tp():
        c.new_sub_path()
        c.move_to(-26, -492); c.curve_to(-50 - bulk, -486, -62 - bulk, -456, -60 - bulk, -420)
        if p.get("prof_far"):                                            # 10 déc. (Noë : « bloc rectangulaire » au bassin) : assis, la veste
            # s'évase sur le haut de la fesse, son bas arrondi remonte en biais et se pose SUR le haut de la cuisse ;
            # sous l'ourlet on voit le bassin (pantalon) rond posé sur l'assise. Plus de boîte jusqu'au siège.
            c.curve_to(-58 - bulk, -370, -60 - bulk * 0.6, -322, -66 - bulk * 0.3, -288)
            c.curve_to(-71 - bulk * 0.3, -276, -72 - bulk * 0.3, -264, -64, -260)
            c.curve_to(-34, -254, 6, -262, 34, -278)
            c.curve_to(48, -286, 58, -292, 58 + bulk * 0.3, -302)
        else:
            c.curve_to(-58 - bulk, -370, -56 - bulk * 0.6, -310, -54, -262)
            c.line_to(58 + bulk * 0.3, -262)
        c.curve_to(62 + bulk, -320, 66 + bulk, -400, 56 + bulk, -452); c.curve_to(48, -476, 34, -490, 22, -494); c.close_path()
    piece(c, lambda: rrect(c, -18, -536, 40, 60, 12), lit(skin, 0.86), lw=3, shadow=False)
    piece(c, tp, fit, lw=3.5)
    c.save(); tp(); c.clip()
    if outfit in ("doudoune", "gilet"):
        for yy in range(-452, -262, 40):
            c.move_to(-80, yy + 12); c.curve_to(-20, yy + 22, 40, yy + 22, 80, yy + 12); c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(4); c.stroke()
    elif outfit == "survet":
        c.move_to(54, -478); c.line_to(56, -262); c.set_source_rgba(1, 1, 1, 0.25); c.set_line_width(3); c.stroke()
        c.move_to(-56, -440); c.curve_to(-58, -380, -56, -320, -54, -262); c.set_source_rgba(*ACCENTS.get(p.get("stripe") or "blanc"), 0.85); c.set_line_width(5); c.stroke()
    elif outfit == "bomber":
        c.move_to(56 + bulk * 0.3, -478); c.line_to(58, -290); c.set_source_rgba(1, 1, 1, 0.2); c.set_line_width(3); c.stroke()
    c.restore()
    if False:                                                            # v18 : assis : le bas de la veste retombe sur la hanche (plus de bloc sombre au bassin)
        def hem():
            c.new_sub_path()
            c.move_to(-56, -270); c.line_to(60, -270)
            c.curve_to(66, -252, 62, -236, 44, -230); c.curve_to(14, -226, -26, -228, -60, -236)
            c.curve_to(-66, -248, -62, -262, -56, -270); c.close_path()
        piece(c, hem, fit, lw=3.2, shadow=False)
        c.save(); hem(); c.clip()
        c.move_to(-60, -238); c.curve_to(-26, -232, 14, -230, 46, -234); c.set_source_rgba(1, 0.8, 0.6, 0.18); c.set_line_width(4); c.stroke()
        c.restore()
    body_light(c, tp)
    if not p.get("prof_far"):                                            # v20 : assis : plus de liserés en dégradé (effet verre / fantôme)
        rim(c, tp, -62 - bulk, 66 + bulk, 1.3, 0.16)
    edge_light(c, tp, a=0.5, w=7, y_top=-500, y_bot=-260, sx=-1)          # v17 : liseré chaud (dos / épaule) contre le violet
    if not p.get("prof_far"):                                            # v17 : assis : plus de bande de ceinture (rectangles empilés au bassin)
        piece(c, lambda: rrect(c, -56, -286, 116 + bulk, 26, 10), lit(fit, 0.8 if outfit != "bomber" else 1.1), lw=2.6, shadow=False)
    if outfit == "bomber":
        for k in range(12):
            c.move_to(-50 + k * 10, -284); c.line_to(-50 + k * 10, -262)
        c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(1.6); c.stroke()
        piece(c, lambda: (c.move_to(-30, -494), c.curve_to(-10, -506, 20, -506, 34, -494), c.line_to(30, -476), c.curve_to(10, -486, -14, -486, -28, -478), c.close_path()), lit(fit, 1.35), lw=2.6, shadow=False)
    elif outfit in ("survet", "polaire"):
        piece(c, lambda: (c.move_to(-28, -494), c.line_to(-24, -514), c.line_to(36, -510), c.line_to(40, -488), c.close_path()), lit(fit, 1.15), lw=2.6, shadow=False)
    SHp = (2, -444)
    if role in ("clope", "vaper"):
        up = q.get("up", 0.0)
        rest_h = (66, -388) if role == "clope" else (44, -306); mouth_h = (52, -522)   # v23 : clope à hauteur de poitrine, devant lui (braise sur le vide, plus contre le torse)
        hd = (rest_h[0] + (mouth_h[0] - rest_h[0]) * up, rest_h[1] + (mouth_h[1] - rest_h[1]) * up)
        el = (20 - 8 * up, -352 + 10 * up) if role != "clope" else (14, -336)
        # 9 déc. : la main monte jusqu'à mettre le FILTRE aux lèvres (bouche retrouvée dans le repère de la tête)
        c.save(); c.set_matrix(M_body); c.translate(238 * math.sin(p.get("prof_lean", 0.0)), 0)
        c.translate(0, -500 + bob); c.rotate(q["tilt"] * 0.6 + p.get("prof_tilt", 0.0)); c.scale(p.get("head_k", 0.85), p.get("head_k", 0.85)); c.translate(0, 500 - bob)
        mouth_d = c.user_to_device(62, -527); c.restore()
        mouth_u = c.device_to_user(*mouth_d)
        CL_ANG = (-1.75, -1.62)                                          # angle de la main : au repos (doigts vers le haut) / à la bouche
        cl_ang = CL_ANG[0] + (CL_ANG[1] - CL_ANG[0]) * up
        wm = clope_wrist_for_mouth(mouth_u, CL_ANG[1])
        hd = (rest_h[0] + (wm[0] - rest_h[0]) * up, rest_h[1] + (wm[1] - rest_h[1]) * up)
    elif p.get("prof_arm"):
        el, hd = p["prof_arm"]
    elif role == "talker":
        a = t * 3.6 + p["seed"]
        el, hd = (22, -352), (82 + 16 * math.sin(a), -338 + 18 * math.sin(a * 0.7 + 1))   # v23 : geste plus bas (sa main ne vient plus sur la braise du fumeur)
    else:
        el, hd = (14, -352), (36, -300)
    hand_at_mouth = role in ("clope", "vaper") and q.get("up", 0.0) > 0.6
    armp = lambda: (seg_path(c, SHp, el, 52, 48), seg_path(c, el, hd, 48, 42))
    union(c, [lambda: seg_path(c, SHp, el, 52, 48), lambda: seg_path(c, el, hd, 48, 42)], fit)
    body_light(c, armp)                                                 # bras entier : une seule lumière, même liseré que le buste
    if not p.get("prof_far"):
        rim(c, armp, -62 - bulk, 66 + bulk, 1.3, 0.16)
    edge_light(c, armp, a=0.5, w=5, sx=1)                                 # v17 : bras lisible sur le buste
    if role in ("clope", "vaper") and not hand_at_mouth:
        pass
    if p.get("prof_hand") and not p.get("prof_hand_late"):
        p["prof_hand"](c, hd, q, skin)
    elif role in ("clope", "vaper"):                                     # 9 déc. : clope entre index et majeur près du filtre (mains.main_clope), dépasse du dos de la main
        if not hand_at_mouth:
            clope_main(c, hd, cl_ang, skin, t, drift=2.4, soft=True)
    elif role not in ("listen2", "laugher", "listener"):
        draw_hand_t(c, hd[0], hd[1], skin, 1, el=el, ang=_ang(el, hd) - 0.3, thumb=(0, -1), pli=0.3)   # 9 déc. : main qui accompagne le geste, pouce en haut
    c.restore()
    # ---------- tête de profil
    c.save(); c.translate(238 * math.sin(p.get("prof_lean", 0.0)), 0)                # v16 : la tête suit le buste penché
    c.translate(0, -500 + bob); c.rotate(q["tilt"] * 0.6 + p.get("prof_tilt", 0.0)); c.scale(p.get("head_k", 0.85), p.get("head_k", 0.85)); c.translate(0, 500 - bob)
    c.push_group()
    hat = p.get("hat")
    piece(c, lambda: head_profile_path(c), skin, lw=3.5, shadow=False)
    c.save(); head_profile_path(c); c.clip()
    ell(c, 30, -540, 22, 12); c.set_source_rgba(0.85, 0.3, 0.3, 0.06); c.fill()
    if p.get("beard"):
        c.move_to(-20, -560); c.curve_to(0, -540, 30, -540, 60, -530); c.line_to(80, -480); c.line_to(-40, -480); c.close_path()
        c.set_source_rgba(*p["hc"], 0.85 if p["beard"] == "courte" else 0.32); c.fill()
        ell(c, 60, -526, 12, 7); c.set_source_rgb(*skin); c.fill()
    c.move_to(-90, -500); c.line_to(-46, -506); c.curve_to(-38, -530, -36, -548, -34, -560)
    c.curve_to(-30, -580, -8, -590, 4, -584); c.line_to(6, -560); c.line_to(16, -560); c.curve_to(18, -590, 30, -604, 48, -602)
    c.line_to(60, -680); c.line_to(-100, -680); c.close_path()
    c.set_source_rgb(*p["hc"]); c.fill()
    c.restore()
    rim(c, lambda: head_profile_path(c), -72, 80, 1.1, 0.18)
    piece(c, lambda: ell(c, -20, -558, 13, 21), lit(skin, 0.9), lw=3, shadow=False)
    ell(c, -20, -556, 5, 10); c.set_source_rgba(*lit(skin, 0.6), 0.8); c.fill()
    ex, ey = 34, -574
    if q["eyes"] > 0.25:
        c.move_to(ex - 10, ey); c.curve_to(ex - 4, ey - 9, ex + 8, ey - 8, ex + 12, ey - 2); c.curve_to(ex + 6, ey + 6, ex - 4, ey + 6, ex - 10, ey); c.close_path()
        c.set_source_rgb(0.98, 0.97, 0.95); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(2.2); c.stroke()
        circle(c, ex + 6 + 3 * q["gx"], ey - 1 + 2 * q["gy"], 5); c.set_source_rgb(0.1, 0.06, 0.05); c.fill()
        c.move_to(ex - 11, ey - 3); c.curve_to(ex - 3, ey - 11, ex + 8, ey - 10, ex + 13, ey - 3); c.set_source_rgb(*INK); c.set_line_width(3.2); c.stroke()
    else:
        c.move_to(ex - 10, ey); c.curve_to(ex - 2, ey + 5, ex + 6, ey + 5, ex + 12, ey); c.set_source_rgb(*INK); c.set_line_width(3.2); c.stroke()
    c.move_to(ex - 12, ey - 16 - 4 * q["brow"]); c.curve_to(ex, ey - 22 - 4 * q["brow"], ex + 10, ey - 20, ex + 18, ey - 14)
    c.set_source_rgb(*lit(p["hc"], 1.0)); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    if q["mouth"] > 0.15:
        ell(c, 58, -528, 7, 3 + 6 * q["mouth"]); c.set_source_rgb(0.25, 0.06, 0.08); c.fill()
    hc = ACCENTS.get(p.get("hatcol", "noir"), (0.1, 0.1, 0.12))
    if hat == "bonnet":
        def dome():
            c.new_sub_path(); c.move_to(-70, -568); c.curve_to(-80, -660, 50, -680, 58, -594); c.close_path()
        piece(c, dome, hc, lw=3.5, shadow=False)
        piece(c, lambda: (c.move_to(-74, -570), c.line_to(60, -596), c.line_to(62, -572), c.line_to(-72, -546), c.close_path()), lit(hc, 0.88), lw=3, shadow=False)
    elif hat in ("casquette", "casquette_dos"):
        def crown():
            c.new_sub_path(); c.move_to(-66, -578); c.curve_to(-70, -650, 40, -664, 52, -596); c.close_path()
        piece(c, crown, hc, lw=3.5, shadow=False)
        c.save()
        if hat == "casquette_dos":                                       # v16 : casquette à l'envers, visière dans la nuque
            c.translate(-14, 0); c.scale(-1, 1)
        piece(c, lambda: (c.move_to(44, -600), c.curve_to(80, -606, 104, -598, 112, -590), c.line_to(48, -584), c.close_path()), lit(hc, 0.8), lw=3, shadow=False)
        c.restore()
        rim(c, crown, -70, 52, 0.8)
    elif hat == "bob":
        def crown():
            c.new_sub_path(); c.move_to(-62, -590); c.curve_to(-66, -664, 46, -672, 50, -600); c.close_path()
        piece(c, crown, hc, lw=3.5, shadow=False)
        piece(c, lambda: (c.move_to(-64, -604), c.curve_to(-78, -594, -84, -578, -84, -566), c.curve_to(-30, -588, 30, -588, 72, -566),
                          c.curve_to(70, -582, 62, -598, 50, -606), c.close_path()), lit(hc, 0.85), lw=3, shadow=False)
        rim(c, crown, -66, 50, 0.8)
    if p.get("prof_head"):
        p["prof_head"](c, q, skin)
    warm_top_end(c, -690, -590)
    c.restore()
    if hand_at_mouth:                                                    # 9 déc. : main devant le visage, filtre aux lèvres (repère du buste, comme le bras)
        c.save(); c.set_matrix(M_torso)
        clope_main(c, hd, cl_ang, skin, t, drift=1.0, soft=False)
        c.restore()
    if p.get("prof_hand_late"):                                          # v19 : téléphone à l'oreille : la main passe DEVANT la tête
        p["prof_hand"](c, p["prof_hand_late"], q, skin)
    c.restore()


PS.person = person_t                                    # seated(), etc. de persos utilisent la version locale
PS.person_profile = person_profile_t


def camping_chair_t(c, back, col=(0.14, 0.3, 0.26)):
    """Chaise de camping (copie locale) : porte-gobelet passé côté table (gauche), loin des pieds du vapoteur."""
    if back:
        return PS_camping_chair(c, True, col)
    frame_c = (0.12, 0.12, 0.14)
    for sx in (-1, 1):
        c.move_to(sx * 150, -10); c.line_to(sx * 40, 185)
        c.move_to(sx * 60, -10); c.line_to(sx * 170, 185)
    c.set_source_rgb(*INK); c.set_line_width(16); c.stroke()
    for sx in (-1, 1):
        c.move_to(sx * 150, -10); c.line_to(sx * 40, 185)
        c.move_to(sx * 60, -10); c.line_to(sx * 170, 185)
    c.set_source_rgb(*frame_c); c.set_line_width(9); c.stroke()
    piece(c, lambda: (c.move_to(-150, -24), c.curve_to(-60, 8, 60, 8, 150, -24), c.line_to(150, -6), c.curve_to(60, 28, -60, 28, -150, -6), c.close_path()), lit(col, 0.85), lw=3, shadow=False)
    for sx in (-1, 1):
        piece(c, lambda sx=sx: rrect(c, sx * 150 - 26, -60, 52, 18, 8), lit(col, 0.8), lw=3, shadow=False)
        c.move_to(sx * 150, -50); c.line_to(sx * 150, -10); c.set_source_rgb(*frame_c); c.set_line_width(8); c.stroke()
    piece(c, lambda: (c.move_to(-146, -70), c.line_to(-196, -70), c.line_to(-190, -30), c.line_to(-152, -30), c.close_path()), lit(col, 0.7), lw=2.5, shadow=False)


PS_camping_chair = PS.camping_chair


PHONE_EAR_SLEEVE = (18, 20)                                              # prof_arm (-6, -528) - prof_hand_late (-24, -548) de « appel »


def phone_ear(c, hd, q, skin):
    """v19 / 9 déc. : téléphone plaqué contre l'oreille (profil) : on voit le dos du tél sur l'oreille, la main derrière
    (paume contre le dos du tél), doigts posés en biais sur la coque vers le haut, poignet sous la mâchoire."""
    ax = math.atan2(0.9, 0.42)                                           # axe du tél : haut derrière l'oreille -> bas vers la bouche
    L, Wd = 88, 40
    ctr = (hd[0] + 16 * math.cos(ax), hd[1] + 16 * math.sin(ax))
    c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, ctr[0], ctr[1], 52, (0.45, 0.7, 1.0), 0.35); c.restore()   # v23 : lueur de l'écran (le téléphone se lit sur le fond)
    c.save(); c.translate(*ctr); c.rotate(ax - math.pi / 2)              # repère du tél : y = axe long (bas vers +y)
    # 10 déc. (Noë, capture 5 : doigts en travers de la joue) : la main est DERRIÈRE le tél. Repère du tél : -x = côté nuque,
    # +x = côté visage. On ne voit que la tranche de la main / les bouts des doigts qui dépassent de la coque côté nuque
    # (sur les cheveux) et le poignet sous le bas du tél, qui rejoint la manche. Rien sur la joue.
    sw = (hd[0] + PHONE_EAR_SLEEVE[0] - ctr[0], hd[1] + PHONE_EAR_SLEEVE[1] - ctr[1])   # bout de manche (prof_arm) dans le repère du tél
    ra = -(ax - math.pi / 2)
    sx_, sy_ = sw[0] * math.cos(ra) - sw[1] * math.sin(ra), sw[0] * math.sin(ra) + sw[1] * math.cos(ra)
    sy_ = max(sy_, L / 2 + 6)
    hs = lit(skin, 1.12, 0.02)                                           # dos de main un peu plus clair que la tête (se détache de l'oreille)
    def hand_sil():
        MN._smooth(c, [(-6, -L / 2 + 6), (-Wd / 2 - 10, -L / 2 + 8), (-Wd / 2 - 20, -L / 2 + 26), (-Wd / 2 - 21, -2),
                       (-Wd / 2 - 17, L / 2 - 16), (-Wd / 2 - 8, L / 2 + 6), (min(sx_ - 14, -4), sy_ + 8), (sx_ + 10, sy_ + 8),
                       (Wd / 2 - 2, L / 2 - 4), (Wd / 2 - 8, 0)])
    hand_sil(); c.set_source_rgb(*INK); c.set_line_width(6.0); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgb(*hs); c.fill()
    c.save(); hand_sil(); c.clip()
    g = cairo.LinearGradient(-Wd / 2 - 22, 0, Wd / 2, 0); g.add_color_stop_rgba(0, *lit(skin, 1.3, 0.03), 0.55); g.add_color_stop_rgba(1, *lit(skin, 0.7), 0.8)
    c.set_source(g); c.paint(); c.restore()
    for fy in (-L / 2 + 30, -L / 2 + 50):                                # bouts des doigts : 2 plis doux, courts, sur la partie qui dépasse
        MN._crease(c, [(-Wd / 2 - 20, fy), (-Wd / 2 - 8, fy + 2)], hs, 3.4, 0.85, 0.58)
    MN._crease(c, [(-Wd / 2 - 12, L / 2 - 2), (-Wd / 2 + 2, L / 2 + 4)], hs, 3.2, 0.5, 0.64)   # tranche de la main sous le tél
    rrect(c, -Wd / 2 - 3, -L / 2 - 3, Wd + 6, L + 6, 11); c.set_source_rgba(0.55, 0.78, 1.0, 0.85); c.set_line_width(3); c.stroke()   # lumière de l'écran qui déborde sur la tranche
    piece(c, lambda: rrect(c, -Wd / 2, -L / 2, Wd, L, 9), (0.2, 0.21, 0.27), lw=2.8, shadow=False)                                   # dos (coque)
    for ly in (-L / 2 + 11, -L / 2 + 24):                                                                                          # bloc photo, en haut
        circle(c, -Wd / 2 + 11, ly, 5); c.set_source_rgb(0.05, 0.05, 0.08); c.fill()
    c.move_to(Wd / 2 - 6, -L / 2 + 8); c.line_to(Wd / 2 - 6, L / 2 - 30); c.set_source_rgba(1, 1, 1, 0.45); c.set_line_width(2.5); c.stroke()   # reflet
    c.restore()


def cast():
    mk = K.mk
    A = PS.ACCENTS
    B = PS.BLACKS
    hero = dict(role="listener", kind="parapet", x=1300, y=PAR_TOP - 4, s=0.88, turn=0.0, seed=2.3, outfit="coupevent",
                fit=B[1], pants=B[0], shoes=A["blanc"], skin=K.SKINS["metisse"], hair="boucles", hc=K.HAIRCOLS["noir"],
                hat=None, hatcol="noir", beard=None, stripe=None, phone_hand=True, armrest=True, hero=True, skip_arm=1)
    return [
        # 1. de dos sur le muret, regarde la ville : doudoune, bonnet rouge, mains posées sur la couvertine
        mk("listen2", "parapet", 780, PAR_TOP - 4, 0.72, 0.0, back=True, hat="bonnet", hatcol="rouge", outfit="doudoune", fit=B[2], pants=B[0],
           skin=K.SKINS["foncee"], hair="buzz", hc=K.HAIRCOLS["noir"], shoes=A["blanc"], seed=1.1),
        # 2. + 3. les deux qui parlent / clopent, de profil
        mk("clope", "debout", 830, 2016, 1.0, 0.0, view="profil", facing=1, head_k=0.78,
           prof_legs=(((-6, -262), (-14, -144), (-30, -26)), ((8, -262), (54, -150), (62, -26))),      # v24 : genou avant plus fléchi, jambe arrière d'appui      # v21 : appui sur la jambe arrière, jambe avant en avant
           outfit="survet", stripe="blanc", hat="casquette", hatcol="beige", fit=B[3], pants=B[1],
           skin=K.SKINS["doree"], hair="taper", hc=K.HAIRCOLS["brun"], beard=None, shoes=A["rouge"], seed=0.4),
        mk("talker", "debout", 1080, 1984, 0.92, 0.0, view="profil", facing=-1, head_k=0.78,
           prof_legs=(((-6, -262), (-20, -144), (-40, -26)), ((8, -262), (44, -152), (36, -26))),      # v24 : poids sur la jambe arrière tendue, genou avant fléchi (moins raide)      # v21 : pied arrière reculé (il se marre, en retrait)
           outfit="bomber", hat="bob", hatcol="gris", fit=B[0], pants=B[4], skin=K.SKINS["ebene"],
           hair="buzz", hc=K.HAIRCOLS["noir"], beard="courte", shoes=A["orange"], seed=1.7),
        # 4. sur la chaise de camping, téléphone (dos du téléphone vers nous) : polaire, afro, banane
        mk("phone", "chaise", 1575, 2250, 1.02, -0.15, head_k=0.79, chair=(0.13, 0.3, 0.3), hat="casquette_dos", hatcol="vert", outfit="polaire", fit=B[4], pants=B[2], bag=None,
           skin=K.SKINS["mate"], hair="taper", hc=K.HAIRCOLS["noir"], beard=None, shoes=A["beige"], seed=2.2),
        # vapoteur : veste coach, bonnet orange, baskets grises
        mk("vaper", "debout", 1755, 1998, 0.94, 0.55, seed=3.49, relax=-1, hipx=10, head_lean=0.09,
           legs_front={-1: ((-26, -140), (-64, -44)), 1: ((38, -144), (36, -46))},                   # v23 : poids sur la jambe droite, jambe gauche relâchée pied dehors                   # v21 : pieds serrés, penché vers son pote
           hat="bonnet", hatcol="orange", outfit="coach", fit=B[2], pants=B[0], skin=K.SKINS["claire"],
           hair="taper", hc=K.HAIRCOLS["chatain"], beard="rase", shoes=A["gris"]),
        # 5. celui qui rit : gilet sans manches sur sweat, casquette bleue, tresses (v17 : plus de sacoche = bloc noir illisible)
        mk("laugher", "debout", 2085, 2046, 0.96, -0.55, seed=0.8, relax=1, hipx=-8,
           legs_front={-1: ((-44, -144), (-54, -46)), 1: ((60, -146), (88, -46))},                  # v21 : jambes écartées, il part en arrière de rire
           hat="casquette", hatcol="bleu", outfit="gilet", fit=B[1], pants=B[3], bag=None,
           skin=K.SKINS["metisse"], hair="tresses", hc=K.HAIRCOLS["noir"], beard="courte", shoes=A["blanc"], rim_side=-1),
        # 6. au téléphone devant la porte de l'escalier : sweat col rond, bouclettes (v17 : un pas en retrait, tourné vers les deux)
        mk("appel", "debout", 2296, 1978, 0.9, -0.3, relax=1, view="profil", facing=-1, prof_lean=-0.05, head_k=0.79,
           prof_arm=((50, -396), (-6, -528)), prof_hand=phone_ear, prof_hand_late=(-24, -548), hat=None, outfit="sweat", fit=B[1], pants=B[3], skin=K.SKINS["foncee"], hair="bouclettes", hc=K.HAIRCOLS["noir"],
           beard="courte", shoes=A["vert"], seed=3.3, rim_side=-1),
        hero,
    ]


CAST = None

_pose0 = PS.pose


def _pose(p, t):
    q = _pose0(p, t)
    nod = nod_amt(t)
    rc = react(t)
    if p.get("hero"):
        q["arms"][1] = ("libre", (78, -246))                  # main droite posée sur la cuisse, tape le rythme (redessinée après les jambes)
        q["eyes"] = 0.0 if PS.blink_on(t, p["seed"]) else 1.0  # yeux mi-clos constants (paupières lourdes), plus de yeux fermés d'un plan à l'autre
        q["gx"], q["gy"] = 0.15, 0.35
    elif p["role"] == "listen2":
        q["arms"] = {-1: ("appui", None), 1: ("appui", None)}          # v18 : assis de dos sur le muret, mains à plat sur la couvertine (avant-bras visibles)
        q["prop"] = None
        q["tilt"] += 0.05 * nod
        q["lean"] = 0.03 * math.sin(t * 0.5)
    elif p["role"] == "laugher":
        burst = 0.6 + 0.4 * max(0.0, math.sin((t + p["seed"]) * 0.6))
        shake = math.sin((t + p["seed"]) * 26) * burst
        q.update(bounce=9 * abs(shake), lean=0.04 * shake, tilt=-0.12 * burst + 0.04 * shake, mouth=0.0, laugh=0.6 + 0.4 * burst, eyes=0.0, smile=1.0)
        q["arms"] = {-1: ("tend", (-146, -424 - 4 * abs(shake))), 1: ("poche", None)}   # v23 : main tout contre la vape          # v17 : il tend la main vers la vape que son pote lui passe
        q["elbow"] = {-1: (-162, -330)}
        if CUR_SHOT == "W":                                                     # v22 : hors champ en W : aucune main qui dépasse dans le cadre
            q["arms"] = {-1: ("poche", None), 1: ("poche", None)}
    elif p["role"] == "appel":
        q["arms"][-1] = ("poche", None)
    elif p["role"] == "phone":
        q["tilt"] += 0.03 * nod
    if not p.get("hero") and p.get("view") != "profil":
        q["tilt"] += 0.035 * nod * (1 if p["role"] != "laugher" else 0)          # tout le monde hoche la tête sur le beat
    # ---------- v11 : de la VIE (Jade) : expressions variées, regards entre potes, petits gestes
    if p.get("hero"):
        q["mouth"] = 0.0; q["smile"] = 0.55; q["brow"] = 0.25                  # petit sourire posé (plus de petit « o »)
    elif p["role"] == "vaper":
        up = q.get("up", 0.0)
        up = 0.0                                                                # v17 : il TEND sa vape à celui qui rit (bras dehors, coude visible)
        q["up"] = 0.0
        sw_ = 6 * math.sin(t * 1.3 + 0.4)
        q["arms"][1] = ("tend", (176 + sw_, -394 - sw_ * 0.5))
        q["elbow"] = {1: (128, -338)}
        if CUR_SHOT == "W":                                                     # v22 : plan large : vape tenue près du torse (le bras ne sort plus du cadre)
            q["arms"][1] = ("tend", (96 + sw_ * 0.3, -430 - sw_ * 0.3))
            q["elbow"] = {1: (118, -330)}
        q["arms"][-1] = ("poche", None)
        q["lean"] = q.get("lean", 0.0) + 0.07                                   # penché vers celui qui rit (v19 : plus franc)
        if up < 0.5:
            q.update(gx=0.7, gy=0.0, smile=0.9, brow=0.6, mouth=0.0, laugh=0.0 if (t * 0.7) % 2 < 1.0 else 0.45)   # il regarde son pote et se marre
        else:
            q.update(smile=0.4, brow=-0.3)
    elif p["role"] == "phone":
        if (t % 8.0) > 5.0:                                                     # il lève les yeux de son écran et rigole avec les autres
            q.update(gx=0.8, gy=-0.3, tilt=-0.04, smile=1.0, mouth=0.0, laugh=0.55 + 0.25 * abs(math.sin(t * 11)), brow=0.7, eyes=1.0)
        else:
            q.update(smile=0.6, brow=0.3, mouth=0.0)
    elif p["role"] == "appel":                                                  # au téléphone : il explique avec la main libre, sourcils levés
        a = t * 2.4 + p["seed"]
        q["arms"][-1] = ("poche", None)                                         # v17 : main libre dans la poche (plus de main isolée entre lui et celui qui rit)
        q.update(brow=0.6 + 0.3 * math.sin(t * 3), gx=-0.5, gy=-0.1, smile=0.35)
        q["lean"] = q.get("lean", 0.0) - 0.03
    elif p["role"] == "laugher":
        q["lean"] = q.get("lean", 0.0) + 0.05                                  # v21 : il part en arrière de rire (plus en miroir du vapoteur)
        q["tilt"] = q.get("tilt", 0.0) - 0.06
    elif p["role"] == "talker":                                                 # v18 : il raconte un truc et se marre, tête en arrière, penché vers son pote
        burst = max(0.0, math.sin(t * 0.8 + 0.6))
        q["lean"] = q.get("lean", 0.0) + 0.06 - 0.05 * burst
        q["tilt"] = q.get("tilt", 0.0) - 0.28 * burst
        q["mouth"] = 0.25 + 0.55 * burst * (0.75 + 0.25 * abs(math.sin(t * 11)))
    elif p["role"] == "clope":                                                  # v18 : penché vers celui qui raconte, il rit avec lui
        q["lean"] = q.get("lean", 0.0) - 0.05                                  # v21 : en appui arrière, détendu (l'autre se penche)
        q["tilt"] = q.get("tilt", 0.0) - 0.05
        q["mouth"] = 0.45 if (t * 0.8) % 2 < 1.1 else 0.0
    if p.get("view") != "profil" and not p.get("hero") and 0.06 < q.get("mouth", 0.0) < 0.3:
        q["mouth"] = 0.0                                                        # bouche fermée ou vraiment ouverte : plus de petit « o » figé
    return q


PS.pose = _pose


def turned(p, t):
    """Pendant la réaction au lancement du son, les potes tournent la tête vers le hero.
    v11 : le hero tourne doucement la tête (vers ses potes), le gars à la chaise se tourne vers celui qui rit quand il lève les yeux."""
    if p.get("hero"):
        return dict(p, turn=0.2 * math.sin(t * 0.37))
    if p["role"] == "phone" and (t % 8.0) > 5.0:
        p = dict(p, turn=0.32)
    rc = react(t)
    if rc <= 0 or p.get("hero") or p.get("back") or p.get("view") == "profil":
        return p
    side = -1 if p["x"] > 1300 else 1
    return dict(p, turn=p.get("turn", 0.0) * (1 - rc) + side * 0.45 * rc)


# ============================================================================ monde
FAR = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW, WH)
TOWER = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW, WH)
FARF = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW, WH)
NEAR = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW, WH)


def blurred(src, k):
    """v19 : vrai flou gaussien à pleine résolution (le sous-échantillonnage donnait des bords en escalier, « fond crénelé », une fois zoomé)."""
    from PIL import Image, ImageFilter
    src.flush()
    w_, h_, st = src.get_width(), src.get_height(), src.get_stride()
    im = Image.frombuffer("RGBA", (w_, h_), bytes(src.get_data()), "raw", "RGBA", st, 1)
    im = im.filter(ImageFilter.GaussianBlur(k * 0.7))
    out = cairo.ImageSurface(cairo.FORMAT_ARGB32, w_, h_)
    buf = out.get_data(); raw = im.tobytes("raw", "RGBA", out.get_stride())
    buf[:len(raw)] = raw; out.mark_dirty()
    return out


def init():
    global CAST, FAR_B, NEAR_B, TOWER_B, FARF_B
    build_far(FAR, TOWER, FARF); build_near(NEAR)
    FAR_B, NEAR_B = blurred(FAR, 6), blurred(NEAR, 4)
    TOWER_B, FARF_B = blurred(TOWER, 2), blurred(FARF, 6)
    CAST = cast()


def paint_layer(c, surf, small, k, blur):
    if blur and small is not None:
        c.set_source_surface(small, 0, 0); c.paint()
    else:
        c.set_source_surface(surf, 0, 0); c.paint()


BULBS = []
STR = [((CHIM_X + 140, CHIM_TOP - 150), (2250, 820), 110), ((CHIM_X + 220, CHIM_TOP - 268), (2250, 740), 90)]   # v11 : 2e fil plus bas (ne passe plus derrière « PARIS · 02:14 » en W)


def string_lights(c, t, glow_pass):
    """Guirlande d'ampoules : câble en chaînette + globes chauds."""
    for si, (a, b, sag) in enumerate(STR):
        n = 17 if si == 0 else 13
        pts = []
        for i in range(n + 1):
            u = i / n
            pts.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + sag * 4 * u * (1 - u)))
        if not glow_pass:
            c.move_to(*pts[0])
            for p in pts[1:]:
                c.line_to(*p)
            c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
        for i, (px, py) in enumerate(pts[1:-1], 1):
            fl = 0.88 + 0.12 * math.sin(t * 3 + i * 1.7 + si)
            if glow_pass:
                c.save(); c.set_operator(cairo.OPERATOR_ADD)
                glow(c, px, py + 22, 170, (1, 0.66, 0.3), 0.16 * fl)          # v11 : halo plus large et plus chaud
                glow(c, px, py + 22, 70, (1, 0.8, 0.5), 0.22 * fl)
                c.restore()
            else:
                c.move_to(px, py); c.line_to(px, py + 8); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
                gb = cairo.RadialGradient(px - 4, py + 18, 2, px, py + 22, 15)             # v11 : ampoule chaude (cœur blanc, bord orangé), plus de disque jaune-olive
                gb.add_color_stop_rgb(0, 1, 0.99, 0.92); gb.add_color_stop_rgb(0.55, 1, 0.86, 0.5); gb.add_color_stop_rgb(1, 1, 0.66, 0.28)
                circle(c, px, py + 22, 14); c.set_source(gb); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(2.6); c.stroke()
                c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, px, py + 22, 46, (1, 0.75, 0.38), 0.6 * fl); c.restore()


def smoke(c, t, x, y, seed, k=1.0):
    """Fumée de cheminée : volutes douces gris-violet qui montent et se dispersent."""
    rr = random.Random(int(seed * 1000))                   # v18 : bouffées irrégulières et larges (plus de cordon de perles)
    for j in range(9):
        u = ((t * 0.1 + j / 9.0 + seed + rr.uniform(-0.04, 0.04)) % 1.0)
        px = x + rr.uniform(-30, 30) * k + 50 * math.sin(u * 4 + j) * u * k + 120 * u * u * k
        py = y - 380 * u * k + rr.uniform(-20, 20)
        a = 0.17 * (1 - u) ** 1.5 * min(1, u * 6)
        c.save(); c.translate(px, py); c.scale(1.5, 1.0)
        glow(c, 0, 0, (60 + 150 * u) * k, (0.78, 0.7, 0.88), a)
        c.restore()


def plane(c, t):
    """Avion lointain : deux petites lumières qui clignotent, traverse le ciel lentement."""
    u = (t * 0.018 + 0.15) % 1.0
    x, y = -100 + u * (WW + 200), 760 - 160 * u
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    on = (t * 1.2) % 1.0 < 0.18
    glow(c, x, y, 18, (1, 0.2, 0.2), 0.9 if on else 0.35)
    glow(c, x + 18, y + 2, 12, (0.9, 0.95, 1), 0.9 if (t * 1.2 + 0.5) % 1.0 < 0.1 else 0.25)
    c.restore()


SEAT_FOOT = 112                                          # (repère local du hero) semelles sur la caisse : tibia ~1,4 tête (v13, avant 192 = tibias nains)


def front_shoe(c, x, y, sx, col):
    """v13 : basket vue de face (un peu d'en haut) : bout rond large, semelle, lacets. y = dessous de la semelle.
    Le haut (col) est caché par l'ourlet du pantalon, dessiné par-dessus."""
    c.save(); c.scale(1, 0.18); c.translate(0, (y + 2) / 0.18); glow(c, x, 0, 70, (0, 0, 0), 0.6); c.restore()   # ombre de contact
    light = sum(col) > 1.5
    sole = (0.93, 0.92, 0.9) if not light else (0.78, 0.78, 0.8)
    piece(c, lambda: rrect(c, x - 44, y - 16, 88, 16, 7), sole, lw=3, shadow=False)                       # semelle
    def upper():
        c.new_sub_path()
        c.move_to(x - 42, y - 14)
        c.curve_to(x - 46, y - 40, x - 30, y - 60, x, y - 60)
        c.curve_to(x + 30, y - 60, x + 46, y - 40, x + 42, y - 14)
        c.close_path()
    piece(c, upper, col, lw=3, shadow=False)
    c.save(); upper(); c.clip()
    g = cairo.LinearGradient(0, y - 60, 0, y - 14)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.25); g.add_color_stop_rgba(1, 1, 1, 1, 0.12)
    c.set_source(g); c.paint(); c.restore()
    c.move_to(x - 34, y - 22); c.curve_to(x - 16, y - 30, x + 16, y - 30, x + 34, y - 22)                 # couture du bout
    ac = (0.15, 0.15, 0.18) if light else (0.95, 0.95, 0.95)
    c.set_source_rgba(*ac, 0.5); c.set_line_width(2.5); c.stroke()
    for k in range(2):                                                                                  # lacets
        yy = y - 50 + k * 9
        c.move_to(x - 13, yy); c.line_to(x + 13, yy); c.set_source_rgba(*ac, 0.75); c.set_line_width(3); c.stroke()


def _cr_path(c, pts, start=True):
    """Courbe lisse (Catmull-Rom -> Bézier) passant par pts."""
    if start:
        c.move_to(*pts[0])
    else:
        c.line_to(*pts[0])
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        c.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6,
                   p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, p2[0], p2[1])


def leg_path(c, hip, knee, hem, w):
    """v14 : UNE jambe de pantalon vue de profil (pointe du pied vers +x), d'un seul contour lisse :
    devant = cuisse (quadriceps légèrement bombé) > rotule > tibia droit > cheville ; derrière = cheville > mollet bombé
    > creux du genou > dessous de cuisse > fesse. w = (hanche, cuisse, genou, mollet, ourlet, fesse).
    Marche debout (hanche au-dessus du genou) comme assis (cuisse horizontale, tibia vertical) : le « derrière » est
    toujours le côté +normale (dessous de la cuisse quand on est assis)."""
    wh, wt, wk, wc, wa, bt = w
    def nrm(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
        return (-dy / L, dx / L)
    def at(a, b, u, n, d):
        return (a[0] + (b[0] - a[0]) * u + n[0] * d, a[1] + (b[1] - a[1]) * u + n[1] * d)
    n1, n2 = nrm(hip, knee), nrm(knee, hem)
    nk = (n1[0] + n2[0], n1[1] + n2[1]); L = math.hypot(*nk) or 1; nk = (nk[0] / L, nk[1] / L)
    bend = 1.0 + 0.25 * max(0.0, 1 - (n1[0] * n2[0] + n1[1] * n2[1]))     # genou plié : la rotule s'arrondit vers l'extérieur
    front = [at(hip, knee, 0.0, n1, -wh / 2), at(hip, knee, 0.45, n1, -wt / 2 - 3), at(hip, knee, 0.86, n1, -wk / 2 - 1),
             at(knee, knee, 0, nk, -wk / 2 * bend), at(knee, hem, 0.16, n2, -wk / 2 + 2), at(knee, hem, 0.6, n2, -wa / 2 - 3),
             at(knee, hem, 1.0, n2, -wa / 2)]
    back = [at(knee, hem, 1.0, n2, wa / 2), at(knee, hem, 0.72, n2, wa / 2 + 1), at(knee, hem, 0.36, n2, wc / 2),
            at(knee, hem, 0.08, n2, wk / 2 - 2), at(knee, knee, 0, nk, wk * 0.36), at(hip, knee, 0.84, n1, wk / 2),
            at(hip, knee, 0.42, n1, wt / 2), at(hip, knee, 0.0, n1, wh / 2 + bt)]
    c.new_sub_path()
    _cr_path(c, front)
    c.curve_to(front[-1][0] - n2[1] * 3, front[-1][1] + n2[0] * 3, back[0][0] - n2[1] * 3, back[0][1] + n2[0] * 3, *back[0])   # ourlet
    _cr_path(c, back, start=False)
    d1 = (hip[0] - knee[0], hip[1] - knee[1]); L1 = math.hypot(*d1) or 1
    c.curve_to(back[-1][0] + d1[0] / L1 * 12, back[-1][1] + d1[1] / L1 * 12,
               front[0][0] + d1[0] / L1 * 10, front[0][1] + d1[1] / L1 * 10, *front[0])
    c.close_path()
    return n1, n2, nk


def draw_leg(c, hip, knee, hem, w, col, far=False):
    """Une jambe de pantalon pleine (contour encre), lumière harmonisée, pli derrière le genou."""
    path = lambda: leg_path(c, hip, knee, hem, w)
    piece(c, path, lit(col, 0.7) if far else col, lw=3.2, shadow=False)
    c.save(); n1, n2, nk = leg_path(c, hip, knee, hem, w); c.clip()
    g = cairo.LinearGradient(knee[0] - nk[0] * 60, knee[1] - nk[1] * 60, knee[0] + nk[0] * 60, knee[1] + nk[1] * 60)
    g.add_color_stop_rgba(0, 0.9, 0.85, 1, 0.12 if not far else 0.04)                                 # devant/dessus éclairé
    g.add_color_stop_rgba(1, 0, 0, 0.04, 0.3)                                                      # derrière/dessous dans l'ombre
    c.set_source(g); c.paint(); c.restore()
    if n1[0] * n2[0] + n1[1] * n2[1] < 0.6:                                                        # genou plié : petit pli dans le creux
        bk = (knee[0] + nk[0] * w[2] * 0.3, knee[1] + nk[1] * w[2] * 0.3)
        d = (hip[0] - knee[0], hip[1] - knee[1]); L = math.hypot(*d) or 1
        c.move_to(*bk); c.curve_to(bk[0] + d[0] / L * 10 - nk[0] * 8, bk[1] + d[1] / L * 10 - nk[1] * 8,
                                   bk[0] + d[0] / L * 22 - nk[0] * 12, bk[1] + d[1] / L * 22 - nk[1] * 12,
                                   bk[0] + d[0] / L * 30 - nk[0] * 12, bk[1] + d[1] / L * 30 - nk[1] * 12)
        c.set_source_rgba(0, 0, 0, 0.4); c.set_line_width(3); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()


def sneaker_side_t(c, x, y, col):
    """v17 : basket de profil SANS trait courbe (évoquait un logo) : semelle + couture droite + œillets."""
    piece(c, lambda: (c.move_to(x - 44, y - 6), c.curve_to(x - 46, y - 34, x - 20, y - 46, x + 4, y - 42), c.curve_to(x + 30, y - 32, x + 66, y - 24, x + 80, y - 8),
                      c.line_to(x + 80, y + 10), c.line_to(x - 44, y + 10), c.close_path()), col, lw=3, shadow=False)
    c.rectangle(x - 44, y + 1, 124, 9); c.set_source_rgb(*((0.95, 0.95, 0.94) if sum(col) < 1.5 else (0.8, 0.8, 0.82))); c.fill()
    c.move_to(x - 40, y - 3); c.line_to(x + 76, y - 3); c.set_source_rgba(0, 0, 0, 0.22); c.set_line_width(2.4); c.stroke()
    for k in range(3):
        circle(c, x + 2 + k * 12, y - 34 + k * 4, 2.6); c.set_source_rgba(0, 0, 0, 0.35); c.fill()


def side_shoe(c, x, y, col, k=0.75, far=False):
    """v14 : basket de profil, pointe vers +x, ~25 % plus petite ; x = au-dessus du TALON (cheville), y = sol."""
    c.save(); c.scale(1, 0.18); c.translate(0, y / 0.18); glow(c, x + 18, 0, 70 * k / 0.75, (0, 0, 0), 0.55); c.restore()
    c.save(); c.translate(x, y); c.scale(k, k)
    sneaker_side_t(c, 20, -10, lit(col, 0.72) if far else col)
    c.restore()


# ============================================================================ v16 : ASSIS DE PROFIL (hero sur le muret, gars à la chaise)
# Construction remplacée (plus de trois quarts) : profil franc, regard vers +x dans le repère local.
# Origine = dessus de l'assise sous la hanche. Bassin + cuisse avant + tibia avant = UNE forme opaque ;
# cuisse posée à plat sur l'assise, genou au bord, tibia vertical, pied à plat. Jambe arrière décalée, un ton plus sombre.
SIT_W = (84, 80, 60, 62, 48, 12)                               # hanche, cuisse, genou, mollet, ourlet, fesse
SIT_KX = 128                                                   # hanche -> genou (cuisse ~ tibia)


def sit_profile(c, p, t, sh, foot_y, lean=0.06, tilt=0.0, arm=None, far=None, far_hand=False, hand_fn=None, head_fn=None, butt=1.0, legs_rim=False, rim=False):
    pants = lit(p["pants"], sh * 1.1, 0.01)
    KX = SIT_KX
    # jambe arrière : décalée vers l'arrière et un peu plus haut, plus sombre (on voit son genou, son tibia et sa basket derrière)
    fh, fk, fm = (-8, -58), (KX + 20, -64), (KX + 14, foot_y - 38)        # v20 : trois quarts : genou lointain plus haut et plus avant
    if legs_rim:                                                          # v22 (chaise) : genou lointain juste derrière le proche (plus de « bloc » qui dépasse devant)
        fh, fk, fm = (-8, -54), (KX - 4, -50), (KX - 10, foot_y - 32)
    side_shoe(c, fm[0] - 4, foot_y - 14, p["shoes"], 0.78, True)
    draw_leg(c, fh, fk, fm, SIT_W, lit(pants, 0.85), far=True)
    # jambe avant + bassin : une seule forme
    nh, nk, nm = (0, -44), (KX, -36), (KX - 6, foot_y - 24)
    side_shoe(c, nm[0] - 4, foot_y, p["shoes"], 0.8, False)
    def pelvis():
        # 10 déc. (Noë : « bloc rectangulaire à la place des fesses ») : le bassin était tracé dans le sens INVERSE de la
        # jambe ; rempli avec elle (règle non nulle), leur zone commune s'annulait et laissait un trou rectangulaire
        # où l'on voyait la jambe arrière, sombre. Même sens que leg_path désormais : bassin et cuisse = une seule masse.
        c.new_sub_path()
        c.move_to(36, -104); c.curve_to(50, -100, 60, -92, 60, -80); c.line_to(60, 0); c.line_to(-54, 0)
        c.curve_to(-36 - 36 * butt, 0, -36 - 46 * butt, -8, -36 - 48 * butt, -30)            # fesse écrasée sur l'assise
        c.curve_to(-36 - 52 * butt, -66, -36 - 34 * butt, -104, -36, -108)                   # fesse -> dos (butt < 1 : moins de « boule »)
        c.close_path()
    nl = lambda: leg_path(c, nh, nk, nm, SIT_W)
    pelvis(); nl(); c.set_source_rgb(*INK); c.set_line_width(6.4); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    pelvis(); nl(); c.set_source_rgb(*pants); c.fill()
    c.save(); pelvis(); nl(); c.clip()
    g = cairo.LinearGradient(0, -100, 0, foot_y)                    # lumière de la guirlande au-dessus : dessus de cuisse un peu plus clair
    g.add_color_stop_rgba(0, 1, 0.86, 0.7, 0.13); g.add_color_stop_rgba(0.3, 1, 0.86, 0.7, 0.06); g.add_color_stop_rgba(0.6, 0, 0, 0.04, 0.08)   # v18 : plus de bande sombre au bassin
    g.add_color_stop_rgba(1, 0, 0, 0.04, 0.24)
    c.set_source(g); c.paint()
    c.move_to(-60, -2); c.curve_to(0, -6, 60, -6, KX - 34, -4)      # ombre du dessous de la cuisse sur l'assise
    c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(10); c.stroke()
    # 10 déc. (charte : cuisses avec du VOLUME, fesse ronde posée) : rondeur claire sur le dessus de la cuisse,
    # reflet arrondi sur la fesse, ombre de l'ourlet de la veste sur le bassin
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(-6, -70); c.curve_to(30, -78, 80, -76, KX - 14, -66)
    c.set_source_rgba(1, 0.88, 0.74, 0.07); c.set_line_width(20); c.stroke()
    bx = -36 - 48 * butt
    c.move_to(bx + 14, -74); c.curve_to(bx + 2, -58, bx + 2, -34, bx + 14, -18)
    c.set_source_rgba(1, 0.88, 0.74, 0.08); c.set_line_width(12); c.stroke()
    c.move_to(bx - 10, -44); c.curve_to(-30, -36, 10, -44, 60, -62)
    c.set_source_rgba(0, 0, 0.03, 0.3); c.set_line_width(9); c.stroke()
    c.restore()
    if rim and not legs_rim:                                        # v24 (héros) : liseré chaud cuisse / genou / tibia : jambes détachées des caisses et du muret
        edge_light(c, lambda: (pelvis(), nl()), a=0.6, w=6, y_top=-110, y_bot=foot_y, sx=1)
    if legs_rim:                                                    # v22 : liseré chaud sur le dessus de la cuisse, la rotule et le devant du tibia (noir sur tapis sombre)
        edge_light(c, lambda: (pelvis(), nl()), a=0.55, w=6, y_top=-110, y_bot=foot_y, sx=1)
    c.move_to(KX - 40, -4); c.curve_to(KX - 30, 4, KX - 22, 8, KX - 20, 16)   # creux du genou (un seul trait)
    c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(3.2); c.stroke()
    PS.folds(c, [((nm[0] - 26, nm[1] - 8), (nm[0] - 4, nm[1] - 2), (nm[0] + 22, nm[1] - 8))], (0, 0, 0), 0.3, 3)   # ourlet qui casse sur la basket
    # buste, bras, tête : profil standard, hanche (-262) posée en (0, -44)
    pp = dict(p, x=0, y=0, s=1.0, facing=1, view="profil", prof_lean=lean, prof_tilt=tilt, prof_arm=arm, prof_far=far,
              prof_far_hand=far_hand, prof_hand=hand_fn, prof_head=head_fn)
    c.save(); c.translate(0, 218)
    person_profile_t(c, pp, t, sh, legs=False)
    c.restore()


def sit_phone(c, hd, skin, flash=0.0, ang=-0.5):
    """Téléphone tenu dans la main, écran tourné vers le visage (9 déc. : mains.main_tel_dos : paume derrière le tél,
    doigts enroulés sur la coque, pouce côté écran ; on voit la coque, le bloc photo et la tranche éclairée)."""
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, hd[0] - 10, hd[1] - 50, 70 + 60 * flash, (0.5, 0.62, 1.0), 0.16 + 0.4 * flash)
    c.restore()
    tel_dos_t(c, hd, ang, SIT_PHONE_SIZE, skin)


def tel_dos_t(c, wrist, ang, size, skin, coque=(0.15, 0.15, 0.19), ink=INK):
    """10 déc. (Noë, capture 4 : « gant à barres, pouce vertical ») : tél vu de DOS tenu par le bas, dans le repère de
    mains.main_poing. Les doigts s'enroulent sur la coque (côté nous) en UNE forme pleine, lus par 3 plis courts ; le pouce
    est côté écran, donc DERRIÈRE le tél : on ne voit que sa base qui part du haut du poing et passe sous la coque.
    Plus de pouce en boudin posé en travers devant les doigts."""
    lw = MN._lw(size)
    MN._frame(c, wrist, ang, size, False)
    pw, ph = 36, 76
    xe = 78
    def fist():
        MN._smooth(c, [(0, -15), (22, -19), (xe - 10, -21), (xe + 1, -16), (xe + 4, 0), (xe + 1, 17), (xe - 10, 21), (22, 19), (0, 15)])
    thumb = [(12, -14), (28, -22), (46, -30)]
    # 1. silhouette commune poing + base du pouce (un seul contour)
    MN._hand(c, [('cap', thumb, 13.0, MN.lit(skin, 0.95)), ('path', fist, skin)], skin, ink, lw)
    # 2. le tél passe DEVANT le pouce mais DERRIÈRE les doigts (clip : tout sauf le poing)
    def phone_path():
        c.new_sub_path(); x, y, w, h, r = 58 - pw / 2, -24 - ph / 2 - 8, pw, ph, 6
        c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
        c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()
    c.save()
    c.rectangle(-400, -400, 800, 800); fist(); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.clip(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
    phone_path(); c.set_source_rgb(*coque); c.fill_preserve(); c.set_source_rgb(*ink); c.set_line_width(lw * 0.9); c.stroke()
    y0 = -24 - ph / 2 - 8
    for dy in (9, 20):                                                    # bloc photo
        c.new_sub_path(); c.arc(58 - pw / 2 + 9, y0 + dy, 5.2, 0, 2 * math.pi); c.set_source_rgb(0.05, 0.05, 0.08); c.fill()
    c.move_to(58 + pw / 2 - 5, y0 + 6); c.line_to(58 + pw / 2 - 5, y0 + ph - 14); c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(lw * 0.8); c.stroke()
    c.move_to(58 - pw / 2 + 3, y0 - 0.5); c.line_to(58 + pw / 2 - 3, y0 - 0.5)          # lumière de l'écran sur la tranche
    c.set_source_rgba(0.6, 0.75, 1, 0.8); c.set_line_width(lw * 0.9); c.stroke()
    c.restore()
    c.save(); phone_path(); c.clip(); fist(); c.set_source_rgb(*ink); c.set_line_width(2 * lw); c.stroke(); c.restore()   # contour du poing repassé sur la coque
    # 3. modelé et plis doux du poing
    c.save(); fist(); c.clip(); g = cairo.LinearGradient(0, -21, 0, 21)
    g.add_color_stop_rgba(0, *MN.lit(skin, 1.1), 0.45); g.add_color_stop_rgba(1, *MN.lit(skin, 0.84), 0.85); c.set_source(g); c.paint(); c.restore()
    for y in (-9.5, 0.5, 10.5):
        MN._crease(c, [(xe + 3, y), (xe - 8, y + 0.8)], skin, lw, 0.8, 0.58)
    MN._crease(c, [(xe - 16, -15), (xe - 18, 0), (xe - 16, 15)], skin, lw, 0.3, 0.7)
    MN._crease(c, [(14, -12), (30, -16)], skin, lw, 0.45, 0.66)          # pli à la base du pouce
    c.restore()


SIT_PHONE_SIZE = 80
SIT_PHONE_PLUG = (58, 22)                                               # bas du tél (prise du fil), repère local de la main


def sit_head(kind):
    def f(c, q, skin):
        c.save(); head_profile_path(c); c.clip()                    # lumière froide de l'écran, par en dessous et devant
        g = cairo.LinearGradient(70, -500, 0, -600)
        g.add_color_stop_rgba(0, 0.4, 0.55, 1.0, 0.28); g.add_color_stop_rgba(1, 0.4, 0.55, 1.0, 0.0)
        c.set_source(g); c.paint(); c.restore()
        if kind == "hero":
            ex, ey = 34, -574                                       # yeux mi-clos : paupière lourde
            if q["eyes"] > 0.25:
                c.move_to(ex - 12, ey + 1); c.curve_to(ex - 3, ey - 12, ex + 8, ey - 11, ex + 14, ey - 2); c.line_to(ex + 14, ey + 1)
                c.curve_to(ex + 6, ey - 2, ex - 3, ey - 2, ex - 12, ey + 1); c.close_path(); c.set_source_rgb(*lit(skin, 0.92)); c.fill()
                c.move_to(ex - 11, ey + 0.5); c.curve_to(ex - 2, ey - 3, ex + 7, ey - 3, ex + 13, ey); c.set_source_rgb(*INK); c.set_line_width(3.2); c.stroke()
            hc = (0.06, 0.05, 0.06)
            for (bx, by) in ((-66, -592), (-64, -614), (-52, -632), (-32, -644), (-8, -648), (16, -642), (36, -628), (48, -612)):   # boucles
                piece(c, lambda bx=bx, by=by: circle(c, bx, by, 15), hc, lw=2.4, shadow=False)
            piece(c, lambda: circle(c, -16, -552, 13 if CUR_SHOT in ("W", "R", "L") else 10), (0.98, 0.98, 1.0), lw=2.6, shadow=False)   # v24 : oreillette plus grosse en plan large    # écouteur filaire blanc
    return f


def sit_wire(c, ear, hand):
    """Fil d'écouteur : de l'oreille au bas du téléphone (repère assis)."""
    c.move_to(*ear); c.curve_to(ear[0] + 4, ear[1] + 60, hand[0] - 24, hand[1] - 10, hand[0] - 2, hand[1] + 2)   # v20 : sans boucle   # v17 : passe sous le poing
    wide = CUR_SHOT in ("W", "R", "L")                                       # v24 : plan large : fil blanc plus lisible
    c.set_source_rgba(*INK, 0.35); c.set_line_width(4.4 if wide else 3.2); c.stroke_preserve(); c.set_source_rgba(0.92, 0.92, 0.97, 0.95 if wide else 0.75); c.set_line_width(2.8 if wide else 1.6); c.stroke()   # v19 : fil fin et discret


def _rot_hip(pt, th):
    x, y = pt[0], pt[1] + 262
    return (x * math.cos(th) - y * math.sin(th), x * math.sin(th) + y * math.cos(th) - 262 + 218)


def hero_seated(c, p, t, sh):
    """Hero sur le muret, profil franc tourné vers ses potes (gauche) ; main arrière posée sur la couvertine derrière lui,
    main avant qui tient le téléphone devant la poitrine (loin des jambes) ; pieds à plat sur les caisses."""
    flash = max(0.0, 1 - abs(t - EVENT_T) / 0.35)
    arm = ((-6, -348), (86, -392))
    lean, tilt = 0.07, 0.14
    c.save(); c.scale(-1, 1)
    seat_contact(c, 110, -2)
    sit_profile(c, p, t, sh, SEAT_FOOT, lean, tilt, arm=arm, far=((34, -334), (116, -286)), far_hand="knee",   # v17 : vrai bras d'appui, coude vers l'arrière
                hand_fn=lambda c_, hd, q, skin: sit_phone(c_, hd, skin, flash), head_fn=sit_head("hero"), rim=True)
    th = 0.035 + 0.07 + PS.pose(p, t)["lean"] * 0.5
    o_ = MN._to_world((0, 0), -0.5, SIT_PHONE_SIZE, False, SIT_PHONE_PLUG)   # 9 déc. : prise du tél tenu par main_tel_dos
    hand = _rot_hip((arm[1][0] + o_[0], arm[1][1] + o_[1]), th)       # v17 : le fil finit sur la prise du téléphone (plus dans les doigts)
    ear = (238 * math.sin(lean) - 12, -552 + 218 + 8)
    sit_wire(c, ear, hand)
    c.restore()



def seated_legs_3q(c, p, t, sh, foot_y, side=-1):
    """v14 : assis de TROIS QUARTS (buste de face, bassin tourné) : les deux jambes partent du même côté (side),
    cuisse longue posée sur l'assise, genou plié net au bord, tibia presque vertical, pied à plat de profil.
    Repère : milieu de l'assise, hanches à y=0. Jambe proche (dessinée devant) un ton plus claire."""
    pants = lit(p["pants"], sh * 1.1, 0.01)
    c.save(); c.scale(side * -1, 1)                                                            # jambes vers -x dans le repère local
    W_ = (84, 80, 58, 62, 46, 10)
    legs = (dict(hip=(-18, -12), knee=(-148, 34), hem=(-156, foot_y - 30), far=True, fy=foot_y - 4),
            dict(hip=(36, 0), knee=(-100, 54), hem=(-104, foot_y - 26), far=False, fy=foot_y + 4))
    # v15 : UN seul bassin, posé à plat sur l'assise, soudé à la cuisse avant (un contour, aucune coupe) ;
    # la jambe arrière, plus sombre, sort de dessous. Repère retourné : genoux vers +x, fesse vers -x.
    far_, near = legs
    F = lambda q: (-q[0], q[1])
    c.save(); c.scale(-1, 1)
    side_shoe(c, -far_["hem"][0] + 2, far_["fy"], p["shoes"], 0.8, True)
    draw_leg(c, F(far_["hip"]), F(far_["knee"]), F(far_["hem"]), W_, pants, True)
    side_shoe(c, -near["hem"][0] + 2, near["fy"], p["shoes"], 0.8, False)
    def pelvis():
        c.new_sub_path()
        c.move_to(70, -42); c.curve_to(-40, -50, -96, -44, -112, -24)
        c.curve_to(-124, -6, -118, 16, -100, 22); c.line_to(60, 22); c.curve_to(76, 18, 82, -20, 70, -42); c.close_path()
    nl = lambda: leg_path(c, F(near["hip"]), F(near["knee"]), F(near["hem"]), W_)
    pc = lit(pants, 1.3, 0.02)                                                                  # jambe avant plus claire que l'arrière
    pelvis(); nl()
    c.set_source_rgb(*INK); c.set_line_width(6.4); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    pelvis(); nl(); c.set_source_rgb(*pc); c.fill()
    c.save(); pelvis(); nl(); c.clip()
    g = cairo.LinearGradient(0, -50, 0, foot_y)
    g.add_color_stop_rgba(0, 0.9, 0.85, 1, 0.1); g.add_color_stop_rgba(0.35, 0, 0, 0.04, 0.12); g.add_color_stop_rgba(1, 0, 0, 0.04, 0.3)
    c.set_source(g); c.paint()
    c.save(); c.translate(-2, 3); nl(); c.restore()                                             # liseré : dessus de cuisse et devant du tibia
    c.set_source_rgba(1, 0.86, 0.7, 0.3); c.set_line_width(6); c.stroke()
    c.restore()
    c.move_to(-96, 22); c.curve_to(-60, 26, 20, 26, 56, 22); c.set_source_rgba(0, 0, 0, 0.5); c.set_line_width(4); c.stroke()   # appui à plat
    kn = F(near["knee"])
    c.move_to(kn[0] - 30, kn[1] + 20); c.curve_to(kn[0] - 22, kn[1] + 12, kn[0] - 10, kn[1] + 14, kn[0] - 4, kn[1] + 24)          # pli au creux du genou
    c.set_source_rgba(0, 0, 0, 0.4); c.set_line_width(3); c.stroke()
    c.restore()
    seat_contact(c, 150, 26)
    c.restore()
    return 4 * nod_amt(t)


def seated_legs(c, p, t, sh, foot_y, wall_shadow=False):
    """v13 : jambes d'un perso assis de face (origine = milieu de l'assise, hanches à y=0), d'UN SEUL contour du bassin
    à l'ourlet : cuisse vue en raccourci (dessus éclairé) qui avance vers nous et se termine par une rotule ronde AU BORD
    de l'assise ; sous le genou, le tibia rentre (le genou le déborde : la pliure se lit), pend presque vertical et
    s'affine (genou > mollet > cheville) ; l'ourlet couvre le col de la basket, vue de face, posée à plat à foot_y.
    Genoux à peine plus écartés que les hanches (plus de « grenouille »). Renvoie le « tap » du beat (main sur la cuisse)."""
    pants = lit(p["pants"], sh * 1.1, 0.01)
    if wall_shadow:
        c.save(); c.scale(1, 0.55); glow(c, 0, 150, 150, (0, 0, 0), 0.45); c.restore()
    tapk = 4 * nod_amt(t)
    A = foot_y - 52                                                                           # cheville
    H = foot_y - 36                                                                           # ourlet (sur la basket)

    def leg(sx):
        c.new_sub_path()
        c.move_to(0, -16)
        c.line_to(sx * 102, -16)
        c.curve_to(sx * 110, -2, sx * 106, 18, sx * 102, 34)                                  # dehors de la cuisse (s'affine vers le genou)
        c.curve_to(sx * 100, 50, sx * 96, 60, sx * 90, 66)                                    # genou
        c.curve_to(sx * 94, 96, sx * 96, 124, sx * 90, A)                                     # mollet -> cheville
        c.curve_to(sx * 89, A + 8, sx * 90, H - 4, sx * 92, H)
        c.line_to(sx * 36, H)                                                                 # ourlet
        c.curve_to(sx * 38, H - 4, sx * 40, A + 8, sx * 42, A)
        c.curve_to(sx * 34, 124, sx * 32, 96, sx * 36, 68)                                    # mollet intérieur
        c.curve_to(sx * 30, 62, sx * 26, 48, sx * 26, 34)                                     # dedans du genou
        c.curve_to(sx * 20, 14, sx * 8, 2, 0, 0)                                              # dedans de cuisse -> entrejambe
        c.close_path()

    for sx in (-1, 1):
        front_shoe(c, sx * 66, foot_y, sx, p["shoes"])
    for sx in (-1, 1):
        piece(c, lambda sx=sx: leg(sx), pants, lw=3.2, shadow=False)
        c.save(); leg(sx); c.clip()
        g = cairo.LinearGradient(0, -16, 0, H)                                                # dessus de cuisse éclairé, ombre sous le genou
        g.add_color_stop_rgba(0, 0.9, 0.85, 1, 0.05)
        g.add_color_stop_rgba(0.2, 0.9, 0.85, 1, 0.13)
        g.add_color_stop_rgba(0.27, 0, 0, 0.04, 0.42)
        g.add_color_stop_rgba(0.5, 0, 0, 0.04, 0.2)
        g.add_color_stop_rgba(1, 0, 0, 0.04, 0.3)
        c.set_source(g); c.paint()
        c.restore()
        c.move_to(sx * 44, 40); c.curve_to(sx * 56, 48, sx * 76, 48, sx * 88, 40)            # rotule (petit reflet, pas de « ballon »)
        c.set_source_rgba(0.88, 0.84, 1, 0.18); c.set_line_width(4); c.stroke()
        c.move_to(sx * 34, 60); c.curve_to(sx * 48, 72, sx * 80, 72, sx * 94, 60)            # dessous du genou : la cuisse déborde du tibia
        c.set_source_rgba(*INK, 0.85); c.set_line_width(3.2); c.stroke()
        PS.folds(c, [((sx * 20, -2), (sx * 46, 8), (sx * 76, 2)),                             # pli de l'aine
                     ((sx * 48, H - 10), (sx * 64, H - 4), (sx * 82, H - 10))], (0, 0, 0), 0.32, 3)  # cassure de l'ourlet
    c.move_to(0, -12); c.line_to(0, 4); c.set_source_rgba(*INK, 0.6); c.set_line_width(3); c.stroke()
    return tapk


def chair_side_seated(c, p, t, sh):
    """v16 : chaise de camping vue de PROFIL (croisillon en X, toile d'assise, dossier incliné), le gars assis dessus de profil,
    tourné vers celui qui rit (droite). Repère : sol à y=0. Rien ne passe devant le gars (pas d'accoudoir côté nous)."""
    col = p["chair"]; fr = (0.12, 0.12, 0.14)
    Y = -SEAT_FOOT                                                                             # dessus de l'assise
    def bars(pairs, w, colr):
        for a, b in pairs:
            c.move_to(*a); c.line_to(*b)
        c.set_source_rgb(*colr); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    fr = (0.5, 0.52, 0.58)                                                                   # v23 : alu clair (plus de noir sur noir)
    frame = [((98, Y + 6), (-118, 0)), ((-96, Y + 12), (118, 0)), ((-96, Y + 12), (-150, Y - 250)), ((-108, Y - 86), (60, Y - 86)), ((60, Y - 86), (60, Y + 4))]   # v22 : assise plus profonde (cuisse posée dessus jusqu'au genou)
    bars(frame, 15, INK); bars(frame, 8, fr)
    piece(c, lambda: (c.move_to(-150, Y - 252), c.line_to(-128, Y - 256), c.line_to(-80, Y - 6), c.line_to(-100, Y + 6), c.close_path()), lit(col, 1.8, 0.05), lw=3, shadow=False)   # dossier
    piece(c, lambda: rrect(c, -112, Y - 96, 176, 18, 8), lit(col, 1.5, 0.04), lw=2.6, shadow=False)                                                  # accoudoir (côté loin)
    piece(c, lambda: (c.move_to(-104, Y - 2), c.curve_to(-40, Y + 8, 40, Y + 6, 106, Y - 4), c.line_to(108, Y + 10),
                      c.curve_to(40, Y + 22, -40, Y + 24, -104, Y + 14), c.close_path()), lit(col, 1.6, 0.04), lw=3, shadow=False)            # toile d'assise
    c.move_to(-100, Y + 13); c.curve_to(-40, Y + 22, 40, Y + 20, 104, Y + 9)
    c.set_source_rgba(1, 0.82, 0.58, 0.45); c.set_line_width(3.5); c.stroke()                   # v22 : ourlet avant de la toile éclairé (on lit l'assise sous la cuisse)
    for x_ in (-118, 118):
        c.save(); c.translate(x_, 0); c.scale(1, 0.25); glow(c, 0, 0, 22, (0, 0, 0), 0.6); c.restore()
    c.save(); c.translate(-6, Y)
    seat_contact(c, 100, 0)
    sit_profile(c, p, t, sh, SEAT_FOOT, 0.09, 0.16, arm=((-4, -350), (82, -384)), far=((-26, -352), (66, -372)),
                hand_fn=lambda c_, hd, q, skin: sit_phone(c_, hd, skin, 0.0, -0.45), head_fn=sit_head("chaise"), butt=0.55, legs_rim=True)   # v17 : fesse plate contre le dossier
    c.restore()


def seat_contact(c, w=150, y=-18):
    """Ombre de contact des fesses sur l'assise (visible de chaque côté du bassin)."""
    c.save(); c.translate(0, y); c.scale(1, 0.16); glow(c, 0, 0, w, (0, 0, 0), 0.75); c.restore()


def seated_chair_t(c, p, t, sh):
    """Assis sur la chaise de camping (copie locale de persos.seated « avant ») avec les jambes refaites.
    v13 : toile d'assise pleine, plus large que le bassin, sous les fesses (il ne flotte plus)."""
    col = p["chair"]
    piece(c, lambda: (c.move_to(-158, -44), c.curve_to(-60, -32, 60, -32, 158, -44), c.line_to(152, 14),
                      c.curve_to(60, 34, -60, 34, -152, 14), c.close_path()), lit(col, 2.2, 0.08), lw=3.2, shadow=False)
    c.move_to(-150, 6); c.curve_to(-60, 26, 60, 26, 150, 6); c.set_source_rgba(1, 1, 1, 0.22); c.set_line_width(4); c.stroke()  # ourlet de la toile
    c.move_to(-156, -40); c.curve_to(-60, -28, 60, -28, 156, -40); c.set_source_rgba(1, 0.85, 0.6, 0.25); c.set_line_width(3); c.stroke()  # bord éclairé par la guirlande
    seat_contact(c, 135, -14)
    c.save(); c.translate(0, 262)
    PS.person(c, dict(p, x=0, y=0, s=1.0), t, sh, legs=False)
    c.restore()
    seated_legs_3q(c, p, t, sh, 204, side=1)                                                 # v14 : trois quarts, genoux vers la droite


def seated_ledge(c, p, t, sh):
    """v13 : assis sur le muret. De face (hero) : fesses sur la couvertine (ombre de contact de chaque côté du bassin),
    cuisses en raccourci jusqu'à l'arête avant, tibias qui pendent devant le muret, pieds sur les caisses.
    De dos (bonnet rouge) : bassin et fesses écrasés sur la couvertine, jambes pendant côté vide (cachées)."""
    if p.get("back"):
        c.save(); c.translate(0, -26)                                                          # assis au milieu du dessus du muret
        seat_contact(c, 150, 10)
        c.save(); c.translate(0, 262)
        PS.person(c, dict(p, x=0, y=0, s=1.0), t, sh, legs=False)
        c.restore()
        pants = lit(p["pants"], sh * 1.1, 0.01)
        def seat():
            c.new_sub_path()
            c.move_to(-104, -34); c.curve_to(-124, -20, -128, 8, -118, 22)
            c.line_to(118, 22); c.curve_to(128, 8, 124, -20, 104, -34); c.close_path()
        piece(c, seat, lit(pants, 1.5, 0.03), lw=3.2, shadow=False)                         # bassin / fesses écrasés sur la couvertine
        c.move_to(0, -30); c.curve_to(3, -8, 0, 10, 0, 21); c.set_source_rgba(*INK, 0.7); c.set_line_width(3); c.stroke()   # couture arrière
        for sx in (-1, 1):
            c.move_to(sx * 20, -4); c.curve_to(sx * 50, 4, sx * 90, 4, sx * 112, -6); c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(3); c.stroke()  # poches arrière / pli de fesse
        c.move_to(-100, -32); c.line_to(100, -32); c.set_source_rgba(0, 0, 0, 0.4); c.set_line_width(6); c.stroke()  # ombre de la doudoune sur la ceinture
        c.save(); c.translate(0, 262); c.rectangle(-200, -600, 400, 600 - 262 - 34); c.clip()
        PS.person(c, dict(p, x=0, y=0, s=1.0), t, sh, legs=False)                            # le buste repasse devant le haut du bassin
        c.restore()
        c.restore()
        return
    hero_seated(c, p, t, sh)                                                                   # v16 : profil franc (plus de trois quarts)


def milk_crates(c, x, yb, w=250, hh=88):
    """Deux caisses de lait empilées devant le muret : le repose-pieds du hero."""
    for k in range(2):
        y1 = yb - k * hh
        col = (0.27, 0.30, 0.42) if k == 0 else (0.32, 0.35, 0.48)          # v24 : plastique gris-bleu plus clair (jambes noires détachées)
        piece(c, lambda: rrect(c, x - w / 2, y1 - hh, w, hh, 8), col, lw=3.2, shadow=(k == 0))
        for i in range(5):
            c.rectangle(x - w / 2 + 16 + i * (w - 32) / 5, y1 - hh + 18, (w - 32) / 5 - 12, hh - 34); c.set_source_rgba(0, 0, 0, 0.5); c.fill()
        c.move_to(x - w / 2 + 6, y1 - hh + 7); c.line_to(x + w / 2 - 6, y1 - hh + 7); c.set_source_rgba(1, 0.8, 0.55, 0.5); c.set_line_width(4); c.stroke()
    piece(c, lambda: (c.move_to(x - w / 2, yb - 2 * hh), c.line_to(x + w / 2, yb - 2 * hh), c.line_to(x + w / 2 - 14, yb - 2 * hh - 22), c.line_to(x - w / 2 + 14, yb - 2 * hh - 22), c.close_path()),
          (0.42, 0.44, 0.58), lw=3, shadow=False)                                              # dessus de la caisse (vu d'en haut) (v24 : plus clair)


def draw_member(c, p, t, sh):
    global RIM_K
    RIM_K = 1.0 if p.get("hero") else (1.7 if p["kind"] == "chaise" else (1.75 if CUR_SHOT in ("W", "R") else 1.4))   # v24 : plans larges : contour plus franc face au violet   # v22 : persos noirs plus lisibles (héros inchangé)
    try:
        _draw_member(c, p, t, sh)
    finally:
        RIM_K = 1.0


def _draw_member(c, p, t, sh):
    p = turned(p, t)
    kind = p["kind"]
    if kind == "chaise":
        sc = p["s"]
        c.save(); c.translate(p["x"], p["y"]); c.scale(sc, sc)
        c.save(); c.scale(1, 0.2); glow(c, 0, 0, 200, (0, 0, 0), 0.6); c.restore()
        chair_side_seated(c, p, t, sh)                                                         # v16 : chaise et gars de profil
        c.restore()
    elif kind == "parapet":
        if not p.get("back"):
            c.save(); c.translate(p["x"], PAR_BASE + 16); c.scale(1, 0.2); glow(c, -130 * p["s"], 0, 200, (0, 0, 0), 0.55); c.restore()
            milk_crates(c, p["x"] - 130 * p["s"], PAR_BASE + 16, 250 * p["s"], (p["y"] + SEAT_FOOT * p["s"] + 11 - PAR_BASE - 16) / -2.0)
        c.save(); c.translate(p["x"], p["y"]); c.scale(p["s"], p["s"])
        seated_ledge(c, p, t, sh)
        c.restore()
    else:
        PS.person(c, p, t, sh)


def speaker(c, x, y, t):
    """Enceinte Bluetooth cylindrique posée sur la couvertine (sans logo) : anneau LED qui bat sur les basses, s'allume au lancement."""
    on = ease((t - EVENT_T) / 0.2)
    bass = fv(BASS, t) * on
    c.save(); c.translate(x, y)
    c.save(); c.scale(1, 0.25); glow(c, 0, 40, 110, (0, 0, 0), 0.5); c.restore()
    piece(c, lambda: rrect(c, -80, -46, 160, 56, 26), (0.14, 0.14, 0.18), lw=3.2)
    c.save(); rrect(c, -80, -46, 160, 56, 26); c.clip()
    for i in range(16):
        for j in range(4):
            circle(c, -70 + i * 9.5, -36 + j * 12, 1.8); c.set_source_rgba(0, 0, 0, 0.5); c.fill()
    g = cairo.LinearGradient(0, -46, 0, 10); g.add_color_stop_rgba(0, 1, 1, 1, 0.14); g.add_color_stop_rgba(0.5, 1, 1, 1, 0); c.set_source(g); c.paint()
    c.restore()
    for sx in (-1, 1):
        piece(c, lambda sx=sx: ell(c, sx * 76, -18, 12, 27), (0.2, 0.2, 0.25), lw=2.6, shadow=False)
    col = (0.65 + 0.35 * bass, 0.35, 1.0)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    for sx in (-1, 1):
        ell(c, sx * 76, -18, 8, 20); c.set_source_rgba(*col, 0.25 + 0.7 * on * (0.5 + bass)); c.set_line_width(4); c.stroke()
        glow(c, sx * 76, -18, 60 + 60 * bass, col, 0.25 * on + 0.3 * bass)
    c.restore()
    c.restore()


def moth_and_cat(c, t):
    """Chat noir sur le muret : assis, il bondit de temps en temps sur un papillon de nuit (instant d'action)."""
    x0, y0 = 1575, PAR_TOP - 6
    jump = None
    for j0 in CAT_JUMPS:
        if j0 <= t < j0 + 1.1:
            jump = (t - j0) / 1.1
    # v11 : papillon de nuit supprimé (il se lisait comme des « lunettes » beiges qui flottent dans le ciel)
    if jump is None:
        cat(c, x0, y0, t)
        return
    h = 250 * math.sin(math.pi * jump)                                                     # bond de profil, vers la droite
    ang = -0.75 + 1.3 * jump
    blk = (0.08, 0.075, 0.1)
    reach = math.sin(math.pi * min(1.0, jump * 1.4))
    c.save(); c.translate(x0 - 50 + 110 * jump, y0 - 70 - h); c.rotate(ang)
    c.move_to(-80, -6); c.curve_to(-140, -10, -170, -70, -215, -60)                      # queue
    c.set_source_rgb(*INK); c.set_line_width(24); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke_preserve(); c.set_source_rgb(*blk); c.set_line_width(15); c.stroke()
    PS.chain(c, [((-60, 14), (-110, 40), 30, 22), ((-110, 40), (-150, 30), 22, 16)], lit(blk, 0.8), 3)      # pattes arrière tendues
    piece(c, lambda: ell(c, 0, 0, 96, 40), blk, lw=3.4)                                    # corps
    PS.chain(c, [((60, 16), (110 + 40 * reach, 8 - 30 * reach), 26, 18)], lit(blk, 0.85), 3)                # patte avant (fond)
    PS.chain(c, [((70, 20), (130 + 40 * reach, 22 - 20 * reach), 26, 18)], blk, 3)                         # patte avant (devant)
    piece(c, lambda: ell(c, 112, -26, 38, 32), (0.09, 0.085, 0.11), lw=3.2, shadow=False)  # tête
    piece(c, lambda: (c.move_to(92, -48), c.line_to(96, -90), c.line_to(116, -56), c.close_path()), blk, lw=3, shadow=False)
    piece(c, lambda: (c.move_to(118, -54), c.line_to(132, -92), c.line_to(140, -50), c.close_path()), blk, lw=3, shadow=False)
    c.set_source_rgb(1, 0.85, 0.2); ell(c, 130, -30, 9, 8); c.fill()
    c.set_source_rgb(0.05, 0.03, 0.04); ell(c, 133, -30, 3.5, 7); c.fill()
    rim(c, lambda: ell(c, 0, 0, 96, 40), -96, 96, 1.2, 0.25)
    c.restore()


def play_wave(c, t):
    """Lancement du son : onde de lumière qui part du téléphone du hero."""
    u = (t - EVENT_T) / 1.2
    if not (0 <= u <= 1):
        return
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    for k in range(3):
        uu = u - k * 0.12
        if 0 < uu < 1:
            circle(c, 1225, 1405, 40 + 900 * uu); c.set_source_rgba(0.7, 0.5, 1, 0.35 * (1 - uu)); c.set_line_width(10 * (1 - uu) + 2); c.stroke()
    c.restore()


def crate_table(c, x, y):
    """Deux caisses de lait empilées + planche : canettes, boîte à pizza ouverte."""
    sc = 1.0
    piece(c, lambda: rrect(c, x - 130, y - 130, 120, 110, 8), (0.12, 0.15, 0.28), lw=3.2)
    piece(c, lambda: rrect(c, x + 10, y - 130, 120, 110, 8), (0.16, 0.18, 0.3), lw=3.2)
    for bx in (x - 130, x + 10):
        for k in range(4):
            c.rectangle(bx + 12 + k * 26, y - 112, 14, 74); c.set_source_rgba(0, 0, 0, 0.55); c.fill()
        c.move_to(bx + 4, y - 122); c.line_to(bx + 116, y - 122); c.set_source_rgba(0.7, 0.75, 1, 0.3); c.set_line_width(2.5); c.stroke()
    piece(c, lambda: c.rectangle(x - 190, y - 160, 380, 32), (0.38, 0.27, 0.2), lw=3.2)
    for k in range(5):
        c.move_to(x - 180 + k * 74, y - 154); c.line_to(x - 150 + k * 74, y - 134)
    c.set_source_rgba(0, 0, 0, 0.22); c.set_line_width(2.2); c.stroke()
    for (cx_, col) in ((x - 110, (0.78, 0.6, 0.2)), (x - 66, (0.3, 0.55, 0.85)), (x - 24, (0.8, 0.8, 0.82))):   # canettes sans logo : bandes de couleur
        piece(c, lambda: rrect(c, cx_ - 16, y - 240, 32, 82, 7), (0.8, 0.8, 0.84), lw=2.6, shadow=False)
        c.rectangle(cx_ - 16, y - 218, 32, 30); c.set_source_rgb(*col); c.fill()
        c.rectangle(cx_ - 16, y - 240, 32, 6); c.set_source_rgb(0.55, 0.56, 0.6); c.fill()
    # boîte à pizza ouverte (kraft, sans inscription)
    piece(c, lambda: (c.move_to(x + 20, y - 160), c.line_to(x + 170, y - 160), c.line_to(x + 158, y - 188), c.line_to(x + 32, y - 188), c.close_path()), (0.62, 0.48, 0.32), lw=3, shadow=False)
    piece(c, lambda: (c.move_to(x + 36, y - 188), c.line_to(x + 154, y - 188), c.line_to(x + 162, y - 232), c.line_to(x + 28, y - 232), c.close_path()), (0.52, 0.4, 0.27), lw=3, shadow=False)
    c.set_source_rgb(0.85, 0.5, 0.2); ell(c, x + 95, y - 172, 56, 10); c.fill()
    c.set_source_rgb(0.95, 0.75, 0.35); ell(c, x + 95, y - 174, 46, 7); c.fill()
    for (dx_, dy_) in ((-30, 1), (-6, -3), (14, 2), (34, -2), (-16, 4)):          # v18 : pepperonis éparpillés (plus en rang)
        circle(c, x + 95 + dx_, y - 174 + dy_, 4); c.set_source_rgb(0.7, 0.2, 0.15); c.fill()


def cat(c, x, y, t):
    """Chat noir assis sur le muret, de face : queue qui bat, yeux jaunes."""
    c.save(); c.translate(x, y)
    tail = math.sin(t * 1.4) * 14
    c.move_to(44, -6); c.curve_to(86, 0, 96 + tail, -34, 80 + tail, -62)          # v21 : queue plus courte et plus fine
    c.set_source_rgb(*INK); c.set_line_width(17); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke_preserve()
    c.set_source_rgb(0.08, 0.075, 0.1); c.set_line_width(10); c.stroke()
    body = lambda: (c.move_to(-52, 0), c.curve_to(-62, -60, -34, -120, 0, -122), c.curve_to(34, -120, 62, -60, 52, 0), c.close_path())
    piece(c, body, (0.08, 0.075, 0.1), lw=3.4)
    for sx in (-1, 1):
        piece(c, lambda sx=sx: (c.move_to(sx * 30, -118), c.line_to(sx * 42, -166), c.line_to(sx * 12, -140), c.close_path()), (0.08, 0.075, 0.1), lw=3, shadow=False)
        piece(c, lambda sx=sx: ell(c, sx * 30, 0, 22, 12), (0.1, 0.095, 0.13), lw=2.6, shadow=False)
    piece(c, lambda: ell(c, 0, -134, 36, 30), (0.09, 0.085, 0.11), lw=3.2, shadow=False)
    for sx in (-1, 1):
        c.set_source_rgb(1, 0.85, 0.2); ell(c, sx * 14, -138, 7, 5.5 if (t % 4.0) > 0.15 else 1.2); c.fill()
        c.set_source_rgb(0.05, 0.03, 0.04); ell(c, sx * 14 - 2.5, -137, 2.2, 5.5 if (t % 4.0) > 0.15 else 1.0); c.fill()
    glow(c, 0, -138, 60, (1, 0.8, 0.3), 0.08)
    c.restore()


def door_light(c, t):
    """Lumière chaude de l'escalier qui déborde sur le toit."""
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    fl = 0.92 + 0.08 * math.sin(t * 9) * (1 if int(t * 0.7) % 5 else 1.8)
    for k in range(7):
        wdt = 40 + k * 55
        g = cairo.LinearGradient(2245, 1960, 2000, 2640)
        g.add_color_stop_rgba(0, 1, 0.7, 0.32, 0.075 * fl); g.add_color_stop_rgba(1, 1, 0.6, 0.25, 0)
        c.move_to(2160 - wdt * 0.2, 1960); c.line_to(2330 + wdt * 0.2, 1960); c.line_to(2200 - 60 + wdt * 0.0 + 150, 2680); c.line_to(1500 - wdt * 0.6, 2680); c.close_path()
        c.set_source(g); c.fill()
    c.save(); c.translate(2150, 2300); c.scale(1, 0.5); glow(c, 0, 0, 640, (1, 0.68, 0.3), 0.14 * fl); c.restore()
    glow(c, 2245, 1750, 420, (1, 0.7, 0.35), 0.17 * fl)
    glow(c, LAMP[0], LAMP[1], 130, (1, 0.9, 0.55), 0.55 * fl)
    c.restore()


def hero_aura(c, t):
    """v10 : plus de gros halo violet sur le hero (il « lavait » tout le buste) : juste un léger souffle sur les basses."""
    bass = fv(BASS, t)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, 1300, 1330, 380, (0.6, 0.35, 1), 0.02 + 0.05 * bass)
    c.restore()


def floor_light_and_shadows(c, t):
    """v10 : lumière au sol cohérente avec les sources.
    - guirlande : une flaque chaude sous chaque ampoule (projetée sur le zinc devant le muret), pas autour des gens ;
    - porte de l'escalier : les gens à droite ont une ombre longue qui part à l'opposé de la porte (vers nous, à gauche) ;
    - à gauche (loin de la porte) : lune derrière à gauche + guirlande au-dessus -> ombre courte vers la droite."""
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    for si, (a, b, sag) in enumerate(STR[:1]):
        n = 17
        for i in range(1, n):
            u = i / n
            bx = a[0] + (b[0] - a[0]) * u
            fy = 2060 + 60 * math.sin(u * math.pi)                              # sol à l'aplomb de la guirlande
            fl = 0.88 + 0.12 * math.sin(t * 3 + i * 1.7 + si)
            c.save(); c.translate(bx, fy); c.scale(1, 0.22); glow(c, 0, 0, 170, (1, 0.72, 0.4), 0.1 * fl); c.restore()
    c.restore()
    door = (2245, 1960)
    for p in CAST:
        if p["kind"] not in ("debout", "chaise"):
            continue
        fx, fy = p["x"], p["y"]
        s_ = p.get("s", 1.0)
        if fx > 1650:
            dx, dy = fx - door[0], (fy - door[1]) * 3.0 + 120
            L = 230 + 120 * min(1.0, 300 / max(60.0, math.hypot(fx - door[0], fy - door[1])))
            a_ = 0.5
        else:                                                                   # v23 : guirlande au-dessus + lune derrière à gauche : ombre nette vers nous, à droite
            dx, dy = 0.55, 1.0
            L, a_ = 190, 0.5
        ang = math.atan2(dy, dx)
        c.save(); c.translate(fx, fy - 4); c.scale(1, 0.45); c.rotate(ang); c.translate(L * 0.5 * s_, 0); c.scale(1, 0.32)
        glow(c, 0, 0, L * 0.62 * s_, (0.02, 0.0, 0.05), a_)
        c.restore()
        c.save(); c.translate(fx, fy - 4); c.scale(1, 0.18); glow(c, 0, 0, 120 * s_, (0, 0, 0), 0.5); c.restore()    # contact au sol


def world(c, t, blur, k_shot=0):
    paint_layer(c, NEAR, NEAR_B, 4, blur > 1)
    # reflets des ampoules dans les flaques
    # v11 : plus de traînées horizontales (lues comme un « flare » posé au sol) : les reflets sont dans les flaques
    door_light(c, t)
    smoke(c, t, 190, CHIM_TOP - 150, 0.3, 1.1)
    floor_light_and_shadows(c, t)
    # v24 : enceinte retirée (Nora : « barre violette flottante » illisible sur le muret)
    moth_and_cat(c, t)                                                     # le chat est sur le muret : derrière les potes debout
    for p in sorted(CAST, key=lambda q: q["y"] if q["kind"] != "parapet" else 0):
        if p["kind"] == "chaise":
            crate_table(c, 1250, 2300)
        sh = 0.9 if p["kind"] == "parapet" else 0.95 - 0.12 * max(0, (p["x"] - 2000) / 400) * 0
        draw_member(c, p, t, 1.0 if p.get("hero") else sh)
    hero_aura(c, t)
    play_wave(c, t)
    string_lights(c, t, False)
    string_lights(c, t, True)
    # vapeur / poussière chaude autour de la guirlande
    r = random.Random(5)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    for k in range(28):
        ph = r.uniform(0, 100); sp = r.uniform(0.04, 0.1)
        xx = 400 + r.uniform(0, 1700) + 40 * math.sin(ph + t * sp * 4)
        yy = 1150 + ((ph * 40 + t * 22 * sp * 10) % 900)
        c.set_source_rgba(1, 0.9, 0.7, 0.3); circle(c, xx, yy, 2.2); c.fill()
    c.restore()


def far(c, t, blur):
    paint_layer(c, FAR, FAR_B, 6, blur > 0)
    moon(c)
    paint_layer(c, TOWER, TOWER_B, 2, blur > 0)                          # la tour reste nette et dorée même quand le fond est flou
    eiffel_dyn(c, t)
    paint_layer(c, FARF, FARF_B, 6, blur > 0)
    # v23 : plus d'avion (Nora : point rouge isolé lu comme un objet flottant)
    r = random.Random(9)
    c.save()
    for i, (wx, wy, ww_, wh_) in enumerate(TWINK[:60]):                   # fenêtres lointaines qui s'allument / s'éteignent
        v = S.twinkle(t, i, 0.12)
        if v < 0.12:
            c.rectangle(wx, wy, ww_, wh_); c.set_source_rgb(0.12, 0.1, 0.22); c.fill()
        elif v > 0.93:
            c.rectangle(wx, wy, ww_, wh_); c.set_source_rgb(1, 0.82, 0.45); c.fill()
    c.restore()
    smoke(c, t, 700, 1330, 0.6, 0.9)


def fg_bokeh(c, t, u, cx):
    """Grosses ampoules floues au premier plan (profondeur de champ)."""
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    r = random.Random(41)
    for i in range(5):
        bx = (r.uniform(-0.1, 1.1) * W + 40 * math.sin(t * 0.3 + i) - (u - 0.5) * 120 * (1 + i % 3)) 
        by = r.uniform(1500, 1980)
        rad = r.uniform(60, 110)
        g = cairo.RadialGradient(bx, by, rad * 0.5, bx, by, rad)
        g.add_color_stop_rgba(0, 1, 0.78, 0.45, 0.07); g.add_color_stop_rgba(0.6, 1, 0.78, 0.45, 0.035); g.add_color_stop_rgba(1, 1, 0.78, 0.45, 0)
        c.set_source(g); c.arc(bx, by, rad, 0, 2 * math.pi); c.fill()
    c.restore()


CUR_SHOT = None                                                         # v22 : plan en cours (pose du vapoteur repliée en W)
RIM_K = 1.0                                                            # v22 : renfort du liseré (1 = héros inchangé, M et C intacts)


def shot(cx, cy, z0, z1, blur, pan=0.0, key=None):
    def f(c, t, u):
        global CUR_SHOT
        CUR_SHOT = key
        z = z0 + (z1 - z0) * u
        ph, idx = K.beat_phase(t)
        nod = math.exp(-ph * 5) * (1 if idx % 2 == 0 else 0.5)
        rot = 0.006 * math.sin(t * 1.1) + 0.003 * nod
        hx, hy = 6 * math.sin(t * 0.7), 4 * math.sin(t * 1.3) + 4 * nod
        x = cx + pan * (u - 0.5)
        zf = 1 + (z - 1) * 0.45
        c.save(); c.translate(W / 2, H / 2); c.rotate(rot); c.scale(zf, zf)
        c.translate(-(1200 + (x - 1200) * 0.45) + hx * 0.5, -(1350 + (cy - 1350) * 0.6) + hy * 0.5)
        far(c, t, blur)
        c.restore()
        c.save(); c.translate(W / 2, H / 2); c.rotate(rot); c.scale(z, z); c.translate(-x + hx, -cy + hy)
        world(c, t, blur)
        if z1 < 1.0:                                                           # v17 : plan large : vignette qui ramène l'œil sur le hero
            hx_, hy_ = 1300, PAR_TOP - 260
            g = cairo.RadialGradient(hx_, hy_, 260, hx_, hy_, 1250)
            g.add_color_stop_rgba(0, 0.02, 0, 0.06, 0.0); g.add_color_stop_rgba(0.5, 0.02, 0, 0.06, 0.28); g.add_color_stop_rgba(1, 0.02, 0, 0.06, 0.55)
            c.set_source(g); c.paint()
            c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, hx_ + 20, hy_ + 40, 300, (1, 0.72, 0.45), 0.09); c.restore()
        c.restore()
        fg_bokeh(c, t, u, cx)
    return f


def caption_toit(c, t):
    """Bandeau titre v9 : plus petit, translucide, calé en haut à gauche sous la barre TikTok (dégage la tour)."""
    a = min(1, t / 0.4)
    c.select_font_face(K.FONT_TITLE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if sys.platform == "win32" else cairo.FONT_WEIGHT_NORMAL)
    fs = 38
    c.set_font_size(fs)
    line = f"{K.ARTISTE} – {K.MORCEAU}"
    e = c.text_extents(line)
    if e.x_advance > 520:
        fs = fs * 520 / e.x_advance; c.set_font_size(fs); e = c.text_extents(line)
    note_w = 46
    x, y = 74, 470
    bx, by, bw, bh, rr_ = x - 24, y - 46, e.x_advance + note_w + 48, 66, 20
    c.save()
    c.set_source_rgba(0.08, 0.05, 0.14, 0.42 * a); rrect(c, bx, by, bw, bh, rr_); c.fill()
    c.set_source_rgba(1, 1, 1, 0.28 * a); rrect(c, bx, by, bw, bh, rr_); c.set_line_width(2); c.stroke()
    ph, _ = K.beat_phase(t)
    ny = y - 14 - 5 * math.exp(-ph * 5)
    c.set_source_rgba(0.78, 0.6, 1, 0.95 * a)
    c.save(); c.translate(x + 12, ny + 8); c.scale(1.2, 0.9); c.arc(0, 0, 9, 0, 2 * math.pi); c.restore(); c.fill()
    c.rectangle(x + 20, ny - 26, 5, 34); c.fill()
    c.move_to(x + 25, ny - 26); c.curve_to(x + 37, ny - 20, x + 40, ny - 13, x + 35, ny - 5); c.set_line_width(4.5); c.stroke()
    c.move_to(x + note_w, y); c.set_source_rgba(1, 1, 1, 0.92 * a); c.show_text(line)
    c.set_font_size(31)                                                          # v17 : « PARIS · 02:14 » lisible (plus grand, plein, détouré)
    sub = f"{os.environ.get('VILLE', 'paris').upper().replace(chr(95), chr(32))} · {K.HEURE}"
    es = c.text_extents(sub)
    c.set_source_rgba(0.06, 0.03, 0.12, 0.55 * a); rrect(c, x - 14, y + 26, es.x_advance + 26, 42, 14); c.fill()
    c.move_to(x - 2, y + 58); c.text_path(sub)
    c.set_source_rgba(0.04, 0.02, 0.1, 0.8 * a); c.set_line_width(4); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgba(1, 0.93, 0.82, 0.97 * a); c.fill()
    c.restore()


S.caption = caption_toit


def planche_from_stills(name):
    from PIL import Image, ImageDraw
    files = sorted(glob.glob("still_*_*.png"))
    order = [k for k in dict.fromkeys(PATTERN)]                   # v18 : la planche suit l'ordre du montage (1re case = plan d'ouverture)
    byname = {f.split("_")[-1][:-4]: f for f in files}
    tw, th = 540, 960
    sheet = Image.new("RGB", (tw * 3, th * 2), (10, 8, 18))
    for i, n in enumerate(order):
        if n not in byname:
            continue
        im = Image.open(byname[n]).convert("RGB")
        im.save(f"{name}_{n}.png")
        sheet.paste(im.resize((tw, th), Image.LANCZOS), ((i % 3) * tw, (i // 3) * th))
        ImageDraw.Draw(sheet).text(((i % 3) * tw + 12, (i // 3) * th + 10), n, fill=(255, 255, 255))
    sheet.save(f"{name}.png")
    for f in files:
        os.remove(f)


SHOTS = {
    "W": shot(1275, 1600, 0.83, 0.85, 0, 10, key="W"),              # v22 : recadré à droite (vapoteur entier, bras replié)                      # v21 : persos plus grands                      # v19 : large plus lisible (plus serré, centré sur le groupe)
    "M": shot(1350, 1370, 1.7, 1.82, 1, 30),
    "L": shot(860, 1440, 1.4, 1.52, 1, 50),
    "C": shot(1265, 1300, 3.0, 3.25, 2, 20),                     # v16 : recentré sur la tête de profil
    "R": shot(1820, 1640, 1.26, 1.3, 1, 10),                      # v19 : personne coupé au bord  # v17 : recadré sur l'échange vape                     # v11 : la tête du chat sort du cartouche titre
    "F": shot(1900, 1640, 1.12, 1.15, 2, 0),                        # v20 : bord droit dans le décor (plus de bande sombre), chaise entière                      # v19 : trio entier (vape, rire, appel)
}
PATTERN = ["C", "M", "R", "L", "W", "F", "C", "R", "L", "M", "W", "C"]   # v18 : on ouvre SERRÉ sur le hero (gros plan écouteurs), le large vient après
DURB = {"W": 12, "M": 10, "L": 8, "C": 10, "R": 8, "F": 6}

init()

if __name__ == "__main__":
    S.run("toit", SHOTS, PATTERN, DURB, tint=(0.3, 0.16, 0.45))             # v10 : pulsation violette globale adoucie
    if PLANCHE:
        planche_from_stills(PLANCHE)
