"""Scénario « parking » v2 (11 déc.) : même scène que parking.py (mêmes persos, mêmes plans), décor refait.

parking.py n'est PAS modifié : ce fichier l'importe, efface ses deux calques de décor (FAR, BG) et les redessine,
puis remplace les lumières (lampadaires, reflets, premier plan).
Usage (dossier de travail avec drive.npz) :
  python parking_nuit.py video.mp4 <durée> [--still t1,t2,...]
"""
import os, sys, math, random

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cairo
import numpy as np
import parking as K
from parking import piece, circle, ell, rrect, glow, lit, INK

WW, WH = K.WW, K.WH
GROUND = 1392                     # bord du trottoir = début du bitume
VP = (1100, 760)                  # point de fuite des lignes de places
SODIUM = (1.0, 0.78, 0.45)
LED = (0.86, 0.9, 1.0)
# lampadaires : (x du mât, y du pied, x de la tête, y de la tête, couleur, force)
LAMPS2 = [(420, 1386, 560, 560, SODIUM, 0.85), (1240, 1386, 1100, 520, SODIUM, 1.15), (1790, 1386, 1640, 560, LED, 0.8)]
K.LAMPS = [(lx_head + 80, 1330) for (_, _, lx_head, _, _, _) in LAMPS2]   # lamp_shade() des persos suit les nouvelles têtes


def clear(surf):
    c = cairo.Context(surf); c.set_operator(cairo.OPERATOR_CLEAR); c.paint()


# ============================================================================ plan lointain
def sky(f):
    g = cairo.LinearGradient(0, 0, 0, 1400)
    g.add_color_stop_rgb(0, 0.025, 0.02, 0.07); g.add_color_stop_rgb(0.45, 0.07, 0.05, 0.17)
    g.add_color_stop_rgb(0.78, 0.2, 0.11, 0.27); g.add_color_stop_rgb(1, 0.42, 0.22, 0.3)
    f.set_source(g); f.rectangle(0, 0, WW, 1420); f.fill()
    r = random.Random(21)
    for _ in range(55):                                                   # peu d'étoiles : ciel de ville
        y = r.uniform(0, 620)
        f.set_source_rgba(1, 1, 1, r.uniform(0.1, 0.45) * (1 - y / 800)); circle(f, r.uniform(0, WW), y, r.uniform(0.8, 1.9)); f.fill()
    # nuages bas éclairés par la ville (orange par-dessous)
    for (x, y, w, h, a) in [(-100, 640, 900, 90, 0.18), (600, 560, 1100, 70, 0.12), (1500, 690, 900, 110, 0.2), (200, 820, 1300, 120, 0.16), (1300, 880, 1100, 90, 0.14)]:
        for k in range(6):
            cx = x + w * (0.15 + 0.14 * k) + r.uniform(-30, 30)
            f.save(); f.translate(cx, y + r.uniform(-12, 12)); f.scale(1, h / w * 2.4)
            glow(f, 0, 0, w * 0.22, (0.55, 0.3, 0.42), a); f.restore()
    # lune voilée
    glow(f, 1760, 330, 300, (0.9, 0.85, 1.0), 0.16)
    glow(f, 1760, 330, 110, (0.95, 0.92, 1.0), 0.3)
    piece(f, lambda: circle(f, 1760, 330, 52), (0.95, 0.93, 0.86), lw=2.5, shadow=False)
    f.set_source_rgba(0.75, 0.72, 0.7, 0.35)
    for (dx, dy, rr) in [(-14, -10, 11), (12, 8, 8), (-4, 18, 6)]:
        circle(f, 1760 + dx, 330 + dy, rr); f.fill()
    f.save(); f.translate(1760, 360); f.scale(1, 0.18); glow(f, 0, 0, 260, (0.3, 0.2, 0.4), 0.5); f.restore()   # banc de nuage devant


def tower(f, x, yb, w, h, seed, col, lit_rate, side=36, rows_h=46, beacon=True):
    """Tour d'habitation lointaine : façade, face d'ombre, fenêtres en grille, toit technique."""
    r = random.Random(seed)
    f.set_source_rgb(*col); f.rectangle(x, yb - h, w, h); f.fill()
    f.set_source_rgb(*lit(col, 0.6)); f.rectangle(x + w, yb - h + 6, side, h - 6); f.fill()
    f.set_source_rgb(*lit(col, 1.25)); f.rectangle(x - 4, yb - h - 6, w + 8, 8); f.fill()          # acrotère
    f.set_source_rgb(*lit(col, 0.85)); f.rectangle(x + w * 0.3, yb - h - 30, w * 0.28, 26); f.fill()  # local technique
    nc = max(2, int(w // 26))
    for j in range(int((h - 20) // rows_h)):
        for i in range(nc):
            wx = x + 8 + i * (w - 16) / nc; wy = yb - h + 18 + j * rows_h
            if r.random() < lit_rate:
                warm = r.choice([(1, 0.76, 0.42), (1, 0.68, 0.34), (0.8, 0.86, 1), (1, 0.85, 0.6)])
                f.set_source_rgba(*warm, r.uniform(0.55, 0.95))
            else:
                f.set_source_rgba(*lit(col, 0.72), 1)
            f.rectangle(wx, wy, (w - 16) / nc - 8, rows_h * 0.45); f.fill()
    for i in range(3):
        f.set_source_rgb(*lit(col, 0.7)); f.set_line_width(2.5)
        ax = x + w * (0.65 + 0.1 * i); f.move_to(ax, yb - h - 6); f.line_to(ax, yb - h - 40 - 14 * (i % 2)); f.stroke()
    if beacon:
        glow(f, x + w / 2, yb - h - 34, 22, (1, 0.15, 0.2), 0.7)
        f.set_source_rgb(1, 0.3, 0.3); circle(f, x + w / 2, yb - h - 34, 4); f.fill()


def build_far():
    f = cairo.Context(K.FAR)
    sky(f)
    # silhouettes très lointaines noyées dans la brume
    r = random.Random(4)
    x = -40
    while x < WW:
        w = r.uniform(90, 200); h = r.uniform(120, 300)
        f.set_source_rgb(0.22, 0.13, 0.27); f.rectangle(x, 1150 - h, w, h + 300); f.fill()
        for _ in range(int(w * h / 3000)):
            f.set_source_rgba(1, 0.75, 0.45, r.uniform(0.15, 0.4)); f.rectangle(x + r.uniform(5, w - 10), 1150 - h + r.uniform(8, h), 5, 6); f.fill()
        x += w - 10
    g = cairo.LinearGradient(0, 850, 0, 1200)
    g.add_color_stop_rgba(0, 0.45, 0.25, 0.38, 0.0); g.add_color_stop_rgba(1, 0.42, 0.24, 0.36, 0.4)
    f.set_source(g); f.rectangle(0, 850, WW, 400); f.fill()
    # tours de la cité voisine (16-18 étages), derrière la barre
    for (x, w, h, sd, rate) in [(40, 230, 700, 1, 0.3), (430, 200, 820, 2, 0.26), (760, 250, 640, 3, 0.22), (1080, 210, 760, 4, 0.2),
                                (1380, 240, 690, 5, 0.3), (1700, 220, 850, 6, 0.28), (1990, 240, 720, 7, 0.3)]:
        tower(f, x, 1330, w, h, sd * 13, (0.1, 0.08, 0.19), rate)
    g = cairo.LinearGradient(0, 950, 0, 1340)                             # brume orangée de la ville au ras du sol
    g.add_color_stop_rgba(0, 0.6, 0.32, 0.42, 0.0); g.add_color_stop_rgba(1, 0.62, 0.36, 0.42, 0.22)
    f.set_source(g); f.rectangle(0, 950, WW, 400); f.fill()


# ============================================================================ plan proche
WALL = (0.16, 0.13, 0.25)


def window(c, x, y, w, h, r):
    """Fenêtre d'HLM : encadrement, appui, volet roulant plus ou moins baissé, intérieur allumé ou non."""
    state = r.random()
    c.set_source_rgb(*lit(WALL, 1.3)); c.rectangle(x - 4, y - 4, w + 8, h + 8); c.fill()           # encadrement béton
    if state < 0.42:                                                     # éteinte : vitre sombre qui reflète un peu le ciel
        g = cairo.LinearGradient(x, y, x + w, y + h)
        g.add_color_stop_rgb(0, 0.1, 0.09, 0.2); g.add_color_stop_rgb(1, 0.05, 0.04, 0.11)
        c.set_source(g)
    elif state < 0.52:                                                   # télé : lueur bleue
        c.set_source_rgb(0.45, 0.6, 0.95)
    elif state < 0.6:                                                    # rideau orangé
        c.set_source_rgb(0.95, 0.5, 0.25)
    elif state < 0.66:                                                   # cuisine : néon blanc
        c.set_source_rgb(0.9, 0.95, 0.95)
    else:
        c.set_source_rgb(*r.choice([(1, 0.78, 0.45), (1, 0.7, 0.36), (1, 0.84, 0.58)]))
    c.rectangle(x, y, w, h); c.fill()
    on = state >= 0.42
    if on:
        c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, x + w / 2, y + h / 2, w * 1.1, (1, 0.7, 0.4), 0.12); c.restore()
        if r.random() < 0.35:                                            # silhouette de plante / meuble
            c.set_source_rgba(0, 0, 0, 0.35); rrect(c, x + w * 0.62, y + h * 0.55, w * 0.25, h * 0.45, 4); c.fill()
    vol = r.choice([0, 0, 0.15, 0.3, 0.5, 0.8, 1.0]) if on else r.choice([0.6, 1.0, 1.0, 0.3, 0])
    if vol > 0:                                                          # volet roulant (lames)
        vh = h * vol
        c.set_source_rgb(*lit(WALL, 1.05)); c.rectangle(x, y, w, vh); c.fill()
        c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(1.2)
        yy = y + 5
        while yy < y + vh:
            c.move_to(x, yy); c.line_to(x + w, yy); yy += 5
        c.stroke()
    c.set_source_rgb(*lit(WALL, 0.55)); c.set_line_width(2.2)              # meneau
    c.move_to(x + w / 2, y + h * vol); c.line_to(x + w / 2, y + h); c.stroke()
    c.set_source_rgb(*lit(WALL, 1.5)); c.rectangle(x - 6, y + h + 3, w + 12, 5); c.fill()          # appui
    return on


def balcony(c, x, y, w, r):
    """Balcon filant à barreaux, parfois une parabole ou du linge."""
    c.set_source_rgba(0.04, 0.03, 0.09, 0.9); c.rectangle(x, y, w, 9); c.fill()                  # dalle
    c.set_source_rgba(0.06, 0.05, 0.12, 0.85); c.rectangle(x, y - 34, w, 3); c.fill()             # main courante
    c.set_line_width(1.6); c.set_source_rgba(0.05, 0.04, 0.11, 0.8)
    bx = x + 4
    while bx < x + w:
        c.move_to(bx, y - 33); c.line_to(bx, y); bx += 9
    c.stroke()
    if r.random() < 0.3:                                                 # parabole
        px = x + r.uniform(10, w - 30)
        c.save(); c.translate(px, y - 42); c.rotate(-0.4)
        piece(c, lambda: ell(c, 0, 0, 15, 12), (0.6, 0.6, 0.66), lw=2, shadow=False)
        c.restore()
    if r.random() < 0.18:                                                # linge
        lx = x + r.uniform(8, w - 50)
        for k in range(3):
            c.set_source_rgb(*r.choice([(0.7, 0.25, 0.3), (0.85, 0.85, 0.9), (0.25, 0.35, 0.6), (0.9, 0.7, 0.3)]))
            c.rectangle(lx + k * 15, y - 30, 12, r.uniform(14, 22)); c.fill()


def barre(c, x, yb, w, h, seed, side_left=False, side=60, hall_x=None, stair_x=None):
    """Barre d'HLM vue de face, avec pignon pour le volume, cage d'escalier vitrée et hall allumé."""
    r = random.Random(seed)
    # pignon (face d'ombre)
    sx = x - side if side_left else x + w
    c.set_source_rgb(*lit(WALL, 0.55)); c.move_to(sx, yb - h + (12 if side_left else 0)); c.line_to(sx + side, yb - h + (0 if side_left else 12))
    c.line_to(sx + side, yb); c.line_to(sx, yb); c.close_path(); c.fill()
    # façade : léger dégradé (plus clair en bas, éclairé par le parking)
    g = cairo.LinearGradient(0, yb - h, 0, yb)
    g.add_color_stop_rgb(0, *lit(WALL, 0.85)); g.add_color_stop_rgb(1, *lit(WALL, 1.25))
    c.set_source(g); c.rectangle(x, yb - h, w, h); c.fill()
    # bandes de béton entre étages
    FL = 76
    floors = int((h - 40) // FL)
    for j in range(floors + 1):
        c.set_source_rgba(1, 1, 1, 0.04); c.rectangle(x, yb - h + 26 + j * FL, w, 6); c.fill()
    # acrotère + antennes
    c.set_source_rgb(*lit(WALL, 1.4)); c.rectangle(x - 6, yb - h - 10, w + 12, 12); c.fill()
    for k in range(3):
        ax = x + w * r.uniform(0.15, 0.85)
        c.set_source_rgb(*lit(WALL, 0.6)); c.set_line_width(3); c.move_to(ax, yb - h - 10); c.line_to(ax, yb - h - 70); c.stroke()
        for q in range(3):
            L = 24 - q * 6
            c.move_to(ax - L, yb - h - 64 + q * 9); c.line_to(ax + L, yb - h - 64 + q * 9); c.stroke()
    cols = int(w // 64)
    cw = w / cols
    for j in range(floors):
        y = yb - h + 40 + j * FL
        if j == floors - 1:
            break                                                        # rez-de-chaussée traité à part
        for i in range(cols):
            wx = x + i * cw + cw * 0.22
            if stair_x is not None and abs((x + i * cw + cw / 2) - stair_x) < cw / 2:
                continue
            window(c, wx, y, cw * 0.56, 40, r)
        for i in range(cols):
            if (i + j) % 3 == 0 and r.random() < 0.7:
                balcony(c, x + i * cw + 4, y + 56, cw - 8, r)
    # cage d'escalier : bande verticale de pavés de verre, allumée par endroits
    if stair_x is not None:
        sw = 34
        for j in range(floors - 1):
            y = yb - h + 40 + j * FL
            on = r.random() < 0.7
            col = (0.75, 0.95, 0.8) if on else (0.12, 0.14, 0.18)
            for q in range(4):
                for p in range(2):
                    c.set_source_rgba(*col, 0.85 if on else 1); c.rectangle(stair_x - sw / 2 + p * 18, y + q * 15, 15, 12); c.fill()
            if on:
                c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, stair_x, y + 30, 60, (0.6, 0.9, 0.7), 0.12); c.restore()
    # rez-de-chaussée : hall vitré allumé + boîte de l'interphone
    if hall_x is not None:
        hy = yb - 96
        c.set_source_rgb(*lit(WALL, 0.5)); c.rectangle(hall_x - 70, hy - 14, 140, 110); c.fill()
        g = cairo.LinearGradient(0, hy, 0, yb)
        g.add_color_stop_rgb(0, 0.95, 0.92, 0.8); g.add_color_stop_rgb(1, 0.75, 0.7, 0.55)
        c.set_source(g); c.rectangle(hall_x - 58, hy, 116, 96); c.fill()
        c.set_source_rgba(0.1, 0.08, 0.12, 0.9); c.set_line_width(4)
        c.move_to(hall_x, hy); c.line_to(hall_x, yb); c.stroke()
        c.rectangle(hall_x - 58, hy, 116, 96); c.stroke()
        c.set_source_rgba(0, 0, 0, 0.4); c.rectangle(hall_x - 40, hy + 20, 20, 40); c.fill()      # boîtes aux lettres au fond
        c.save(); c.set_operator(cairo.OPERATOR_ADD)
        glow(c, hall_x, hy + 40, 170, (1, 0.9, 0.7), 0.22)
        c.save(); c.translate(hall_x, yb + 6); c.scale(1, 0.2); glow(c, 0, 0, 200, (1, 0.9, 0.7), 0.3); c.restore()
        c.restore()
        c.set_source_rgb(0.2, 0.2, 0.25); c.rectangle(hall_x + 72, hy + 34, 16, 26); c.fill()
        c.set_source_rgb(0.3, 0.9, 0.5); circle(c, hall_x + 80, hy + 40, 2.5); c.fill()
    # bas de façade : lumière du parking qui remonte
    g = cairo.LinearGradient(0, yb - 260, 0, yb)
    g.add_color_stop_rgba(0, 1, 0.75, 0.45, 0); g.add_color_stop_rgba(1, 1, 0.75, 0.45, 0.1)
    c.set_source(g); c.rectangle(x, yb - 260, w, 260); c.fill()


def container(c, x, y, col, lid):
    """Bac poubelle à roulettes (vue de face), y = sol."""
    piece(c, lambda: (c.move_to(x - 40, y - 110), c.line_to(x + 40, y - 110), c.line_to(x + 34, y - 10), c.line_to(x - 34, y - 10), c.close_path()), col, lw=3)
    piece(c, lambda: rrect(c, x - 46, y - 124, 92, 18, 5), lid, lw=3, shadow=False)
    c.set_source_rgba(0, 0, 0, 0.2); c.rectangle(x - 30, y - 96, 60, 4); c.fill()
    for wx in (x - 26, x + 26):
        piece(c, lambda wx=wx: circle(c, wx, y - 6, 9), (0.08, 0.08, 0.1), lw=2.5, shadow=False)


def caddie(c, x, y):
    c.save(); c.translate(x, y)
    c.set_source_rgba(0.65, 0.66, 0.72, 0.9); c.set_line_width(3)
    c.move_to(-60, -120); c.line_to(50, -120); c.line_to(40, -50); c.line_to(-50, -50); c.close_path(); c.stroke()
    for k in range(1, 7):
        c.move_to(-60 + k * 16, -120); c.line_to(-50 + k * 14, -50)
    for k in range(1, 4):
        c.move_to(-60 + k * 2.5, -120 + k * 17); c.line_to(50 - k * 2.5, -120 + k * 17)
    c.set_line_width(1.8); c.stroke()
    c.set_line_width(3); c.move_to(50, -120); c.line_to(72, -140); c.stroke()
    c.move_to(-48, -50); c.line_to(-44, -8); c.move_to(38, -50); c.line_to(34, -8); c.stroke()
    for wx in (-44, 34):
        c.set_source_rgb(0.08, 0.08, 0.1); circle(c, wx, -6, 7); c.fill()
    c.restore()


def scooter(c, x, y, face_right=True):
    """Gros scooter garé sur sa béquille, y = sol."""
    c.save(); c.translate(x, y)
    if not face_right:
        c.scale(-1, 1)
    def body():
        c.move_to(-120, -40); c.curve_to(-125, -90, -90, -120, -40, -118); c.line_to(30, -112)
        c.curve_to(60, -110, 70, -90, 80, -70); c.line_to(110, -150); c.line_to(128, -146); c.line_to(104, -50)
        c.curve_to(96, -30, 60, -30, 40, -40); c.close_path()
    piece(c, body, (0.12, 0.12, 0.15), lw=3)
    piece(c, lambda: (c.move_to(-110, -118), c.curve_to(-80, -150, -10, -150, 20, -124), c.close_path()), (0.06, 0.06, 0.08), lw=3, shadow=False)  # selle
    piece(c, lambda: (c.move_to(104, -150), c.line_to(140, -190), c.line_to(150, -184), c.line_to(122, -146), c.close_path()), (0.3, 0.33, 0.45), lw=2.5, shadow=False)  # bulle
    for wx in (-82, 92):
        piece(c, lambda wx=wx: circle(c, wx, -26, 26), (0.06, 0.06, 0.08), lw=3, shadow=False)
        piece(c, lambda wx=wx: circle(c, wx, -26, 11), (0.5, 0.5, 0.56), lw=2, shadow=False)
    c.set_source_rgb(0.9, 0.12, 0.15); rrect(c, -126, -78, 14, 10, 3); c.fill()
    c.set_source_rgba(1, 1, 1, 0.25); c.move_to(-60, -112); c.line_to(20, -106); c.set_line_width(3); c.stroke()
    c.restore()


def fence_and_bushes(c):
    """Muret bas + grillage rigide + massifs : sépare le parking du pied des barres."""
    r = random.Random(8)
    for i in range(-20, WW + 60, 38):                                   # massifs de buissons, deux tons
        hh = 40 + (i * 13 % 27)
        c.set_source_rgb(0.05, 0.12, 0.1); ell(c, i, 1318, 34, hh); c.fill()
    for i in range(-10, WW + 60, 52):
        c.set_source_rgb(0.08, 0.18, 0.14); ell(c, i + r.uniform(-8, 8), 1312 + r.uniform(-6, 6), 26, 22); c.fill()
        c.set_source_rgba(0.95, 0.75, 0.45, 0.16); ell(c, i - 6, 1300, 14, 8); c.fill()               # haut éclairé
    # grillage rigide (panneaux à mailles verticales) + poteaux
    c.set_source_rgba(0.12, 0.2, 0.18, 0.75); c.set_line_width(1.6)
    for i in range(0, WW, 12):
        c.move_to(i, 1240); c.line_to(i, 1340)
    c.stroke()
    for yy in (1246, 1290, 1334):
        c.set_line_width(2.4); c.move_to(0, yy); c.line_to(WW, yy); c.stroke()
    for i in range(0, WW, 240):
        piece(c, lambda i=i: c.rectangle(i - 5, 1232, 10, 116), (0.1, 0.17, 0.15), lw=2, shadow=False)
    # muret béton
    piece(c, lambda: c.rectangle(-20, 1336, WW + 40, 38), (0.25, 0.22, 0.3), lw=3, shadow=False)
    c.set_source_rgba(1, 1, 1, 0.08); c.rectangle(-20, 1336, WW + 40, 6); c.fill()
    for i in range(0, WW, 170):
        c.set_source_rgba(0, 0, 0, 0.25); c.rectangle(i, 1338, 3, 34); c.fill()                     # joints
    # trottoir + bordure
    c.set_source_rgb(0.21, 0.19, 0.27); c.rectangle(-20, 1374, WW + 40, 14); c.fill()
    c.set_source_rgb(0.34, 0.31, 0.38); c.rectangle(-20, 1386, WW + 40, 8); c.fill()
    c.set_source_rgba(0, 0, 0, 0.45); c.rectangle(-20, 1394, WW + 40, 5); c.fill()


def asphalt(c):
    g = cairo.LinearGradient(0, GROUND, 0, WH)
    g.add_color_stop_rgb(0, 0.16, 0.14, 0.21); g.add_color_stop_rgb(0.35, 0.1, 0.09, 0.15); g.add_color_stop_rgb(1, 0.05, 0.045, 0.08)
    c.set_source(g); c.rectangle(-20, GROUND, WW + 40, WH - GROUND); c.fill()
    # grain du bitume (gravillons clairs/sombres), plus fin au loin
    rng = np.random.default_rng(7)
    n = 26000
    ys = GROUND + (rng.random(n) ** 1.6) * (WH - GROUND)
    xs = rng.random(n) * WW
    for x, y in zip(xs, ys):
        d = (y - GROUND) / (WH - GROUND)
        s = 0.6 + 2.2 * d
        if rng.random() < 0.5:
            c.set_source_rgba(1, 0.92, 0.85, 0.05 + 0.06 * d)
        else:
            c.set_source_rgba(0, 0, 0, 0.12 + 0.1 * d)
        c.rectangle(x, y, s, s * 0.7); c.fill()
    r = random.Random(12)
    for _ in range(9):                                                   # rapiéçages de bitume plus sombres
        x, y = r.uniform(0, WW), r.uniform(1450, 2300)
        d = (y - GROUND) / (WH - GROUND)
        c.set_source_rgba(0.02, 0.02, 0.05, 0.25); rrect(c, x, y, r.uniform(120, 320) * (0.5 + d), r.uniform(18, 50) * (0.4 + d), 6); c.fill()
    c.set_line_width(1.6)                                                # fissures
    for _ in range(14):
        x, y = r.uniform(0, WW), r.uniform(1480, 2350)
        c.move_to(x, y)
        for k in range(5):
            x += r.uniform(-50, 50); y += r.uniform(-8, 12); c.line_to(x, y)
        c.set_source_rgba(0, 0, 0, 0.35); c.stroke()
    for _ in range(7):                                                   # taches d'huile
        x, y = r.uniform(100, WW - 100), r.uniform(1500, 2250)
        d = (y - GROUND) / (WH - GROUND)
        c.set_source_rgba(0.01, 0.01, 0.03, 0.4); ell(c, x, y, r.uniform(30, 70) * (0.6 + d), r.uniform(8, 16) * (0.6 + d)); c.fill()


def bay_lines(c):
    """Lignes de places en perspective (peinture usée, en tirets abîmés), vers le point de fuite."""
    r = random.Random(30)
    y0, y1 = 1420, 1640                                                  # rangée de places du fond (sous les voitures)
    for i in range(-3, 14):
        xb = -150 + i * 215
        xt = VP[0] + (xb - VP[0]) * (y0 - VP[1]) / (y1 - VP[1])
        seg = 0.0
        while seg < 1:
            s2 = min(1, seg + r.uniform(0.12, 0.3))
            if r.random() > 0.15:
                ax, ay = xt + (xb - xt) * seg, y0 + (y1 - y0) * seg
                bx, by = xt + (xb - xt) * s2, y0 + (y1 - y0) * s2
                w = 3 + 6 * seg
                c.move_to(ax - w / 2, ay); c.line_to(ax + w / 2, ay); c.line_to(bx + w / 2, by); c.line_to(bx - w / 2, by); c.close_path()
                c.set_source_rgba(0.92, 0.9, 0.85, r.uniform(0.28, 0.45)); c.fill()
            seg = s2 + r.uniform(0.01, 0.05)
    c.set_source_rgba(0.92, 0.9, 0.85, 0.3); c.rectangle(-20, y1, WW + 40, 9); c.fill()             # ligne de fond de place
    # allée : grande flèche au sol à moitié effacée + ligne jaune près du trottoir
    c.save(); c.translate(1580, 2080); c.scale(1, 0.32)
    c.move_to(-40, 160); c.line_to(-40, -40); c.line_to(-100, -40); c.line_to(0, -170); c.line_to(100, -40); c.line_to(40, -40); c.line_to(40, 160); c.close_path()
    c.set_source_rgba(0.92, 0.9, 0.85, 0.16); c.fill(); c.restore()
    c.set_source_rgba(0.95, 0.75, 0.2, 0.35)
    x = -20
    while x < WW:
        c.rectangle(x, 1402, 60, 6); x += 100
    c.fill()


def manhole(c, x, y, rx):
    piece(c, lambda: ell(c, x, y, rx, rx * 0.3), (0.12, 0.11, 0.15), lw=3, shadow=False)
    c.set_source_rgba(1, 1, 1, 0.07); c.set_line_width(2)
    for k in range(1, 4):
        ell(c, x, y, rx * k / 4, rx * 0.3 * k / 4); c.stroke()


def puddles(c):
    """Flaques : plus sombres, avec un liseré de ciel (le reflet se fait en dynamique)."""
    r = random.Random(3)
    out = []
    for (x, y, w) in [(700, 1760, 210), (1500, 1840, 260), (1230, 2120, 320), (300, 2010, 240), (1950, 1980, 230), (940, 1560, 120), (1820, 1600, 140)]:
        h = w * 0.11
        g = cairo.LinearGradient(0, y - h, 0, y + h)
        g.add_color_stop_rgba(0, 0.18, 0.12, 0.3, 0.75); g.add_color_stop_rgba(1, 0.03, 0.03, 0.07, 0.75)
        c.set_source(g); ell(c, x, y, w, h); c.fill()
        c.set_source_rgba(0.6, 0.45, 0.8, 0.08); c.set_line_width(1.5); ell(c, x, y, w, h); c.stroke()
        out.append((x, y, w, h))
    return out


def lamp_post(c, px, py, hx, hy, col):
    """Lampadaire de cité : mât conique, crosse courbe, tête plate allongée."""
    def pole():
        c.move_to(px - 13, py); c.line_to(px - 7, hy + 60); c.line_to(px + 7, hy + 60); c.line_to(px + 13, py); c.close_path()
    piece(c, pole, (0.17, 0.17, 0.22), lw=3, shadow=False)
    c.set_source_rgba(1, 1, 1, 0.08); c.rectangle(px - 6, hy + 60, 3, py - hy - 60); c.fill()
    piece(c, lambda: rrect(c, px - 20, py - 60, 40, 60, 6), (0.15, 0.15, 0.2), lw=3, shadow=False)          # socle
    sgn = 1 if hx > px else -1
    c.set_source_rgb(*INK); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(px, hy + 62); c.curve_to(px, hy + 5, px + sgn * 30, hy - 8, hx - sgn * 40, hy - 6); c.stroke()
    c.set_source_rgb(0.17, 0.17, 0.22); c.set_line_width(8)
    c.move_to(px, hy + 62); c.curve_to(px, hy + 5, px + sgn * 30, hy - 8, hx - sgn * 40, hy - 6); c.stroke()
    piece(c, lambda: (c.move_to(hx - 70, hy - 18), c.line_to(hx + 70, hy - 18), c.curve_to(hx + 80, hy - 18, hx + 80, hy + 4, hx + 66, hy + 6),
                      c.line_to(hx - 66, hy + 6), c.curve_to(hx - 80, hy + 4, hx - 80, hy - 18, hx - 70, hy - 18), c.close_path()), (0.2, 0.2, 0.26), lw=3, shadow=False)
    piece(c, lambda: rrect(c, hx - 58, hy + 2, 116, 10, 5), lit(col, 1.0), lw=2, shadow=False)                # verrine


def build_near():
    c = cairo.Context(K.BG)
    # barres d'HLM (de gauche à droite) : la trouée au centre laisse voir les tours, derrière la tête du héros
    barre(c, -80, 1340, 580, 520, 101, side_left=False, side=70, hall_x=200, stair_x=380)
    barre(c, 1300, 1340, 470, 600, 102, side_left=True, side=80, hall_x=1520, stair_x=1380)
    barre(c, 1800, 1340, 460, 480, 103, side_left=True, side=50, hall_x=2060)
    fence_and_bushes(c)
    # props au pied du muret
    container(c, 690, 1392, (0.12, 0.32, 0.2), (0.85, 0.7, 0.15))
    container(c, 790, 1392, (0.22, 0.24, 0.28), (0.18, 0.2, 0.25))
    caddie(c, 1205, 1394)
    # panneau « parking réservé aux résidents » (signalétique, permise)
    piece(c, lambda: c.rectangle(1004, 1196, 8, 196), (0.5, 0.5, 0.55), lw=2, shadow=False)
    piece(c, lambda: rrect(c, 958, 1150, 100, 66, 6), (0.12, 0.28, 0.65), lw=3, shadow=False)
    c.set_source_rgb(1, 1, 1); c.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(46)
    e = c.text_extents("P"); c.move_to(1008 - e.x_advance / 2, 1200); c.show_text("P")
    c.set_font_size(9); e = c.text_extents("RÉSIDENTS"); c.move_to(1008 - e.x_advance / 2, 1211); c.show_text("RÉSIDENTS")
    asphalt(c)
    bay_lines(c)
    manhole(c, 1300, 2210, 70)
    K.PUDDLES2 = puddles(c)
    for (px, py, hx, hy, col, _) in LAMPS2:                              # lampadaires sur le trottoir, donc DERRIÈRE les voitures
        lamp_post(c, px, py, hx, hy, col)
    # voitures garées : mêmes places que parking.py (le pote assis sur le coffre en dépend), + une au fond
    K.draw_car(c, 1720, 1440, 820, "hatch", (0.2, 0.08, 0.1), True)       # Clio bordeaux, plus loin
    K.draw_car(c, 560, 1430, 1040, "hatch", (0.07, 0.07, 0.09), True)     # golf noire
    K.draw_car(c, 1930, 1425, 1080, "suv", (0.55, 0.56, 0.6), False)
    for (x, w) in ((560, 1040), (1930, 1080)):                           # ombre portée sous les voitures + reflet du lampadaire sur la carrosserie
        c.save(); c.translate(x, 1434); c.scale(1, 0.09); glow(c, 0, 0, w * 0.55, (0, 0, 0), 0.7); c.restore()
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    c.set_source_rgba(1, 0.85, 0.6, 0.18); c.set_line_width(5); c.move_to(300, 1305); c.curve_to(420, 1290, 600, 1288, 760, 1300); c.stroke()
    c.set_source_rgba(0.85, 0.9, 1, 0.22); c.move_to(1700, 1290); c.curve_to(1850, 1272, 2050, 1275, 2200, 1290); c.stroke()
    c.restore()
    scooter(c, 1460, 1400, face_right=False)


# ============================================================================ lumières vivantes
BEAM_K = 8                                                                  # faisceaux pré-rendus en basse définition puis agrandis = bords vraiment doux


def make_beam(hx, hy, col):
    sm = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW // BEAM_K, WH // BEAM_K)
    b = cairo.Context(sm); b.scale(1 / BEAM_K, 1 / BEAM_K)
    top, bot = hy + 10, 1620
    b.move_to(hx - 55, top); b.line_to(hx + 55, top); b.line_to(hx + 470, bot); b.line_to(hx - 470, bot); b.close_path()
    g = cairo.RadialGradient(hx, top, 0, hx, top, bot - top + 120)
    g.add_color_stop_rgba(0, *col, 0.34); g.add_color_stop_rgba(0.5, *col, 0.12); g.add_color_stop_rgba(1, *col, 0.0)
    b.set_source(g); b.fill()
    b.save(); b.translate(hx, 1570); b.scale(1, 0.2); glow(b, 0, 0, 600, col, 0.3); glow(b, 0, 0, 280, col, 0.22); b.restore()   # flaque de lumière au sol
    return sm


BEAMS = [make_beam(hx, hy, col) for (_, _, hx, hy, col, _) in LAMPS2]


def lamp_lights(c, t):
    """Faisceaux doux (pré-rendus flous), halo de la tête, flaque de lumière ovale au sol."""
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    for i, (px, py, hx, hy, col, k) in enumerate(LAMPS2):
        fl = 1.0
        if i == 0:                                                       # le lampadaire de gauche grésille de temps en temps
            fl = 0.8 + 0.2 * (math.sin(t * 17) > -0.3) * (1 if int(t * 1.3) % 7 else 0.55)
        kk = k * fl
        c.save(); c.scale(BEAM_K, BEAM_K); c.set_source_surface(BEAMS[i], 0, 0); c.get_source().set_filter(cairo.FILTER_BILINEAR)
        c.paint_with_alpha(min(1.0, 0.75 * kk)); c.restore()
        glow(c, hx, hy + 8, 190, col, 0.32 * kk)
        glow(c, hx, hy + 8, 55, (1, 1, 0.95), 0.65 * kk)
    c.restore()


def world_extras_back(c, t):
    """Phares qui passent derrière le muret, reflets des lampadaires dans les flaques et sur le bitume mouillé."""
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    per = 7.3
    u = ((t + 2.0) % per) / 2.6
    if u <= 1:
        x = -400 + u * (WW + 800)
        c.save(); c.translate(x, 1330); c.scale(1, 0.22); glow(c, 0, 0, 420, (1, 0.95, 0.8), 0.28); c.restore()
        glow(c, x + 60, 1322, 40, (1, 1, 0.9), 0.7)
        for (sx, sw) in ((-80, 580), (1300, 470)):                       # balayage des phares sur le bas des façades
            if sx < x < sx + sw + 300:
                c.save(); c.translate(x - 120, 1250); c.scale(1, 0.4); glow(c, 0, 0, 260, (1, 0.95, 0.85), 0.07); c.restore()
    for i, (px, py, hx, hy, col, k) in enumerate(LAMPS2):               # traînée verticale de reflet sur le bitume
        for q in range(12):
            y = 1640 + q * 48
            w = 30 + 10 * math.sin(t * 3 + q * 1.7 + i)
            a = 0.13 * k * (1 - q / 12)
            c.save(); c.translate(hx + 7 * math.sin(t * 2.3 + q), y); c.scale(1, 0.16); glow(c, 0, 0, w * 2.4, col, a); c.restore()
    for (x, y, w, h) in getattr(K, "PUDDLES2", []):                    # dans chaque flaque : reflet net de la tête la plus proche, qui tremble
        hx, hy, col = min(((L[2], L[3], L[4]) for L in LAMPS2), key=lambda L: abs(L[0] - x))
        rx = x + (hx - x) * 0.25 + 4 * math.sin(t * 2.1 + x)
        c.save(); ell(c, x, y, w, h); c.clip()
        c.save(); c.translate(rx, y); c.scale(1, 0.35); glow(c, 0, 0, w * 0.5, col, 0.35); c.restore()
        c.set_source_rgba(1, 1, 1, 0.12); c.set_line_width(1.5)
        for q in range(3):
            yy = y - h * 0.4 + q * h * 0.4 + 2 * math.sin(t * 3 + q + x)
            c.move_to(x - w * 0.6, yy); c.line_to(x + w * 0.6, yy); c.stroke()
        c.restore()
    c.restore()


def dust(c, t):
    """Poussière / bruine dans les faisceaux."""
    r = random.Random(5)
    for i, (px, py, hx, hy, col, k) in enumerate(LAMPS2):
        for q in range(18):
            ph = r.uniform(0, 100); sp = r.uniform(0.05, 0.14)
            yy = hy + 40 + ((ph * 40 + t * 400 * sp) % 1000)
            spread = (yy - hy) / 1060 * 330
            xx = hx + spread * math.sin(ph + t * sp)
            c.set_source_rgba(*col, 0.32 * k * (1 - (yy - hy) / 1100)); circle(c, xx, yy, 2.2); c.fill()


def foreground(c, t):
    """Potelets anti-stationnement flous au premier plan (cadre le plan large)."""
    for (x, y) in ((790, 1990), (1420, 2010)):
        for k in range(7, 0, -1):
            c.set_source_rgba(0.05, 0.04, 0.08, 0.18); rrect(c, x - 44 - k * 6, y - 300 - k * 6, 88 + k * 12, 520 + k * 12, 40 + k * 6); c.fill()
        c.set_source_rgba(0.09, 0.08, 0.12, 0.92); rrect(c, x - 42, y - 296, 84, 520, 40); c.fill()
        c.set_source_rgba(0.75, 0.75, 0.8, 0.4); c.rectangle(x - 42, y - 230, 84, 18); c.fill()          # bague métal
        c.set_source_rgba(1, 0.82, 0.55, 0.12); rrect(c, x - 36, y - 290, 20, 500, 10); c.fill()



# ============================================================================ assis : jambes refaites (11 déc., retour Noë « les genoux !!! »)
# persos.seated (utilisé par parking.py) pose une ellipse sombre sur chaque genou = deux boules noires.
# Ici (charte §2) : même pose détendue (genoux ouverts, une jambe allongée), mais la cuisse en raccourci a du volume
# (dessus éclairé, dessous dans l'ombre) et finit en genou d'un seul tenant ; le genou se lit par un reflet doux et
# deux plis courts ; son ombre tombe sur le haut du tibia ; le tibia s'affine vers la cheville. persos.py intouché.
import persos as PS
_seated_orig = PS.seated


def _hull(c, A, ra, B, rb):
    """Contour d'un tronc de cône vu de face : deux cercles reliés par leurs tangentes extérieures."""
    dx, dy = B[0] - A[0], B[1] - A[1]
    d = max(1e-3, math.hypot(dx, dy))
    ang = math.atan2(dy, dx)
    k = math.acos(max(-1.0, min(1.0, (ra - rb) / d)))
    c.new_sub_path()
    c.arc(A[0], A[1], ra, ang + k, ang - k + 2 * math.pi)
    c.arc(B[0], B[1], rb, ang - k, ang + k)
    c.close_path()


def _leg(c, sx, knee, foot, pants, shoes):
    """sx = -1 gauche / +1 droite. La cuisse sort de sous le bas de la veste (y=-14) et finit en genou arrondi."""
    kx, ky = knee
    # tibia d'abord (le genou passe devant)
    ankle = (foot[0], foot[1] + 4)
    def shin():
        _hull(c, (kx, ky + 6), 28, ankle, 20)
    g = cairo.LinearGradient(0, ky, 0, ankle[1])
    g.add_color_stop_rgb(0, *lit(pants, 0.8)); g.add_color_stop_rgb(0.35, *lit(pants, 1.05)); g.add_color_stop_rgb(1, *lit(pants, 0.92))
    piece(c, shin, g, lw=3.5, shadow=False)
    c.save(); shin(); c.clip()
    gs = cairo.LinearGradient(0, ky + 20, 0, ky + 70)
    gs.add_color_stop_rgba(0, 0, 0, 0, 0.5); gs.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(gs); c.rectangle(-300, ky, 600, 90); c.fill(); c.restore()
    K.sneaker(c, foot[0] + sx * 4, foot[1] + 26, sx, shoes)
    # cuisse en raccourci, d'un seul tenant avec le genou
    ox, ix = kx + sx * 36, kx - sx * 34                 # bord extérieur / intérieur du genou
    def thigh():
        c.move_to(sx * 4, -16); c.line_to(sx * 90, -16)
        c.curve_to(sx * 98, 10, ox + sx * 6, ky - 24, ox, ky)
        c.curve_to(ox - sx * 4, ky + 26, kx + sx * 16, ky + 34, kx, ky + 34)
        c.curve_to(kx - sx * 18, ky + 34, ix + sx * 2, ky + 22, ix, ky)
        c.curve_to(ix - sx * 2, ky - 26, sx * 4, 10, sx * 4, -16); c.close_path()
    g = cairo.LinearGradient(0, -16, 0, ky + 34)
    g.add_color_stop_rgb(0, *lit(pants, 1.15)); g.add_color_stop_rgb(0.45, *lit(pants, 1.5, 0.03)); g.add_color_stop_rgb(0.8, *lit(pants, 1.2, 0.015)); g.add_color_stop_rgb(1, *lit(pants, 0.75))
    piece(c, thigh, g, lw=3.5, shadow=False)
    c.save(); thigh(); c.clip()
    c.save(); c.translate(kx + sx * 2, ky + 2); c.scale(1, 0.6)                          # reflet doux de la rotule
    gg = cairo.RadialGradient(0, 0, 0, 0, 0, 30); gg.add_color_stop_rgba(0, 1, 1, 1, 0.14); gg.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(gg); c.arc(0, 0, 30, 0, 2 * math.pi); c.fill(); c.restore()
    gi = cairo.LinearGradient(sx * 4, 0, sx * 30, 0)                                      # intérieur de cuisse dans l'ombre
    gi.add_color_stop_rgba(0, 0, 0, 0, 0.35); gi.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(gi); c.rectangle(-300, -20, 600, 200); c.fill()
    c.restore()
    c.set_source_rgba(*INK, 0.6); c.set_line_width(2.4); c.set_line_cap(cairo.LINE_CAP_ROUND)   # 2 plis courts du genou plié
    c.move_to(ix + sx * 8, ky - 14); c.curve_to(ix + sx * 14, ky - 8, ix + sx * 18, ky - 2, ix + sx * 20, ky + 8); c.stroke()
    c.move_to(ox - sx * 8, ky - 16); c.curve_to(ox - sx * 12, ky - 8, ox - sx * 14, ky - 2, ox - sx * 14, ky + 6); c.stroke()


def seated(c, p, t, shade=1.0, legs="avant", bag=False):
    if legs != "avant" or p.get("back") or bag:
        return _seated_orig(c, p, t, shade, legs, bag)
    c.save(); c.translate(0, 262)
    PS.person(c, dict(p, x=0, y=0, s=1.0), t, shade, legs=False)
    c.restore()
    pants = lit(p["pants"], shade)
    # même pose que persos.seated : jambe gauche repliée pied écarté, jambe droite allongée vers l'avant
    # 12 déc. : pieds sous les genoux (avant : pieds écartés en dehors = jambes arquées)
    _leg(c, -1, (-62, 52), (-70, 170), pants, p["shoes"])
    _leg(c, 1, (62, 56), (74, 166), pants, p["shoes"])


K.seated = seated


# ============================================================================ le joueur de foot (12 déc., « le pied du gars qui tient la balle est tordu »)
# persos.person lève la jambe qui frappe vers le haut et l'extérieur et accroche dessous une semelle verticale :
# le pied a l'air retourné. Ici : le talon part DERRIÈRE la jambe (tibia replié derrière la cuisse, caché en partie),
# la basket pointe vers le bas, on n'en voit que l'avant qui dépasse à côté du genou. persos.py intouché.
_person_orig = PS.person


def _foot_kick_legs(c, p, q, shade):
    k = q["kick"]
    pants = lit(p["pants"], shade * 1.12, 0.012)
    st = p.get("stance", 1.0)
    c.save(); c.scale(1, 0.18); glow(c, 0, 0, 150, (0, 0, 0), 0.55); c.restore()
    # jambe qui frappe (droite, sx=1) : dessinée d'abord, elle est derrière l'autre
    hip, knee = (38, -262), (50 + 6 * k, -150 - 12 * k)
    ank = (knee[0] + 14 + 16 * k, knee[1] - 20 - 70 * k)          # le tibia remonte derrière la cuisse
    c.save(); c.translate(*ank); c.rotate(math.pi / 2 - 0.25)      # basket pointe vers le bas, talon vers le haut
    PS.sneaker(c, 36, 0, 1, p["shoes"]); c.restore()
    PS.chain(c, [(knee, ank, 56, 50)], lit(pants, 0.8))
    PS.chain(c, [(hip, knee, 66, 58)], pants)
    PS.folds(c, [((20, -150), (40, -130), (62, -140))], (0, 0, 0), 0.3, 3)
    # jambe d'appui (gauche), identique à persos
    sx = -1
    hip, knee, ank = (sx * 38, -262), (sx * (44 + 6 * st), -140), (sx * (44 + 10 * st), -44)
    PS.chain(c, [(hip, knee, 66, 58), (knee, ank, 58, 50)], pants)
    PS.folds(c, [((sx * 20, -150), (sx * 40, -130), (sx * 62, -140)), ((sx * 22, -80), (sx * 44, -64), (sx * 64, -76))], (0, 0, 0), 0.3, 3)
    PS.chain(c, [((ank[0], ank[1] - 6), (ank[0], ank[1] + 4), 60, 60)], lit(pants, 0.85), 3)
    PS.sneaker(c, ank[0] + sx * 2, ank[1] + 32, sx, p["shoes"])


def person(c, p, t, shade=1.0, legs=True):
    if p.get("role") != "foot" or not legs or p.get("view") in ("profil",) or p.get("back") or p.get("stripe"):
        return _person_orig(c, p, t, shade, legs)
    q = PS.pose(p, t)
    if q["kick"] <= 0:
        return _person_orig(c, p, t, shade, legs)
    s_ = p.get("s", 1.0)
    c.save(); c.translate(p.get("x", 0), p.get("y", 0)); c.scale(s_, s_)
    if p.get("view") == "3/4":
        c.scale(0.87, 1)
    _foot_kick_legs(c, p, q, shade)
    c.restore()
    return _person_orig(c, p, t, shade, False)


K.person = person

# ============================================================================ branchement
clear(K.FAR); clear(K.BG)
build_far(); build_near()
K.FAR_B, K.BG_B = K.blurred(K.FAR, 6), K.blurred(K.BG, 4)
K.lamp_lights, K.world_extras_back, K.dust, K.foreground = lamp_lights, world_extras_back, dust, foreground

if __name__ == "__main__":
    K.main()
