"""Scénario « balcon » : la nuit (2h14), sur un balcon d'immeuble haussmannien, le gars aux écouteurs accoudé à la rambarde
(fer forgé) avec deux potes ; en face la façade du voisin (fenêtres éclairées, volets, paraboles, linge), toits de zinc,
cheminées, lune.  La caméra est dans l'appartement, face à la rambarde : on voit les visages, et la rue/cour derrière eux.

Même interface que parking.py / solo.py : drive.npz + extract.wav dans le dossier de travail.
Usage : python balcon.py video.mp4 <durée> [--still t1,t2] [--shots] [--plan]
   --shots : une image par type de plan W/M/L/C/R/F (planches de validation, aucun rendu vidéo).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cairo, math, random
import solo
import parking as K
from parking import (W, H, INK, fv, beat_phase, ease, circle, ell, rrect, piece, limb, glow, lit, BASS, ENV, SKINS, HAIRCOLS)
from persos import person, seated, ACCENTS, BLACKS, draw_hand

# ------------------------------------------------------------------ repères du décor (coordonnées « écran à zoom 1 »)
HOR = 942                 # ligne d'horizon (hauteur des yeux de la caméra)
FLOOR = 1490              # sol du balcon sous les pieds
RAIL_TOP, RAIL_BASE = 1205, 1478
CW, XOFF = 240, 180       # colonnes de fenêtres de la façade d'en face
FLA, FLB, FLC = 1090, 760, 1420     # lignes de plancher de la façade d'en face (A = même niveau que nous)
PX_L, PX_R = 56, 1040     # intérieur des deux piliers de pierre du balcon
CAT2_X = 985              # tour 5 : chat du balcon filant (visible dans le plan F)
SMOKER_X = 780            # fumeur du balcon filant d'en face (entre deux fenêtres)
SWITCH_ON = ("B", 0)      # fenêtre qui s'allume au début du clip
JARD_X = 352              # tour 5 : jardinière posée sur la lisse, entre le pote assis et le héros

STONE = (0.235, 0.205, 0.325)
STONE_L = (0.33, 0.295, 0.43)
STONE_D = (0.15, 0.13, 0.23)
IRON = (0.045, 0.04, 0.075)
ZINC = (0.2, 0.22, 0.34)
WCOL = {"warm": (1.0, 0.78, 0.4), "orange": (1.0, 0.6, 0.28), "tv": (0.5, 0.72, 1.0), "kitchen": (0.96, 0.95, 0.78),
        "pink": (1.0, 0.45, 0.62), "off": (0.09, 0.1, 0.2), "violet": (0.68, 0.42, 1.0)}

rb = random.Random(2140)


# ------------------------------------------------------------------ petits objets
def glass_gradient(y0, y1, col, k=1.0):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgb(0, *lit(col, 1.05 * k)); g.add_color_stop_rgb(1, *lit(col, 0.68 * k))
    return g


def dish(c, x, y, s=1.0, ang=-0.7, col=(0.74, 0.76, 0.82), arm=True):
    """Parabole (paraboles d'immeuble : bras + tête, pointée vers le ciel côté droit)."""
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(ang)
    if arm:
        c.move_to(0, 0); c.line_to(0, 70); c.set_source_rgb(*INK); c.set_line_width(9); c.stroke_preserve()
        c.set_source_rgb(0.5, 0.52, 0.58); c.set_line_width(5); c.stroke()
    piece(c, lambda: ell(c, 0, -6, 20, 50), lit(col, 0.7), lw=3, shadow=False)           # dos de la parabole
    piece(c, lambda: ell(c, 6, -6, 17, 46), col, lw=3, shadow=False)
    c.move_to(6, -6); c.line_to(54, -6); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    piece(c, lambda: circle(c, 56, -6, 6), (0.3, 0.3, 0.36), lw=2.4, shadow=False)           # tête LNB
    c.restore()


def tv_antenna(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.set_source_rgb(*INK); c.set_line_width(5)
    c.move_to(0, 0); c.line_to(0, -120); c.stroke()
    for i in range(5):
        yy = -30 - i * 20; w = 52 - i * 7
        c.move_to(-w, yy); c.line_to(w, yy); c.stroke()
    c.restore()


def chimney(c, x, y, w, h, s=1.0):
    piece(c, lambda: c.rectangle(x - w / 2, y - h, w, h), (0.19, 0.12, 0.2), lw=3, shadow=False)
    for yy in range(int(y - h + 14), int(y), 22):
        c.move_to(x - w / 2, yy); c.line_to(x + w / 2, yy); c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(2); c.stroke()
    piece(c, lambda: c.rectangle(x - w / 2 - 8, y - h - 12, w + 16, 14), STONE_L, lw=3, shadow=False)
    for dx in (-w * 0.28, w * 0.28):
        piece(c, lambda dx=dx: rrect(c, x + dx - 10, y - h - 52, 20, 42, 5), (0.5, 0.25, 0.2), lw=3, shadow=False)     # mitron


def leaf(c, x, y, ang, L, Wd, col, rib=True):
    c.save(); c.translate(x, y); c.rotate(ang)
    def p():
        c.new_sub_path(); c.move_to(0, 0); c.curve_to(L * 0.25, -Wd, L * 0.75, -Wd * 0.8, L, 0); c.curve_to(L * 0.75, Wd * 0.8, L * 0.25, Wd, 0, 0); c.close_path()
    piece(c, p, col, lw=2.6, shadow=False)
    if rib:
        c.move_to(0, 0); c.line_to(L * 0.92, 0); c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(2); c.stroke()
    c.restore()


def frond(c, x, y, dx, dy, bend, col, n=11, size=60, t=0.0, seed=0):
    """Palme : arc + folioles de chaque côté."""
    sway = 4 * math.sin(t * 0.8 + seed)
    p0, p1, p2 = (x, y), (x + dx * 0.4 + bend, y + dy * 0.9), (x + dx + sway, y + dy)
    pts = []
    for i in range(n + 1):
        u = i / n
        px = (1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u * u * p2[0]
        py = (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u * u * p2[1]
        pts.append((px, py))
    c.move_to(*pts[0])
    for q in pts[1:]:
        c.line_to(*q)
    c.set_source_rgb(*INK); c.set_line_width(7); c.stroke_preserve(); c.set_source_rgb(*lit(col, 0.7)); c.set_line_width(3.4); c.stroke()
    for i in range(2, n + 1):
        u = i / n
        a = math.atan2(pts[i][1] - pts[i - 1][1], pts[i][0] - pts[i - 1][0])
        L = size * (0.5 + 0.7 * math.sin(math.pi * min(1, u * 1.05)))
        for sd in (-1, 1):
            leaf(c, pts[i][0], pts[i][1], a + sd * 0.95, L, size * 0.17, lit(col, 0.9 + 0.2 * (i % 2)), rib=False)


def pot(c, x, y, w, h, col=(0.62, 0.3, 0.2)):
    def body():
        c.move_to(x - w / 2, y - h); c.line_to(x + w / 2, y - h); c.line_to(x + w * 0.38, y); c.line_to(x - w * 0.38, y); c.close_path()
    piece(c, body, col, lw=3)
    piece(c, lambda: rrect(c, x - w / 2 - 5, y - h - 6, w + 10, h * 0.2, 5), lit(col, 1.12), lw=3, shadow=False)
    c.save(); body(); c.clip()
    g = cairo.LinearGradient(x - w / 2, 0, x + w / 2, 0)
    g.add_color_stop_rgba(0, 1, 0.8, 0.5, 0.3); g.add_color_stop_rgba(0.45, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.35)
    c.set_source(g); c.paint(); c.restore()


def geraniums(c, x, y, w, t, seed=0, hang=True):
    r = random.Random(seed)
    GREENS = [(0.12, 0.34, 0.2), (0.16, 0.42, 0.24), (0.1, 0.28, 0.2)]
    for i in range(int(w / 20)):
        px = x - w / 2 + 10 + i * 20 + r.uniform(-4, 4)
        piece(c, lambda px=px: circle(c, px, y - r.uniform(14, 40), r.uniform(15, 22)), r.choice(GREENS), lw=2.4, shadow=False)
    for i in range(int(w / 38)):
        px = x - w / 2 + 20 + i * 38 + r.uniform(-8, 8); py = y - r.uniform(40, 66)
        col = r.choice([(0.92, 0.2, 0.3), (0.95, 0.4, 0.5), (0.86, 0.12, 0.22)])
        for k in range(6):
            a = k * 1.05
            piece(c, lambda a=a: circle(c, px + 9 * math.cos(a), py + 9 * math.sin(a), 8), lit(col, 0.9 + 0.1 * (k % 2)), lw=1.8, shadow=False)
        piece(c, lambda: circle(c, px, py, 7), lit(col, 1.15), lw=1.8, shadow=False)
    if hang:
        for i in range(int(w / 46)):
            px = x - w / 2 + 14 + i * 46
            for k in range(3):
                piece(c, lambda k=k, px=px: ell(c, px + 3 * math.sin(t * 0.9 + i + k), y + 10 + k * 17, 11, 14), GREENS[(i + k) % 3], lw=2, shadow=False)


# ------------------------------------------------------------------ voisins (silhouettes dans les fenêtres)
def neighbor(c, x, y, kind, t, seed, s=1.0):
    """Silhouette d'un voisin : (x, y) = milieu bas du buste (appui de fenêtre)."""
    c.save(); c.translate(x, y); c.scale(s, s)
    body = (0.05, 0.045, 0.085)
    if kind == "cat":
        piece(c, lambda: ell(c, 0, -26, 30, 30), body, lw=2.4, shadow=False)
        piece(c, lambda: circle(c, -6, -64, 18), body, lw=2.4, shadow=False)
        for sx in (-1, 1):
            c.move_to(-6 + sx * 6, -76); c.line_to(-6 + sx * 15, -92); c.line_to(-6 + sx * 17, -72); c.close_path(); c.set_source_rgb(*body); c.fill()
        sw = math.sin(t * 2.2 + seed)                         # tour 3 : la queue fouette franchement (mouvement lisible)
        c.move_to(26, -8); c.curve_to(64 + 10 * sw, -4 + 14 * sw, 66 + 16 * sw, -40, 44 + 22 * sw, -56 + 8 * sw); c.set_source_rgb(*INK); c.set_line_width(9); c.stroke_preserve()
        c.set_source_rgb(*body); c.set_line_width(6); c.stroke()
        for sx in (-1, 1):
            c.set_source_rgb(0.9, 0.95, 0.3); ell(c, -6 + sx * 7, -66, 3, 4); c.fill()
    else:
        piece(c, lambda: (c.move_to(-60, 0), c.curve_to(-62, -52, -34, -70, 0, -72), c.curve_to(34, -70, 62, -52, 60, 0), c.close_path()), body, lw=2.4, shadow=False)
        piece(c, lambda: circle(c, 0, -102, 27), lit((0.5, 0.35, 0.28), 0.45), lw=2.4, shadow=False)
        c.save(); circle(c, 0, -102, 27); c.clip()
        c.set_source_rgb(0.04, 0.03, 0.06); ell(c, 0, -116, 30, 20); c.fill(); c.restore()
        if kind == "phone":
            # tour 3 : on voit le DOS du téléphone (l'écran est tourné vers lui), tenu par une main ; seule la lumière bleue déborde sur son visage
            c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, 4, -100, 44, (0.5, 0.72, 1), 0.55); c.restore()
            c.move_to(40, -24); c.curve_to(44, -44, 34, -58, 24, -66); c.set_source_rgb(*INK); c.set_line_width(17); c.stroke_preserve()
            c.set_source_rgb(*body); c.set_line_width(12); c.stroke()                                   # avant-bras (manche sombre)
            c.save(); c.translate(18, -86); c.rotate(-0.12)
            c.set_operator(cairo.OPERATOR_ADD); rrect(c, -12, -21, 24, 40, 5); c.set_source_rgba(0.55, 0.78, 1, 0.75); c.set_line_width(4); c.stroke()  # lumière qui déborde
            c.set_operator(cairo.OPERATOR_OVER)
            piece(c, lambda: rrect(c, -11, -20, 22, 38, 5), (0.16, 0.16, 0.2), lw=2, shadow=False)       # dos du téléphone
            piece(c, lambda: rrect(c, -8, -17, 9, 10, 3), (0.26, 0.26, 0.3), lw=1.4, shadow=False)        # bloc photo
            c.restore()
            hand = lit((0.5, 0.35, 0.28), 0.75)
            piece(c, lambda: ell(c, 20, -66, 10, 9), hand, lw=2, shadow=False)                            # main qui tient le bas
            piece(c, lambda: ell(c, 8, -80, 4, 8, 0.3), hand, lw=1.6, shadow=False)                      # pouce sur le bord
        elif kind == "smoke":
            up = max(0.0, math.sin(t * 0.7 + seed))
            ex, ey = 26, -90 + 20 * (1 - up)
            c.move_to(30, -40); c.line_to(ex, ey); c.set_source_rgb(*body); c.set_line_width(14); c.stroke()
            c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, ex + 4, ey - 4, 16, (1, 0.5, 0.15), 0.9); c.restore()
            for k in range(5):
                c.set_source_rgba(0.85, 0.85, 0.95, 0.22 * (1 - k / 5)); circle(c, ex + 6 + 10 * math.sin(t + k) * 0.6, ey - 14 - k * 20, 8 + k * 4); c.fill()
    c.restore()


# ------------------------------------------------------------------ fenêtres de la façade d'en face
def window(c, cx, yb, w, h, kind, t, seed, volets="ouverts", fig=None, rail=True, lintel=1):
    x0, y0 = cx - w / 2, yb - h
    # encadrement de pierre + linteau
    piece(c, lambda: rrect(c, x0 - 13, y0 - 16, w + 26, h + 16, 3), STONE_L, lw=3, shadow=False)
    if lintel == 1:
        piece(c, lambda: c.rectangle(x0 - 22, y0 - 32, w + 44, 15), lit(STONE_L, 1.08), lw=3, shadow=False)
    else:                                                                              # fronton triangulaire
        piece(c, lambda: (c.move_to(x0 - 24, y0 - 17), c.line_to(cx, y0 - 52), c.line_to(x0 + w + 24, y0 - 17), c.close_path()), lit(STONE_L, 1.08), lw=3, shadow=False)
    col = WCOL[kind]
    fl = 1.0
    if kind == "tv":
        fl = 0.72 + 0.28 * (0.5 + 0.5 * math.sin(t * 9 + seed) * math.sin(t * 3.3 + seed * 2))
    elif kind in ("warm", "orange", "kitchen"):
        fl = 0.94 + 0.06 * math.sin(t * 2 + seed)
    c.rectangle(x0, y0, w, h); c.set_source(glass_gradient(y0, yb, col, fl)); c.fill()
    c.save(); c.rectangle(x0, y0, w, h); c.clip()
    if kind == "off":                                                                  # reflet du ciel dans la vitre sombre
        g = cairo.LinearGradient(x0, y0, x0 + w, yb); g.add_color_stop_rgba(0, 0.5, 0.4, 0.8, 0.28); g.add_color_stop_rgba(0.5, 0.5, 0.4, 0.8, 0.0)
        c.set_source(g); c.paint()
    else:
        # intérieur : lampe suspendue + meuble
        c.move_to(cx, y0); c.line_to(cx, y0 + h * 0.2); c.set_source_rgba(0.1, 0.05, 0.1, 0.7); c.set_line_width(2); c.stroke()
        c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, cx, y0 + h * 0.24, w * 0.7, (1, 0.95, 0.8), 0.28 * fl); c.restore()
        piece(c, lambda: (c.move_to(cx - 14, y0 + h * 0.26), c.line_to(cx + 14, y0 + h * 0.26), c.line_to(cx + 8, y0 + h * 0.18), c.line_to(cx - 8, y0 + h * 0.18), c.close_path()), (1, 0.97, 0.85), lw=1.6, shadow=False)
        r = random.Random(seed)
        if kind == "tv":
            piece(c, lambda: rrect(c, x0 + w * 0.1, yb - h * 0.34, w * 0.8, h * 0.2, 7), (0.07, 0.06, 0.12), lw=2, shadow=False)      # dos du canapé
        else:
            sh = r.choice(["biblio", "plante", "tableau"])
            if sh == "biblio":
                for k in range(3):
                    c.rectangle(x0 + 6, y0 + h * (0.36 + 0.17 * k), w * 0.32, 4); c.set_source_rgba(0.1, 0.05, 0.1, 0.65); c.fill()
                    for b in range(4):
                        c.rectangle(x0 + 8 + b * 9, y0 + h * (0.36 + 0.17 * k) - 14, 6, 14); c.set_source_rgba(0.1, 0.05, 0.1, 0.4); c.fill()
            elif sh == "plante":
                for a in (-0.6, -0.1, 0.5):
                    leaf(c, x0 + w * 0.78, yb - 8, -math.pi / 2 + a, 52, 10, (0.07, 0.18, 0.12))
            else:
                piece(c, lambda: c.rectangle(x0 + w * 0.15, y0 + h * 0.4, w * 0.28, h * 0.2), lit(col, 0.5), lw=2, shadow=False)
    if fig:
        neighbor(c, cx + (w * 0.12 if fig == "phone" else 0), yb - (6 if fig != "cat" else 4), fig, t, seed, s=w / 130)
    # rideaux (voilage) sur les côtés
    if kind != "off":
        for sx in (-1, 1):
            xs = cx + sx * w / 2
            c.move_to(xs, y0); c.curve_to(xs - sx * w * 0.34, y0 + h * 0.3, xs - sx * w * 0.2, y0 + h * 0.7, xs - sx * w * 0.3, yb); c.line_to(xs, yb); c.close_path()
            c.set_source_rgba(*lit(col, 0.55, 0.12), 0.62); c.fill()
    c.restore()
    # croisée : montant central + imposte + petits-bois
    c.set_source_rgb(*lit(STONE_D, 0.9)); c.set_line_width(4.5)
    c.move_to(cx, y0); c.line_to(cx, yb); c.stroke()
    c.move_to(x0, y0 + h * 0.3); c.line_to(x0 + w, y0 + h * 0.3); c.set_line_width(3.5); c.stroke()
    c.set_line_width(1.6)
    for k in (1, 2):
        c.move_to(x0, y0 + h * 0.3 + (h * 0.7) * k / 3); c.line_to(x0 + w, y0 + h * 0.3 + (h * 0.7) * k / 3); c.stroke()
    c.rectangle(x0, y0, w, h); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    if kind != "off":
        c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, cx, cy_mid(y0, yb), w * 1.15, col, 0.12 * fl); c.restore()
    # volets battants ouverts de chaque côté
    if volets == "ouverts":
        for sx in (-1, 1):
            vx = x0 - 6 - 30 if sx == -1 else x0 + w + 6
            piece(c, lambda vx=vx: c.rectangle(vx, y0 - 4, 30, h + 4), (0.13, 0.17, 0.24), lw=2.6, shadow=False)
            for yy in range(int(y0 + 4), int(yb), 11):
                c.move_to(vx + 3, yy); c.line_to(vx + 27, yy + 3); c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(2); c.stroke()
    elif volets == "fermes":                                                           # persiennes : fentes de lumière
        c.save(); c.rectangle(x0, y0, w, h); c.clip()
        c.rectangle(x0, y0, w, h); c.set_source_rgba(0.1, 0.13, 0.19, 0.93); c.fill()
        for yy in range(int(y0), int(yb), 12):
            c.rectangle(x0, yy + 8, w, 2.5); c.set_source_rgba(*lit(WCOL["warm"], 1.0), 0.6); c.fill()
        c.rectangle(x0, y0, w, h); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
        c.restore()
    # petit garde-corps de fenêtre
    if rail:
        rail_iron(c, x0 - 22, yb - 104, w + 44, 104, 2, thick=5)
        piece(c, lambda: c.rectangle(x0 - 28, yb - 2, w + 56, 12), STONE_L, lw=3, shadow=False)


def cy_mid(a, b):
    return (a + b) / 2


def rail_iron(c, x, y, w, h, panels, thick=7, scroll=True, col=IRON, lit_edge=True):
    """Garde-corps en fer forgé : lisse haute, barreaux, rinceaux, lisse basse, potelets à boule."""
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    def stroke(f, lw):
        f(); c.set_source_rgb(*col); c.set_line_width(lw); c.stroke()
    stroke(lambda: (c.move_to(x, y), c.line_to(x + w, y)), thick * 1.8)
    stroke(lambda: (c.move_to(x, y + h), c.line_to(x + w, y + h)), thick * 1.6)
    stroke(lambda: (c.move_to(x, y + h * 0.16), c.line_to(x + w, y + h * 0.16)), thick * 0.7)
    n = max(2, int(w / 34))
    for i in range(n + 1):
        xx = x + w * i / n
        post = (i % max(1, int(n / panels)) == 0)
        stroke(lambda xx=xx: (c.move_to(xx, y), c.line_to(xx, y + h)), thick * (1.9 if post else 0.85))
        if post:
            c.set_source_rgb(*col); circle(c, xx, y - thick * 1.4, thick * 1.3); c.fill()
    if scroll and h > 120:
        pw = w / panels
        for i in range(panels):
            xm = x + pw * (i + 0.5); ym = y + h * 0.58; r = min(pw * 0.2, h * 0.17)
            for sx in (-1, 1):
                stroke(lambda sx=sx: (c.new_sub_path(), c.arc(xm + sx * r * 1.05, ym, r, 0, 2 * math.pi)), thick * 0.55)
            stroke(lambda: (c.new_sub_path(), c.arc(xm, ym - r * 1.25, r * 0.55, 0, 2 * math.pi)), thick * 0.5)
            stroke(lambda: (c.new_sub_path(), c.arc(xm, ym + r * 1.25, r * 0.55, 0, 2 * math.pi)), thick * 0.5)
    if lit_edge:                                               # reflet chaud sur la lisse haute
        c.move_to(x, y - thick * 0.55); c.line_to(x + w, y - thick * 0.55); c.set_source_rgba(1, 0.8, 0.5, 0.18); c.set_line_width(2); c.stroke()


# ------------------------------------------------------------------ la façade d'en face + ciel (couche lointaine)
GRID = {  # (ligne, colonne) -> (kind, volets, fig)
    ("B", -2): ("off", "fermes", None), ("B", -1): ("warm", "ouverts", None), ("B", 0): ("tv", "ouverts", None), ("B", 1): ("off", "ouverts", "cat"),
    ("B", 2): ("orange", "ouverts", "smoke"), ("B", 3): ("off", "fermes", None), ("B", 4): ("warm", "ouverts", None), ("B", 5): ("kitchen", "ouverts", None),
    ("A", -2): ("warm", "ouverts", None), ("A", -1): ("off", "ouverts", None), ("A", 0): ("warm", "ouverts", None), ("A", 1): ("off", "fermes", None),
    ("A", 2): ("warm", "ouverts", "phone"), ("A", 3): ("tv", "ouverts", None), ("A", 4): ("off", "ouverts", None), ("A", 5): ("pink", "ouverts", None),
    ("C", -2): ("off", "ouverts", None), ("C", -1): ("kitchen", "ouverts", None), ("C", 0): ("off", "ouverts", None), ("C", 1): ("warm", "ouverts", None),
    ("C", 2): ("off", "fermes", None), ("C", 3): ("orange", "ouverts", None), ("C", 4): ("tv", "ouverts", None), ("C", 5): ("off", "ouverts", None),
}


def sky_layer(c, t):
    g = cairo.LinearGradient(0, -700, 0, 700)
    g.add_color_stop_rgb(0, 0.015, 0.02, 0.07); g.add_color_stop_rgb(0.55, 0.07, 0.06, 0.2); g.add_color_stop_rgb(1, 0.34, 0.17, 0.33)
    c.set_source(g); c.rectangle(-900, -800, 2900, 1700); c.fill()
    r = random.Random(7)
    for _ in range(140):
        c.set_source_rgba(1, 1, 1, r.uniform(0.15, 0.7) * (0.7 + 0.3 * math.sin(t * r.uniform(0.5, 2) + r.random() * 9)))
        circle(c, r.uniform(-700, 1750), r.uniform(-700, 330), r.uniform(1.0, 2.3)); c.fill()
    glow(c, 880, 215, 380, (0.85, 0.82, 1), 0.2)
    piece(c, lambda: circle(c, 880, 215, 70), (0.97, 0.95, 0.86), lw=3, shadow=False)
    for (mx, my, mr) in ((858, 199, 14), (902, 233, 10), (874, 243, 7)):                     # mers
        c.set_source_rgba(0.82, 0.78, 0.7, 0.55); circle(c, mx, my, mr); c.fill()
    for (yy, a) in ((130, 0.07), (210, 0.06)):                                         # voile de nuages
        c.save(); c.translate(300 + 200 * math.sin(yy), yy); c.scale(1, 0.07); glow(c, 0, 0, 760, (0.7, 0.6, 0.9), a * 6); c.restore()
    # avion qui clignote, très loin
    px = (t * 14) % 1900 - 400
    c.set_source_rgba(1, 0.25, 0.2, 0.9 if int(t * 1.6) % 2 == 0 else 0.15); circle(c, px, 150, 3.2); c.fill()
    c.set_source_rgba(1, 1, 1, 0.7 if int(t * 1.6 + 0.5) % 2 == 0 else 0.1); circle(c, px - 18, 154, 2.6); c.fill()


def roof_layer(c, t):
    """Toit en zinc mansardé de l'immeuble d'en face : lucarnes, cheminées, antenne, parabole."""
    x0, x1 = -900, 2000
    # cheminées derrière le toit
    for (cx_, h, w) in ((-40, 190, 92), (410, 150, 84), (760, 205, 96), (1180, 170, 88)):
        chimney(c, cx_, 420, w, h)
    # pan haut du toit + pan bas (mansard)
    def top():
        c.move_to(x0, 470); c.line_to(x0, 372); c.line_to(x1, 372); c.line_to(x1, 470); c.close_path()
    piece(c, top, lit(ZINC, 0.9), lw=3, shadow=False)
    def low():
        c.move_to(x0, 668); c.line_to(x0, 462); c.line_to(x1, 462); c.line_to(x1, 668); c.close_path()
    g = cairo.LinearGradient(0, 462, 0, 668); g.add_color_stop_rgb(0, *lit(ZINC, 1.12)); g.add_color_stop_rgb(1, *lit(ZINC, 0.78))
    piece(c, low, g, lw=3, shadow=False)
    c.save(); c.rectangle(x0, 372, x1 - x0, 296); c.clip()
    for xx in range(int(x0), int(x1), 44):                                             # joints à tasseaux
        c.move_to(xx, 372); c.line_to(xx, 668); c.set_source_rgba(0, 0, 0, 0.28); c.set_line_width(2.2); c.stroke()
        c.move_to(xx + 3, 372); c.line_to(xx + 3, 668); c.set_source_rgba(0.7, 0.7, 1, 0.1); c.set_line_width(1.5); c.stroke()
    g = cairo.LinearGradient(700, 0, 1200, 0); g.add_color_stop_rgba(0, 0.9, 0.85, 1, 0.0); g.add_color_stop_rgba(1, 0.9, 0.85, 1, 0.15)   # reflet de lune
    c.set_source(g); c.rectangle(x0, 372, x1 - x0, 296); c.fill()
    c.restore()
    c.move_to(x0, 372); c.line_to(x1, 372); c.set_source_rgb(*lit(ZINC, 1.5)); c.set_line_width(5); c.stroke()
    # lucarnes
    for k in range(-3, 7):
        cx_ = XOFF + CW * k
        kind = GRID[("C", k)][0] if ("C", k) in GRID else "off"
        lit_ = {0: "warm", 3: "orange", -1: "off", 1: "off", 2: "violet", 4: "off", 5: "warm"}.get(k % 6 if k >= 0 else k, "off")
        wtt = 74; yb = 640; h = 108
        piece(c, lambda: (c.move_to(cx_ - wtt / 2 - 12, yb), c.line_to(cx_ - wtt / 2 - 12, yb - h), c.line_to(cx_, yb - h - 54), c.line_to(cx_ + wtt / 2 + 12, yb - h), c.line_to(cx_ + wtt / 2 + 12, yb), c.close_path()), lit(ZINC, 1.2), lw=3, shadow=False)
        col = WCOL[lit_]
        c.rectangle(cx_ - wtt / 2, yb - h + 4, wtt, h - 8); c.set_source(glass_gradient(yb - h, yb, col, 1.0)); c.fill()
        c.set_source_rgb(*INK); c.set_line_width(3); c.rectangle(cx_ - wtt / 2, yb - h + 4, wtt, h - 8); c.stroke()
        c.move_to(cx_, yb - h + 4); c.line_to(cx_, yb - 4); c.set_line_width(3); c.stroke()
        if lit_ != "off":
            c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, cx_, yb - h * 0.5, 80, col, 0.22); c.restore()
    # antennes + paraboles de toit
    tv_antenna(c, 560, 372, 1.0)
    tv_antenna(c, -250, 372, 1.15)
    dish(c, 1040, 372, 1.25, -0.8)
    # corniche
    piece(c, lambda: c.rectangle(x0, 662, x1 - x0, 26), STONE_L, lw=3, shadow=False)
    c.rectangle(x0, 688, x1 - x0, 12); c.set_source_rgb(*STONE_D); c.fill()


# tour 6 (Jade, 3) : progression -> les fenêtres d'en face s'éteignent une à une au fil du clip ; à la fin il ne reste
# que la fenêtre du fumeur et celle de la voisine au téléphone : eux aussi, ils ne dorment pas.
OFF_AT = {("C", 3): 0.18, ("A", -2): 0.27, ("C", -1): 0.36, ("B", 4): 0.45, ("A", 0): 0.54, ("C", 4): 0.62,
          ("B", -1): 0.70, ("A", 3): 0.78, ("C", 1): 0.84, ("B", 5): 0.88, ("A", 5): 0.91}


def facade_layer(c, t):
    x0, x1 = -900, 2000
    g = cairo.LinearGradient(0, 700, 0, 1900)
    g.add_color_stop_rgb(0, *lit(STONE, 1.12)); g.add_color_stop_rgb(0.5, *STONE); g.add_color_stop_rgb(1, *lit(STONE, 0.55))
    c.set_source(g); c.rectangle(x0, 696, x1 - x0, 1500); c.fill()
    # assises : joints horizontaux
    c.set_source_rgba(0, 0, 0, 0.16); c.set_line_width(2)
    for yy in range(704, 2100, 46):
        c.move_to(x0, yy); c.line_to(x1, yy); c.stroke()
    # bandeaux filants aux planchers
    for yl in (FLB, FLA, FLC):
        piece(c, lambda yl=yl: c.rectangle(x0, yl + 4, x1 - x0, 26), STONE_L, lw=3, shadow=False)
        c.rectangle(x0, yl + 30, x1 - x0, 12); c.set_source_rgba(0, 0, 0, 0.3); c.fill()
    # balcon filant du 1er étage de l'immeuble d'en face (ligne B)
    ks = range(-3, 7)
    for k in ks:
        cx_ = XOFF + CW * k
        for (row, yl, h) in (("C", FLC, 230), ("A", FLA, 235), ("B", FLB, 250)):
            kind, vol, fig = GRID.get((row, k), ("off", "ouverts", None))
            if (row, k) == SWITCH_ON and (t < 0.45 or 0.55 < t < 0.62):                   # tour 3 : un voisin allume dès la 1re seconde
                kind = "off"
            if (row, k) in OFF_AT and t > OFF_AT[(row, k)] * solo.DUR:                     # tour 6 (Jade, 3) : la ville s'endort
                kind = "off"
            window(c, cx_, yl, 128, h, kind, t, seed=k * 11 + yl, volets=vol, fig=None, rail=(row != "B"), lintel=2 if row == "B" else 1)
    # balcon filant B : dalle + garde-corps continu (+ voisins sur le balcon)
    piece(c, lambda: c.rectangle(x0, FLB - 6, x1 - x0, 22), STONE_L, lw=3, shadow=False)
    rail_iron(c, x0, FLB - 112, x1 - x0, 106, int((x1 - x0) / 150), thick=5, scroll=True)
    # voisins (dessinés après les fenêtres, devant la vitre)
    for (row, yl) in (("B", FLB), ("A", FLA)):
        for k in ks:
            kind, vol, fig = GRID.get((row, k), (None, None, None))
            if fig:
                cx_ = XOFF + CW * k
                if fig == "smoke":                                                    # tour 3 : entre deux fenêtres, plus jamais derrière une tête
                    neighbor(c, SMOKER_X, FLB - 18, "smoke", t, 3, s=1.05)
                else:
                    c.save(); c.rectangle(cx_ - 64, yl - 235, 128, 235); c.clip()
                    neighbor(c, cx_ + (12 if fig == "phone" else 0), yl - 6, fig, t, k * 3, s=128 / 130)
                    c.restore()
    # tour 5 (Nora, F) : un 2e chat, assis sur le balcon filant devant les persiennes, pour qu'il entre dans le plan F
    neighbor(c, CAT2_X, FLB - 14, "cat", t, 5, s=0.95)
    # paraboles sur les garde-corps (tour 3 : celle du balcon filant, coupée par le pilier en R, est retirée)
    for (dx, dy, s, a) in ((XOFF - CW * 1 + 40, FLA - 92, 0.95, -0.75),):
        dish(c, dx, dy, s, a)
    # étendoir d'en face : corde à linge entre deux fenêtres (tour 3 : déplacée loin des têtes, côté gauche)
    ly0, ly1 = FLA - 150, FLA - 160
    xa, xb = XOFF + CW * 0 + 74, XOFF + CW * 1 - 74
    sag = 22
    def cord(u):
        return xa + (xb - xa) * u, ly0 + (ly1 - ly0) * u + sag * math.sin(math.pi * u)
    c.move_to(*cord(0)); [c.line_to(*cord(u / 20)) for u in range(1, 21)]
    c.set_source_rgba(*INK, 0.9); c.set_line_width(2.2); c.stroke()
    for i, (u, col, hh) in enumerate(((0.2, (0.9, 0.9, 0.95), 34), (0.38, (0.75, 0.3, 0.3), 26), (0.56, (0.35, 0.4, 0.6), 40), (0.76, (0.85, 0.8, 0.4), 22))):
        px, py = cord(u)
        sw = 3 * math.sin(t * 1.1 + i)
        piece(c, lambda px=px, py=py, hh=hh, sw=sw: (c.move_to(px - 10, py), c.line_to(px + 10, py), c.line_to(px + 11 + sw, py + hh), c.line_to(px - 11 + sw, py + hh), c.close_path()), col, lw=2, shadow=False)
    # lampadaire de la rue + platane : on les devine entre les barreaux, loin sous nous
    lx, ly = 705, 1385
    c.move_to(lx, ly); c.line_to(lx, 1900); c.set_source_rgb(*INK); c.set_line_width(9); c.stroke()
    c.move_to(lx, ly); c.curve_to(lx, ly - 52, lx - 30, ly - 62, lx - 64, ly - 50); c.set_line_width(9); c.stroke()
    piece(c, lambda: rrect(c, lx - 100, ly - 66, 56, 22, 8), (1, 0.92, 0.65), lw=3, shadow=False)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, lx - 72, ly - 44, 190, (1, 0.8, 0.45), 0.6)
    c.restore()
    # brume de la rue (profondeur) : le bas de la façade se noie
    g = cairo.LinearGradient(0, 1180, 0, 1700)
    g.add_color_stop_rgba(0, 0.1, 0.07, 0.18, 0.0); g.add_color_stop_rgba(1, 0.06, 0.04, 0.12, 0.75)
    c.set_source(g); c.rectangle(x0, 1180, x1 - x0, 560); c.fill()
    # fenêtres de la façade : halo orangé de la rue sur la pierre
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    c.save(); c.translate(lx - 72, 1500); c.scale(1.4, 1); glow(c, 0, 0, 340, (1, 0.7, 0.35), 0.22); c.restore()
    c.restore()


def platane(c, t):
    """Branche de platane au premier plan gauche (feuilles éclairées par le lampadaire), loin sous le balcon."""
    r = random.Random(41)
    c.move_to(-120, 1370); c.curve_to(60, 1360, 200, 1330, 330, 1260); c.set_source_rgb(*INK); c.set_line_width(14); c.stroke()
    for i in range(34):
        px = r.uniform(-60, 360); py = 1290 + (px - 120) * 0.05 + r.uniform(-60, 80)
        a = r.uniform(0, 6.28)
        k = r.choice([0.9, 1.0, 1.15])
        piece(c, lambda px=px, py=py, a=a: (c.save(), c.translate(px, py), c.rotate(a + 0.2 * math.sin(t * 0.9 + px)), ell(c, 0, 0, 36, 28), c.restore()), lit((0.1, 0.22, 0.17), k), lw=2.4, shadow=False)


# ------------------------------------------------------------------ le balcon (premier plan)
def floor_layer(c, t):
    g = cairo.LinearGradient(0, RAIL_BASE, 0, 2400)
    g.add_color_stop_rgb(0, 0.07, 0.06, 0.12); g.add_color_stop_rgb(0.35, 0.13, 0.115, 0.19); g.add_color_stop_rgb(1, 0.2, 0.17, 0.24)
    c.set_source(g); c.rectangle(-900, RAIL_BASE - 4, 2900, 1200); c.fill()
    K0 = (FLOOR - 12 - HOR)
    c.set_source_rgba(0.55, 0.5, 0.7, 0.28); c.set_line_width(2.5)
    z = 3.3
    while z > 0.9:                                                                      # joints de dalles : perspective à un point de fuite
        y = HOR + (RAIL_BASE - HOR) * 3.3 / z
        if y < 2400:
            c.move_to(-900, y); c.line_to(2000, y); c.stroke()
        z -= 0.6
    for j in range(-14, 15):
        xa = 540 + j * 190; xb = 540 + (xa - 540) * (2400 - HOR) / (RAIL_BASE - HOR)
        c.move_to(xa, RAIL_BASE); c.line_to(xb, 2400); c.stroke()
    # lumière chaude qui vient de la porte-fenêtre (derrière la caméra)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    c.save(); c.translate(540, 2200); c.scale(1.5, 1); glow(c, 0, 0, 800, (1, 0.74, 0.4), 0.3); c.restore()
    c.restore()
    # tapis rayé sous le groupe (perspective un point de fuite)
    def rug(ya, yb, hw_top):
        kx = lambda y: (y - HOR) / (RAIL_BASE - HOR)
        return [(540 - hw_top * kx(ya), ya), (540 + hw_top * kx(ya), ya), (540 + hw_top * kx(yb), yb), (540 - hw_top * kx(yb), yb)]
    quad = rug(1536, 1840, 330)
    def rpath():
        c.move_to(*quad[0]); [c.line_to(*q) for q in quad[1:]]; c.close_path()
    piece(c, rpath, (0.3, 0.12, 0.17), lw=3, shadow=False)
    for (u0, u1, col) in ((0.08, 0.16, (0.86, 0.72, 0.5)), (0.26, 0.34, (0.16, 0.22, 0.4)), (0.46, 0.54, (0.86, 0.72, 0.5)), (0.66, 0.74, (0.16, 0.22, 0.4)), (0.86, 0.93, (0.86, 0.72, 0.5))):
        ya_, yb_ = 1536 + 304 * u0, 1536 + 304 * u1
        q = rug(ya_, yb_, 330)
        c.move_to(*q[0]); [c.line_to(*p) for p in q[1:]]; c.close_path(); c.set_source_rgba(*col, 0.85); c.fill()
    c.save(); rpath(); c.clip(); c.set_source_rgba(0, 0, 0, 0.18); c.paint(); c.restore()
    c.set_source_rgba(0, 0, 0, 0.7); rpath(); c.set_line_width(3); c.stroke()
    # seuil de pierre en bord de rambarde
    piece(c, lambda: c.rectangle(-900, RAIL_BASE - 4, 2900, 20), STONE_L, lw=3, shadow=False)


def rail_layer(c, t):
    rail_iron(c, PX_L - 10, RAIL_TOP, PX_R - PX_L + 20, RAIL_BASE - RAIL_TOP, 5, thick=7)
    piece(c, lambda: rrect(c, PX_L - 14, RAIL_TOP - 10, PX_R - PX_L + 28, 22, 8), (0.2, 0.17, 0.26), lw=3.2, shadow=False)     # main courante
    c.move_to(PX_L - 8, RAIL_TOP - 4); c.line_to(PX_R + 8, RAIL_TOP - 4); c.set_source_rgba(1, 0.78, 0.5, 0.5); c.set_line_width(3); c.stroke()


def persp(x, y, k):
    """Point (x, y) du plan de la rambarde, ramené k fois plus près de la caméra (point de fuite unique = (540, HOR))."""
    return 540 + (x - 540) * k, HOR + (y - HOR) * k


def pier(c, t, left=True):
    """Tour 4 (perspective) : les « piliers » deviennent les deux murs de retour du balcon (loggia), vus en fuyante.
    Leurs arêtes (chaperon, socle, joints) filent toutes vers le point de fuite (540, HOR) : la dalle du balcon est
    enfin bornée à gauche et à droite, comme le tapis et les joints du sol."""
    edge = PX_L if left else PX_R
    top, bot = 470, RAIL_BASE + 14
    KM = 4.0                                                    # jusqu'à la caméra (bien au-delà du cadre)
    def face(y0, y1, k0=1.0, k1=KM):
        c.move_to(*persp(edge, y0, k0)); c.line_to(*persp(edge, y0, k1)); c.line_to(*persp(edge, y1, k1)); c.line_to(*persp(edge, y1, k0)); c.close_path()
    piece(c, lambda: face(top, bot), STONE, lw=3.5, shadow=False)
    c.save(); face(top, bot); c.clip()
    x_far, x_near = persp(edge, 0, 1)[0], persp(edge, 0, 1.6)[0]
    g = cairo.LinearGradient(x_far, 0, x_near, 0)              # fond du mur dans l'ombre, partie proche éclairée par l'appartement
    g.add_color_stop_rgba(0, 0, 0, 0, 0.45); g.add_color_stop_rgba(1, 1, 0.72, 0.42, 0.10)
    c.set_source(g); c.paint()
    for yy in range(top + 40, bot, 52):                          # joints d'assise : fuyantes
        c.move_to(*persp(edge, yy, 1)); c.line_to(*persp(edge, yy, KM)); c.set_source_rgba(0, 0, 0, 0.22); c.set_line_width(2); c.stroke()
    c.restore()
    piece(c, lambda: face(top - 18, top + 6), STONE_L, lw=3, shadow=False)                 # chaperon (fuyant)
    piece(c, lambda: face(bot - 26, bot), lit(STONE_L, 0.85), lw=3, shadow=False)          # socle (fuyant)
    c.move_to(edge, top - 18); c.line_to(edge, bot); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()     # arête du mur contre la rambarde
    if not left:
        # tuyau de descente en zinc (vertical, posé sur le mur à k = 1.07) + colliers
        k = 1.07
        px = persp(edge, 0, k)[0]
        y0, y1 = persp(edge, top, k)[1] + 10 * k, persp(edge, bot - 26, k)[1]
        piece(c, lambda: c.rectangle(px - 11 * k, y0, 22 * k, y1 - y0), (0.52, 0.54, 0.62), lw=3, shadow=False)
        for yy in range(int(y0 + 90), int(y1 - 60), 250):
            piece(c, lambda yy=yy: c.rectangle(px - 16 * k, yy, 32 * k, 10 * k), (0.3, 0.3, 0.38), lw=2.4, shadow=False)
        # applique murale allumée (fixée au mur à k = 1.16), elle éclaire le mur autour d'elle
        k = 1.16
        lx_, ly_ = persp(edge, 700, k)
        c.save(); face(top, bot); c.clip(); c.set_operator(cairo.OPERATOR_ADD)
        glow(c, lx_ - 64 * k, ly_ + 10, 240 * k, (1, 0.78, 0.45), 0.34 + 0.04 * math.sin(t * 1.7))
        c.restore()
        c.move_to(lx_, ly_); c.line_to(lx_ - 64 * k, ly_); c.set_source_rgb(*INK); c.set_line_width(7 * k); c.stroke()
        hx_ = lx_ - 64 * k
        piece(c, lambda: (c.move_to(hx_ - 16 * k, ly_ - 10 * k), c.line_to(hx_ + 16 * k, ly_ - 10 * k), c.line_to(hx_ + 10 * k, ly_ + 40 * k), c.line_to(hx_ - 10 * k, ly_ + 40 * k), c.close_path()), (1, 0.9, 0.62), lw=3, shadow=False)
        c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, hx_, ly_ + 16 * k, 110 * k, (1, 0.8, 0.5), 0.35); c.restore()


def dish_wall(c, t):
    """Tour 5 (bloquant n°2 de Nora) : parabole du mur de retour gauche, ANCRÉE dans la pierre.
    Platine vissée sur la face du mur (dessinée en fuyante, comme les joints), bras tubulaire qui sort du mur
    vers l'intérieur du balcon, puis la parabole (le disque déborde vers l'intérieur, le support touche la pierre)."""
    k0, k1 = 1.015, 1.12                                       # platine : de k0 à k1 le long du mur (vers la caméra)
    ya, yb = 846, 914
    quad = [persp(PX_L, ya, k0), persp(PX_L, ya, k1), persp(PX_L, yb, k1), persp(PX_L, yb, k0)]
    piece(c, lambda: (c.move_to(*quad[0]), [c.line_to(*q) for q in quad[1:]], c.close_path()), (0.36, 0.37, 0.43), lw=2.6, shadow=False)
    for (kk, yy) in ((k0 + 0.03, ya + 12), (k1 - 0.03, ya + 12), (k0 + 0.03, yb - 12), (k1 - 0.03, yb - 12)):   # 4 vis
        c.set_source_rgb(*INK); circle(c, *persp(PX_L, yy, kk), 3.2); c.fill()
    mx, my = persp(PX_L, (ya + yb) / 2, (k0 + k1) / 2)       # milieu de la platine (sur la pierre)
    cx_, cy_ = 112, 800                                        # centre de la parabole (à l'intérieur du balcon)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(mx, my); c.line_to(mx + 34, my); c.line_to(cx_ - 6, cy_ + 30)   # bras coudé : sort du mur à l'horizontale puis monte
    c.set_source_rgb(*INK); c.set_line_width(13); c.stroke_preserve(); c.set_source_rgb(0.5, 0.52, 0.58); c.set_line_width(7); c.stroke()
    dish(c, cx_, cy_, 1.15, -0.55, arm=False)
    # câble coaxial : de la tête LNB, longe le bras puis descend contre le mur jusqu'au sol (avec 2 attaches)
    c.move_to(mx + 4, my + 6); c.curve_to(mx - 6, my + 120, persp(PX_L, 1100, 1.3)[0], 1050, persp(PX_L, 1300, 1.32)[0], persp(PX_L, 1300, 1.32)[1])
    c.set_source_rgba(*INK, 0.9); c.set_line_width(4); c.stroke()


def clothesline(c, t):
    xa, ya = PX_L + 6, 604
    xb, yb = PX_R - 6, 640
    sag = 46
    def pt(u):
        return xa + (xb - xa) * u, ya + (yb - ya) * u + sag * math.sin(math.pi * u)
    c.move_to(*pt(0)); [c.line_to(*pt(u / 40)) for u in range(1, 41)]
    c.set_source_rgba(*INK, 0.95); c.set_line_width(3); c.stroke()
    # tour 3 : linge espacé pour laisser libres les voisins d'en face (chat x≈420, fumeur x≈780) ; plus de chaussette devant un visage
    items = ((0.1, "tee", (0.92, 0.92, 0.94)), (0.24, "towel", (0.76, 0.34, 0.3)), (0.5, "jean", (0.2, 0.28, 0.5)), (0.6, "socks", (0.9, 0.85, 0.55)),
             (0.9, "towel", (0.3, 0.45, 0.55)))
    for i, (u, kind, col) in enumerate(items):
        px, py = pt(u)
        sw = 5 * math.sin(t * 1.15 + i * 1.7)
        c.save(); c.translate(px, py); c.rotate(0.03 * math.sin(t * 1.15 + i * 1.7))
        if kind == "tee":
            sh = lambda: (c.move_to(-26, 0), c.line_to(-14, 0), c.line_to(-8, 8), c.line_to(8, 8), c.line_to(14, 0), c.line_to(26, 0), c.line_to(44, 30 + sw * 0.3), c.line_to(30, 40), c.line_to(24, 30), c.line_to(24, 100), c.line_to(-24, 100), c.line_to(-24, 30), c.line_to(-30, 40), c.line_to(-44, 30), c.close_path())
        elif kind == "towel":
            sh = lambda: (c.move_to(-26, 0), c.line_to(26, 0), c.line_to(28 + sw, 118), c.line_to(-28 + sw, 118), c.close_path())
        elif kind == "jean":
            sh = lambda: (c.move_to(-24, 0), c.line_to(24, 0), c.line_to(27 + sw * 0.5, 130), c.line_to(4, 130), c.line_to(0, 40), c.line_to(-4, 130), c.line_to(-27 + sw * 0.5, 130), c.close_path())
        elif kind == "socks":
            sh = lambda: (c.move_to(-14, 0), c.line_to(14, 0), c.line_to(14 + sw * 0.4, 48), c.line_to(30, 56), c.line_to(28, 70), c.line_to(-14, 66), c.close_path())
        else:
            sh = lambda: (c.move_to(-60, 0), c.line_to(60, 0), c.line_to(66 + sw * 1.4, 150), c.line_to(-52 + sw * 1.4, 156), c.close_path())
        piece(c, sh, col, lw=2.4, shadow=False)
        c.save(); sh(); c.clip()
        g = cairo.LinearGradient(-60, 0, 60, 0); g.add_color_stop_rgba(0, 1, 0.85, 0.6, 0.22); g.add_color_stop_rgba(0.5, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.32)
        c.set_source(g); c.paint(); c.restore()
        for sx in ((-12, 12) if kind != "sheet" else (-40, 40)):
            piece(c, lambda sx=sx: rrect(c, sx - 3.5, -9, 7, 16, 2), (0.9, 0.75, 0.3), lw=1.6, shadow=False)
        c.restore()


def garland(c, t, xa=PX_L + 6, ya=468, xb=PX_R - 6, yb_=486, sag=74):
    def pt(u):
        return xa + (xb - xa) * u, ya + (yb_ - ya) * u + sag * math.sin(math.pi * u)
    c.move_to(*pt(0)); [c.line_to(*pt(u / 40)) for u in range(1, 41)]
    c.set_source_rgba(*INK, 0.95); c.set_line_width(3); c.stroke()
    n = 17
    for i in range(1, n):
        px, py = pt(i / n)
        on = 0.82 + 0.18 * math.sin(t * 2.2 + i * 1.3)
        c.move_to(px, py); c.line_to(px, py + 18); c.set_source_rgba(*INK, 0.9); c.set_line_width(2); c.stroke()
        c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, px, py + 28, 46, (1, 0.78, 0.4), 0.42 * on); c.restore()
        piece(c, lambda px=px, py=py: ell(c, px, py + 28, 7, 10), (1, 0.93, 0.7), lw=1.6, shadow=False)


CH_FRONT = 64           # tour 4 : les pieds avant de la chaise (plus près de nous) touchent le sol 64 px plus bas que les pieds arrière


def chair_bistro(c, x, y, s=1.0, back=True):
    """Chaise de bistrot en métal (y = sol au pied de la rambarde, sous les pieds ARRIÈRE).
    Tour 4 (perspective) : assise vue en ellipse (on la voit d'au-dessus), pieds arrière sur la ligne de la rambarde,
    pieds avant plus bas (plus près de la caméra) ; ombre portée au sol."""
    c.save(); c.translate(x, y); c.scale(s, s)
    col = (0.1, 0.1, 0.14)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    def rod(x0, y0, x1, y1, w=12, k=1.5):
        c.move_to(x0, y0); c.line_to(x1, y1); c.set_source_rgb(*INK); c.set_line_width(w); c.stroke_preserve()
        c.set_source_rgb(*lit(col, k)); c.set_line_width(w * 0.5); c.stroke()
    if back:
        # ombre de la chaise (la lumière vient de l'appartement, derrière la caméra : l'ombre file vers la rambarde)
        c.save(); c.translate(0, CH_FRONT * 0.45); c.scale(1, 0.2); glow(c, 0, 0, 190, (0, 0, 0), 0.6); c.restore()
        for sx in (-1, 1):                                       # pieds arrière (contre la rambarde)
            rod(sx * 96, -196, sx * 104, -4, 11, 1.3)
        for sx in (-1, 1):                                       # montants du dossier
            rod(sx * 128, -206, sx * 128, -410, 13, 1.5)
        piece(c, lambda: rrect(c, -138, -424, 276, 30, 14), lit(col, 1.2), lw=3, shadow=False)
        for xx in (-100, -50, 50, 100):
            c.move_to(xx, -396); c.line_to(xx, -216); c.set_source_rgb(*INK); c.set_line_width(8); c.stroke()
    else:
        # assise ronde vue d'au-dessus : bord arrière à -214, bord avant à -150 (plus bas = plus près)
        piece(c, lambda: ell(c, 0, -182, 140, 34), lit(col, 1.25), lw=3, shadow=False)
        c.save(); ell(c, 0, -182, 140, 34); c.clip()
        g = cairo.LinearGradient(0, -216, 0, -148); g.add_color_stop_rgba(0, 0, 0, 0, 0.35); g.add_color_stop_rgba(1, 1, 0.8, 0.55, 0.18)
        c.set_source(g); c.paint(); c.restore()
        piece(c, lambda: (c.move_to(-140, -182), c.curve_to(-140, -140, 140, -140, 140, -182), c.line_to(140, -170), c.curve_to(140, -126, -140, -126, -140, -170), c.close_path()), lit(col, 0.9), lw=2.6, shadow=False)   # tranche de l'assise
        for sx in (-1, 1):                                       # pieds avant : partent du bord avant, arrivent plus bas
            rod(sx * 112, -150, sx * 128, CH_FRONT - 4, 12, 1.5)
    c.restore()


def side_objects(c, t, layer):
    """Objets du balcon : plantes, pots, étendoir, parabole, mégots, enceinte..."""
    if layer == "behind":
        # parabole fixée sur le mur de retour gauche (tour 5, bloquant n°2 de Nora : le support entre dans la pierre)
        dish_wall(c, t)
    elif layer == "jardiniere":
        # tour 5 (Nora) : jardinière de géraniums dégagée, posée sur la lisse ENTRE le pote assis et le héros (bac visible)
        jx, jw = JARD_X, 118
        c.save(); c.translate(jx, RAIL_TOP - 8); c.scale(1, 0.2); glow(c, 0, 0, 80, (0, 0, 0), 0.5); c.restore()
        def bac():
            c.move_to(jx - jw / 2, RAIL_TOP - 50); c.line_to(jx + jw / 2, RAIL_TOP - 50); c.line_to(jx + jw / 2 - 7, RAIL_TOP - 6); c.line_to(jx - jw / 2 + 7, RAIL_TOP - 6); c.close_path()
        piece(c, bac, (0.62, 0.32, 0.22), lw=3)
        c.save(); bac(); c.clip()
        g = cairo.LinearGradient(jx - jw / 2, 0, jx + jw / 2, 0); g.add_color_stop_rgba(0, 1, 0.8, 0.5, 0.25); g.add_color_stop_rgba(0.5, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.3)
        c.set_source(g); c.paint(); c.restore()
        piece(c, lambda: rrect(c, jx - jw / 2 - 5, RAIL_TOP - 56, jw + 10, 11, 3), (0.7, 0.38, 0.26), lw=2.6, shadow=False)   # rebord
        for sx in (-1, 1):                                    # 2 crochets sur la lisse
            c.move_to(jx + sx * 36, RAIL_TOP - 12); c.line_to(jx + sx * 36, RAIL_TOP + 8); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
        geraniums(c, jx, RAIL_TOP - 56, jw - 6, t, seed=3, hang=False)
        for i in range(3):                                    # quelques tiges qui retombent devant le bac
            px = jx - 40 + i * 40
            for k in range(2):
                piece(c, lambda k=k, px=px: ell(c, px + 3 * math.sin(t * 0.9 + i + k), RAIL_TOP - 30 + k * 16, 10, 12), (0.14, 0.38, 0.22), lw=2, shadow=False)
    elif layer == "pots":
        # tour 3 : petits pots posés au sol DEVANT les pieds -> dessinés après le cast (le pot passe devant la chaussure)
        pot(c, 712, FLOOR + 14, 56, 54, (0.7, 0.32, 0.2))
        for a in (-0.9, -0.3, 0.3, 0.9):
            leaf(c, 712, FLOOR - 40, -math.pi / 2 + a, 44, 13, (0.14, 0.4, 0.2))
        pot(c, 1000, FLOOR + 46, 64, 62, (0.68, 0.34, 0.22))
        for a in (-0.8, -0.25, 0.3, 0.85):
            leaf(c, 1000, FLOOR - 24, -math.pi / 2 + a, 46, 14, (0.15, 0.42, 0.22))
    elif layer == "mid":
        # monstera / plante tropicale dans un seau en zinc, côté droit (tour 4 : décalée de 36 px pour ne plus rentrer dans le mur de droite en fuyante)
        c.save(); c.translate(-36, 0)
        def seau():
            c.move_to(1032, FLOOR - 120); c.line_to(1152, FLOOR - 120); c.line_to(1132, FLOOR + 50); c.line_to(1052, FLOOR + 50); c.close_path()
        piece(c, seau, (0.5, 0.52, 0.58), lw=3.5)
        c.save(); seau(); c.clip()
        g = cairo.LinearGradient(1032, 0, 1152, 0); g.add_color_stop_rgba(0, 1, 1, 1, 0.3); g.add_color_stop_rgba(0.5, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.4)
        c.set_source(g); c.paint(); c.restore()
        for i, (dx, dy, ang) in enumerate(((-60, -150, -1.95), (30, -230, -1.55), (90, -150, -0.95), (-20, -80, -2.1), (70, -90, -0.45), (-100, -250, -1.8), (110, -300, -1.2))):
            lx, ly = 1092 + dx * 0.2, FLOOR - 110
            ang_ = ang + 0.04 * math.sin(t * 0.8 + i)
            ex, ey = lx + 170 * math.cos(ang_), ly + 170 * math.sin(ang_)
            c.move_to(lx, ly); c.line_to(ex, ey); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke_preserve(); c.set_source_rgb(0.16, 0.34, 0.2); c.set_line_width(3); c.stroke()
            leaf(c, ex - 2 * math.cos(ang_), ey - 2 * math.sin(ang_), ang_, 108, 60, (0.1 + 0.025 * (i % 3), 0.32 + 0.04 * (i % 2), 0.2), rib=True)
        c.restore()
    else:
        # grande plante (kentia) dans un gros pot en terre, devant le pilier gauche
        pot(c, 6, FLOOR + 48, 140, 140, (0.62, 0.3, 0.2))
        for i, (dx, dy, b) in enumerate(((-90, -380, -20), (-40, -470, -10), (20, -500, 0), (70, -440, 10), (90, -340, 14), (-120, -280, -30), (40, -300, 6))):
            frond(c, 6 + dx * 0.05, FLOOR - 96, dx, dy, b, (0.12 + 0.02 * i, 0.4, 0.22), n=11, size=62, t=t, seed=i)


SPK_X, SPK_Y = 850, 1772


def floor_front(c, t):
    """Objets posés devant, sur le tapis : enceinte qui pulse sur les basses, mug, baskets au rebut."""
    b = fv(BASS, t)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    c.save(); c.translate(SPK_X, SPK_Y - 35); c.scale(1.7, 0.45); glow(c, 0, 0, 260, (0.62, 0.35, 1.0), 0.16 + 0.2 * b); c.restore()
    c.restore()
    # enceinte nomade (sans marque) : cylindre sombre, grille, anneau lumineux
    # tour 5 (Nora, gênant 7) : déplacée à droite du tapis, le cartouche titre ne la cache plus
    x, y = SPK_X, SPK_Y
    # tour 6 (Nora, gênant 3) : vrai cylindre (ellipse du dessus, base arrondie) ASSIS sur son ombre
    c.save(); c.translate(x + 14, y + 2); c.scale(1, 0.24); c.arc(0, 0, 92, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(0, 0, 0, 0.6); c.fill()
    RY = 14
    def cyl():
        c.move_to(x - 62, y - 150); c.line_to(x - 62, y)
        c.save(); c.translate(x, y); c.scale(1, RY / 62); c.arc_negative(0, 0, 62, math.pi, 0); c.restore()
        c.line_to(x + 62, y - 150)
        c.save(); c.translate(x, y - 150); c.scale(1, RY / 62); c.arc_negative(0, 0, 62, 0, math.pi); c.restore()
        c.close_path()
    piece(c, cyl, (0.14, 0.14, 0.19), lw=3.5, shadow=False)
    c.save(); cyl(); c.clip()
    for k in range(7):
        for m in range(6):
            c.set_source_rgba(0, 0, 0, 0.55); circle(c, x - 44 + m * 17.6 + (k % 2) * 8, y - 128 + k * 18, 3.4); c.fill()
    g = cairo.LinearGradient(x - 62, 0, x + 62, 0); g.add_color_stop_rgba(0, 1, 1, 1, 0.16); g.add_color_stop_rgba(0.4, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.3)
    c.set_source(g); c.paint(); c.restore()
    piece(c, lambda: ell(c, x, y - 150, 62, RY), (0.22, 0.22, 0.28), lw=3, shadow=False)          # dessus (bouton central)
    c.set_source_rgba(0, 0, 0, 0.5); ell(c, x, y - 150, 16, 4); c.fill()
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    c.set_source_rgba(0.75, 0.5, 1, 0.55 + 0.4 * b); c.set_line_width(7)
    c.save(); c.translate(x, y - 14); c.scale(1, RY / 62); c.arc(0, 0, 61, 0, math.pi); c.restore(); c.stroke()   # anneau : moitié avant, suit la courbure
    glow(c, x, y - 10, 90, (0.7, 0.45, 1), 0.25 + 0.3 * b)
    ph, _ = beat_phase(t)                                      # tour 3 : onde lumineuse qui part du pied de l'enceinte à chaque temps
    for k_ in (0.0, 0.5):
        u_ = (ph + k_) % 1.0
        c.set_source_rgba(0.75, 0.5, 1, 0.5 * (1 - u_) ** 1.5); c.set_line_width(5 * (1 - u_) + 1); ell(c, x, y + 2, 64 + 170 * u_, 15 + 40 * u_); c.stroke()
    c.restore()
    # paire de baskets blanches abandonnée à gauche
    for (sx, sy, a) in ((130, 1790, -0.1), (222, 1812, 0.08)):
        c.save(); c.translate(sx, sy + 8); c.scale(1, 0.2); c.arc(0, 0, 66, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(0, 0, 0, 0.55); c.fill()                                       # tour 6 : ombre de contact au sol
        c.save(); c.translate(sx, sy); c.rotate(a)
        piece(c, lambda: (c.move_to(-48, 0), c.curve_to(-50, -30, -20, -42, 10, -36), c.curve_to(34, -30, 52, -14, 56, 0), c.close_path()), (0.9, 0.9, 0.92), lw=3)
        piece(c, lambda: rrect(c, -50, -2, 108, 12, 5), (0.35, 0.35, 0.4), lw=2.4, shadow=False)
        piece(c, lambda: ell(c, -14, -33, 22, 7), (0.12, 0.12, 0.15), lw=2.4, shadow=False)     # tour 6 : ouverture (on voit dedans)
        for k_ in range(3):
            c.move_to(10 + k_ * 9, -34 + k_ * 3); c.line_to(16 + k_ * 9, -26 + k_ * 3)
        c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(3); c.stroke()                   # lacets
        c.restore()
    # mug + paquet de cartes sur le tapis, côté droit
    mx = 452                                                   # tour 5 : mug passé à gauche (l'enceinte prend sa place)
    # tour 6 (Nora, gênant 1) : tasse en perspective : ombre de contact, fond arrondi, ouverture elliptique (thé), anse ajourée
    c.save(); c.translate(mx + 26, 1751); c.scale(1, 0.25); c.arc(0, 0, 36, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(0, 0, 0, 0.6); c.fill()
    c.save(); c.translate(mx + 46, 1726); c.scale(0.8, 1); c.arc(0, 0, 15, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(*INK); c.set_line_width(13); c.stroke()
    c.save(); c.translate(mx + 46, 1726); c.scale(0.8, 1); c.arc(0, 0, 15, 0, 2 * math.pi); c.restore()
    c.set_source_rgb(0.9, 0.88, 0.82); c.set_line_width(7); c.stroke()
    def mug():
        c.move_to(mx, 1704); c.line_to(mx, 1744)
        c.save(); c.translate(mx + 22, 1744); c.scale(1, 6 / 22); c.arc_negative(0, 0, 22, math.pi, 0); c.restore()
        c.line_to(mx + 44, 1704); c.close_path()
    piece(c, mug, (0.9, 0.88, 0.82), lw=3, shadow=False)
    piece(c, lambda: ell(c, mx + 22, 1704, 22, 6), (0.96, 0.95, 0.9), lw=2.6, shadow=False)
    c.set_source_rgb(0.32, 0.17, 0.08); ell(c, mx + 22, 1705, 17, 4); c.fill()


# ------------------------------------------------------------------ nuage de vape doux (remplace, pour ce scénario seulement, les disques à bord dur de persos)
import persos as _PS
from persos import ik, chain, folds, sneaker, talk_amount, union
from persos import seg_path as seg_path_l


def soft_vape_cloud(c, x, y, t, seed, k=1.0):
    cyc = (t + seed * 2) % 9.0
    if cyc < 3.35:
        return
    u = cyc - 3.35
    for j in range(8):                                        # tour 3 : nuage plus dense et plus large (lisible en image fixe)
        r = (36 + 30 * u + j * 9) * k
        a = max(0.0, 0.36 * (1 - u / 5.5) * (1 - j * 0.09))
        # tour 4 (lumière) : le nuage dérive sur le côté avec l'air de la rue au lieu de faire une auréole blanche derrière la tête
        glow(c, x + (34 * u * (j % 3 - 1) + 16 * math.sin(t * 1.5 + j) + 70 * u + 12 * j) * k, y - (52 * u + j * 12) * k, r * 0.85, (0.93, 0.95, 1.0), a * 0.85)


_PS.vape_cloud = soft_vape_cloud

# liseré de contre-jour : la lumière jaune des fenêtres d'en face (derrière eux) accroche les deux bords des silhouettes
_PS.RIM.update(l=(1.0, 0.74, 0.42), r=(1.0, 0.8, 0.5), k=0.4)

# ------------------------------------------------------------------ poses « instant d'action » (tour 3), pour ce scénario seulement
_base_pose = _PS.pose


def pose_balcon(p, t):
    q = _base_pose(p, t)
    if not p.get("bal"):
        return q
    ph, idx = beat_phase(t)
    if p["role"] == "listener":                               # le héros hoche franchement la tête de gauche à droite, sur le temps
        sway = math.sin(math.pi * (idx + ph))
        q["tilt"] = 0.11 * sway + 0.02 * math.sin(t * 0.9)
        q["bounce"] = 7 * abs(sway)
        q["mouth"] = 0.0                                     # bouche fermée, sourire (tour 5 : il ne « chante » plus, c'est A qui parle)
        q["smile"] = 0.7
        q["lean"] = 0.02 * math.sin(math.pi * (idx + ph) * 0.5)  # tour 6 (Jade, 2) : il balance le buste sur la musique
        if t < 0.75:                                          # 1re seconde : tête baissée, yeux fermés...
            q["eyes"] = 0.0; q["tilt"] = -0.16 * (1 - t / 0.75); q["gy"] = 0.9; q["smile"] = 0.2
        elif t < 1.6:                                         # ... puis il relève la tête et regarde la caméra
            q["eyes"] = 1.0; q["gy"] = -0.1; q["gx"] = 0.0
    elif p["role"] == "listen2":                              # pote assis : une main sur le genou, l'autre qui parle (clope entre les doigts)
        q["mouth"] = talk_amount(t, p["seed"])
        g = 0.5 + 0.5 * math.sin(t * 2.4 + p["seed"])
        q["arms"] = {-1: ("libre", (-62, -224)), 1: ("libre", (60 + 22 * g, -404 - 40 * g))}
        q["brow"] = 0.4 * g
        q["gx"] = 0.5; q["gy"] = -0.05; q["smile"] = 0.5          # tour 5 : il raconte son truc en regardant les deux autres
        q["tilt"] = 0.06 + 0.03 * math.sin(t * 1.7)
        q["prop"] = "clope"
    elif p["role"] == "balcon":                               # tour 5 : B écoute A et se marre ; main gauche dans la poche (coude rentré)
        q["arms"][-1] = ("poche", None)
        if q.get("up", 0.0) < 0.3:
            burst = max(0.0, math.sin((t + 1.3) * 0.9)) ** 2
            q["gx"] = -0.6; q["gy"] = 0.0
            q["smile"] = 0.6 + 0.4 * burst
            q["mouth"] = 0.38 * burst
            q["tilt"] = -0.03 - 0.07 * burst + 0.02 * math.sin(t * 20) * burst
            q["lean"] = -0.035 - 0.04 * burst                  # tour 6 (Jade, 2) : il se penche vers A en riant (hanché, plus de pose en T)
            if burst > 0.55:
                q["eyes"] = 0.0
    return q


_PS.pose = pose_balcon


# ------------------------------------------------------------------ « anneau au coude » (tour 4, retour de Noë), pour ce scénario seulement
# Dans persos.person, le contour des manches est tracé segment par segment : le bout rond du haut du bras se voit
# comme un cercle sur l'avant-bras (l'« anneau »). Copie locale de person() (persos.py n'est pas modifié) où ce
# contour est effacé à l'intérieur des manches : il ne reste que le contour extérieur, bras d'un seul tenant.
import inspect as _insp
_src = _insp.getsource(_PS.person)
_OLD_STROKE = "arms_path(); c.set_source_rgba(*INK, 0.8); c.set_line_width(3); c.stroke(); c.restore()"
assert _OLD_STROKE in _src, "persos.person a changé : revoir le correctif de l'anneau au coude dans balcon.py"
_src = _src.replace(_OLD_STROKE, "c.push_group(); arms_path(); c.set_source_rgba(*INK, 0.8); c.set_line_width(3); c.stroke(); "
                    "c.set_operator(cairo.OPERATOR_DEST_OUT); [seg_path(c, sg[0], sg[1], max(1, sg[2] - 7), max(1, sg[3] - 7)) for sg in segs_all]; "
                    "c.set_source_rgba(0, 0, 0, 1); c.fill(); c.pop_group_to_source(); c.paint(); c.restore()")
_OLD_BANDES = 'c.set_source_rgba(*ACCENTS.get(p.get("stripe") or "blanc"), 0.9)'
assert _src.count(_OLD_BANDES) == 1
# tour 5 (Nora, gênant 5) : veste de survêtement de B SANS bandes blanches (brief) -> simple couture ton sur ton
_src = _src.replace(_OLD_BANDES, 'c.set_source_rgba(*(lit(fit, 1.0, 0.05) if p.get("sans_bandes") else ACCENTS.get(p.get("stripe") or "blanc")), 0.45 if p.get("sans_bandes") else 0.9)')
_OLD_CLIP = "    c.save(); c.rectangle(-600, -418, 1200, 900); c.clip()\n"
assert _src.count(_OLD_CLIP) == 1
# même ombrage latéral sur tout le bras que sur le buste : le haut du bras (épaule) et l'avant-bras ont la même lumière
_src = _src.replace(_OLD_CLIP, "    c.save(); arms_path(); c.clip(); _g = cairo.LinearGradient(-110, 0, 110, 0); "
                    "_g.add_color_stop_rgba(0, 0, 0, 0, 0.3); _g.add_color_stop_rgba(0.3, 0, 0, 0, 0); _g.add_color_stop_rgba(0.72, 0, 0, 0, 0); "
                    "_g.add_color_stop_rgba(1, 0, 0, 0, 0.25); c.push_group(); c.set_source(_g); c.paint(); "
                    "c.rectangle(-600, -900, 1200, 475); c.clip(); tp(); c.set_operator(cairo.OPERATOR_DEST_OUT); c.set_source_rgba(0, 0, 0, 1); c.fill(); "
                    "c.pop_group_to_source(); c.paint(); c.restore()\n" + _OLD_CLIP)
# tour 6 (Nora, B3) : SANS capuche ni cordons pour les persos marqués sans_capuche (héros, B) -> col rond seul
_OLD_HOOD = "        if p.get(\"hat\") != \"capuche\":\n            piece(c, lambda: ell(c, 0, -474, 76, 24)"
assert _src.count(_OLD_HOOD) == 1
_src = _src.replace(_OLD_HOOD, "        if p.get(\"hat\") != \"capuche\" and not p.get(\"sans_capuche\"):\n            piece(c, lambda: ell(c, 0, -474, 76, 24)")
_OLD_BACKHOOD = "        if outfit != \"doudoune\":\n            piece(c, lambda: ell(c, 0, -470, 70, 34)"
assert _src.count(_OLD_BACKHOOD) == 1
_src = _src.replace(_OLD_BACKHOOD, "        if outfit != \"doudoune\" and not p.get(\"sans_capuche\"):\n            piece(c, lambda: ell(c, 0, -470, 70, 34)")
_OLD_CORD = "        if outfit == \"sweat\":\n            for sx in (-1, 1):\n                c.move_to(sx * 15, -462)"
assert _src.count(_OLD_CORD) == 1
_src = _src.replace(_OLD_CORD, "        if outfit == \"sweat\" and not p.get(\"sans_capuche\"):\n            for sx in (-1, 1):\n                c.move_to(sx * 15, -462)")
# tour 6 (Nora, B1) : main de B dans une VRAIE poche de veste (passepoil en biais par-dessus le poignet), plus de moignon
_OLD_POCHE = "            ell(c, hd[0], hd[1] + 6, 26, 14); c.set_source_rgba(0, 0, 0, 0.5); c.fill()"
assert _src.count(_OLD_POCHE) == 1
_src = _src.replace(_OLD_POCHE, "            if p.get(\"poche_veste\"):\n"
    "                _ps = 1 if hd[0] > 0 else -1; c.save(); c.translate(hd[0] + _ps * 4, hd[1] + 4); c.rotate(-_ps * 0.32)\n"
    "                c.rectangle(-36, -6, 72, 20); c.set_source_rgba(0, 0, 0, 0.55); c.fill()\n"
    "                piece(c, lambda: rrect(c, -38, -14, 76, 14, 4), lit(fit, 1.12), lw=2.6, shadow=False)\n"
    "                c.move_to(-34, 10); c.line_to(34, 10); c.set_source_rgba(*lit(fit, 1.0, 0.05), 0.5); c.set_line_width(2); c.stroke(); c.restore()\n"
    "            else:\n"
    "                ell(c, hd[0], hd[1] + 6, 26, 14); c.set_source_rgba(0, 0, 0, 0.5); c.fill()")
_ns = dict(vars(_PS))
exec(compile(_src, _PS.__file__ + " (copie balcon)", "exec"), _ns)
_PS.person = _ns["person"]
person = _ns["person"]


# ------------------------------------------------------------------ casting
def mk(role, x, y, s, skin, outfit, fit, pants, shoes, hair, hc, hat=None, hatcol="noir", beard=None, seed=1.0, **kw):
    p = dict(role=role, x=x, y=y, s=s, turn=0.0, seed=seed, skin=SKINS[skin], outfit=outfit, fit=BLACKS[fit], pants=BLACKS[pants],
             shoes=ACCENTS[shoes], hair=hair, hc=HAIRCOLS[hc], hat=hat, hatcol=hatcol, beard=beard, stripe=None, bal=True)
    p.update(kw)
    return p


# tour 5 : héros +37 px et B +16 px vers la droite (main du héros / coude de B : 80 px d'air), A 20 px à gauche et
# agrandi (0,92 -> 1,05 : il est plus près de nous que les deux debout, ses pieds sont plus bas) ; jardinière dégagée entre A et le héros.
# Différenciation (avis Jade, décision de Noë « varier, si c'est joli ») : A = bonnet rouge assorti à ses baskets rouges + clope ;
# B = veste de survêtement SANS bandes (brief), vape ; le héros = écouteurs blancs, baskets blanches.
HERO = mk("listener", 585, FLOOR, 1.0, "foncee", "sweat", 1, 0, "blanc", "boucles", "noir", beard="courte", armrest=True, seed=2.3, sans_capuche=True)
POTE_A = mk("listen2", 160, FLOOR, 1.05, "ebene", "doudoune", 0, 3, "rouge", "buzz", "noir", hat="bonnet", hatcol="rouge", seed=5.8)
POTE_B = mk("balcon", 930, FLOOR, 0.93, "metisse", "survet", 4, 2, "orange", "taper", "brun", seed=0.705, sans_bandes=True, sans_capuche=True, poche_veste=True)


def seated_balcon(c, p, t, seat_drop):
    """Pote assis (tour 4, retour de Noë) : copie locale des jambes assises, dessinées en perspective.
    Cuisse vue en raccourci posée SUR l'assise (courte, large), genou au bord avant de l'assise, tibia VERTICAL
    jusqu'au sol (le sol à la profondeur du genou est plus bas que la ligne de la rambarde : + CH_FRONT), pied à plat.
    Rien ne traverse la chaise : les jambes sont devant l'assise, les pieds de chaise passent à l'extérieur des genoux.
    Repère : origine = milieu de l'assise ; la ligne du sol au pied de la rambarde est à y = seat_drop."""
    c.save(); c.translate(0, 262)
    _PS.person(c, dict(p, x=0, y=0, s=1.0), t, 1.0, legs=False)
    c.restore()
    pants = p["pants"]
    knee_y = 16                                                # tour 6 : bas du genou (16 + 30) ~ bord avant de l'assise (42)
    c.save(); c.translate(0, 20); c.scale(1, 0.22); c.arc(0, 0, 118, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(0, 0, 0, 0.45); c.fill()                 # ombre de contact des cuisses sur l'assise
    # ancien commentaire : bord avant de l'assise (ellipse : -182 + 34 = -148 au sol -> 42 ici)
    sole_y = seat_drop + CH_FRONT                              # sol sous les genoux
    for sx in (-1, 1):
        hip = (sx * 44, -2)
        knee = (sx * 60, knee_y)
        ank = (sx * 62, sole_y - 34)
        # tour 6 (Nora, B2) : cuisse courte (raccourci) + tibia en UNE pièce, genou de la largeur du haut du tibia, cerne continu
        union(c, [lambda: seg_path_l(c, hip, knee, 72, 60), lambda: seg_path_l(c, knee, ank, 60, 50)], lit(pants, 0.94))
        c.save(); seg_path_l(c, knee, ank, 60, 50); c.clip()
        g = cairo.LinearGradient(0, knee[1], 0, knee[1] + 60); g.add_color_stop_rgba(0, 0, 0, 0, 0.35); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(g); c.paint(); c.restore()
        folds(c, [((ank[0] - 20, ank[1] - 46), (ank[0], ank[1] - 36), (ank[0] + 20, ank[1] - 48))], (0, 0, 0), 0.3, 3)
        sneaker(c, ank[0] + sx * 2, ank[1] + 32, sx, p["shoes"])
        c.save(); seg_path_l(c, hip, knee, 72, 60); c.clip(); c.set_source_rgb(*lit(pants, 1.06, 0.01)); c.paint(); c.restore()   # dessus de cuisse
        c.move_to(knee[0] - 26, knee[1] + 26); c.curve_to(knee[0] - 8, knee[1] + 33, knee[0] + 8, knee[1] + 33, knee[0] + 26, knee[1] + 26)
        c.set_source_rgba(0, 0, 0, 0.4); c.set_line_width(3); c.stroke()                       # pli du genou
        c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, knee[0], knee[1] - 4, 26, (1, 0.8, 0.55), 0.04); c.restore()
    # main gauche posée sur le genou : avant-bras + main redessinés par-dessus la cuisse
    q = pose_balcon(p, t)
    bulk = 18
    mode, tg = q["arms"][-1]
    SH = (-(94 + bulk * 0.8), -440)
    el, hd = ik(SH, tg, 114, 108, side=-1)
    if el[1] < SH[1] + 70:
        el = (-(122 + bulk), -362)
    el, hd = (el[0], el[1] + 262), (hd[0], hd[1] + 262)
    chain(c, [(el, hd, 58, 50)], lit(p["fit"], 1.0))
    _PS.draw_hand(c, hd[0], hd[1], p["skin"], -1)


def draw_cast(c, t):
    # pote A assis sur une chaise de bistrot (dos à la rambarde)
    sA = POTE_A["s"]
    seat_y = FLOOR - 190 * sA
    chair_bistro(c, POTE_A["x"], FLOOR, sA, back=True)
    chair_bistro(c, POTE_A["x"], FLOOR, sA, back=False)
    c.save(); c.translate(POTE_A["x"], seat_y); c.scale(sA, sA)
    seated_balcon(c, dict(POTE_A, x=0, y=0, s=1.0), t, 190)
    c.restore()
    for p in (HERO, POTE_B):
        person(c, p, t, 1.0)


def cast_lights(t):
    """Sources de lumière posées sur les persos (coordonnées du décor)."""
    b = fv(BASS, t)
    lamp = persp(PX_R, 700, 1.16)
    return [
        (HERO["x"], 2150, 1250, (1.0, 0.72, 0.44), 0.14),                                  # porte-fenêtre (appartement)
        (lamp[0] - 40, lamp[1] + 60, 420, (1.0, 0.76, 0.46), 0.13 + 0.02 * math.sin(t * 1.7)),   # applique murale -> B
        (SPK_X, SPK_Y - 60, 520, (0.62, 0.38, 1.0), 0.05 + 0.12 * b),                      # enceinte (basses)
        (POTE_A["x"] + 80 * POTE_A["s"], FLOOR - 190 * POTE_A["s"] - 150 * POTE_A["s"], 170, (1.0, 0.5, 0.2), 0.16),   # braise de A
        (300, 760, 520, (1.0, 0.8, 0.5), 0.07),                                            # fenêtres d'en face (haut gauche)
    ]


def backlit(c, draw, col=(1.0, 0.8, 0.48), a=0.6, d=5, lights=None):
    """Contre-jour (tour 3) : dessine `draw`, puis ajoute un liseré chaud sur les bords HAUTS des silhouettes
    (crânes, épaules, bras) = la lumière des fenêtres d'en face qui passe derrière eux."""
    c.push_group(); draw(c); pat = c.pop_group()
    c.set_source(pat); c.paint()
    m = pat.get_matrix()
    # tour 5 (Nora, X) : le décalage était en unités du décor ; en très gros plan (zoom 5,6) le liseré faisait 28 px
    # d'épaisseur et recouvrait le haut des cheveux -> « double contour ». Il est maintenant fixé à ~6 px à l'écran.
    zx = math.hypot(*c.user_to_device_distance(1, 0))
    d = min(d, 6.0 / max(zx, 1e-3))
    for (dx, dy, k) in ((0, d, 1.0), (d * 0.8, d * 0.6, 0.45), (-d * 0.8, d * 0.6, 0.45)):
        sh = cairo.SurfacePattern(pat.get_surface())
        sh.set_matrix(cairo.Matrix(1, 0, 0, 1, -dx, -dy).multiply(m))
        c.push_group()
        c.set_source_rgba(*col, a * k); c.mask(pat)
        c.set_operator(cairo.OPERATOR_DEST_OUT); c.set_source_rgba(0, 0, 0, 1); c.mask(sh)
        rimp = c.pop_group()
        c.save(); c.set_operator(cairo.OPERATOR_ADD); c.set_source(rimp); c.paint(); c.restore()
    if lights:
        # tour 5 (avis Jade + lumière de Noë) : les sources du décor éclairent VRAIMENT les persos (masqué par leur silhouette) :
        # lumière chaude de la porte-fenêtre (derrière la caméra, de face et d'en bas), applique du mur droit sur B,
        # braise de la clope de A, bulle violette de l'enceinte qui pulse sur les basses.
        c.push_group()
        for (x, y, r, col, a) in lights(c):
            glow(c, x, y, r, col, a)
        lp = c.pop_group()
        c.save(); c.set_operator(cairo.OPERATOR_ADD); c.set_source(lp); c.mask(pat); c.restore()


# ------------------------------------------------------------------ bandeau titre (tour 3) : plus petit, plus bas, sous-titre sur cartouche sombre
def caption_balcon(c, t):
    a = min(1, t / 0.4)
    c.save()
    c.select_font_face(K.FONT_TITLE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if sys.platform == "win32" else cairo.FONT_WEIGHT_NORMAL)
    fs = 40
    c.set_font_size(fs)
    line = f"{K.ARTISTE} – {K.MORCEAU}"
    e = c.text_extents(line)
    if e.x_advance > W - 320:
        fs = fs * (W - 320) / e.x_advance; c.set_font_size(fs); e = c.text_extents(line)
    note_w = 50
    tw = e.x_advance + note_w
    y = 1585                                                  # bas du cadre, au-dessus de la zone légende TikTok
    x = (W - tw) / 2
    bx, by, bw, bh, rr_ = x - 26, y - 50, tw + 52, 70, 20
    c.set_source_rgba(0, 0, 0, 0.35 * a); rrect(c, bx + 4, by + 6, bw, bh, rr_); c.fill()
    c.set_source_rgba(1, 1, 1, 0.93 * a); rrect(c, bx, by, bw, bh, rr_); c.fill()
    ph, _ = beat_phase(t)
    ny = y - 14 - 6 * math.exp(-ph * 5)
    c.set_source_rgba(0.55, 0.2, 0.9, a)
    c.save(); c.translate(x + 12, ny + 8); c.scale(1.2, 0.9); c.arc(0, 0, 9, 0, 2 * math.pi); c.restore(); c.fill()
    c.rectangle(x + 20, ny - 28, 5, 37); c.fill()
    c.move_to(x + 25, ny - 28); c.curve_to(x + 38, ny - 21, x + 42, ny - 14, x + 36, ny - 6); c.set_line_width(4.5); c.stroke()
    c.move_to(x + note_w, y); c.set_source_rgba(*INK, a); c.show_text(line)
    c.set_font_size(26)
    sub = f"{K.VILLE.upper().replace(chr(95), chr(32))} · {K.HEURE}"
    e2 = c.text_extents(sub)
    sx_, sy_ = (W - e2.x_advance) / 2, y + 56
    c.set_source_rgba(0.04, 0.03, 0.08, 0.62 * a); rrect(c, sx_ - 16, sy_ - 27, e2.x_advance + 32, 38, 12); c.fill()   # cartouche sombre
    c.move_to(sx_ + 2, sy_ + 2); c.set_source_rgba(0, 0, 0, 0.8 * a); c.show_text(sub)                                 # ombre portée
    c.move_to(sx_, sy_); c.set_source_rgba(1, 1, 1, 0.97 * a); c.show_text(sub)
    c.restore()


solo.caption = caption_balcon


# ------------------------------------------------------------------ monde, caméra, plans
def far_world(c, t):
    sky_layer(c, t)
    roof_layer(c, t)
    facade_layer(c, t)


def near_world(c, t):
    floor_layer(c, t)
    pier(c, t, True); pier(c, t, False)
    side_objects(c, t, "behind")
    rail_layer(c, t)
    clothesline(c, t)
    garland(c, t)
    side_objects(c, t, "jardiniere")
    side_objects(c, t, "mid")
    backlit(c, lambda c_: draw_cast(c_, t), lights=lambda c_: cast_lights(t))
    side_objects(c, t, "pots")
    side_objects(c, t, "front")
    floor_front(c, t)
    # lumières vivantes : halo des fenêtres d'en face sur les visages, liseré chaud, bassin de lumière autour du héros
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, HERO["x"], FLOOR - 400, 320, (1, 0.8, 0.5), 0.07 + 0.03 * math.sin(t * 1.3))
    glow(c, HERO["x"], FLOOR - 260, 520, (0.6, 0.35, 1.0), 0.05 + 0.09 * fv(BASS, t))      # sa bulle : pulse sur les basses
    c.restore()


import numpy as _np


def _box_blur(surf, r):
    """Flou quasi gaussien (3 passes de flou-boîte, en numpy) d'une surface ARGB32 prémultipliée, en place.
    Tour 5 (Nora, gênant 2) : remplace l'agrandissement d'une image réduite ×6/×8 qui faisait des escaliers."""
    r = int(round(r))
    if r < 1:
        return
    surf.flush()
    h, w, st = surf.get_height(), surf.get_width(), surf.get_stride()
    a = _np.ndarray((h, st // 4, 4), _np.uint8, surf.get_data())[:, :w].astype(_np.float32)
    for _ in range(3):
        for ax in (0, 1):
            pad = [(0, 0)] * 3; pad[ax] = (r + 1, r)
            cs = _np.cumsum(_np.pad(a, pad, mode="edge"), axis=ax)
            if ax == 0:
                a = (cs[2 * r + 1:] - cs[:-2 * r - 1]) / (2 * r + 1)
            else:
                a = (cs[:, 2 * r + 1:] - cs[:, :-2 * r - 1]) / (2 * r + 1)
    _np.ndarray((h, st // 4, 4), _np.uint8, surf.get_data())[:, :w] = _np.clip(a + 0.5, 0, 255).astype(_np.uint8)
    surf.mark_dirty()


def _blurred(c, draw, radius, k=2):
    """Dessine draw(ctx) (dans le repère écran) dans une image réduite ×k, la floute (rayon en px écran), la repose."""
    small = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // k, H // k)
    sc = cairo.Context(small); sc.scale(1.0 / k, 1.0 / k)
    draw(sc)
    _box_blur(small, radius / k / 1.7)
    c.save(); c.scale(k, k); c.set_source_surface(small, 0, 0); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.paint(); c.restore()


def shot(cx, cy, z0, z1, blur_k=0, pan=0.0, par=0.35, align=1.0, near=None, near_blur=0):
    """Plan = caméra sur le décor ; le lointain (façade, ciel) bouge moins, flou pour les gros plans.
    Tour 5 : near=(ncx, ncy, nz) cadre le premier plan indépendamment du lointain, near_blur = flou du premier plan
    (plan F : voisins nets, pote flou devant)."""
    def f(c, t, u):
        z = z0 + (z1 - z0) * u
        ph, idx = beat_phase(t)
        nod = math.exp(-ph * 5) * (1 if idx % 2 == 0 else 0.5)
        rot = 0.005 * math.sin(t * 1.1) + 0.0025 * nod
        hx, hy = 5 * math.sin(t * 0.7), 3 * math.sin(t * 1.3) + 3 * nod
        ccx = cx + pan * (u - 0.5)
        # lointain
        zf = 1 + (z - 1) * 0.55
        fcx = 540 + (ccx - 540) * 0.6; fcy = 960 + (cy - 960) * 0.6
        def tr(ctx, scale):
            # tour 4 (perspective) : l'horizon du lointain tombe EXACTEMENT sur celui du balcon (hauteur des yeux de la caméra).
            # Avant, la façade d'en face glissait verticalement par rapport au balcon dès qu'on zoomait (M, L, R : jusqu'à 250 px d'écart).
            vx = (540 - fcx + hx * 0.5) * zf                              # léger décalage latéral gardé (travelling)
            vy = (HOR - cy + hy) * z * align + (HOR - fcy + hy * 0.5) * zf * (1 - align)
            ctx.translate(W / 2 * scale, H / 2 * scale); ctx.rotate(rot); ctx.scale(scale, scale)
            ctx.translate(vx, vy); ctx.scale(zf, zf); ctx.translate(-540, -HOR)
        if blur_k:
            _blurred(c, lambda sc: (tr(sc, 1.0), far_world(sc, t)), blur_k * 2.2)
        else:
            c.save(); tr(c, 1.0); far_world(c, t); c.restore()
        if near:
            ncx, ncy, nz = near[0] + pan * (u - 0.5), near[1], near[2] * (z / z0)
        else:
            ncx, ncy, nz = ccx, cy, z
        def nw(ctx):
            ctx.translate(W / 2, H / 2); ctx.rotate(rot); ctx.scale(nz, nz); ctx.translate(-ncx + hx, -ncy + hy)
            near_world(ctx, t)
        if near_blur:
            _blurred(c, nw, near_blur)
        else:
            c.save(); nw(c); c.restore()
    return f


def moon_shot(c, t, u):
    """Plan « lune » (tour 3) : on lève les yeux au-dessus de la rue — lune, toits de zinc, cheminées, antenne ;
    la guirlande du balcon passe floue au premier plan (bokeh)."""
    z = 1.55 + 0.12 * u
    c.save(); c.translate(W / 2, H / 2); c.rotate(-0.02 + 0.006 * math.sin(t * 0.8)); c.scale(z, z); c.translate(-800 - 30 * u, -440 + 40 * u)
    far_world(c, t)
    c.restore()
    k = 4
    small = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // k, H // k)
    sc = cairo.Context(small); sc.scale(1.0 / k, 1.0 / k)
    sc.translate(W / 2, 1560); sc.scale(2.3, 2.3); sc.translate(-540 + 60 * u, -520)
    garland(sc, t)
    c.save(); c.scale(k, k); c.set_source_surface(small, 0, 0); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.paint(); c.restore()


SHOTS = {
    "W": shot(540, 1000, 1.0, 1.06, 0, par=60),       # plan large : la façade d'en face, le balcon, les trois potes
    "M": shot(573, 1130, 2.55, 2.65, 3, par=80),      # moyen : le héros seul, cadré entier (tour 5 : suit le héros, x 585)
    "C": shot(589, 1010, 3.0, 3.25, 6, par=30),       # gros plan : visage, écouteurs, coudes sur la rambarde
    "L": shot(382, 1185, 1.42, 1.5, 3, par=60),       # pote assis + jardinière + héros, entiers (tour 5 : un peu plus large)
    "R": shot(968, 1140, 2.25, 2.4, 3, par=60),       # pote qui vape, linge, plantes (héros hors cadre)
    # tour 5 (Nora, gênant 1) : mise au point remise à l'endroit -> façade d'en face NETTE (fumeur, téléphone, chat),
    # pote B FLOU au premier plan, en bas à droite (sa tête ne passe plus sous le cartouche titre)
    "F": shot(950, 610, 2.2, 2.35, 0, par=60, align=0.0, near=(763, 747, 2.4), near_blur=16),
    "X": shot(589, 935, 5.6, 5.9, 8, par=20),         # très serré : yeux, écouteurs, bouche
    "N": moon_shot,                                    # lune et toits, guirlande en bokeh
}
# tour 6 (Jade, 1) : on OUVRE sur le très serré X (tête baissée, yeux fermés, puis il relève la tête et regarde l'objectif), le large ensuite
PATTERN = ["X", "W", "M", "L", "C", "R", "F", "N", "W", "C", "L", "M", "R", "X"]
DURB = {"W": 12, "M": 10, "L": 8, "C": 10, "R": 8, "F": 6, "X": 6, "N": 6}


# ------------------------------------------------------------------ découpage (tour 5, bloquant n°1 de Nora)
# solo.cuts_for place les coupes sur TOUS les temps de drive.npz, sans regarder la durée demandée (DUR) : avec un
# extrait de 30 s, X tombait dans le fondu au noir final (28,2 → 31,2 s) et N commençait APRÈS la fin (31,2 s).
# Version locale : (1) aucune coupe après DUR − 1,5 s (le dernier plan dure au moins ~1,5 s avant le fondu de 0,6 s),
# (2) si la durée est trop courte pour un premier passage complet des 8 plans, leurs durées (en temps) sont réduites
# en proportion (minimum 4 temps) : chaque plan du PATTERN apparaît au moins une fois, hors fondu.
FIRST_BEATS = 8                                               # durée du 1er plan (comme solo.cuts_for)


def cuts_balcon(pattern, durb):
    beats = solo.BEATS
    dur = solo.DUR
    nb = int(sum(1 for b in beats if b < dur - 0.6))         # temps utilisables avant le fondu final
    uniq = []
    for sh in pattern:
        if sh not in uniq:
            uniq.append(sh)
    first = [FIRST_BEATS] + [durb[sh] for sh in pattern[1:len(uniq)]]
    k = min(1.0, (nb - 1) / max(1, sum(first)))               # le 1er passage des 8 plans doit tenir dans la durée
    lens = [max(4, int(round(x * k))) for x in first]
    cuts, b = [], 0
    for i in range(400):
        b += lens[i] if i < len(lens) else max(4, int(round(durb[pattern[i % len(pattern)]] * k)))
        if b >= min(len(beats), nb) - 3:                     # plus de coupe trop près de la fin (ni après DUR)
            break
        cuts.append(float(beats[b]))
    return cuts, [pattern[i % len(pattern)] for i in range(len(cuts) + 1)]


solo.cuts_for = cuts_balcon

if __name__ == "__main__":
    solo.run("balcon", SHOTS, PATTERN, DURB, tint=(1.0, 0.65, 0.35))
