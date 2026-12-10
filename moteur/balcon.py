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
import mains as MN                 # 9 déc. : bibliothèque commune des mains (mains.py)

# ------------------------------------------------------------------ repères du décor (coordonnées « écran à zoom 1 »)
HOR = 942                 # ligne d'horizon (hauteur des yeux de la caméra)
FLOOR = 1490              # sol du balcon sous les pieds
RAIL_TOP, RAIL_BASE = 1150, 1478   # tour 7 : rambarde à hauteur réelle (~1 m) pour que le héros s'y accoude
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
def _ik2(a, b, l1, l2, out=1):
    """Coude d'un bras à 2 segments de a vers b (out = +1 / -1 : côté du pli)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = max(1e-3, min(math.hypot(dx, dy), l1 + l2 - 1))
    ca = (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)
    ang = math.atan2(dy, dx) + out * math.acos(max(-1, min(1, ca)))
    return a[0] + l1 * math.cos(ang), a[1] + l1 * math.sin(ang)


def neighbor(c, x, y, kind, t, seed, s=1.0, light=None):
    """Silhouette d'un voisin : (x, y) = milieu bas du buste (appui de fenêtre).
    Tour 9 (Jade) : light = (lx, ly, r, col, a) en coordonnées du décor = la fenêtre allumée voisine qui l'éclaire
    (halo additif masqué par la silhouette) : voisins et chats ne se perdent plus dans le noir."""
    if light:
        c.push_group()
        neighbor(c, x, y, kind, t, seed, s)
        pat = c.pop_group()
        c.set_source(pat); c.paint()
        lx, ly, lr, lcol, la = light
        c.push_group(); glow(c, lx, ly, lr, lcol, la); lp = c.pop_group()
        c.save(); c.set_operator(cairo.OPERATOR_ADD); c.set_source(lp); c.mask(pat); c.restore()
        return
    c.save(); c.translate(x, y); c.scale(s, s)
    body = (0.07, 0.06, 0.1)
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
        ext = 60 if kind == "phone" else 0
        piece(c, lambda: (c.move_to(-60, ext), c.line_to(-60, 0), c.curve_to(-62, -52, -34, -70, 0, -72), c.curve_to(34, -70, 62, -52, 60, 0), c.line_to(60, ext), c.close_path()), body, lw=2.4, shadow=False)   # tour 11 : le buste continue sous le garde-corps (plus de dôme posé)
        piece(c, lambda: circle(c, 0, -102, 27), lit((0.5, 0.35, 0.28), 0.45), lw=2.4, shadow=False)
        c.save(); circle(c, 0, -102, 27); c.clip()
        c.set_source_rgb(0.04, 0.03, 0.06); ell(c, 0, -116, 30, 20); c.fill(); c.restore()
        if kind == "phone":
            # tour 3 : on voit le DOS du téléphone (l'écran est tourné vers lui), tenu par une main ; seule la lumière bleue déborde sur son visage
            c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, 4, -100, 54, (0.5, 0.72, 1), 0.7); c.restore()   # tour 11 : visage plus éclairé (point focal du plan F)
            c.move_to(40, -24); c.curve_to(44, -44, 34, -58, 24, -66); c.set_source_rgb(*INK); c.set_line_width(17); c.stroke_preserve()
            c.set_source_rgb(*body); c.set_line_width(12); c.stroke()                                   # avant-bras (manche sombre)
            # 9 déc. : tél tenu par mains.main_tel_dos (paume derrière, doigts enroulés sur la coque), la main au bout de
            # l'avant-bras, tournée vers son visage
            hand = lit((0.5, 0.35, 0.28), 0.75)
            MN.main_tel_dos(c, (26, -64), math.pi - 0.2, 50, hand, mirror=True, lueur=False)
        elif kind == "smoke":
            # tour 9 (Nora, bloquant 3) : UN seul bras (épaule -> coude vers l'extérieur -> main), épaisseur continue, dessiné d'un
            # seul trait ; la cigarette est pincée entre les doigts (petite, braise discrète).
            sh = (40, -56)
            # tour 11 (Nora G7) : plus de « salut » en F ; même pose dans tous les plans (coude posé sur la lisse, main qui
            # monte doucement vers la bouche et redescend un peu), indépendante du plan
            up = 0.55 + 0.25 * math.sin(t * 0.7 + seed)
            hd = (66 + (30 - 66) * up, -60 + (-96 + 60) * up)
            el = _ik2(sh, hd, 56, 54, out=1)
            if el[0] < sh[0] + 14:                              # le coude reste dehors
                el = (sh[0] + 30, el[1])
            c.move_to(*sh); c.line_to(*el); c.line_to(*hd)
            c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.set_source_rgb(*INK); c.set_line_width(22); c.stroke_preserve()
            c.set_source_rgb(*body); c.set_line_width(16); c.stroke()
            # 9 déc. : main de mains.main_clope (clope entre index et majeur, près du filtre), dans l'axe de l'avant-bras
            ux_, uy_ = _dir(el, hd)
            bx, by = MN.main_clope(c, (hd[0] - ux_ * 6, hd[1] - uy_ * 6), math.atan2(uy_, ux_), 36, lit((0.5, 0.35, 0.28), 0.8),
                                   mirror=True, t=t, longueur=50)
            c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, bx, by, 9, (1, 0.5, 0.15), 0.7); c.restore()
            for k in range(3):
                c.set_source_rgba(0.85, 0.85, 0.95, 0.12 * (1 - k / 3)); circle(c, bx + 6 * math.sin(t + k), by - 12 - k * 16, 6 + k * 3); c.fill()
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
    ("B", -2): ("off", "fermes", None), ("B", -1): ("warm", "ouverts", None), ("B", 0): ("tv", "ouverts", None), ("B", 1): ("warm", "ouverts", "cat"),
    ("B", 2): ("orange", "ouverts", "smoke"), ("B", 3): ("off", "fermes", None), ("B", 4): ("warm", "ouverts", None), ("B", 5): ("kitchen", "ouverts", None),
    ("A", -2): ("warm", "ouverts", None), ("A", -1): ("off", "ouverts", None), ("A", 0): ("warm", "ouverts", None), ("A", 1): ("off", "fermes", None),
    ("A", 2): ("orange", "ouverts", "phone"), ("A", 3): ("tv", "ouverts", None), ("A", 4): ("off", "ouverts", None), ("A", 5): ("pink", "ouverts", None),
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
    # tour 11 (Nora G7) : le fumeur et le chat du balcon filant passent DERRIÈRE le garde-corps (comme les potes devant la rambarde)
    neighbor(c, SMOKER_X, FLB - 4, "smoke", t, 3, s=1.05, light=(XOFF + CW * 2 + 10, FLB - 110, 200, (1.0, 0.7, 0.45), 0.16))
    neighbor(c, CAT2_X, FLB - 4, "cat", t, 5, s=0.95, light=(XOFF + CW * 4 - 30, FLB - 120, 190, (1.0, 0.78, 0.45), 0.4))
    piece(c, lambda: c.rectangle(x0, FLB - 6, x1 - x0, 22), STONE_L, lw=3, shadow=False)
    rail_iron(c, x0, FLB - 112, x1 - x0, 106, int((x1 - x0) / 150), thick=5, scroll=True)
    # voisins (dessinés après les fenêtres, devant la vitre)
    for (row, yl) in (("B", FLB), ("A", FLA)):
        for k in ks:
            kind, vol, fig = GRID.get((row, k), (None, None, None))
            if fig:
                cx_ = XOFF + CW * k
                if fig == "smoke":                                                    # tour 11 : dessiné avant le garde-corps (plus haut)
                    pass
                else:
                    c.save(); c.rectangle(cx_ - 64, yl - 235, 128, 235); c.clip()
                    neighbor(c, cx_ + (12 if fig == "phone" else 0), yl - (48 if fig == "phone" else 6), fig,   # tour 11 : debout, tête au-dessus du garde-corps
                             t, k * 3, s=128 / 130,
                             light=(cx_ - 40, yl - 200, 170, WCOL[kind] if kind != "off" else (1, 0.8, 0.5), 0.3))
                    c.restore()
                    # tour 15 : la bulle « ... » de la voisine est dessinée par warm_accent (fil rouge, dans tous les plans)
                    if row != "B":                                                    # tour 11 (Nora G7) : le garde-corps de la fenêtre passe DEVANT le voisin
                        rail_iron(c, cx_ - 64 - 22, yl - 104, 128 + 44, 104, 2, thick=5)
                        piece(c, lambda cx_=cx_, yl=yl: c.rectangle(cx_ - 64 - 28, yl - 2, 128 + 56, 12), STONE_L, lw=3, shadow=False)
    # tour 5 (Nora, F) : un 2e chat, assis sur le balcon filant devant les persiennes, pour qu'il entre dans le plan F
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
        pot(c, 800, FLOOR + 46, 64, 62, (0.68, 0.34, 0.22))          # tour 7 (Nora) : entre le héros et B, ne cache plus une basket
        for a in (-0.8, -0.25, 0.3, 0.85):
            leaf(c, 800, FLOOR - 24, -math.pi / 2 + a, 46, 14, (0.15, 0.42, 0.22))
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
        pot(c, -60, FLOOR + 48, 140, 140, (0.62, 0.3, 0.2))          # tour 8 (Nora) : poussée vers le bord, elle ne mange plus A
        for i, (dx, dy, b) in enumerate(((-90, -380, -20), (-40, -470, -10), (20, -500, 0), (70, -440, 10), (90, -340, 14), (-120, -280, -30), (40, -300, 6))):
            frond(c, -60 + dx * 0.05, FLOOR - 96, dx * 0.8, dy, b, (0.12 + 0.02 * i, 0.4, 0.22), n=11, size=62, t=t, seed=i)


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
CUR = ("W", 0.5)                                              # tour 7 : plan en cours (nom, avancement 0..1), posé par chaque plan
RAIL_TOP_REL = -340                                           # haut de la main courante, au-dessus des pieds du héros
HERO_RAIL_ARM = ((160, RAIL_TOP_REL - 34), (212, RAIL_TOP_REL - 30))   # coude sur la barre, main qui la tient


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
        q["bounce"] = 2 * abs(sway)                           # tour 7 : coude posé sur la lisse -> le buste ne saute plus
        q["lean"] *= 0.5
        # tour 7 (Nora B2 + Jade) : coude droit POSÉ sur la main courante, avant-bras couché le long de la barre, main qui la
        # tient ; main gauche qui tient le téléphone (le fil des écouteurs y descend)
        q["arms"] = {-1: ("tient", (-40, -318)), 1: ("fixe", HERO_RAIL_ARM)}
        shot_, u_ = CUR
        if shot_ == "X":                                      # gros plan d'accroche : tête baissée sur l'écran, puis il relève les yeux vers nous
            if u_ < 0.35:
                q["eyes"] = 1.0; q["gy"] = 1.0; q["gx"] = -0.2; q["tilt"] = -0.1; q["smile"] = 0.2
            else:
                q["eyes"] = 1.0; q["gy"] = -0.1; q["gx"] = 0.0; q["smile"] = 0.85; q["brow"] = 0.5
        elif shot_ == "Y":                                    # tour 15 (Jade) : il vient de lire « je te vois » -> surpris, il lève les yeux et sourit grand
            k_ = min(1.0, u_ / 0.25)
            q["eyes"] = 1.0; q["gy"] = 1.0 - 1.4 * k_; q["gx"] = 0.35 * k_; q["smile"] = 1.0; q["brow"] = 0.0
            q["mouth"] = 0.42 * k_ if u_ < 0.7 else 0.0               # « oh » surpris, puis grand sourire
            q["tilt"] = -0.08 * k_ + 0.02 * math.sin(t * 0.9)
        elif shot_ == "M":                                    # tour 8 (Jade, événement) : il vient de passer son écouteur droit à B
            q["arms"][1] = ("poche", None)
            q["gx"] = 0.6; q["gy"] = 0.05; q["smile"] = 1.0; q["brow"] = 0.4; q["tilt"] += 0.05
        else:                                                 # tour 7 (Jade, interaction) : il écoute A raconter, tourné vers lui, et sourit
            q["gx"] = -0.55; q["gy"] = 0.05; q["smile"] = 0.85; q["tilt"] += -0.05
    elif p["role"] == "listen2":                              # pote assis : une main sur le genou, l'autre qui parle (clope entre les doigts)
        q["mouth"] = talk_amount(t, p["seed"])
        g = 0.5 + 0.5 * math.sin(t * 2.4 + p["seed"])
        # tour 11 (Nora G5) : coude droit DEHORS et haut (plus de contact avec le genou), main devant l'épaule, braise au-dessus d'elle
        q["arms"] = {-1: ("fixe", A_LAP_ARM), 1: ("fixe", ((180, -314 + 3 * g), (168 + 4 * g, -444 - 6 * g)))}   # main > -455 : clope pincée (pas « à la bouche »)
        # tour 16 (Nora G1) : bras en V : coude bas et dehors, avant-bras qui REMONTE à la verticale, la main est au BOUT de la manche
        q["lean"] = 0.1                                       # tour 9 : penché vers le héros (de trois quarts)
        q["brow"] = 0.4 * g
        q["gx"] = 0.5; q["gy"] = -0.05; q["smile"] = 0.5          # tour 5 : il raconte son truc en regardant les deux autres
        q["tilt"] = 0.06 + 0.03 * math.sin(t * 1.7)
        q["prop"] = "clope"
    elif p["role"] == "balcon":                               # tour 5 : B écoute A et se marre ; main gauche dans la poche (coude rentré)
        q["arms"][-1] = ("pend", None)                       # tour 8 (Nora) : plus de bras-moignon dans une poche
        q["prop"] = "canette"                                 # tour 9 (Jade) : moins de clopes à l'écran -> B boit une canette
        up = min(q.get("up", 0.0), 0.35)                      # la main reste devant la poitrine : avant-bras détaché, coude dehors
        q["arms"][1] = ("tient", (78 + (44 - 78) * up, -318 + (-528 + 318) * up)); q["up"] = up
        if CUR[0] == "M":                                     # tour 8 (Jade) : B a pris l'écouteur du héros, il se marre en le regardant
            q["gx"] = -0.75; q["gy"] = 0.1; q["smile"] = 1.0; q["mouth"] = 0.35; q["lean"] = -0.07; q["eyes"] = 1.0; q["brow"] = 0.0
            q["arms"][-1] = ("tient", (-96, -506))            # tour 9 (Jade) : il tient l'écouteur à son oreille (geste « j'écoute »)
            return q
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
# tour 7 (Nora gênant 1 + Jade) : mode de bras « fixe » = coude ET main placés à la main (héros VRAIMENT accoudé :
# coude posé sur la lisse, avant-bras couché le long de la barre, main qui la tient)
_OLD_ACC = "        elif mode == \"accoudoir\":\n"
assert _src.count(_OLD_ACC) == 1
_src = _src.replace(_OLD_ACC, "        elif mode == \"fixe\":\n            el, hd = tg\n" + _OLD_ACC)
# tour 7 (Nora, gênant écouteurs) : écouteurs réduits (11x14 -> 5,5x7), ils ne se lisent plus comme un casque
_OLD_BUD = "ell(c, hx + sx * R * 0.98, hy + R * 0.16, 11, 14)"
assert _src.count(_OLD_BUD) == 1
_src = _src.replace(_OLD_BUD, "ell(c, hx + sx * R * 0.98, hy + R * 0.2, 5.5, 7)")
# tour 7 (Nora, gênant chevilles) : plus de « bas resserré » en dôme détouré au-dessus de chaque basket
_OLD_ANK = "            chain(c, [((ank[0], ank[1] - 6), (ank[0], ank[1] + 4), 60, 60)], lit(pants, 0.85), 3)       # bas resserré\n"
assert _src.count(_OLD_ANK) == 1
_src = _src.replace(_OLD_ANK, "")
# tour 8 (Nora) : clope PINCÉE entre index et majeur (plus de poing fermé d'où sort la cigarette)
_OLD_CIGHAND = "        draw_hand(c, h[0], h[1], skin, 1)                      # les doigts par-dessus : tenue, pas transpercée\n"
assert _src.count(_OLD_CIGHAND) == 1
_src = _src.replace(_OLD_CIGHAND, "        (pinch_hand(c, h[0], h[1], skin) if pr in (\"clope\", \"roulee\") else draw_hand(c, h[0], h[1], skin, 1))\n")
# tour 8 (Jade, événement) : « one_bud » = le héros a donné son écouteur droit à B (plan M)
_OLD_BUD2 = "                piece(c, lambda sx=sx: ell(c, hx + sx * R * 0.98, hy + R * 0.2, 5.5, 7)"
assert _src.count(_OLD_BUD2) == 1
_src = _src.replace(_OLD_BUD2, "                if p.get(\"one_bud\") and sx == 1:\n                    continue\n" + _OLD_BUD2)
_OLD_EAR = "            e = ear(sx)\n"
assert _src.count(_OLD_EAR) == 1
_src = _src.replace(_OLD_EAR, "            if p.get(\"one_bud\") and sx == 1:\n                continue\n" + _OLD_EAR)
# tour 9 (Jade : moins de cigarettes à l'écran) : B tient une canette (prop « canette »), plus de clope
_OLD_CIGDRAW = "        else:\n            _cig(c, (h[0] - 2, h[1] - 6), (h[0] + 52, h[1] - 22), t, leaf=(pr == \"roulee\"))\n"
assert _src.count(_OLD_CIGDRAW) == 1
_src = _src.replace(_OLD_CIGDRAW, "        elif pr == \"canette\":\n            canette(c, h)\n" + _OLD_CIGDRAW)
_OLD_PRCOND = "    elif pr in (\"vape\", \"clope\", \"roulee\") and 1 in hands and hands[1][1] > -455:"
assert _src.count(_OLD_PRCOND) == 1
_src = _src.replace(_OLD_PRCOND, "    elif pr in (\"vape\", \"clope\", \"roulee\", \"canette\") and 1 in hands and hands[1][1] > -455:")
# tour 11 (Nora G2) : matelassage de la doudoune sans « bandes réfléchissantes » grises (reflets très atténués)
_OLD_MATEL = "c.set_source_rgba(*hi, 0.35); c.set_line_width(6); c.stroke()"
assert _src.count(_OLD_MATEL) == 1
_src = _src.replace(_OLD_MATEL, "c.set_source_rgba(*hi, 0.09); c.set_line_width(4); c.stroke()")
# tour 12 (Nora G1) : « bras_g_local » = le bras gauche n'est pas dessiné par person (il était soudé au buste et faisait un
# coin rigide sous l'épaule) : seated_balcon le dessine seul, coude rond, poignet resserré
_OLD_UPPER = "        upper = (SH[sx], el, sw[0], sw[1])\n"
assert _src.count(_OLD_UPPER) == 1
_src = _src.replace(_OLD_UPPER, "        if sx == -1 and p.get(\"bras_g_local\"):\n            continue\n" + _OLD_UPPER)
# tour 16 (Nora G1/G5) : « poignets » = la manche s'arrête avant la main (bord-côte), un poignet nu la relie à la main
_OLD_FORE = "        fore = (el, hd, sw[1], sw[2])\n"
assert _src.count(_OLD_FORE) == 1
_src = _src.replace(_OLD_FORE, "        fore = (el, hd, sw[1], sw[2])\n"
    "        if p.get(\"poignets\") and mode in (\"fixe\", \"tient\"):\n"
    "            _f = p.get(\"manche_f\") or (0.45 if mode == \"fixe\" else 0.32); _m = (el[0] + (hd[0] - el[0]) * _f, el[1] + (hd[1] - el[1]) * _f)\n"
    "            fore = (el, _m, sw[1], sw[2] - 6); _WR[sx] = (el, _m, hd)\n")
_OLD_INIT = "    front_fore, hands, outer_segs, uppers = [], {}, [], []\n"
assert _src.count(_OLD_INIT) == 1
_src = _src.replace(_OLD_INIT, _OLD_INIT + "    _WR = {}\n")
_OLD_DH = "        draw_hand(c, hd[0], hd[1], skin, sx)\n        hands[sx] = hd\n"
assert _src.count(_OLD_DH) == 1
_src = _src.replace(_OLD_DH, "        if sx in _WR:\n            wrist_balcon(c, _WR[sx], skin, sleeve, q[\"prop\"] if sx == 1 else None)\n"
    "        if not (sx == 1 and q[\"prop\"] in (\"clope\", \"roulee\") and p.get(\"poignets\")):\n"
    "            draw_hand(c, hd[0], hd[1], skin, sx)\n        hands[sx] = hd\n")
# 9 déc. (Noë : mains tordues, tél et clopes mal tenus) : toutes les mains des persos passent par mains.py.
# On garde le coude de chaque bras (_EL) pour orienter la main dans le prolongement de l'avant-bras.
_src = _src.replace("    _WR = {}\n", "    _WR = {}; _EL = {}\n", 1)
_OLD_FORE2 = "        fore = (el, hd, sw[1], sw[2])\n"
assert _src.count(_OLD_FORE2) == 1
_src = _src.replace(_OLD_FORE2, "        fore = (el, hd, sw[1], sw[2]); _EL[sx] = el\n")
_OLD_DH2 = "            draw_hand(c, hd[0], hd[1], skin, sx)\n        hands[sx] = hd\n"
assert _src.count(_OLD_DH2) == 1
_src = _src.replace(_OLD_DH2, "            hand_balcon(c, p, q, sx, mode, _EL.get(sx), hd, skin)\n        hands[sx] = hd\n")
# clope (A) et canette (B) : main + objet dessinés ensemble par mains.py (plus de poing d'où sort l'objet)
_OLD_PRCOND2 = "    elif pr in (\"vape\", \"clope\", \"roulee\", \"canette\") and 1 in hands and hands[1][1] > -455:"
assert _src.count(_OLD_PRCOND2) == 1
_src = _src.replace(_OLD_PRCOND2, "    elif pr in (\"clope\", \"canette\") and 1 in hands and hands[1][1] > -455:\n"
                    "        prop_hand_balcon(c, p, pr, hands[1], _EL.get(1), _WR.get(1), skin, t)\n" + _OLD_PRCOND2)
# téléphone du héros (plan moyen) : main_tel_dos (paume derrière, doigts sur la coque), le fil arrive sur la prise du tél
_OLD_WIRE = "ph_[0] + 30, ph_[1] - 90, ph_[0] + 4, ph_[1] - 40)"
assert _src.count(_OLD_WIRE) == 1
_src = _src.replace(_OLD_WIRE, "*_jack_balcon(ph_, _EL.get(-1)))")
_i0 = _src.index("        c.save(); c.translate(ph_[0], ph_[1] - 14); c.rotate(-0.25)\n")
_i1 = _src.index("    if ball and not ball[2]:\n", _i0)
_src = _src[:_i0] + "        tel_hand_balcon(c, ph_, _EL.get(-1), skin)\n" + _src[_i1:]
_ns = dict(vars(_PS))
exec(compile(_src, _PS.__file__ + " (copie balcon)", "exec"), _ns)


def draw_hand_balcon(c, x, y, skin, sx=1, r=24, grip=True):
    """Tour 7 (Nora, gênant mains) : main qui SAISIT : dos de la main + 4 phalanges repliées en rangée (on lit un poing
    refermé sur l'objet ou la barre) + pouce couché par-dessus, au lieu de l'ovale à deux traits."""
    piece(c, lambda: (c.move_to(x - r * 0.85, y - r * 0.55), c.curve_to(x - r * 0.7, y - r * 1.05, x + r * 0.7, y - r * 1.05, x + r * 0.85, y - r * 0.55),
                      c.line_to(x + r * 0.9, y + r * 0.35), c.line_to(x - r * 0.9, y + r * 0.35), c.close_path()), skin, lw=3, shadow=False)
    for k in range(4):                                          # phalanges repliées
        fx = x - r * 0.66 + k * r * 0.44
        piece(c, lambda fx=fx: ell(c, fx, y + r * 0.42, r * 0.25, r * 0.3), lit(skin, 0.92 - 0.03 * k), lw=2.2, shadow=False)
    # tour 11 (Nora G8) : vrai pouce qui remonte sur le côté de l'objet tenu (verre, téléphone), plus clair, bien détouré
    if not grip:                                                # main simplement posée (cuisse) : pouce couché
        piece(c, lambda: ell(c, x - sx * r * 0.5, y - r * 0.05, r * 0.42, r * 0.2, sx * 0.35), lit(skin, 1.06), lw=2.2, shadow=False)
        return
    # tour 12 (Nora G4) : le pouce part du côté de la main et passe en DIAGONALE devant l'objet (il le contourne), gros et clair
    # tour 13 (Nora G3) : pouce plus gros, en DEUX phalanges : la 1re monte sur le côté, la 2e se couche en travers de l'objet
    c.save(); c.translate(x - sx * r * 0.9, y + r * 0.05); c.rotate(sx * 0.55)
    piece(c, lambda: rrect(c, -r * 0.42, -r * 1.15, r * 0.84, r * 1.35, r * 0.42), lit(skin, 1.12), lw=3, shadow=False)   # tour 15 (Nora G3) : plus gros
    c.translate(0, -r * 0.78); c.rotate(sx * 0.5)
    piece(c, lambda: rrect(c, -r * 0.37, -r * 1.05, r * 0.74, r * 1.3, r * 0.37), lit(skin, 1.2), lw=3, shadow=False)
    piece(c, lambda: ell(c, 0, -r * 0.68, r * 0.22, r * 0.28), lit(skin, 1.5, 0.08), lw=1.4, shadow=False)         # ongle
    c.move_to(-r * 0.3, r * 0.08); c.line_to(r * 0.3, r * 0.06); c.set_source_rgba(*lit(skin, 0.6), 0.7); c.set_line_width(2); c.stroke()   # pli
    c.restore()
    c.move_to(x - r * 0.55, y - r * 0.55); c.curve_to(x - r * 0.2, y - r * 0.68, x + r * 0.2, y - r * 0.68, x + r * 0.55, y - r * 0.55)
    c.set_source_rgba(*lit(skin, 0.55), 0.6); c.set_line_width(2); c.stroke()                # jointures


def sneaker_balcon(c, x, y, sx, col):
    """Tour 7 (Nora) : basket sans le trait latéral « virgule » : empeigne, semelle, 3 lacets sur le dessus."""
    piece(c, lambda: (c.move_to(x - sx * 30, y - 22), c.curve_to(x - sx * 10, y - 34, x + sx * 30, y - 26, x + sx * 46, y - 6), c.line_to(x + sx * 46, y + 8), c.line_to(x - sx * 40, y + 8), c.curve_to(x - sx * 44, y - 4, x - sx * 40, y - 18, x - sx * 30, y - 22), c.close_path()), col, lw=3, shadow=False)
    c.rectangle(min(x - sx * 40, x + sx * 46), y + 1, 86, 8); c.set_source_rgb(0.96, 0.96, 0.95) if sum(col) < 1.5 else c.set_source_rgb(0.82, 0.82, 0.84); c.fill()
    acc = (0.95, 0.95, 0.95) if sum(col) < 1.5 else (0.3, 0.3, 0.34)
    for k in range(3):
        lx = x - sx * 14 + sx * k * 11
        c.move_to(lx - 6, y - 27 + k * 2.5); c.line_to(lx + 6, y - 23 + k * 2.5)
    c.set_source_rgba(*acc, 0.85); c.set_line_width(3); c.stroke()


def pinch_hand(c, x, y, skin):
    """Main qui tient une clope entre index et majeur (la cigarette part de (x-2, y-6) vers le haut à droite)."""
    c.save(); c.translate(x - 2, y - 6); c.rotate(math.atan2(-16, 54))
    piece(c, lambda: ell(c, -18, 10, 21, 19), skin, lw=3, shadow=False)                               # paume / dos de la main
    for (fx, fy) in ((-10, 27), (-24, 26)):                                                           # annulaire, auriculaire repliés
        piece(c, lambda fx=fx, fy=fy: ell(c, fx, fy, 8, 7), lit(skin, 0.9), lw=2, shadow=False)
    piece(c, lambda: rrect(c, -8, 4, 40, 12, 6), lit(skin, 0.94), lw=2.2, shadow=False)              # majeur, sous la clope
    piece(c, lambda: rrect(c, -8, -16, 42, 12, 6), lit(skin, 1.04), lw=2.2, shadow=False)            # index, au-dessus
    piece(c, lambda: ell(c, -24, -8, 13, 7, -0.6), lit(skin, 1.06), lw=2.2, shadow=False)            # pouce
    c.restore()


def wrist_balcon(c, wr, skin, sleeve, prop):
    """Tour 16 (Nora G1/G5) : bord-côte au bout de la manche raccourcie, puis poignet nu jusqu'à la main.
    10 déc., tour 2 (Nora : « tube/prothèse à bout net », « disque ») : le poignet nu part de l'INTÉRIEUR de la manche et
    s'évase vers la main (qui le recouvre) ; le bord-côte est une bande à bouts plats (plus de disque au bout de la manche)."""
    el, m, hd = wr
    dx, dy = hd[0] - el[0], hd[1] - el[1]; L = math.hypot(dx, dy) or 1; ux, uy = dx / L, dy / L
    end = (hd[0] - ux * 2, hd[1] - uy * 2)                     # la main (mains.py) part de hd - 6 : elle recouvre le bout
    a = (m[0] - ux * 14, m[1] - uy * 14)
    s0 = (m[0] - ux * 2, m[1] - uy * 2)                        # départ caché sous le bord-côte (le bout rond n'en dépasse pas)
    chain(c, [(s0, end, 24, 30)], lit(skin, 0.92))                                         # poignet nu (s'évase vers la main)
    nx, ny = -uy, ux
    def cuff():
        w0, w1 = 22, 21
        c.move_to(a[0] + nx * w0, a[1] + ny * w0); c.line_to(m[0] + nx * w1, m[1] + ny * w1)
        c.line_to(m[0] - nx * w1, m[1] - ny * w1); c.line_to(a[0] - nx * w0, a[1] - ny * w0); c.close_path()
    cuff(); c.set_source_rgb(*INK); c.set_line_width(5); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgb(*lit(sleeve, 1.25)); c.fill()
    for k in (-1, 0, 1):
        c.move_to(a[0] + ux * (7 + 3 * k) - uy * 19, a[1] + uy * (7 + 3 * k) + ux * 19); c.line_to(a[0] + ux * (7 + 3 * k) + uy * 19, a[1] + uy * (7 + 3 * k) - ux * 19)
    c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(1.6); c.stroke()


def canette(c, h):
    """Canette sans marque tenue dans la main (h = centre de la main) : corps mat, couvercle en ellipse, reflet."""
    x, y = h[0] + 2, h[1] - 20
    piece(c, lambda: rrect(c, x - 19, y - 34, 38, 70, 7), (0.36, 0.42, 0.5), lw=2.6, shadow=False)
    c.rectangle(x - 19, y - 8, 38, 16); c.set_source_rgba(0.85, 0.5, 0.25, 0.8); c.fill()                # bandeau uni
    piece(c, lambda: ell(c, x, y - 34, 19, 5), (0.78, 0.8, 0.84), lw=2, shadow=False)                     # couvercle
    c.rectangle(x - 12, y - 28, 5, 58); c.set_source_rgba(1, 1, 1, 0.25); c.fill()                         # reflet


# ------------------------------------------------------------------ mains (9 déc., retour de Noë)
# Toutes les mains passent par mains.py (repère : origine = poignet, +x = vers les doigts, size = poignet -> bout du majeur).
# La main part du bout de la manche (ou du poignet nu), dans le prolongement de l'avant-bras.
HAND = 96                     # longueur de la main en unités perso (tête R = 64 : main ~ visage)
TEL = 100                     # main qui tient le tél (plan moyen) : tél ~ 36 x 76 % de la main


def _dir(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
    return dx / L, dy / L


def _horiz(ang, lim):
    """Angle ramené à ±lim de l'horizontale : la main qui serre un objet vertical (canette, tél) le garde à peu près droit."""
    a = math.atan2(math.sin(ang), math.cos(ang))
    if math.cos(a) >= 0:
        return max(-lim, min(lim, a))
    d = a - math.pi if a > 0 else a + math.pi
    return math.pi + max(-lim, min(lim, d))


def _fumee(c, b, t):
    """Braise + filet de fumée de la clope (le même que persos._cig, repris tel quel à partir de la braise)."""
    glow(c, b[0], b[1], 18, (1, 0.45, 0.1), 0.8)
    c.move_to(*b)
    for k in range(1, 16):
        c.line_to(b[0] + 10 * math.sin(t * 2.2 + k * 0.55) * (k / 15) ** 0.8, b[1] - k * 13)
    c.set_source_rgba(0.9, 0.9, 0.95, 0.35); c.set_line_width(4); c.stroke()


def hand_balcon(c, p, q, sx, mode, el, hd, skin):
    """Main d'un perso debout, appelée par la copie de person() à la place de draw_hand. Les mains qui tiennent quelque chose
    (tél du héros, clope de A, canette de B, écouteur de B au plan M) sont dessinées avec leur objet, ailleurs."""
    pr = q.get("prop")
    if sx == 1 and pr in ("clope", "roulee", "canette"):
        return
    if sx == -1 and p.get("phone_hand"):
        return
    if p["role"] == "balcon" and sx == -1 and mode == "tient":         # plan M : B tient l'écouteur (shared_wire)
        return
    if el is None:
        el = (hd[0], hd[1] - 60)
    ux, uy = _dir(el, hd)
    if mode == "pend":                                                 # bras le long du corps : main détendue, pouce vers l'avant
        a_ = max(math.pi / 2 - 0.3, min(math.pi / 2 + 0.3, math.atan2(uy, ux)))   # 10 déc. : dans l'axe de l'avant-bras
        MN.main_relax(c, (hd[0] - ux * 22, hd[1] - uy * 22), a_, HAND, skin, mirror=(sx > 0), curl=0.3)
    elif mode == "fixe" and p["role"] == "listener":                   # héros : main POSÉE à plat sur la main courante
        # 10 déc. : main_posee (vue côté pouce) : dessous de la main sur le haut de la barre, dans l'axe de l'avant-bras
        # couché sur la barre, bouts des doigts qui retombent par-dessus l'arête, pouce contre la face avant de la barre
        # 10 déc., tour 2 (Nora : « moignon en crochet ») : prise simple vue de dos (main_poing) : le dos de la main passe
        # par-dessus la barre, les quatre doigts s'enroulent DEVANT la main courante (axe de la barre = axe y local)
        bar_y = RAIL_TOP_REL + 1                                       # milieu de la main courante (repère du perso)
        a_ = math.pi / 2 - 0.22                                        # main qui plonge vers la barre, un peu vers l'avant
        k_ = 58 * HAND / 100
        w_ = (hd[0] + 6 - k_ * math.cos(a_), bar_y - k_ * math.sin(a_))
        MN.main_poing(c, w_, a_, HAND, skin, mirror=False, objet=None, ow=24)
    else:
        ang = math.atan2(uy, ux)
        MN.main_relax(c, (hd[0] - ux * 14, hd[1] - uy * 14), ang, HAND, skin, mirror=(math.cos(ang) < 0), curl=0.35)


def _canette_locale(c):
    """Canette sans marque dans le repère de main_poing (axe = y local, haut = -y, centrée sur x = 58)."""
    x0 = 58 - 19
    piece(c, lambda: rrect(c, x0, -50, 38, 76, 7), (0.36, 0.42, 0.5), lw=2.6, shadow=False)
    c.rectangle(x0, -36, 38, 13); c.set_source_rgba(0.85, 0.5, 0.25, 0.8); c.fill()                  # bandeau uni
    piece(c, lambda: ell(c, 58, -50, 19, 5), (0.78, 0.8, 0.84), lw=2, shadow=False)                 # couvercle
    c.rectangle(x0 + 7, -44, 5, 62); c.set_source_rgba(1, 1, 1, 0.25); c.fill()                     # reflet


def prop_hand_balcon(c, p, pr, hd, el, wr, skin, t):
    """Main + objet : canette serrée (B, doigts enroulés devant), clope entre index et majeur près du filtre (A)."""
    ux, uy = _dir(el, hd) if el else (1.0, 0.0)
    w0 = (hd[0] - ux * 6, hd[1] - uy * 6)                              # bout du poignet nu (wrist_balcon)
    if pr == "canette":
        ang = _horiz(math.atan2(uy, ux), 0.12)
        MN.main_poing(c, w0, ang, HAND, skin, math.cos(ang) < 0, objet=_canette_locale, ow=38)
    else:                                                              # clope : la main continue l'avant-bras, dos de la main
        # 10 déc., tour 2 (Nora : doigts en colonne) : main vue de DOS, index + majeur en V, clope dans le creux du V,
        # braise vers l'extérieur
        b = MN.main_clope_dos(c, w0, math.atan2(uy, ux), HAND, skin, mirror=(hd[0] < 0))
        _fumee(c, b, t)


def _tel_frame(ph_, el):
    ux, uy = _dir(el, ph_) if el else (1.0, 0.0)
    ang = _horiz(math.atan2(uy, ux), 0.3)
    return (ph_[0] - ux * 10, ph_[1] - uy * 10), ang, math.cos(ang) < 0


def tel_hand_balcon(c, ph_, el, skin):
    """Héros, plans moyens : tél vu de dos (écran vers lui), paume derrière, doigts enroulés sur la coque."""
    w0, ang, mir = _tel_frame(ph_, el)
    MN.main_tel_dos(c, w0, ang, TEL, skin, mir, lueur=False)


def _jack_balcon(ph_, el):
    """Point d'arrivée du fil des écouteurs : la prise, sur la tranche du haut du tél (+ point de contrôle de la courbe)."""
    w0, ang, mir = _tel_frame(ph_, el)
    jx, jy = MN._to_world(w0, ang, TEL, mir, (66, -57))
    return (jx + 26, jy - 50, jx, jy)


def main_pince_balcon(c, wrist, ang, size, skin, mirror=False, ink=MN.INK):
    """Conservée pour mémoire (9 déc.) : remplacée le 10 déc. par mains.main_pince (tige de l'écouteur visible entre les doigts)."""
    return MN.main_pince(c, wrist, ang, size, skin, mirror, ink=ink)[0]


_ns["hand_balcon"] = hand_balcon
_ns["prop_hand_balcon"] = prop_hand_balcon
_ns["tel_hand_balcon"] = tel_hand_balcon
_ns["_jack_balcon"] = _jack_balcon
_ns["canette"] = canette
_ns["wrist_balcon"] = wrist_balcon
_ns["pinch_hand"] = pinch_hand
_ns["draw_hand"] = lambda c, x, y, skin, sx=1, r=24, **kw: draw_hand_balcon(c, x, y, skin, sx, r * 1.14, **kw)   # tour 16 (Nora G5) : mains un peu plus grandes
_ns["sneaker"] = sneaker_balcon
_FD0 = _ns["face_details"]
# tour 15 (Jade : réaction visible) : « grands_yeux » = paupières relevées (le rôle listener a des paupières lourdes) pour le plan Y
def _soft_beard(c, p, hx, hy, R):
    """Tour 16 (Nora G3) : barbe courte DÉGRADÉE qui suit la mâchoire (plus de bande à bord net en travers des joues) :
    plus dense le long du contour du bas du visage, elle s'efface vers les joues et laisse la peau claire autour de la bouche."""
    tu = p.get("turn", 0.0); fx = hx + tu * R * 0.34
    c.save(); _ns["head_path"](c, hx, hy, R); c.clip()
    c.push_group()
    g = cairo.RadialGradient(fx, hy - R * 0.05, R * 0.55, fx, hy - R * 0.05, R * 1.08)
    g.add_color_stop_rgba(0, *p["hc"], 0.0); g.add_color_stop_rgba(0.5, *p["hc"], 0.5); g.add_color_stop_rgba(1, *p["hc"], 0.86)
    c.set_source(g); c.paint()
    c.set_operator(cairo.OPERATOR_DEST_IN)                     # fondu vertical : rien au-dessus des pommettes
    m = cairo.LinearGradient(0, hy + R * 0.12, 0, hy + R * 0.5); m.add_color_stop_rgba(0, 0, 0, 0, 0); m.add_color_stop_rgba(1, 0, 0, 0, 1)
    c.set_source(m); c.paint()
    c.pop_group_to_source(); c.paint()
    c.restore()


def _fd16(c, p, hx, hy, R, *a):
    if p.get("barbe_douce"):
        _soft_beard(c, p, hx, hy, R)
    return _FD0(c, dict(p, role="surpris") if p.get("grands_yeux") else p, hx, hy, R, *a)


_ns["face_details"] = _fd16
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
HERO = mk("listener", 585, FLOOR, 1.0, "foncee", "sweat", 2, 0, "blanc", "boucles", "noir", beard=None, barbe_douce=True, armrest=True, phone_hand=True, seed=2.3, sans_capuche=True)
POTE_A = mk("listen2", 160, FLOOR, 0.92, "ebene", "doudoune", 0, 3, "rouge", "buzz", "noir", hat="bonnet", hatcol="noir", seed=5.8, bras_g_local=True, poignets=True, manche_f=0.7)   # 10 déc. : manche_f = poignet nu court (clope) ; tour 10 : tout en noir (bonnet rouge non validé par Noë)
# tour 16 (Jade, lisibilité) : B = casquette à l'envers ORANGE assortie à ses baskets (couvre-chef coloré autorisé), A = bonnet noir + baskets rouges
POTE_B = mk("balcon", 978, FLOOR, 0.93, "metisse", "coupevent", 4, 2, "orange", "taper", "brun", hat="casquette_dos", hatcol="orange", seed=0.705, sans_bandes=True, sans_capuche=True, poche_veste=True, poignets=True)


# tour 9 (Nora, bloquant 1) : A n'est plus de face sur une chaise (il se lisait debout devant elle) mais de TROIS QUARTS,
# tourné vers le héros, sur un TABOURET de bistrot rond (sans dossier). Repères : posture_assise_profil.md (métro).
STOOL_H = 140                 # hauteur de l'assise (~48 cm), en unités perso
STOOL_R = 66                  # rayon de l'assise ronde (~23 cm)
PK = 0.25                     # écrasement de la profondeur (vue plongeante légère, comme l'assise de la chaise d'avant)
A_FACE = math.radians(24)     # A regarde vers la droite (le héros), un peu vers nous
STOOL_DX = 24                 # tour 15 : décalage du tabouret vers la droite (sous le bassin recalé)
A_DEPTH = 36                  # le tabouret est un peu devant la rambarde (son centre au sol est 36 px plus bas que FLOOR)
A_HIPY = -24                  # hanches 24 u au-dessus de l'assise (bassin posé, fesses dessous)
A_TX, A_TY = 38, 12            # tour 11 (Nora G3) : buste recalé à droite et posé plus bas : le bas du blouson touche l'assise
A_THIGH = 132                 # hanche -> genou (~ tibia)
A_LAP_ARM = ((-122, -346), (8, -298))   # tour 11 (Nora G1) : coude un peu dehors    # bras proche (main droite) : coude le long du flanc, main posée sur le haut de la cuisse


def _proj(X, Z, hgt=0.0):
    """Point du sol du tabouret (X à droite, Z vers nous) + hauteur au-dessus de l'assise -> repère local (origine = centre de l'assise)."""
    return X, Z * PK - hgt


def stool_balcon(c, part):
    """Tabouret de bistrot : assise ronde vue d'un peu au-dessus, 4 pieds en métal écartés. part = 'back' (2 pieds du fond)
    ou 'front' (assise + 2 pieds avant). Repère : origine = centre du dessus de l'assise, sol sous le centre à y = STOOL_H."""
    col = (0.1, 0.1, 0.14)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    def rod(x0, y0, x1, y1, w=11, k=1.5):
        c.move_to(x0, y0); c.line_to(x1, y1); c.set_source_rgb(*INK); c.set_line_width(w); c.stroke_preserve()
        c.set_source_rgb(*lit(col, k)); c.set_line_width(w * 0.5); c.stroke()
    legs = [(math.radians(a_), ) for a_ in (45, 135, 225, 315)]
    for (a_,) in legs:
        zt, zb = 0.7 * STOOL_R * math.sin(a_), 1.25 * STOOL_R * math.sin(a_)
        if (part == "back") != (zb < 0):
            continue
        xt, yt = _proj(0.7 * STOOL_R * math.cos(a_), zt)
        xb, yb = _proj(1.25 * STOOL_R * math.cos(a_), zb)
        rod(xt, yt + 16, xb, yb + STOOL_H, 11, 1.2 if zb < 0 else 1.5)
    if part == "back":
        # tour 11 (Nora G6) : l'ombre au sol est dessinée AVANT le contre-jour (cast_shadows) : sinon son bord flou prenait le liseré chaud
        # barreau (repose-pied) du fond
        c.save(); c.translate(0, STOOL_H * 0.62); c.scale(1, PK); c.arc(0, 0, STOOL_R * 1.05, math.pi, 2 * math.pi); c.restore()
        c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
        return
    c.save(); c.translate(0, STOOL_H * 0.62); c.scale(1, PK); c.arc(0, 0, STOOL_R * 1.05, 0, math.pi); c.restore()
    c.set_source_rgb(*INK); c.set_line_width(8); c.stroke_preserve(); c.set_source_rgb(*lit(col, 1.6)); c.set_line_width(3.5); c.stroke()
    ry = STOOL_R * PK
    piece(c, lambda: (c.move_to(-STOOL_R, 0), c.curve_to(-STOOL_R, ry * 1.35, STOOL_R, ry * 1.35, STOOL_R, 0), c.line_to(STOOL_R, 14),
                      c.curve_to(STOOL_R, 14 + ry * 1.35, -STOOL_R, 14 + ry * 1.35, -STOOL_R, 14), c.close_path()), lit(col, 0.9), lw=2.6, shadow=False)  # tranche
    piece(c, lambda: ell(c, 0, 0, STOOL_R, ry), lit(col, 1.3), lw=2.6, shadow=False)                                                 # dessus


def _leg3q(c, hip, knee, sole_y, w_hip, w_knee, w_ank, col, shoes, near):
    """Une jambe assise de trois quarts : cuisse posée (quasi horizontale) -> genou arrondi -> tibia VERTICAL -> pied à plat.
    Tour 10 (Nora 9, B1) : tibia nettement plus fin que la cuisse (~70 % au genou) et CONIQUE jusqu'à la cheville.
    Tour 10 (Nora 9, B2) : le tibia descend DANS la basket (cheville fine, revers de pantalon), talon sous l'axe de la cheville.
    Un seul contour (pas de couture au genou) ; le bout côté hanche est arrondi (fesse), plus de bord vertical net."""
    ang = math.atan2(knee[1] - hip[1], knee[0] - hip[0])
    ux, uy = math.cos(ang), math.sin(ang)
    nx, ny = -uy, ux                                           # normale (vers le dessous de la cuisse)
    rk = w_knee / 2
    wt = 0.62 * w_knee                                         # largeur du tibia sous le genou (~65 % de la cuisse, galbe compris)
    ax = knee[0] + rk * 0.45                                   # axe vertical du tibia (sous l'avant du genou)
    ank_y = sole_y - 34
    top_y = knee[1] + rk                                       # dessous du genou
    def path():
        c.new_sub_path()
        c.move_to(hip[0] - nx * w_hip / 2, hip[1] - ny * w_hip / 2)                          # dessus de la cuisse
        c.line_to(knee[0] - nx * rk, knee[1] - ny * rk)
        c.curve_to(knee[0] + rk * 0.9, knee[1] - rk * 1.0, knee[0] + rk * 1.25, knee[1] - rk * 0.1, ax + wt / 2 + 3, top_y + 6)   # rotule arrondie
        c.curve_to(ax + wt / 2, top_y + 60, ax + w_ank / 2 + 2, ank_y - 50, ax + w_ank / 2, ank_y)              # devant du tibia, qui s'affine
        c.line_to(ax + w_ank / 2, ank_y + 26)                                                # entre dans la basket
        c.line_to(ax - w_ank / 2, ank_y + 26)
        c.line_to(ax - w_ank / 2, ank_y)
        c.curve_to(ax - w_ank / 2 - 2, ank_y - 60, ax - wt / 2 - 8, top_y + 70, ax - wt / 2 - 6, top_y + 30)    # mollet (léger galbe en haut)
        c.curve_to(ax - wt / 2 - 5, top_y + 8, ax - wt / 2 - 10, knee[1] + rk * 0.85, knee[0] - rk * 0.7, knee[1] + rk * 0.9)   # creux sous le genou
        c.line_to(hip[0] + nx * w_hip / 2, hip[1] + ny * w_hip / 2)                          # dessous de la cuisse (sur l'assise)
        c.curve_to(hip[0] + nx * w_hip / 2 - ux * w_hip * 0.6, hip[1] + ny * w_hip / 2 - uy * w_hip * 0.6,
                   hip[0] - nx * w_hip / 2 - ux * w_hip * 0.6, hip[1] - ny * w_hip / 2 - uy * w_hip * 0.6,
                   hip[0] - nx * w_hip / 2, hip[1] - ny * w_hip / 2)                          # bout arrondi (fesse)
        c.close_path()
    piece(c, path, col, lw=3.2, shadow=False)
    if near:                                                   # tour 11 (Nora G4) : liseré froid sur le devant du tibia proche
        c.move_to(ax + wt / 2 + 1, top_y + 10); c.curve_to(ax + wt / 2 - 2, top_y + 60, ax + w_ank / 2, ank_y - 50, ax + w_ank / 2 - 2, ank_y)
        c.set_source_rgba(0.6, 0.68, 0.95, 0.55); c.set_line_width(3.5); c.stroke()
    c.save(); path(); c.clip()
    g = cairo.LinearGradient(0, hip[1] - 30, 0, top_y + 60)                                 # dessus de cuisse un peu éclairé, tibia plus sombre
    g.add_color_stop_rgba(0, 0.7, 0.8, 1, 0.07 if near else 0.02); g.add_color_stop_rgba(0.5, 0.7, 0.8, 1, 0.02); g.add_color_stop_rgba(1, 0, 0, 0, 0.3)
    c.set_source(g); c.paint()
    c.move_to(knee[0] - rk * 0.5, knee[1] + rk * 0.95); c.curve_to(knee[0], knee[1] + rk * 1.3, ax, top_y + 6, ax + wt * 0.3, top_y + 2)
    c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(3); c.stroke()                       # pli derrière le genou
    c.restore()
    # revers du pantalon, posé sur le cou-de-pied
    piece(c, lambda: rrect(c, ax - w_ank / 2 - 3, ank_y - 6, w_ank + 6, 16, 4), lit(col, 1.15), lw=2.4, shadow=False)
    sneaker_balcon(c, ax + 24, ank_y + 34, 1, lit(shoes, 1.0 if near else 0.78))          # talon sous la cheville, pied à plat
    return (ax, ank_y)


def seated_balcon(c, p, t):
    """Pote assis de trois quarts (tour 9). Repère : origine = centre du dessus de l'assise du tabouret, échelle perso."""
    pants = (0.05, 0.058, 0.085)                                # tour 11 (Nora G2) : noir-bleu froid, plus brun
    ca, sa = math.cos(A_FACE), math.sin(A_FACE)
    hw = 34                                                     # demi-écart des hanches
    legs = {}
    for side, sgn in (("near", -1), ("far", 1)):                # hanche droite (proche, vers nous) / gauche (au fond)
        hX, hZ = sgn * sa * hw, -sgn * ca * hw * 1.0
        kX, kZ = hX + A_THIGH * ca, hZ + A_THIGH * sa
        hip = _proj(hX, hZ, -A_HIPY)
        knee = _proj(kX, kZ, 28)                                 # genou : haut de la cuisse posée (épaisseur ~ 56)
        sole = STOOL_H + kZ * PK + 6
        legs[side] = (hip, knee, sole)
    c.save(); c.translate(STOOL_DX, 0)                          # tour 15 (Nora G5) : tabouret sous le bassin, son bord gauche ne dépasse plus du blouson
    stool_balcon(c, "back")
    stool_balcon(c, "front")
    c.restore()
    # fesses / bassin posés sur l'assise (débordent un peu en arrière de la hanche), ombre de contact
    c.save(); c.translate(STOOL_DX, 0); ell(c, 0, 7, STOOL_R + 2, STOOL_R * PK + 9); c.clip()                 # tour 11 (Nora G6) : ombre de contact limitée à l'assise
    c.translate(-6, 4); c.scale(1, 0.3); glow(c, 0, 0, 92, (0, 0, 0), 0.4); c.restore()   # tour 15 (Nora) : moins sombre   # (elle débordait : tache beige floue à gauche)
    c.save(); c.translate(14, 0)                                # tour 15 : bassin recalé avec le tabouret (plus de bout qui dépasse à gauche)
    piece(c, lambda: (c.move_to(-58, -6), c.curve_to(-66, -40, -40, -62, 0, -60), c.curve_to(36, -58, 52, -40, 50, -10),
                      c.curve_to(30, 8, -30, 10, -58, -6), c.close_path()), lit(pants, 0.9), lw=3, shadow=False)
    c.restore()
    hip, knee, sole = legs["far"]
    _leg3q(c, hip, knee, sole, 68, 58, 28, lit(pants, 0.55), p["shoes"], False)        # jambe du fond, nettement plus sombre (tour 11, G4)
    # buste (de trois quarts, penché vers le héros)
    c.save(); c.translate(A_TX, 262 + A_HIPY + A_TY)
    _PS.person(c, dict(p, x=0, y=0, s=1.0, view="3/4"), t, 1.0, legs=False)
    c.restore()
    # tour 13 (Nora G2) : blouson FERMÉ sur l'assise : bord-côte (élastique) posé sur le siège, ombre de contact dessous
    c.save(); c.translate(STOOL_DX, 0); ell(c, 0, 7, STOOL_R + 6, STOOL_R * PK + 12); c.clip()
    c.translate(-4, 10); c.scale(1, 0.32); glow(c, 0, 0, 70, (0, 0, 0), 0.3); c.restore()
    def hem():
        c.move_to(-60, -32); c.curve_to(-40, -22, 0, -16, 40, -18)
        c.line_to(40, -2); c.curve_to(0, 0, -40, -4, -58, -12); c.curve_to(-64, -18, -64, -28, -60, -32); c.close_path()
    piece(c, hem, lit(p["fit"], 1.2), lw=3, shadow=False)
    c.save(); hem(); c.clip()
    for k_ in range(9):
        xk = -54 + k_ * 11
        c.move_to(xk, -40); c.line_to(xk + 1, 4)
    c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(2); c.stroke(); c.restore()
    hip, knee, sole = legs["near"]
    c.push_group()
    _leg3q(c, hip, knee, sole, 74, 62, 32, pants, p["shoes"], True)                    # jambe proche, par-dessus le bas de la doudoune
    c.set_operator(cairo.OPERATOR_ATOP)                                                # racine de la cuisse dans l'ombre de la doudoune
    g = cairo.LinearGradient(hip[0] - 20, 0, hip[0] + 70, 0); g.add_color_stop_rgba(0, 0, 0, 0, 0.35); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g); c.paint()
    c.pop_group_to_source(); c.paint()
    c.save(); c.translate(A_TX, 262 + A_HIPY + A_TY); c.scale(0.87, 1)
    # bras proche redessiné par-dessus la cuisse : main droite posée sur le haut de la cuisse
    q = pose_balcon(p, t)
    c.translate(0, -262 + q["bounce"]); c.rotate(q["lean"]); c.translate(0, 262 - q["bounce"] * 0.5)
    (el, hd) = A_LAP_ARM
    # tour 12 (Nora G1/G2) : bras entier dessiné ici (celui de person est masqué) : haut du bras, coude ROND (pas de coin),
    # avant-bras qui s'affine en poignet ; la main est POSÉE : ombre de contact et pli du pantalon sous les doigts
    wr = (hd[0] - 22, hd[1] - 2)                                # poignet
    # tour 13 (Nora G1) : bras le long d'une COURBE (Bézier passant par le coude) : coude arrondi, plus de coin ;
    # largeur qui diminue régulièrement jusqu'à un poignet resserré
    sh = (-104, -440); mid = ((sh[0] + wr[0]) / 2, (sh[1] + wr[1]) / 2)
    ctl = (2 * el[0] - mid[0], 2 * el[1] - mid[1])
    N_ = 8
    pts = [((1 - u_) ** 2 * sh[0] + 2 * u_ * (1 - u_) * ctl[0] + u_ ** 2 * wr[0],
            (1 - u_) ** 2 * sh[1] + 2 * u_ * (1 - u_) * ctl[1] + u_ ** 2 * wr[1]) for u_ in [k_ / N_ for k_ in range(N_ + 1)]]
    wd = [68 - (68 - 38) * (k_ / (N_ - 1)) ** 0.75 for k_ in range(N_)]                # tour 16 (Nora G6) : épaule gonflée, manche qui s'affine franchement
    chain(c, [(pts[k_], pts[k_ + 1], wd[k_], wd[k_ + 1]) for k_ in range(N_ - 2)], lit(p["fit"], 1.0))
    # 10 déc. (Nora, bloquant : avant-bras nu « en tube » posé sur la doudoune) : la manche descend jusqu'au poignet,
    # seul un court poignet nu dépasse avant la main ; liseré clair sur le dessus de la manche pour la détacher du buste.
    cf_ = (pts[N_ - 1][0] + (pts[N_][0] - pts[N_ - 1][0]) * 0.7, pts[N_ - 1][1] + (pts[N_][1] - pts[N_ - 1][1]) * 0.7)
    chain(c, [(cf_, pts[N_], 23, 22)], p["skin"])                                     # poignet nu, court
    chain(c, [(pts[N_ - 2], pts[N_ - 1], wd[N_ - 2], 36), (pts[N_ - 1], cf_, 36, 33)], lit(p["fit"], 1.2))   # bord-côte jusqu'au poignet
    c.move_to(*pts[1])
    for k_ in range(2, N_):
        c.line_to(pts[k_][0], pts[k_][1] - wd[min(k_, N_ - 1)] / 2 + 3)
    c.set_source_rgba(*lit(p["fit"], 1.9), 0.5); c.set_line_width(3); c.stroke()
    for k_ in (1, 3, 5):                                                               # tour 16 (Nora G6) : coutures du matelassage EN TRAVERS de la manche
        (x0_, y0_), (x1_, y1_) = pts[k_], pts[k_ + 1]
        dx_, dy_ = x1_ - x0_, y1_ - y0_; l_ = math.hypot(dx_, dy_) or 1; nx_, ny_ = -dy_ / l_, dx_ / l_
        hw_ = wd[k_] / 2 - 3; cx_, cy_ = x0_ + dx_ * 0.5, y0_ + dy_ * 0.5
        c.move_to(cx_ - nx_ * hw_, cy_ - ny_ * hw_); c.curve_to(cx_ - nx_ * hw_ * 0.3 + dx_ / l_ * 8, cy_ - ny_ * hw_ * 0.3 + dy_ / l_ * 8,
                                                          cx_ + nx_ * hw_ * 0.3 + dx_ / l_ * 8, cy_ + ny_ * hw_ * 0.3 + dy_ / l_ * 8, cx_ + nx_ * hw_, cy_ + ny_ * hw_)
        c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(3); c.stroke()
    c.move_to(el[0] + 20, el[1] - 30); c.curve_to(el[0] + 30, el[1] - 14, el[0] + 30, el[1] - 2, el[0] + 22, el[1] + 8)
    c.set_source_rgba(0, 0, 0, 0.55); c.set_line_width(4); c.stroke()                                         # pli intérieur du coude
    c.move_to(el[0] - 28, el[1] - 2); c.curve_to(el[0] - 24, el[1] + 24, el[0] - 6, el[1] + 32, el[0] + 16, el[1] + 28)
    c.set_source_rgba(*lit(p["fit"], 1.6), 0.45); c.set_line_width(3); c.stroke()                           # arrondi extérieur du coude
    cw_ = cf_
    c.move_to(cw_[0] - 4, cw_[1] - 20); c.curve_to(cw_[0] + 2, cw_[1] - 7, cw_[0] + 2, cw_[1] + 7, cw_[0] - 4, cw_[1] + 20)
    c.set_source_rgba(*lit(p["fit"], 1.5), 0.5); c.set_line_width(3); c.stroke()                            # bord de manche
    c.restore()
    c.save(); c.translate(A_TX, 262 + A_HIPY + A_TY); c.scale(0.87, 1)
    c.translate(0, -262 + q["bounce"]); c.rotate(q["lean"]); c.translate(0, 262 - q["bounce"] * 0.5)
    c.scale(1 / 0.87, 1)
    hx, hy = hd[0] * 0.87 + 4, hd[1] + 4
    c.save(); c.translate(hx + 4, hy + 30); c.scale(1, 0.32); glow(c, 0, 0, 46, (0, 0, 0), 0.5); c.restore()   # ombre de contact
    for k_ in (-1, 1):                                          # plis du pantalon sous la main
        c.move_to(hx + k_ * 30, hy + 26); c.curve_to(hx + k_ * 40, hy + 34, hx + k_ * 52, hy + 34, hx + k_ * 62, hy + 30)
    c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(3); c.stroke()
    # 9 déc. : main détendue de mains.py, posée à plat sur la cuisse, dans le prolongement du poignet nu
    (ax_, ay_), (bx_, by_) = pts[N_ - 1], pts[N_]
    a_ = math.atan2(by_ - ay_, (bx_ - ax_) * 0.87)
    MN.main_relax(c, (bx_ * 0.87 + 4, by_ + 4), a_ + 0.2, HAND, p["skin"], mirror=False, curl=0.3)
    c.restore()


def cast_shadows(c, t):
    """Ombres douces au sol, hors du contre-jour (tour 11)."""
    sA = POTE_A["s"]
    c.save(); c.translate(POTE_A["x"], FLOOR + A_DEPTH); c.scale(sA, sA); c.scale(1, PK); glow(c, 0, 0, 150, (0, 0, 0), 0.6); c.restore()


def draw_cast(c, t):
    # pote A assis sur une chaise de bistrot (dos à la rambarde)
    sA = POTE_A["s"]
    seat_y = FLOOR + A_DEPTH - STOOL_H * sA                   # tour 9 : tabouret (sans dossier), A de trois quarts
    c.save(); c.translate(POTE_A["x"], seat_y); c.scale(sA, sA)
    seated_balcon(c, dict(POTE_A, x=0, y=0, s=1.0), t)
    c.restore()
    if CUR[0] == "M":                                         # tour 8 (Jade) : écouteur partagé -> B s'est rapproché du héros
        b_ = dict(POTE_B, x=852)
        person(c, dict(HERO, one_bud=True), t, 1.0)
        person(c, b_, t, 1.0)
        shared_wire(c, t, b_)
        return
    for p in ((dict(HERO, grands_yeux=True) if CUR[0] == "Y" and CUR[1] > 0.12 else HERO), POTE_B):
        person(c, p, t, 1.0)


def shared_wire(c, t, b_):
    """Fil de l'écouteur droit du héros : du Y (sous son menton) jusqu'à l'oreille gauche de B."""
    ys = (HERO["x"] - 14, FLOOR - 420)
    qb = pose_balcon(b_, t)
    L = qb["lean"]; s_ = b_["s"]
    px, py = -64 * 0.98, -566 + 64 * 0.2 + 262                 # oreille gauche, repère du buste
    ex = b_["x"] + s_ * (px * math.cos(L) - py * math.sin(L))
    ey = FLOOR + s_ * (px * math.sin(L) + py * math.cos(L) - 262)
    # tour 9 (Jade : « montrer clairement le partage d'écouteur ») : fil plus épais et lumineux, B tient l'écouteur à son oreille
    # (doigts sur l'écouteur), deux petites notes sortent de l'écouteur
    px2, py2 = -96, -506 + 262                                   # main de B (cible du bras « tient » dans pose_balcon)
    hx_ = b_["x"] + s_ * (px2 * math.cos(L) - py2 * math.sin(L))
    hy_ = FLOOR + s_ * (px2 * math.sin(L) + py2 * math.cos(L) - 262)
    # 10 déc. (pince peu lisible) : mains.main_pince, un peu plus grande ; l'écouteur est DANS l'oreille (bout de la tige),
    # B en pince la tige blanche entre le bout du pouce et le bout de l'index (on la voit dépasser des deux côtés),
    # le fil sort du bas de la tige ; halo plus discret, dessiné SOUS la main pour ne plus noyer les doigts
    a_ = math.atan2(ey - hy_, ex - hx_)
    sz_ = HAND * s_ * 1.12
    off_ = MN._to_world((0, 0), a_, sz_, False, (108, -1))
    w_ = (ex - off_[0], ey - off_[1])
    st_ = MN._to_world(w_, a_, sz_, False, (88, -1))             # bas de la tige (dans la pince) : départ du fil
    c.move_to(*ys); c.curve_to(ys[0] + 60, ys[1] + 60, st_[0] - 70, st_[1] + 110, *st_)
    c.save(); c.set_operator(cairo.OPERATOR_ADD); c.set_source_rgba(0.75, 0.8, 1, 0.22); c.set_line_width(14); c.stroke_preserve(); c.restore()
    c.set_source_rgba(*INK, 0.85); c.set_line_width(7); c.stroke_preserve(); c.set_source_rgb(0.97, 0.97, 1); c.set_line_width(3.8); c.stroke()
    c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, ex, ey, 22, (0.8, 0.85, 1), 0.2); c.restore()

    def tige(c):                                                  # tige de l'écouteur (repère de la main), entre les doigts
        MN._capsule(c, [(86, -1), (104, -1)], 8, (0.97, 0.97, 1), MN.INK, MN._lw(sz_) * 0.7)
    MN.main_pince(c, w_, a_, sz_, b_["skin"], mirror=False, objet=tige)
    piece(c, lambda: ell(c, ex, ey, 9 * s_, 10 * s_), (0.98, 0.98, 1), lw=2.5, shadow=False)                 # tête de l'écouteur, dans l'oreille
    for k, (dx, dy, sc_) in enumerate(((-40, -60, 1.0), (-78, -100, 0.8))):                                # notes de musique
        nx, ny = ex + dx + 4 * math.sin(t * 3 + k), ey + dy - 6 * math.sin(t * 2 + k)
        c.save(); c.translate(nx, ny); c.scale(sc_, sc_)
        c.set_source_rgba(1, 1, 1, 0.9); c.save(); c.scale(1.25, 0.95); c.arc(0, 0, 8, 0, 2 * math.pi); c.restore(); c.fill()
        c.rectangle(7, -30, 3.5, 30); c.fill()
        c.move_to(10, -30); c.curve_to(20, -24, 22, -16, 17, -8); c.set_line_width(3); c.set_source_rgba(1, 1, 1, 0.9); c.stroke()
        c.restore()


def cast_lights(t):
    """Sources de lumière posées sur les persos (coordonnées du décor)."""
    b = fv(BASS, t)
    lamp = persp(PX_R, 700, 1.16)
    return [
        (HERO["x"], 2150, 1250, (1.0, 0.72, 0.44), 0.14),                                  # porte-fenêtre (appartement)
        (lamp[0] - 40, lamp[1] + 60, 420, (1.0, 0.76, 0.46), 0.13 + 0.02 * math.sin(t * 1.7)),   # applique murale -> B
        (SPK_X, SPK_Y - 60, 520, (0.62, 0.38, 1.0), 0.05 + 0.12 * b),                      # enceinte (basses)
        (POTE_A["x"] + 150 * POTE_A["s"], FLOOR + A_DEPTH - (STOOL_H + 160) * POTE_A["s"], 120, (1.0, 0.5, 0.2), 0.045),   # braise de A (tour 11 : plus discrète)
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
    a = min(1, max(0.0, (t - 1.25) / 0.4)) * min(1.0, max(0.0, (5.0 - t) / 0.6))   # tour 15 : après le « tu dors ? » seul (~1 s)   # tour 11 : seulement à l'ouverture (Jade : répété ; Nora : sous l'interface TikTok)
    if a <= 0:
        return
    c.save()
    c.select_font_face(K.FONT_TITLE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if sys.platform == "win32" else cairo.FONT_WEIGHT_NORMAL)
    fs = 40
    c.set_font_size(fs)
    line = f"{K.ARTISTE} – {K.MORCEAU}"
    if (K.ARTISTE, K.MORCEAU) == ("Artiste", "Titre"):       # tour 8 (Nora, Jade) : titre non renseigné -> on ne l'affiche pas
        c.set_font_size(54); sub = f"{K.VILLE.upper().replace(chr(95), chr(32))} · {K.HEURE}"     # tour 10 (Jade) : bandeau plus gros
        e2 = c.text_extents(sub); sx_, sy_ = (W - e2.x_advance) / 2, 318   # tour 13 (Nora) : en haut, sous la barre TikTok, au-dessus du téléphone (plus sur le poignet)
        c.set_source_rgba(0.04, 0.03, 0.08, 0.7 * a); rrect(c, sx_ - 26, sy_ - 54, e2.x_advance + 52, 74, 18); c.fill()
        c.move_to(sx_ + 2, sy_ + 2); c.set_source_rgba(0, 0, 0, 0.8 * a); c.show_text(sub)
        c.move_to(sx_, sy_); c.set_source_rgba(1, 1, 1, 0.97 * a); c.show_text(sub)
        c.restore(); return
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
    c.set_font_size(36)                                       # tour 7 (Jade) : « 02:14 » lisible au téléphone
    sub = f"{K.VILLE.upper().replace(chr(95), chr(32))} · {K.HEURE}"
    e2 = c.text_extents(sub)
    sx_, sy_ = (W - e2.x_advance) / 2, y + 56
    c.set_source_rgba(0.04, 0.03, 0.08, 0.62 * a); rrect(c, sx_ - 18, sy_ - 37, e2.x_advance + 36, 50, 14); c.fill()   # cartouche sombre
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
    cast_shadows(c, t)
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


def warm_accent(c, t, k=1.0):
    """Tour 15 (Jade : accent chaud en fil rouge) : la fenêtre orange de la voisine (A, 2) brille plus fort que les autres
    et sa bulle « ... » (elle écrit) flotte au-dessus, dans TOUS les plans qui voient la façade. Dessiné après l'assombrissement
    du fond, pour qu'il ressorte. k = agrandissement de la bulle (plans larges)."""
    cx_, yl = XOFF + CW * 2, FLA
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, cx_, yl - 120, 230, (1.0, 0.55, 0.2), 0.34)
    c.rectangle(cx_ - 60, yl - 228, 120, 222); c.set_source_rgba(1.0, 0.45, 0.12, 0.16); c.fill()
    c.restore()
    if CUR[0] != "F":                                         # ailleurs, la bulle tombait à côté d'une tête (lue comme sa pensée)
        return
    bx_, by_ = cx_ + 64, yl - 236
    c.save(); c.translate(bx_, by_); c.scale(k, k); c.translate(0, -18 * (k - 1))
    c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, 0, 0, 80, (1, 0.6, 0.3), 0.45); c.restore()
    piece(c, lambda: (rrect(c, -40, -22, 80, 44, 20), c.move_to(-26, 16), c.line_to(-40, 36), c.line_to(-12, 20)), (0.99, 0.97, 0.94), lw=2.4, shadow=False)
    rrect(c, -40, -22, 80, 44, 20); c.set_source_rgb(1.0, 0.55, 0.2); c.set_line_width(3); c.stroke()
    for i_ in range(3):
        circle(c, -18 + i_ * 18, -3 * max(0, math.sin(t * 7 - i_)), 6.5); c.set_source_rgb(1.0, 0.48, 0.12); c.fill()
    c.restore()


def shot(cx, cy, z0, z1, blur_k=0, pan=0.0, par=0.35, align=1.0, near=None, near_blur=0, dim=0.0, focus=None):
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
        if dim:                                               # tour 8 (Jade) : fond assombri derrière les persos (plans larges)
            c.set_source_rgba(0.03, 0.02, 0.07, dim); c.paint()
        if focus:                                             # tour 11 (Jade) : point focal -> tout s'assombrit sauf autour de lui
            c.save(); tr(c, 1.0); fx, fy = c.user_to_device(*focus); c.restore()
            g = cairo.RadialGradient(fx, fy, 150, fx, fy, 720)
            g.add_color_stop_rgba(0, 0.03, 0.02, 0.07, 0); g.add_color_stop_rgba(1, 0.03, 0.02, 0.07, 0.62)
            c.set_source(g); c.paint()
        kb = max(1.0, 1.9 / zf)                               # tour 15 : bulle plus grosse dans les plans larges
        if blur_k:
            _blurred(c, lambda sc: (tr(sc, 1.0), warm_accent(sc, t, kb)), blur_k * 1.4)
        else:
            c.save(); tr(c, 1.0); warm_accent(c, t, kb); c.restore()
        if near == "none":                                    # tour 8 (Nora) : plus de bustes flous qui flottent devant la façade
            return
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
    # tour 11 (Jade : fin qui répond au « tu dors ? », point focal) : sa main lève le téléphone vers la lune ; à l'écran, sa
    # réponse (photo de la lune + « non. regarde la lune »), le cœur de la voisine d'en face, puis « je te vois ».
    c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, 400, 1330, 520, (0.55, 0.55, 1.0), 0.18); c.restore()
    c.save(); c.translate(430, 1260 + 10 * math.sin(t * 0.9)); c.rotate(0.04 + 0.01 * math.sin(t * 0.7)); c.scale(0.98, 0.98)   # tour 12 : plus grand, lisible
    phone_in_hand(c, t, u, "reponse")
    c.restore()


def shooting_star(c, u):
    """Tour 7 (Jade, chute) : une étoile filante traverse le ciel au-dessus des toits (dans le plan lune)."""
    v = min(1.0, max(0.0, (u - 0.2) / 0.5))
    if v <= 0:
        return
    hx, hy = 180 + 620 * v, 260 + 300 * v
    tx, ty = hx - 330, hy - 160
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    g = cairo.LinearGradient(tx, ty, hx, hy); g.add_color_stop_rgba(0, 1, 0.9, 0.7, 0); g.add_color_stop_rgba(1, 1, 0.95, 0.85, 0.95 * (1 - 0.6 * max(0, v - 0.8) / 0.2))
    c.move_to(tx, ty); c.line_to(hx, hy); c.set_source(g); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    glow(c, hx, hy, 60, (1, 0.9, 0.7), 0.7); glow(c, hx, hy, 16, (1, 1, 1), 1.0)
    c.restore()


def phone_shot(c, t, u):
    """Tour 7 (Jade, accroche + « 2h14 » visible ; Nora, fil d'écouteurs) : plan d'ouverture, insert sur le téléphone du héros.
    Le balcon et la façade d'en face, flous derrière ; sa main tient le téléphone, l'écran s'allume : 02:14 en grand,
    le lecteur de musique (sans texte), le fil des écouteurs branché en bas."""
    z = 1.5 + 0.1 * u
    _blurred(c, lambda sc: (sc.translate(W / 2, H / 2), sc.scale(z, z), sc.translate(-560, -1020), far_world(sc, t), near_world(sc, t)), 22)
    c.set_source_rgba(0.02, 0.01, 0.05, 0.35); c.paint()
    c.save(); c.translate(575, 920 + 18 * math.sin(t * 0.9)); c.rotate(-0.07 + 0.01 * math.sin(t * 0.7))   # tour 15 : 40 px plus bas (air sous la pastille)
    phone_in_hand(c, t, u, "notif")
    c.restore()
    intro_tu_dors(c, t)


def intro_tu_dors(c, t):
    """Tour 15 (Jade : « agrandir le tu dors ? et le laisser seul à l'écran une seconde avant le reste ») : pendant ~1 s,
    seul à l'écran sur fond nuit, la bulle « tu dors ? » en très gros (avatar de la voisine à la fenêtre orange) ;
    puis elle s'efface et on découvre le téléphone et la pastille PARIS · 02:14."""
    a = 1.0 if t < 1.0 else max(0.0, 1.0 - (t - 1.0) / 0.3)
    if a <= 0:
        return
    c.set_source_rgba(0.03, 0.02, 0.06, 0.9 * a); c.paint()
    pop = min(1.0, t / 0.15)
    k = (0.6 + 0.4 * pop + 0.08 * math.sin(math.pi * pop)) * (1 + 0.03 * max(0.0, t - 0.15))
    c.save(); c.translate(W / 2, 900); c.scale(k, k)
    c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, 0, 0, 620, (1.0, 0.55, 0.22), 0.3 * a); glow(c, 0, 0, 360, (1.0, 0.6, 0.25), 0.22 * a); c.restore()   # tour 16 (Jade) : halo orange plus fort
    c.push_group()
    rrect(c, -440, -150, 880, 300, 90); c.set_source_rgb(1, 1, 1); c.fill()
    rrect(c, -440, -150, 880, 300, 90); c.set_source_rgb(1.0, 0.5, 0.18); c.set_line_width(12); c.stroke()
    c.move_to(-330, 130); c.line_to(-400, 210); c.line_to(-250, 146); c.close_path(); c.set_source_rgb(1, 1, 1); c.fill()   # queue de la bulle
    _avatar(c, -320, 0, 78)
    circle(c, -262, 56, 16); c.set_source_rgb(0.2, 0.85, 0.4); c.fill()
    c.select_font_face(K.FONT_TITLE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if sys.platform == "win32" else cairo.FONT_WEIGHT_NORMAL)
    e_ = _fit_font(c, "tu dors ?", 170, 560)
    c.move_to(-210, -(e_.y_bearing + e_.height / 2)); c.set_source_rgb(0.02, 0.01, 0.05); c.show_text("tu dors ?")
    c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()


def _avatar(c, x, y, r):
    """Tour 11 (Jade, fil rouge) : avatar de la voisine d'en face = sa silhouette dans sa fenêtre orange (le détail chaud qui revient)."""
    c.save(); circle(c, x, y, r); c.clip()
    g = cairo.LinearGradient(0, y - r, 0, y + r); g.add_color_stop_rgb(0, 1.0, 0.7, 0.36); g.add_color_stop_rgb(1, 0.95, 0.45, 0.2)
    c.set_source(g); c.paint()
    c.set_source_rgb(0.07, 0.06, 0.1); circle(c, x, y - r * 0.12, r * 0.34); c.fill()                         # tête
    ell(c, x, y + r * 0.95, r * 0.72, r * 0.6); c.fill()                                                       # épaules
    ell(c, x, y - r * 0.3, r * 0.44, r * 0.3); c.fill()                                                        # chignon / cheveux
    c.restore()
    circle(c, x, y, r); c.set_source_rgba(*INK, 0.8); c.set_line_width(2.4); c.stroke()


def _fit_font(c, txt, size, maxw):
    c.set_font_size(size); e = c.text_extents(txt)
    if e.x_advance > maxw:
        c.set_font_size(size * maxw / e.x_advance)
    return c.text_extents(txt)


def _chat_screen(c, t, u, PW, PH):
    """Tour 11 (Jade : « une fin qui répond au tu dors ? ») : la conversation. Message reçu « tu dors ? », sa réponse envoyée
    (« non. / regarde la lune ») avec la photo de la lune qu'il vient de prendre, puis la voisine réagit (cœur) et répond
    « vue d'en face » : un petit cœur et sa bulle qui écrit. Messages de chat, pas des paroles."""
    g = cairo.LinearGradient(0, -PH / 2, 0, PH / 2)
    g.add_color_stop_rgb(0, 0.09, 0.06, 0.16); g.add_color_stop_rgb(1, 0.05, 0.04, 0.1)
    c.set_source(g); c.paint()
    c.select_font_face(K.FONT_TITLE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    # en-tête : avatar de la voisine + pastille verte (en ligne)
    c.set_source_rgba(1, 1, 1, 0.06); c.rectangle(-PW / 2, -PH / 2, PW, 150); c.fill()
    _avatar(c, 0, -PH / 2 + 82, 40)
    circle(c, 30, -PH / 2 + 110, 9); c.set_source_rgb(0.2, 0.85, 0.4); c.fill()
    # tour 12 (Jade : payoff lisible, réaction sur un visage) : bulles plus grosses ; la voisine répond par un SELFIE
    # (son visage qui sourit dans sa fenêtre orange) + « je te vois ».
    def recu(y, txt, size):
        e = _fit_font(c, txt, size, 330)
        rrect(c, -210, y, e.x_advance + 52, size + 40, 32); c.set_source_rgb(0.96, 0.95, 0.98); c.fill()
        c.move_to(-184, y + size + 6); c.set_source_rgb(0.05, 0.03, 0.1); c.show_text(txt)
    recu(-PH / 2 + 168, "tu dors ?", 52)
    a1 = min(1.0, max(0.0, (u - 0.05) / 0.1))
    if a1 > 0:                                                  # envoyé : photo de la lune + « non. / regarde la lune »
        y = -PH / 2 + 278 + 20 * (1 - a1)
        c.save(); rrect(c, 40, y, 170, 140, 24); c.clip()
        g = cairo.LinearGradient(0, y, 0, y + 140); g.add_color_stop_rgb(0, 0.12, 0.08, 0.3); g.add_color_stop_rgb(1, 0.4, 0.2, 0.42)
        c.set_source(g); c.paint()
        c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, 125, y + 55, 55, (1, 0.95, 0.8), 0.5); c.restore()
        c.set_source_rgb(1, 0.97, 0.86); circle(c, 125, y + 55, 24); c.fill()
        c.move_to(40, y + 140); [c.line_to(x_, y + y_) for (x_, y_) in ((40, 105), (80, 98), (95, 112), (135, 112), (142, 92), (152, 92), (152, 112), (210, 104), (210, 140))]
        c.close_path(); c.set_source_rgb(0.07, 0.05, 0.12); c.fill()
        c.restore()
        y += 152
        c.select_font_face(K.FONT_TITLE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        e2 = _fit_font(c, "regarde la lune", 50, 370); fs2 = c.get_font_matrix().xx
        bw = e2.x_advance + 44; bx = 214 - bw
        rrect(c, bx, y, bw, 2 * fs2 + 46, 30); c.set_source_rgba(0.55, 0.28, 0.95, a1); c.fill()
        c.set_source_rgba(1, 1, 1, a1); c.move_to(bx + 22, y + fs2 + 14); c.show_text("non."); c.move_to(bx + 22, y + 2 * fs2 + 24); c.show_text("regarde la lune")
        hy = y + 2 * fs2 + 46
        a2 = min(1.0, max(0.0, (u - 0.2) / 0.08))              # la réaction de la voisine : un cœur qui pop sur la bulle
        if a2 > 0:
            k = 1 + 0.3 * (1 - a2) + 0.06 * math.sin(t * 5)
            c.save(); c.translate(bx + bw - 10, hy - 2); c.scale(1.25 * k, 1.25 * k)
            circle(c, 0, 0, 30); c.set_source_rgb(0.12, 0.09, 0.2); c.fill()
            c.move_to(0, 15); c.curve_to(-34, -6, -14, -30, 0, -12); c.curve_to(14, -30, 34, -6, 0, 15); c.close_path()
            c.set_source_rgb(1, 0.3, 0.42); c.fill()
            c.restore()
        a3 = min(1.0, max(0.0, (u - 0.34) / 0.06))
        if a3 > 0:
            y = hy + 30
            if u < 0.44:                                        # elle écrit…
                rrect(c, -210, y, 150, 74, 30); c.set_source_rgba(0.96, 0.95, 0.98, a3); c.fill()
                for i in range(3):
                    circle(c, -170 + i * 34, y + 37 - 6 * max(0, math.sin(t * 7 - i)), 10); c.set_source_rgba(0.45, 0.42, 0.55, a3); c.fill()
            else:                                               # … son selfie (elle sourit, dans sa fenêtre orange) + « je te vois »
                _selfie(c, -210, y, 200, 170, t)
                recu(y + 182, "je te vois", 52)


def _selfie(c, x, y, w, h, t):
    """Tour 12 (Jade : « une réaction visible sur un visage ») : photo de la voisine qui sourit, fond de sa fenêtre orange."""
    c.save(); rrect(c, x, y, w, h, 24); c.clip()
    g = cairo.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgb(0, 1.0, 0.72, 0.38); g.add_color_stop_rgb(1, 0.92, 0.42, 0.2)
    c.set_source(g); c.paint()
    cx, cy, R = x + w * 0.5, y + h * 0.5, h * 0.27
    skin = SKINS["metisse"] if "metisse" in SKINS else (0.6, 0.42, 0.3)
    c.set_source_rgb(0.06, 0.05, 0.09); ell(c, cx, cy + R * 0.2, R * 1.35, R * 1.45); c.fill()               # cheveux (derrière)
    c.set_source_rgb(0.07, 0.06, 0.1); ell(c, cx, y + h + R * 0.4, R * 1.7, R * 1.2); c.fill()               # épaules, pull noir
    piece(c, lambda: ell(c, cx, cy, R, R * 1.12), skin, lw=2.4, shadow=False)                                 # visage
    c.set_source_rgb(0.06, 0.05, 0.09); ell(c, cx, cy - R * 0.85, R * 1.1, R * 0.5); c.fill()                # frange / chignon
    circle(c, cx, cy - R * 1.45, R * 0.45); c.fill()
    c.set_source_rgb(0.08, 0.05, 0.08); c.set_line_width(3.2); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for sx in (-1, 1):                                          # yeux rieurs (arcs fermés)
        c.new_sub_path(); c.arc_negative(cx + sx * R * 0.38, cy + R * 0.02, R * 0.16, -0.2, math.pi + 0.2); c.stroke()
    c.new_sub_path(); c.arc(cx, cy + R * 0.28, R * 0.38, 0.25, math.pi - 0.25)                                 # grand sourire
    c.set_source_rgb(0.45, 0.12, 0.16); c.close_path(); c.fill()
    c.set_source_rgba(1, 0.4, 0.4, 0.3)
    for sx in (-1, 1):
        circle(c, cx + sx * R * 0.62, cy + R * 0.35, R * 0.16); c.fill()                                       # joues
    c.restore()

def phone_in_hand(c, t, u, mode="notif"):
    """Main gauche du héros qui tient le téléphone (repère : centre de l'écran). mode = 'notif' (ouverture : l'écran s'allume,
    « tu dors ? » arrive) ou 'reponse' (tour 11, fin : la conversation, sa réponse envoyée, et la réaction de la voisine)."""
    on = min(1.0, max(0.0, (u - 0.12) / 0.1)) if mode == "notif" else 1.0      # l'écran s'allume
    PW, PH = 500, 1000
    # halo de l'écran sur la nuit
    c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, 0, -40, 760, (0.55, 0.6, 1.0), 0.32 * on); c.restore()
    # 9 déc. (Noë : « personne ne tient son tel comme ça ») : main GAUCHE de mains.main_tel_pov, comme la planche de
    # référence : paume et talon de la main derrière / sous le tél, pouce qui entre par la tranche gauche et se pose sur
    # l'écran, bouts de l'index, du majeur et de l'annulaire qui dépassent à peine de la tranche droite, auriculaire sous
    # le coin. Plus de doigts « saucisses » qui sortent du tél vers l'extérieur. Contenu de l'écran inchangé.
    skin = SKINS["foncee"]
    # 10 déc. (Noë : poignet en « pagaie » sous le tél) : la manche est dessinée par main_tel_pov (manche=...), bord-côte juste
    # sous le poignet, avant-bras en biais : le poignet se raccorde à la manche au lieu d'une longue colonne de peau
    c.move_to(174, -PH / 2 - 30)                               # tour 15 (Nora G1) : prise à droite, le fil passe à droite de la pastille
    if mode == "reponse":                                     # tour 11 : bras levé vers la lune, le fil retombe vers lui (hors champ, en bas)
        c.curve_to(150, -PH / 2 - 70, 330, -PH / 2 - 40, 330, 700)
    else:
        c.curve_to(196, -PH / 2 - 70, 300, -PH / 2 - 70, 330, -PH / 2 - 160)   # fil : il part à droite (sous / à côté de la pastille)
        c.curve_to(352, -PH / 2 - 260, 330, -PH / 2 - 420, 300, -1100)          # puis remonte vers le Y sous son menton, hors du texte
    c.set_source_rgba(*INK, 0.85); c.set_line_width(14); c.stroke_preserve(); c.set_source_rgb(0.96, 0.96, 1); c.set_line_width(8); c.stroke()
    def ecran(c, x_, y_, w_, h_):                              # contenu de l'écran (inchangé), repère = centre du tél
        g = cairo.LinearGradient(0, -PH / 2, 0, PH / 2)
        g.add_color_stop_rgb(0, 0.16, 0.08, 0.36); g.add_color_stop_rgb(0.55, 0.42, 0.16, 0.42); g.add_color_stop_rgb(1, 0.95, 0.55, 0.3)
        c.set_source(g); c.paint()
        c.set_source_rgba(1, 0.97, 0.88, 0.95); circle(c, 160, -40, 30); c.fill()                          # fond d'écran : lune sur les toits
        # tour 9 (Nora, gênant) : fond d'écran = vrais toits de zinc (pentes, lucarnes, cheminées), plus de blocs noirs
        c.move_to(-300, 360); [c.line_to(x_, y_) for (x_, y_) in ((-250, 300), (-150, 300), (-120, 340), (-60, 340), (-60, 262), (-40, 262), (-40, 236), (-26, 236), (-26, 262),
                                                                   (-10, 262), (-10, 290), (60, 290), (90, 250), (190, 250), (210, 230), (222, 230), (222, 250), (300, 250), (300, 600), (-300, 600))]
        c.close_path(); c.set_source_rgb(0.1, 0.07, 0.17); c.fill()
        for (x_, y_) in ((-200, 330), (-100, 372), (120, 290), (190, 300)):                 # lucarnes éclairées
            rrect(c, x_ - 9, y_ - 12, 18, 22, 4); c.set_source_rgba(1, 0.75, 0.4, 0.75); c.fill()
        c.move_to(-300, 410); c.line_to(300, 380); c.set_source_rgba(1, 1, 1, 0.08); c.set_line_width(3); c.stroke()
        c.select_font_face(K.FONT_TITLE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if sys.platform == "win32" else cairo.FONT_WEIGHT_NORMAL)
        c.set_font_size(124); e = c.text_extents(K.HEURE)        # tour 8 (Nora) : l'heure rentre dans l'écran avec de la marge
        c.move_to(-e.x_advance / 2 - e.x_bearing / 2 + 3, -275 + 5); c.set_source_rgba(0, 0, 0, 0.35); c.show_text(K.HEURE)
        c.move_to(-e.x_advance / 2 - e.x_bearing / 2, -275); c.set_source_rgb(1, 1, 1); c.show_text(K.HEURE)
        # tour 9 (Jade, accroche) : un message arrive de A (avatar au bonnet rouge) : « tu dors ? » (message de chat, pas des paroles)
        pop = 1.0                                                 # tour 15 : le message a déjà été vu en grand (intro_tu_dors)
        if pop > 0:
            c.save(); c.translate(0, -165 + 30 * (1 - pop))
            rrect(c, -234, -86, 468, 172, 40); c.set_source_rgba(1, 1, 1, pop); c.fill()        # tour 12 (Jade) : notif encore plus grosse
            rrect(c, -234, -86, 468, 172, 40); c.set_source_rgba(0.95, 0.5, 0.2, pop); c.set_line_width(6); c.stroke()   # liseré orange (fil rouge)
            _avatar(c, -192, 0, 32)                               # tour 11 : la voisine d'en face (fenêtre orange), plus le bonnet de A
            circle(c, -166, 24, 8); c.set_source_rgb(0.2, 0.85, 0.4); c.fill()
            c.select_font_face(K.FONT_TITLE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
            e_ = _fit_font(c, "tu dors ?", 100, 362); c.move_to(-138, -e_.y_bearing / 2 - 2); c.set_source_rgba(0.02, 0.01, 0.05, pop); c.show_text("tu dors ?")   # tour 15 : encore plus gros
            c.restore()
        # lecteur de musique : pochette, barre de progression, boutons (aucun texte)
        piece(c, lambda: rrect(c, -205, 0, 410, 190, 34), (0.12, 0.08, 0.2), lw=0.01, shadow=False)
        c.set_source_rgba(1, 1, 1, 0.12); rrect(c, -205, 0, 410, 190, 34); c.fill()
        g2 = cairo.LinearGradient(-180, 25, -80, 105); g2.add_color_stop_rgb(0, 0.95, 0.5, 0.3); g2.add_color_stop_rgb(1, 0.5, 0.2, 0.7)
        rrect(c, -180, 25, 90, 90, 14); c.set_source(g2); c.fill()
        b = fv(BASS, t)
        for i in range(14):                                       # petit égaliseur qui bat
            hh = 12 + 50 * abs(math.sin(i * 1.7 + t * 6)) * (0.4 + 0.6 * b)
            rrect(c, -64 + i * 17, 70 - hh / 2, 10, hh, 4); c.set_source_rgba(1, 1, 1, 0.85); c.fill()
        rrect(c, -180, 140, 360, 8, 4); c.set_source_rgba(1, 1, 1, 0.3); c.fill()
        rrect(c, -180, 140, 360 * (0.3 + 0.5 * u), 8, 4); c.set_source_rgb(1, 1, 1); c.fill()
        for (bx, ww) in ((-11, 8), (5, 8)):                       # pause
            rrect(c, bx, 158, ww, 24, 2); c.set_source_rgb(1, 1, 1); c.fill()
        if mode == "reponse":
            _chat_screen(c, t, u, PW, PH)
        c.set_source_rgba(0, 0, 0, 1 - on); c.paint()           # écran encore éteint
        c.save(); c.set_operator(cairo.OPERATOR_ADD)             # reflet sur la vitre
        g3 = cairo.LinearGradient(-PW / 2, -PH / 2, PW / 2, PH / 2); g3.add_color_stop_rgba(0, 1, 1, 1, 0.1); g3.add_color_stop_rgba(0.4, 1, 1, 1, 0)
        rrect(c, -PW / 2 + 18, -PH / 2 + 18, PW - 36, PH - 36, 46); c.set_source(g3); c.fill(); c.restore()
    # plan final (reponse) : il lève le tél de la main droite -> le pouce se pose à droite, dans le vide à côté du selfie
    # de la voisine (avec le pouce à gauche, il cachait son visage)
    MN.main_tel_pov(c, 0, 0, PW, PH, skin, gauche=(mode != "reponse"), ecran=ecran, lw=3.6, r=60, manche=BLACKS[2], bras=0.14,
                    manche_y=0.6 if mode == "reponse" else 0.68)   # fin (N) : bord-côte remonté pour rester dans le cadre
    piece(c, lambda: rrect(c, 160, -PH / 2 - 44, 28, 46, 6), (0.95, 0.95, 0.97), lw=3, shadow=False)          # prise jack, en haut


def _tag(name, f):
    def g(c, t, u):
        global CUR
        CUR = (name, u)
        f(c, t, u)
        if name == "N":
            shooting_star(c, u)
        if name == "R":                                       # tour 16 (Jade) : le mur gris du plan R reprend la chaleur des autres plans
            c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, W * 0.9, H * 0.22, 700, (1.0, 0.6, 0.28), 0.14); glow(c, W * 0.1, H * 0.12, 520, (1.0, 0.7, 0.4), 0.08); c.restore()
        if name == "Y":                                       # tour 15 : la fenêtre orange d'en face éclaire son visage (fil rouge)
            c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, W * 0.95, H * 0.3, 900, (1.0, 0.55, 0.22), 0.16); c.restore()
        CUR = ("W", 0.5)
    return g


SHOTS = {
    "W": shot(540, 1000, 1.0, 1.06, 2, par=60, dim=0.42),     # tour 11 (Jade) : fond plus flou et plus sombre       # plan large : la façade d'en face, le balcon, les trois potes
    "M": shot(770, 1060, 1.78, 1.86, 4, par=80, dim=0.35),      # tour 7 (brief + Jade) : moyen à deux, le héros accoudé et B qui se marre
    "C": shot(589, 1010, 3.0, 3.25, 6, par=30),       # gros plan : visage, écouteurs, coudes sur la rambarde
    "L": shot(382, 1185, 1.42, 1.5, 4, par=60, dim=0.35),       # pote assis + jardinière + héros, entiers (tour 5 : un peu plus large)
    "R": shot(1090, 1110, 2.1, 2.22, 3, par=60),       # pote qui vape, linge, plantes (héros hors cadre)
    # tour 5 (Nora, gênant 1) : mise au point remise à l'endroit -> façade d'en face NETTE (fumeur, téléphone, chat),
    # pote B FLOU au premier plan, en bas à droite (sa tête ne passe plus sous le cartouche titre)
    "F": shot(700, 960, 4.6, 4.75, 0, par=60, align=0.0, near="none", focus=(672, 1000)),   # tour 16 (Jade) : plus serré sur la fenêtre de la voisine
      # tour 11 (Jade) : point focal = la voisine qui écrit
    "X": shot(589, 935, 5.6, 5.9, 8, par=20),         # très serré : yeux, écouteurs, bouche
    "Y": shot(589, 960, 4.2, 4.5, 8, par=20),         # tour 15 (Jade) : sa réaction à « je te vois » (même cadre que X, un peu plus large)
    "N": moon_shot,                                    # lune et toits, guirlande en bokeh (+ étoile filante, tour 7)
    "P": phone_shot,                                   # tour 7 : ouverture sur l'écran du téléphone, 02:14
}
SHOTS = {k: _tag(k, f) for k, f in SHOTS.items()}
# tour 6 (Jade, 1) : on OUVRE sur le très serré X (tête baissée, yeux fermés, puis il relève la tête et regarde l'objectif), le large ensuite
# tour 7 (Jade) : ouverture sur l'écran qui s'allume (02:14), puis son visage qui se relève vers nous ; plans variés
# (le héros seul de face ne revient plus en boucle), événement (le voisin salue), chute (étoile filante)
# tour 15 (Jade) : M et R raccourcis (5 temps) ; Y = sa réaction à « je te vois », juste après la lune
# tour 16 (Jade) : la bulle « ... » (F) arrive plus tôt, juste après le large ; milieu raccourci (L 8 -> 6 temps)
PATTERN = ["P", "X", "W", "F", "L", "M", "R", "N", "Y", "W", "L", "M", "X", "R", "W"]
DURB = {"W": 10, "M": 5, "L": 6, "C": 8, "R": 5, "F": 8, "X": 6, "N": 6, "P": 6, "Y": 6}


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
    k = min(1.0, (min(len(beats), nb) - 5) / max(1, sum(first)))   # le 1er passage des 8 plans doit tenir dans la durée (tour 7 : marge de fin)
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
