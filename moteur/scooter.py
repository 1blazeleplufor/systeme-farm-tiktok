"""Scooter T-Max à Rotterdam (12 déc. 2026, idée d'un viewer reprise par Noë).

Même scène que la voiture (Rotterdam la nuit, un gars + une fille), mais sur un gros scooter type T-Max
(maxi-scooter sportif : double optique LED en V, bulle haute, selle à deux niveaux, feux arrière en T).
On importe cut.py SANS le modifier (persos, look, danse, décors de Rotterdam) et on remplace la liste de plans :
  D  : poursuite de dos (caméra derrière le scooter, la route et le pont Érasme devant)
  P  : profil (travelling latéral, décors de Rotterdam qui défilent : Markthal, port, Willemsbrug)
  F  : face (caméra qui recule devant le scooter, phares, les deux visages)
Charte de Noë : persos tout en noir, gants noirs (poings = forme pleine + 3 petits plis de mains.py),
cuisses posées sur la selle avec du volume, pieds à plat sur le plancher / les repose-pieds, aucun texte de paroles.

Usage (comme cut.py) : python3 moteur/scooter.py sortie.mp4 60   (dans un dossier avec drive.npz + extract.wav)
"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("VILLE", "rotterdam")
import cairo
import numpy as np
import cut as M
import mains as MA

P, S, RT = M.P, M.S, M.RT
from scene import glow, frame_val, INK, W, H

piece, circle = M.piece, M.circle

# ---- charte : persos tout en noir ----
BLACK_D = M.DRV_COLS["noir"]
BLACK_G = (0.12, 0.115, 0.14)
GLOVE = (0.1, 0.1, 0.12)
JEAN = (0.08, 0.08, 0.1)
SHOE_D = (0.93, 0.93, 0.94)   # baskets blanches (accessoire autorisé)
SHOE_G = (0.08, 0.08, 0.09)
HELMET = (0.07, 0.07, 0.085)

# T-Max : noir mat avec reflets pétrole, touches bronze (fourche, jantes)
BODY = (0.085, 0.09, 0.105)
BODY_HI = (0.2, 0.24, 0.28)
BRONZE = (0.72, 0.52, 0.26)
TAIL = (1.0, 0.12, 0.16)
HEAD = (0.85, 0.93, 1.0)


def lit(col, f, add=0.0):
    return tuple(min(1.0, max(0.0, v * f + add)) for v in col)


def bass(t):
    return frame_val(S.BASS, t)


def poly(c, pts, close=True):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    if close:
        c.close_path()


def smooth(c, pts, close=True, tension=0.5):
    """Courbe lisse (Catmull-Rom) qui passe par tous les points."""
    n = len(pts)
    seq = pts + pts[:3] if close else [pts[0]] + pts + [pts[-1]]
    c.move_to(*seq[1] if close else pts[0])
    rng = range(1, n + 1) if close else range(1, n)
    for i in rng:
        p0, p1, p2, p3 = seq[i - 1], seq[i], seq[i + 1], seq[i + 2]
        c1 = (p1[0] + (p2[0] - p0[0]) * tension / 3, p1[1] + (p2[1] - p0[1]) * tension / 3)
        c2 = (p2[0] - (p3[0] - p1[0]) * tension / 3, p2[1] - (p3[1] - p1[1]) * tension / 3)
        c.curve_to(*c1, *c2, *p2)
    if close:
        c.close_path()


def vgrad(y0, y1, stops):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for o, col in stops:
        g.add_color_stop_rgba(o, *col) if len(col) == 4 else g.add_color_stop_rgb(o, *col)
    return g


def hgrad(x0, x1, stops):
    g = cairo.LinearGradient(x0, 0, x1, 0)
    for o, col in stops:
        g.add_color_stop_rgba(o, *col) if len(col) == 4 else g.add_color_stop_rgb(o, *col)
    return g


def taper(c, a, b, w0, w1, col, lw=3.5, shadow=True, bulge=0.0):
    """Membre en volume : forme fuselée de a (largeur w0) à b (largeur w1), bouts arrondis, rondeur `bulge` côté gauche."""
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    nx, ny = -math.sin(ang), math.cos(ang)
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    wm = (w0 + w1) / 2 * (1 + bulge)

    def build():
        c.move_to(a[0] + nx * w0 / 2, a[1] + ny * w0 / 2)
        c.curve_to(mx + nx * wm / 2 - math.cos(ang) * L * 0.2, my + ny * wm / 2 - math.sin(ang) * L * 0.2,
                   mx + nx * wm / 2 + math.cos(ang) * L * 0.2, my + ny * wm / 2 + math.sin(ang) * L * 0.2,
                   b[0] + nx * w1 / 2, b[1] + ny * w1 / 2)
        c.arc_negative(b[0], b[1], w1 / 2, ang + math.pi / 2, ang - math.pi / 2)
        c.curve_to(mx - nx * wm / 2 + math.cos(ang) * L * 0.2, my - ny * wm / 2 + math.sin(ang) * L * 0.2,
                   mx - nx * wm / 2 - math.cos(ang) * L * 0.2, my - ny * wm / 2 - math.sin(ang) * L * 0.2,
                   a[0] - nx * w0 / 2, a[1] - ny * w0 / 2)
        c.arc_negative(a[0], a[1], w0 / 2, ang - math.pi / 2, ang + math.pi / 2)
        c.close_path()
    g = cairo.LinearGradient(mx - nx * wm / 2, my - ny * wm / 2, mx + nx * wm / 2, my + ny * wm / 2)
    g.add_color_stop_rgb(0, *lit(col, 1.35, 0.04)); g.add_color_stop_rgb(0.45, *col); g.add_color_stop_rgb(1, *lit(col, 0.7))
    piece(c, build, g, lw=lw, shadow=shadow)


def shoe(c, heel, toe, col, h=26, side=None):
    """Basket vue de profil, posée à plat : talon -> pointe, semelle claire."""
    ang = math.atan2(toe[1] - heel[1], toe[0] - heel[0])
    L = math.hypot(toe[0] - heel[0], toe[1] - heel[1])
    c.save(); c.translate(*heel); c.rotate(ang)

    def up():
        c.move_to(-4, 0); c.curve_to(-8, -h * 0.9, 4, -h * 1.35, L * 0.3, -h * 1.25)
        c.curve_to(L * 0.6, -h * 1.1, L * 0.9, -h * 0.85, L + 6, -h * 0.15); c.line_to(L + 6, 0); c.close_path()
    piece(c, up, col, lw=3)
    c.rectangle(-6, -1, L + 13, 9); c.set_source_rgb(*lit(col, 0.6, 0.35) if col[0] < 0.5 else (0.75, 0.74, 0.78)); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()
    c.move_to(L * 0.25, -h * 1.0); c.line_to(L * 0.55, -h * 0.72); c.set_source_rgba(*INK, 0.5); c.set_line_width(2); c.stroke()
    c.restore()


def glove(c, wrist, ang, size, mirror=False):
    """Gant noir en poing (bibliothèque mains.py, poing = silhouette pleine + plis)."""
    MA.main_poing(c, wrist, ang, size, GLOVE, mirror=mirror, ow=20)


# ---------------------------------------------------------------- persos : on réutilise ceux de cut.py
def make_riders():
    d = M.Cut("driver", 0, 0, 1.0); g = M.Cut("girl", 0, 0, 1.0)
    d.coat, g.coat = BLACK_D, BLACK_G
    if g.style == "chignon":  # un chignon ne tient pas sous un casque : queue de cheval qui sort dessous
        g.style = "queue"
    return d, g


DRV, GRL = make_riders()


def head_transform(c, who, t, x, y, k):
    """Même repère que Cut.draw_face (tête face caméra), pour poser le casque par-dessus."""
    p = who.pose(t)
    lg = 0.07 * math.sin(t * 11) if getattr(who, "_expr", "") == "laugh" else 0
    c.translate(x + p["lean"] * 0.5, y + 10 * k * p["nod"]); c.rotate(p["rot"] * 0.6 + lg)
    return p


def face_only(c, who, t, x, y, k):
    """Visage de cut.py sans le buste (le buste est dessiné à part, assis sur le scooter)."""
    o = who.draw_outfit
    who.draw_outfit = lambda *a, **kw: None
    try:
        who.draw_face(c, t, x, y, k)
    finally:
        who.draw_outfit = o


def helmet_front(c, who, t, x, y, k):
    """Casque jet noir mat, visière relevée : couvre le crâne et les oreilles, le visage reste visible."""
    c.save(); head_transform(c, who, t, x, y, k)

    def shell():
        c.save(); c.translate(0, -28 * k); c.scale(184 * k, 192 * k); c.new_sub_path(); c.arc(0, 0, 1, math.pi * 0.06, math.pi * 0.94); c.restore()
        c.save(); c.translate(0, -28 * k); c.scale(184 * k, 192 * k); c.arc_negative(0, 0, 1, math.pi * 0.94, math.pi * 0.06); c.restore()
    def opening():
        c.move_to(-136 * k, 210 * k); c.line_to(-136 * k, -40 * k)
        c.curve_to(-136 * k, -105 * k, -90 * k, -110 * k, 0, -112 * k)
        c.curve_to(90 * k, -110 * k, 136 * k, -105 * k, 136 * k, -40 * k); c.line_to(136 * k, 210 * k); c.close_path()

    def body():
        c.save(); c.translate(0, -28 * k); c.scale(184 * k, 192 * k); c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    # ombre portée
    c.save(); c.translate(6, 7); c.rectangle(-300 * k, -300 * k, 600 * k, 432 * k); c.clip()
    body(); opening(); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.set_source_rgba(0, 0, 0, 0.35); c.fill(); c.restore()
    c.save(); c.rectangle(-300 * k, -300 * k, 600 * k, 432 * k); c.clip()
    body(); opening(); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    g = cairo.RadialGradient(-60 * k, -150 * k, 10 * k, 0, -30 * k, 230 * k)
    g.add_color_stop_rgb(0, *lit(HELMET, 1, 0.22)); g.add_color_stop_rgb(0.45, *lit(HELMET, 1, 0.05)); g.add_color_stop_rgb(1, *HELMET)
    c.set_source(g); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3.5); c.stroke()
    c.restore()
    # bas du casque (bord droit sur les joues)
    # mousse du bord de l'ouverture
    c.save(); c.rectangle(-300 * k, -300 * k, 600 * k, 430 * k); c.clip(); body(); c.clip()
    opening(); c.set_line_width(16 * k); c.set_source_rgb(0.16, 0.15, 0.18); c.stroke(); c.restore()
    # visière relevée, teintée, avec un reflet néon
    def visor():
        c.move_to(-160 * k, -96 * k); c.curve_to(-120 * k, -205 * k, 120 * k, -205 * k, 160 * k, -96 * k)
        c.curve_to(110 * k, -150 * k, -110 * k, -150 * k, -160 * k, -96 * k); c.close_path()
    piece(c, visor, vgrad(-200 * k, -100 * k, [(0, (0.22, 0.2, 0.32)), (1, (0.05, 0.05, 0.08))]), lw=3, shadow=False)
    c.move_to(-110 * k, -158 * k); c.curve_to(-60 * k, -182 * k, 40 * k, -184 * k, 90 * k, -165 * k)
    c.set_source_rgba(*P.AMB1, 0.55); c.set_line_width(4 * k); c.stroke()
    # liseré discret + jugulaire
    c.move_to(-178 * k, -40 * k); c.curve_to(-170 * k, -160 * k, -90 * k, -215 * k, 0, -219 * k)
    c.set_source_rgba(1, 1, 1, 0.12); c.set_line_width(5 * k); c.stroke()
    for sx in (-1, 1):
        c.move_to(sx * 132 * k, 125 * k); c.curve_to(sx * 110 * k, 175 * k, sx * 50 * k, 190 * k, 0, 192 * k)
    c.set_source_rgba(0.05, 0.05, 0.06, 0.9); c.set_line_width(5 * k); c.stroke()
    c.restore()


def head_front(c, who, t, x, y, k):
    face_only(c, who, t, x, y, k)
    helmet_front(c, who, t, x, y, k)


# ---------------------------------------------------------------- décor : route vers l'avant, prolongée jusqu'en bas
def road_forward(c, t, dy=0):
    c.save(); c.translate(0, dy)
    P.draw_outside_forward(c, t)
    # prolongement de la chaussée sous le bas de la vue d'origine (z < 0.8)
    a, b = P.proj(-10.5, 1.3, 0.8), P.proj(5.5, 1.3, 0.8)
    c.move_to(*a); c.line_to(*b); c.line_to(b[0] + 900, H + 400); c.line_to(a[0] - 900, H + 400); c.close_path()
    c.set_source(vgrad(a[1], H, [(0, (0.1, 0.08, 0.14)), (1, (0.06, 0.05, 0.09))])); c.fill()
    off = (t * P.SPEED) % 8
    for i in range(3):
        z1 = i * 8 - off + 1
        for X in (-1.8, 1.8):
            zz1, zz2 = max(0.32, z1), z1 + 3
            if zz2 > 0.8 and zz1 < 0.8:
                p1, p2, p3, p4 = P.proj(X - 0.08, 1.3, min(zz2, 0.8)), P.proj(X + 0.08, 1.3, min(zz2, 0.8)), P.proj(X + 0.08, 1.3, zz1), P.proj(X - 0.08, 1.3, zz1)
                poly(c, [p1, p2, p3, p4]); c.set_source_rgba(1, 1, 0.9, 0.7); c.fill()
    c.restore()


# ---------------------------------------------------------------- plan D : de dos
def tmax_rear(c, t, cx, gy, bob):
    """Arrière du T-Max (vu de dos, légèrement en plongée)."""
    y = gy - bob
    # ombre au sol + reflet rouge des feux
    c.save(); c.translate(cx, gy + 6); c.scale(260, 34); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(0, 0, 0, 0.55); c.fill()
    glow(c, cx, gy + 30, 260, TAIL, 0.25 + 0.15 * bass(t))
    # pneu arrière (large, gomme)
    def tire():
        P.rrect(c, cx - 62, y - 210, 124, 214, 46)
    piece(c, tire, hgrad(cx - 62, cx + 62, [(0, (0.03, 0.03, 0.04)), (0.5, (0.13, 0.13, 0.15)), (1, (0.03, 0.03, 0.04))]))
    for i in range(6):
        yy = y - 190 + ((i * 36 + t * 900) % 200)
        c.move_to(cx - 40, yy); c.line_to(cx + 40, yy); c.set_source_rgba(0, 0, 0, 0.5); c.set_line_width(4); c.stroke()
    # bras oscillant / garde-boue + support de plaque
    def hugger():
        smooth(c, [(cx - 78, y - 160), (cx, y - 205), (cx + 78, y - 160), (cx + 70, y - 135), (cx, y - 170), (cx - 70, y - 135)])
    piece(c, hugger, BODY, lw=3)
    # pot d'échappement (côté droit)
    def pot():
        P.rrect(c, cx + 95, y - 205, 96, 150, 38)
    c.move_to(cx + 60, y - 200); c.line_to(cx + 140, y - 285); c.set_source_rgb(*INK); c.set_line_width(22); c.stroke()
    c.move_to(cx + 60, y - 200); c.line_to(cx + 140, y - 285); c.set_source_rgb(0.18, 0.18, 0.2); c.set_line_width(14); c.stroke()
    piece(c, pot, hgrad(cx + 95, cx + 191, [(0, (0.2, 0.2, 0.23)), (0.45, (0.55, 0.55, 0.6)), (1, (0.12, 0.12, 0.14))]))
    c.arc(cx + 143, y - 92, 26, 0, 2 * math.pi); c.set_source_rgb(0.04, 0.04, 0.05); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    # coque arrière : large en haut (sous la selle), effilée vers le bas
    def cowl():
        smooth(c, [(cx - 205, y - 470), (cx, y - 500), (cx + 205, y - 470), (cx + 190, y - 380), (cx + 120, y - 300),
                   (cx, y - 282), (cx - 120, y - 300), (cx - 190, y - 380)])
    piece(c, cowl, hgrad(cx - 205, cx + 205, [(0, lit(BODY, 0.8)), (0.3, BODY_HI), (0.55, BODY), (1, lit(BODY, 0.7))]))
    # arête centrale + pans sculptés
    c.move_to(cx, y - 497); c.line_to(cx, y - 290); c.set_source_rgba(1, 1, 1, 0.07); c.set_line_width(3); c.stroke()
    for sx in (-1, 1):
        c.move_to(cx + sx * 40, y - 470); c.curve_to(cx + sx * 150, y - 455, cx + sx * 175, y - 400, cx + sx * 110, y - 315)
        c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(3); c.stroke()
    # feux arrière LED en T (deux lames inclinées + barre centrale)
    k_on = 0.85 + 0.15 * bass(t)
    for sx in (-1, 1):
        pts = [(cx + sx * 30, y - 425), (cx + sx * 175, y - 448), (cx + sx * 168, y - 428), (cx + sx * 30, y - 405)]
        poly(c, pts); c.set_source_rgb(0.25, 0.02, 0.04); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()
        c.move_to(cx + sx * 36, y - 415); c.line_to(cx + sx * 165, y - 437)
        c.set_source_rgba(*TAIL, k_on); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        glow(c, cx + sx * 110, y - 428, 120, TAIL, 0.35 * k_on)
    c.rectangle(cx - 9, y - 418, 18, 90); c.set_source_rgba(*TAIL, 0.9 * k_on); c.fill()
    glow(c, cx, y - 380, 90, TAIL, 0.3 * k_on)
    # clignos arrière
    for sx in (-1, 1):
        P.rrect(c, cx + sx * 150 - 14, y - 330, 28, 14, 6); c.set_source_rgb(0.9, 0.55, 0.15); c.fill()
    # plaque (vierge, néerlandaise jaune)
    P.rrect(c, cx - 70, y - 262, 140, 52, 6); c.set_source_rgb(0.98, 0.82, 0.1); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    P.rrect(c, cx - 64, y - 256, 16, 40, 3); c.set_source_rgb(0.15, 0.25, 0.65); c.fill()
    glow(c, cx, y - 270, 50, (1, 1, 0.9), 0.25)
    # poignée passager (arceau) de chaque côté
    for sx in (-1, 1):
        c.move_to(cx + sx * 200, y - 470); c.curve_to(cx + sx * 240, y - 500, cx + sx * 240, y - 530, cx + sx * 200, y - 545)
        c.set_source_rgb(*INK); c.set_line_width(16); c.stroke()
        c.move_to(cx + sx * 200, y - 470); c.curve_to(cx + sx * 240, y - 500, cx + sx * 240, y - 530, cx + sx * 200, y - 545)
        c.set_source_rgb(0.25, 0.25, 0.28); c.set_line_width(9); c.stroke()


def tmax_rear_front_parts(c, t, cx, gy, bob):
    """Ce qu'on voit du T-Max devant les persos depuis l'arrière : guidon, rétros, haut de la bulle."""
    y = gy - bob
    # bulle (on en voit le haut, au-delà du pilote)
    def bulle():
        smooth(c, [(cx - 150, y - 790), (cx, y - 830), (cx + 150, y - 790), (cx + 120, y - 730), (cx - 120, y - 730)])
    c.save(); bulle(); c.set_source_rgba(0.5, 0.55, 0.75, 0.25); c.fill_preserve(); c.set_source_rgba(*INK, 0.8); c.set_line_width(3); c.stroke(); c.restore()
    # rétros sur tiges
    for sx in (-1, 1):
        bx, by = cx + sx * 205, y - 760
        mx, my = cx + sx * 300, y - 905
        c.move_to(bx, by); c.line_to(mx, my); c.set_source_rgb(*INK); c.set_line_width(13); c.stroke()
        c.move_to(bx, by); c.line_to(mx, my); c.set_source_rgb(0.2, 0.2, 0.23); c.set_line_width(7); c.stroke()

        def mir(mx=mx, my=my, sx=sx):
            smooth(c, [(mx - 70, my - 8), (mx - 20, my - 44), (mx + 70, my - 38), (mx + 78, my + 8), (mx + 10, my + 28), (mx - 62, my + 20)])
        c.save(); c.translate(mx, my); c.scale(sx, 1); c.translate(-mx, -my)
        piece(c, mir, hgrad(mx - 70, mx + 78, [(0, BODY_HI), (1, BODY)]), lw=3)
        c.restore()
    # guidon
    c.move_to(cx - 240, y - 735); c.curve_to(cx - 120, y - 760, cx + 120, y - 760, cx + 240, y - 735)
    c.set_source_rgb(*INK); c.set_line_width(20); c.stroke()
    c.move_to(cx - 240, y - 735); c.curve_to(cx - 120, y - 760, cx + 120, y - 760, cx + 240, y - 735)
    c.set_source_rgb(0.22, 0.22, 0.25); c.set_line_width(12); c.stroke()


def rider_back(c, t, who, cx, base, k, arms=None, legs=None):
    """Perso de dos (corps + tête de cut.py), casque jet par-dessus."""
    who.cx, who.base, who.k = cx, base, k
    p = who.pose(t)
    if arms:
        arms(p)
    p = who.draw_back(c, t)
    nx, ny = who.neck(p)
    c.save(); c.translate(nx, ny); c.rotate(p["rot"]); c.translate(0, 14 * k * p["nod"])
    hy = -105 * k
    # casque vu de dos : coque ronde, bord bas droit sur la nuque, liseré
    def shell():
        c.move_to(-150 * k, hy + 72 * k)
        c.curve_to(-170 * k, hy - 40 * k, -130 * k, hy - 160 * k, 0, hy - 160 * k)
        c.curve_to(130 * k, hy - 160 * k, 170 * k, hy - 40 * k, 150 * k, hy + 72 * k)
        c.curve_to(70 * k, hy + 96 * k, -70 * k, hy + 96 * k, -150 * k, hy + 72 * k); c.close_path()
    g = cairo.RadialGradient(-50 * k, hy - 100 * k, 10 * k, 0, hy, 200 * k)
    g.add_color_stop_rgb(0, *lit(HELMET, 1, 0.22)); g.add_color_stop_rgb(0.5, *lit(HELMET, 1, 0.05)); g.add_color_stop_rgb(1, *HELMET)
    piece(c, shell, g)
    c.move_to(0, hy - 158 * k); c.line_to(0, hy + 90 * k); c.set_source_rgba(1, 1, 1, 0.08); c.set_line_width(6 * k); c.stroke()
    c.move_to(-130 * k, hy + 30 * k); c.curve_to(-60 * k, hy + 55 * k, 60 * k, hy + 55 * k, 130 * k, hy + 30 * k)
    c.set_source_rgba(*(P.AMB1 if who.kind == "girl" else P.AMB2), 0.6); c.set_line_width(5 * k); c.stroke()
    # liseré de contre-jour sur le haut du casque
    c.arc(0, hy - 6 * k, 156 * k, math.pi * 1.08, math.pi * 1.92)
    c.set_source_rgba(1, 0.82, 0.55, 0.75); c.set_line_width(6 * k); c.stroke()
    c.arc(0, hy - 6 * k, 156 * k, math.pi * 1.3, math.pi * 1.7)
    c.set_source_rgba(1, 0.95, 0.85, 0.8); c.set_line_width(3 * k); c.stroke()
    c.restore()
    return p


# ---------------------------------------------------------------- plan D : de dos (v2, 12 déc. : la v1 était « super moche »)
def _rear_tire(c, t, cx, y):
    def tire():
        P.rrect(c, cx - 82, y - 255, 164, 262, 64)
    piece(c, tire, hgrad(cx - 82, cx + 82, [(0, (0.02, 0.02, 0.025)), (0.3, (0.1, 0.1, 0.12)), (0.55, (0.15, 0.15, 0.17)), (1, (0.02, 0.02, 0.025))]))
    c.save(); P.rrect(c, cx - 82, y - 255, 164, 262, 64); c.clip()
    for i in range(8):  # rainures qui défilent
        yy = y - 250 + ((i * 34 + t * 700) % 270)
        c.move_to(cx - 60, yy); c.line_to(cx - 15, yy + 12); c.move_to(cx + 60, yy); c.line_to(cx + 15, yy + 12)
        c.set_source_rgba(0, 0, 0, 0.55); c.set_line_width(5); c.stroke()
    c.restore()


def _rear_exhaust(c, cx, y):
    # bride + silencieux anguleux côté droit, fixé au bras oscillant
    c.move_to(cx + 70, y - 205); c.line_to(cx + 150, y - 215); c.set_source_rgb(*INK); c.set_line_width(24); c.stroke()
    c.move_to(cx + 70, y - 205); c.line_to(cx + 150, y - 215); c.set_source_rgb(0.2, 0.2, 0.22); c.set_line_width(15); c.stroke()

    def can():
        poly(c, [(cx + 128, y - 290), (cx + 238, y - 278), (cx + 250, y - 150), (cx + 222, y - 112), (cx + 140, y - 118), (cx + 118, y - 160)])
    piece(c, can, hgrad(cx + 118, cx + 250, [(0, (0.14, 0.14, 0.16)), (0.45, (0.5, 0.5, 0.55)), (0.7, (0.3, 0.3, 0.33)), (1, (0.1, 0.1, 0.12))]))
    for i, (r, col) in enumerate(((30, (0.05, 0.05, 0.06)), (21, (0.02, 0.02, 0.02)))):
        c.arc(cx + 183, y - 195, r, 0, 2 * math.pi); c.set_source_rgb(*col); c.fill()
    c.arc(cx + 183, y - 195, 30, 0, 2 * math.pi); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    c.move_to(cx + 135, y - 270); c.line_to(cx + 230, y - 260); c.set_source_rgba(1, 1, 1, 0.25); c.set_line_width(3); c.stroke()


def _rear_cowl(c, t, cx, y):
    """Coque arrière vue de dos : large sous la selle, pointe effilée, feux LED en T, support de plaque."""
    # flancs bas (sous la selle, vers le bras oscillant)
    def flanks():
        smooth(c, [(cx - 215, y - 540), (cx + 215, y - 540), (cx + 175, y - 400), (cx + 105, y - 300), (cx, y - 285), (cx - 105, y - 300), (cx - 175, y - 400)], tension=0.4)
    piece(c, flanks, hgrad(cx - 215, cx + 215, [(0, lit(BODY, 0.55)), (0.25, BODY), (0.5, lit(BODY, 0.8)), (0.75, BODY), (1, lit(BODY, 0.5))]))
    # garde-boue + support de plaque (bras qui sort sous la pointe)
    def hugger():
        smooth(c, [(cx - 95, y - 262), (cx, y - 300), (cx + 95, y - 262), (cx + 88, y - 238), (cx, y - 272), (cx - 88, y - 238)], tension=0.4)
    piece(c, hugger, lit(BODY, 0.8), lw=3)
    c.move_to(cx, y - 440); c.line_to(cx, y - 352); c.set_source_rgb(*INK); c.set_line_width(26); c.stroke()
    c.move_to(cx, y - 440); c.line_to(cx, y - 352); c.set_source_rgb(0.12, 0.12, 0.14); c.set_line_width(17); c.stroke()
    P.rrect(c, cx - 78, y - 365, 156, 60, 7); c.set_source_rgb(0.98, 0.82, 0.1); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    P.rrect(c, cx - 71, y - 358, 18, 46, 3); c.set_source_rgb(0.15, 0.25, 0.65); c.fill()
    glow(c, cx, y - 370, 70, (1, 1, 0.9), 0.25)
    for sx in (-1, 1):  # clignos sur le support
        c.move_to(cx + sx * 40, y - 405); c.line_to(cx + sx * 110, y - 418); c.set_source_rgb(*INK); c.set_line_width(9); c.stroke()
        P.rrect(c, cx + sx * 112 - 15, y - 428, 30, 18, 7); c.set_source_rgb(0.95, 0.6, 0.15); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()
    # pointe arrière (sous la selle passager) : forme en flèche
    def tail():
        smooth(c, [(cx - 250, y - 640), (cx, y - 668), (cx + 250, y - 640), (cx + 225, y - 575), (cx + 120, y - 498), (cx, y - 470),
                   (cx - 120, y - 498), (cx - 225, y - 575)], tension=0.4)
    piece(c, tail, vgrad(y - 668, y - 470, [(0, BODY_HI), (0.18, lit(BODY, 1.3)), (0.6, BODY), (1, lit(BODY, 0.6))]))
    # arêtes sculptées
    for sx in (-1, 1):
        c.move_to(cx + sx * 240, y - 628); c.curve_to(cx + sx * 190, y - 600, cx + sx * 140, y - 540, cx + sx * 60, y - 500)
        c.set_source_rgba(1, 1, 1, 0.13); c.set_line_width(3); c.stroke()
    c.move_to(cx, y - 664); c.line_to(cx, y - 475); c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(3); c.stroke()
    # feux arrière LED : deux lames en V + barre centrale (le « T »)
    on = 0.85 + 0.15 * bass(t)
    for sx in (-1, 1):
        poly(c, [(cx + sx * 22, y - 560), (cx + sx * 175, y - 602), (cx + sx * 165, y - 578), (cx + sx * 26, y - 538)])
        c.set_source_rgb(0.22, 0.02, 0.04); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()
        c.move_to(cx + sx * 32, y - 552); c.line_to(cx + sx * 162, y - 588)
        c.set_source_rgba(*TAIL, on); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        glow(c, cx + sx * 100, y - 572, 130, TAIL, 0.35 * on)
    P.rrect(c, cx - 9, y - 560, 18, 72, 6); c.set_source_rgba(*TAIL, 0.95 * on); c.fill()
    glow(c, cx, y - 525, 90, TAIL, 0.35 * on)


def _seat_rear(c, cx, y):
    # selle passager vue de dos + poignées passager
    for sx in (-1, 1):
        c.move_to(cx + sx * 232, y - 650); c.curve_to(cx + sx * 275, y - 670, cx + sx * 280, y - 720, cx + sx * 245, y - 740)
        c.set_source_rgb(*INK); c.set_line_width(17); c.stroke()
        c.move_to(cx + sx * 232, y - 650); c.curve_to(cx + sx * 275, y - 670, cx + sx * 280, y - 720, cx + sx * 245, y - 740)
        c.set_source_rgb(0.28, 0.28, 0.31); c.set_line_width(9); c.stroke()

    def seat():
        smooth(c, [(cx - 238, y - 655), (cx - 200, y - 700), (cx + 200, y - 700), (cx + 238, y - 655), (cx, y - 640)], tension=0.4)
    piece(c, seat, vgrad(y - 700, y - 640, [(0, (0.17, 0.16, 0.18)), (1, (0.05, 0.05, 0.06))]), lw=3)
    c.move_to(cx - 205, y - 680); c.curve_to(cx - 80, y - 692, cx + 80, y - 692, cx + 205, y - 680)
    c.set_dash([8, 6]); c.set_source_rgba(*BRONZE, 0.7); c.set_line_width(2); c.stroke(); c.set_dash([])


def _calf_back(c, cx, y, sx):
    """Jambe de la passagère vue de dos : genou sur le côté, mollet qui descend, basket sur le repose-pied."""
    hip = (cx + sx * 140, y - 700)
    knee = (cx + sx * 238, y - 772)
    ankle = (cx + sx * 292, y - 545)
    # repose-pied passager (déplié) sous la basket
    P.rrect(c, cx + sx * 300 - 48, y - 512, 96, 18, 7); c.set_source_rgb(0.22, 0.22, 0.25); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()
    taper(c, knee, ankle, 88, 60, JEAN, bulge=0.12)
    taper(c, hip, knee, 104, 90, JEAN, bulge=0.1)
    # basket vue de dos : talon arrondi, semelle claire
    def heel():
        smooth(c, [(ankle[0] - 40, y - 560), (ankle[0] + 40, y - 560), (ankle[0] + 46, y - 515), (ankle[0] - 46, y - 515)], tension=0.35)
    piece(c, heel, SHOE_G, lw=3)
    c.move_to(ankle[0] - 44, y - 519); c.line_to(ankle[0] + 44, y - 519); c.set_source_rgb(0.75, 0.74, 0.78); c.set_line_width(7); c.stroke()
    P.rrect(c, ankle[0] - 9, y - 556, 18, 22, 4); c.set_source_rgb(0.85, 0.85, 0.9); c.fill()


def _bars_back(c, t, y, drv_x):
    """Guidon, rétros et poings gantés du pilote (vus de dos, derrière lui)."""
    gl, gr = (215, y - 1050), (865, y - 1050)
    # rétros sur tiges
    for (gx, gy_), sx in ((gl, -1), (gr, 1)):
        bx, by = gx + sx * -40, gy_ - 8
        mx, my = gx + sx * 40, gy_ - 175
        c.move_to(bx, by); c.line_to(mx, my); c.set_source_rgb(*INK); c.set_line_width(12); c.stroke()
        c.move_to(bx, by); c.line_to(mx, my); c.set_source_rgb(0.22, 0.22, 0.25); c.set_line_width(6); c.stroke()

        def mir(mx=mx, my=my):
            smooth(c, [(mx - 58, my - 5), (mx - 15, my - 34), (mx + 58, my - 28), (mx + 64, my + 8), (mx + 8, my + 24), (mx - 50, my + 18)])
        c.save(); c.translate(mx, my); c.scale(sx, 1); c.translate(-mx, -my)
        piece(c, mir, hgrad(mx - 58, mx + 64, [(0, BODY_HI), (1, BODY)]), lw=3)
        c.restore()
    # haut de la bulle qui dépasse derrière le pilote
    def bulle():
        smooth(c, [(drv_x - 170, y - 1105), (drv_x - 60, y - 1165), (drv_x + 120, y - 1160), (drv_x + 200, y - 1100), (drv_x + 20, y - 1080)], tension=0.4)
    c.save(); bulle(); c.set_source_rgba(0.45, 0.5, 0.72, 0.3); c.fill_preserve(); c.set_source_rgba(*INK, 0.8); c.set_line_width(3); c.stroke(); c.restore()
    # guidon
    for lw_, col in ((22, INK), (13, (0.2, 0.2, 0.23))):
        c.move_to(gl[0] - 25, gl[1] + 4); c.curve_to(380, y - 1085, 680, y - 1085, gr[0] + 25, gr[1] + 4)
        c.set_source_rgb(*col); c.set_line_width(lw_); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    return gl, gr


def _rim_shoulders(c, who, col=(1, 0.82, 0.55)):
    p = who.pose(0)
    pts = who.body_pts(dict(p, lean=0, nod=0))
    k = who.k
    (sx0, sy0), (sx1, _) = pts[1], pts[2]
    for side in (-1, 1):
        x0 = sx0 - 30 * k if side < 0 else sx1 + 30 * k
        c.move_to(x0, sy0 + 40 * k); c.curve_to(x0 - side * 10 * k, sy0 + 5 * k, x0 - side * 50 * k, sy0 - 8 * k, x0 - side * 95 * k, sy0 - 8 * k)
        c.set_source_rgba(*col, 0.6); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()


def shot_back(c, t):
    bob = 5 * bass(t) + 2 * math.sin(t * 9)
    road_forward(c, t, dy=-330)
    cx, gy = 540, 1850
    y = gy - bob
    # ombre au sol + lueur rouge des feux sur le bitume mouillé
    c.save(); c.translate(cx, gy + 4); c.scale(330, 40); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(0, 0, 0, 0.6); c.fill()
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, cx, gy + 20, 300, TAIL, 0.16 + 0.08 * bass(t))
    for i in range(5):
        c.rectangle(cx - 70 + i * 34, gy + 20, 10, 70 + (i % 2) * 30); c.set_source_rgba(*TAIL, 0.12); c.fill()
    c.restore()
    _rear_tire(c, t, cx, gy)
    _rear_exhaust(c, cx, y)
    # ---- pilote, devant, décalé à gauche (on le voit à côté de la passagère) ----
    xd = 410
    gl, gr = _bars_back(c, t, y, xd)

    def drv_arms(p):
        nx = xd + p["lean"] * 0.3
        k = 0.8
        # bras gauche : épaule -> coude écarté -> poing sur la poignée
        sh, el = (nx - 100 * k, y - 1235), (nx - 175, y - 1135)
        taper(c, sh, el, 76, 66, BLACK_D)
        taper(c, el, (gl[0] + 30, gl[1] + 10), 66, 54, BLACK_D)
        glove(c, (gl[0] + 30, gl[1] + 8), math.pi + 0.35, 62, mirror=True)
        # bras droit : part derrière la passagère et ressort vers la poignée droite
        sh2, el2 = (nx + 100 * k, y - 1235), (nx + 300, y - 1125)
        taper(c, sh2, el2, 76, 66, BLACK_D)
        taper(c, el2, (gr[0] - 30, gr[1] + 10), 66, 54, BLACK_D)
        glove(c, (gr[0] - 30, gr[1] + 8), -0.35, 62)
    rider_back(c, t, DRV, xd, y - 1000, 0.8, arms=drv_arms)

    # ---- passagère, plus près, centrée ----
    for sx in (-1, 1):
        _calf_back(c, cx + 20, y, sx)

    def grl_arms(p):
        for sx in (-1, 1):  # bras qui entourent la taille du pilote : on voit le haut des bras, les mains sont devant lui
            sh = (cx + 20 + sx * 108, y - 1010)
            el = (cx + 20 + sx * 150, y - 875)
            taper(c, sh, el, 70, 62, BLACK_G)
            taper(c, el, (cx + 20 + sx * 112, y - 845), 60, 54, BLACK_G)
    rider_back(c, t, GRL, cx + 20, y - 690, 1.0, arms=grl_arms)

    # hanches et cuisses posées sur la selle (le jean déborde un peu de chaque côté)
    def hips():
        smooth(c, [(cx + 20 - 170, y - 700), (cx + 20, y - 718), (cx + 20 + 170, y - 700), (cx + 20 + 150, y - 668), (cx + 20 - 150, y - 668)], tension=0.4)
    piece(c, hips, JEAN, lw=3, shadow=False)
    for sx in (-1, 1):  # bas du dos de la veste qui tombe sur la ceinture
        pass
    _seat_rear(c, cx, y)
    _rear_cowl(c, t, cx, y)
    # contre-jour : lumière de la ville devant eux qui souligne casques et épaules
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, 470, y - 1350, 520, (1, 0.8, 0.55), 0.10)
    glow(c, 540, y - 1150, 420, (0.55, 0.65, 1), 0.06)
    c.restore()


# ---------------------------------------------------------------- plan F : de face
def tmax_front(c, t, cx, gy, bob, part):
    y = gy - bob
    if part == "low":
        c.save(); c.translate(cx, gy + 8); c.scale(250, 30); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(0, 0, 0, 0.5); c.fill()
        # pneu avant
        def tire():
            P.rrect(c, cx - 44, y - 270, 88, 274, 40)
        piece(c, tire, hgrad(cx - 44, cx + 44, [(0, (0.03, 0.03, 0.04)), (0.5, (0.14, 0.14, 0.16)), (1, (0.03, 0.03, 0.04))]))
        for i in range(6):
            yy = y - 250 + ((i * 46 - t * 900) % 260)
            c.move_to(cx - 28, yy); c.line_to(cx + 28, yy); c.set_source_rgba(0, 0, 0, 0.5); c.set_line_width(4); c.stroke()
        # fourche inversée bronze + étriers
        for sx in (-1, 1):
            def fork(sx=sx):
                P.rrect(c, cx + sx * 66 - 17, y - 470, 34, 360, 12)
            piece(c, fork, hgrad(cx + sx * 66 - 17, cx + sx * 66 + 17, [(0, lit(BRONZE, 0.6)), (0.4, lit(BRONZE, 1.2, 0.05)), (1, lit(BRONZE, 0.55))]), lw=3)
            P.rrect(c, cx + sx * 66 - 22, y - 175, 44, 70, 10); c.set_source_rgb(0.15, 0.15, 0.17); c.fill_preserve()
            c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
        # garde-boue avant
        def fender():
            smooth(c, [(cx - 60, y - 250), (cx, y - 300), (cx + 60, y - 250), (cx + 46, y - 225), (cx, y - 262), (cx - 46, y - 225)])
        piece(c, fender, BODY, lw=3)
        return
    # tablier avant en V, très agressif
    def apron():
        smooth(c, [(cx - 250, y - 760), (cx - 120, y - 800), (cx + 120, y - 800), (cx + 250, y - 760), (cx + 210, y - 610),
                   (cx + 120, y - 380), (cx, y - 320), (cx - 120, y - 380), (cx - 210, y - 610)], tension=0.35)
    piece(c, apron, hgrad(cx - 250, cx + 250, [(0, lit(BODY, 0.75)), (0.35, BODY_HI), (0.5, BODY), (0.65, BODY_HI), (1, lit(BODY, 0.7))]))
    # arête centrale et entrée d'air en boomerang
    c.move_to(cx, y - 800); c.line_to(cx, y - 380); c.set_source_rgba(1, 1, 1, 0.06); c.set_line_width(3); c.stroke()
    def intake():
        poly(c, [(cx - 34, y - 700), (cx + 34, y - 700), (cx + 22, y - 470), (cx, y - 440), (cx - 22, y - 470)])
    piece(c, intake, vgrad(y - 700, y - 440, [(0, (0.02, 0.02, 0.03)), (1, (0.08, 0.08, 0.1))]), lw=2.5, shadow=False)
    for i in range(6):
        c.move_to(cx - 26 + i * 0.5, y - 670 + i * 38); c.line_to(cx + 26 - i * 0.5, y - 670 + i * 38)
    c.set_source_rgba(0.4, 0.4, 0.45, 0.5); c.set_line_width(2); c.stroke()
    # double optique LED (lames inclinées) + gros halo
    on = 0.9 + 0.1 * bass(t)
    for sx in (-1, 1):
        pts = [(cx + sx * 40, y - 625), (cx + sx * 215, y - 700), (cx + sx * 200, y - 660), (cx + sx * 50, y - 592)]
        poly(c, pts); c.set_source_rgb(0.1, 0.12, 0.18); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
        c.move_to(cx + sx * 55, y - 610); c.line_to(cx + sx * 200, y - 675)
        c.set_source_rgba(*HEAD, on); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        glow(c, cx + sx * 130, y - 640, 230, HEAD, 0.45 * on)
        # feu de position (sourcil LED)
        c.move_to(cx + sx * 70, y - 680); c.line_to(cx + sx * 225, y - 740)
        c.set_source_rgba(1, 1, 1, 0.85); c.set_line_width(4); c.stroke()
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, cx, y - 600, 520, (0.5, 0.6, 0.8), 0.28 * on)
    c.restore()
    # clignos
    for sx in (-1, 1):
        P.rrect(c, cx + sx * 238 - 12, y - 600, 24, 30, 6); c.set_source_rgb(0.9, 0.55, 0.15); c.fill()


def shot_front(c, t):
    bob = 5 * bass(t) + 2 * math.sin(t * 9 + 1)
    road_forward(c, t, dy=-260)
    # vitesse : traînées des lampadaires
    for i in range(6):
        x = (i * 211 + t * 700) % 1300 - 100
        c.move_to(x, 300 + (i * 97) % 300); c.line_to(x + 160, 300 + (i * 97) % 300)
        c.set_source_rgba(1, 0.8, 0.5, 0.15); c.set_line_width(3); c.stroke()
    cx, gy = 540, 1880
    y = gy - bob
    tmax_front(c, t, cx, gy - 70, bob, "low")
    # passagère : derrière l'épaule droite du pilote (plus loin -> plus petite, plus haut)
    xg, yg, kg = cx + 150, y - 1240, 0.52
    DRV.cx = cx
    def torso(x, top, w, h, col):
        def b():
            smooth(c, [(x - w * 0.42, top), (x + w * 0.42, top), (x + w * 0.55, top + h * 0.5), (x + w * 0.5, top + h), (x - w * 0.5, top + h), (x - w * 0.55, top + h * 0.5)], tension=0.4)
        piece(c, b, hgrad(x - w / 2, x + w / 2, [(0, lit(col, 0.8)), (0.5, lit(col, 1.08, 0.03)), (1, lit(col, 0.75))]))
    torso(xg, yg + 95, 230, 330, BLACK_G)
    head_front(c, GRL, t, xg, yg, kg)
    # pilote
    xd, yd, kd = cx - 30, y - 1170, 0.6
    torso(xd, yd + 115, 330, 420, BLACK_D)
    # col montant zippé
    def collar():
        smooth(c, [(xd - 60, yd + 100), (xd + 60, yd + 100), (xd + 70, yd + 150), (xd - 70, yd + 150)])
    piece(c, collar, lit(BLACK_D, 1.4, 0.05), lw=2.5, shadow=False)
    c.move_to(xd, yd + 150); c.line_to(xd, yd + 530); c.set_source_rgb(0.5, 0.5, 0.55); c.set_line_width(3); c.stroke()
    head_front(c, DRV, t, xd, yd, kd)
    # bras du pilote vers les poignées
    sh_y = yd + 180
    for sx in (-1, 1):
        sh = (xd + sx * 140, sh_y)
        el = (xd + sx * 215, sh_y + 150)
        hd = (cx + sx * 265, y - 820)
        taper(c, sh, el, 70, 60, BLACK_D)
        taper(c, el, hd, 60, 48, BLACK_D)
    tmax_front(c, t, cx, gy, bob, "high")
    # bulle teintée devant le buste
    def bulle():
        smooth(c, [(cx - 170, y - 790), (cx - 135, y - 1000), (cx, y - 1040), (cx + 135, y - 1000), (cx + 170, y - 790)], close=True, tension=0.3)
    c.save(); bulle(); c.set_source(vgrad(y - 1040, y - 790, [(0, (0.25, 0.3, 0.5, 0.35)), (1, (0.05, 0.06, 0.1, 0.55))])); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(3.5); c.stroke(); c.restore()
    c.move_to(cx - 90, y - 1000); c.line_to(cx - 40, y - 820); c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(10); c.stroke()
    # guidon, rétros, poings gantés sur les poignées
    for sx in (-1, 1):
        bx, by = cx + sx * 170, y - 810
        mx, my = cx + sx * 330, y - 1010
        c.move_to(bx, by); c.line_to(mx, my); c.set_source_rgb(*INK); c.set_line_width(14); c.stroke()
        c.move_to(bx, by); c.line_to(mx, my); c.set_source_rgb(0.22, 0.22, 0.25); c.set_line_width(8); c.stroke()
        def mir(mx=mx, my=my):
            smooth(c, [(mx - 70, my - 6), (mx - 15, my - 42), (mx + 72, my - 34), (mx + 80, my + 10), (mx + 8, my + 30), (mx - 62, my + 22)])
        c.save(); c.translate(mx, my); c.scale(sx, 1); c.translate(-mx, -my)
        piece(c, mir, hgrad(mx - 70, mx + 80, [(0, BODY_HI), (1, BODY)]), lw=3); c.restore()
        c.move_to(cx + sx * 160, y - 805); c.line_to(cx + sx * 300, y - 820); c.set_source_rgb(*INK); c.set_line_width(22); c.stroke()
        c.move_to(cx + sx * 160, y - 805); c.line_to(cx + sx * 300, y - 820); c.set_source_rgb(0.15, 0.15, 0.17); c.set_line_width(14); c.stroke()
        # poing ganté vu de face : serre la poignée, doigts enroulés vers nous
        glove(c, (cx + sx * 232, y - 855), math.pi / 2 + sx * 0.25, 70, mirror=sx > 0)


# ---------------------------------------------------------------- plan P : profil (le scooter va vers la droite)
def wheel_side(c, x, y, r, t):
    def tire():
        circle(c, x, y, r)
    piece(c, tire, (0.05, 0.05, 0.06))
    c.arc(x, y, r * 0.72, 0, 2 * math.pi); c.set_source_rgb(0.02, 0.02, 0.025); c.fill()
    # jante bronze à 5 doubles branches (qui tourne)
    rot = -t * 18
    c.save(); c.translate(x, y); c.rotate(rot)
    c.arc(0, 0, r * 0.7, 0, 2 * math.pi); c.set_source_rgb(*lit(BRONZE, 0.85)); c.set_line_width(r * 0.07); c.stroke()
    for i in range(5):
        a = i * 2 * math.pi / 5
        for da in (-0.09, 0.09):
            c.move_to(r * 0.16 * math.cos(a + da * 2), r * 0.16 * math.sin(a + da * 2)); c.line_to(r * 0.68 * math.cos(a + da), r * 0.68 * math.sin(a + da))
        c.set_source_rgb(*BRONZE); c.set_line_width(r * 0.07); c.stroke()
    c.restore()
    # flou de vitesse sur la jante
    c.arc(x, y, r * 0.5, 0, 2 * math.pi); c.set_source_rgba(0.1, 0.08, 0.06, 0.25); c.fill()
    c.arc(x, y, r * 0.17, 0, 2 * math.pi); c.set_source_rgb(0.25, 0.25, 0.28); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    # disque de frein
    c.arc(x, y, r * 0.48, 0, 2 * math.pi); c.set_source_rgba(0.7, 0.7, 0.75, 0.35); c.set_line_width(r * 0.09); c.stroke()


def tmax_side(c, t, ox, gy, bob, part):
    """T-Max de profil (vu côté gauche, nez vers la droite). ox = axe roue arrière ; gy = sol."""
    R = 118
    xr, xf = ox, ox + 590
    yw = gy - R
    y0 = gy - bob  # carrosserie suspendue
    def X(v):
        return ox + v

    def Y(v):
        return y0 - v
    if part == "back":
        for xx in (xr, xf):
            c.save(); c.translate(xx, gy + 5); c.scale(150, 16); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
            c.set_source_rgba(0, 0, 0, 0.5); c.fill()
        wheel_side(c, xr, yw, R, t)
        wheel_side(c, xf, yw, R, t)
        # bras oscillant + carter moteur
        def arm():
            smooth(c, [(X(-30), Y(150)), (X(200), Y(190)), (X(330), Y(175)), (X(320), Y(110)), (X(180), Y(95)), (X(-20), Y(95))], tension=0.4)
        piece(c, arm, hgrad(X(-30), X(330), [(0, (0.2, 0.2, 0.22)), (1, (0.1, 0.1, 0.12))]))
        c.arc(X(0), Y(118), 24, 0, 2 * math.pi); c.set_source_rgb(0.3, 0.3, 0.33); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
        # fourche avant (bronze) inclinée
        def fork():
            poly(c, [(X(585), Y(118)), (X(611), Y(122)), (X(545), Y(420)), (X(515), Y(414))])
        piece(c, fork, BRONZE, lw=3)
        def caliper():
            P.rrect(c, X(560), Y(175), 46, 62, 10)
        piece(c, caliper, (0.15, 0.15, 0.17), lw=2.5, shadow=False)
        # garde-boue avant
        def fender():
            c.arc_negative(xf, yw, R + 14, -0.35, -math.pi + 0.55); c.arc(xf, yw, R + 4, -math.pi + 0.55, -0.35); c.close_path()
        piece(c, fender, BODY, lw=3)
        # pot d'échappement côté droit : on n'en voit que le bout sous la coque
        return
    # ---- carrosserie principale ----
    # coque arrière + flanc sous la selle
    def rear_body():
        smooth(c, [(X(-150), Y(370)), (X(-60), Y(395)), (X(120), Y(390)), (X(260), Y(345)), (X(330), Y(250)), (X(300), Y(200)),
                   (X(150), Y(205)), (X(40), Y(240)), (X(-90), Y(290)), (X(-160), Y(330))], tension=0.45)
    piece(c, rear_body, vgrad(Y(395), Y(200), [(0, BODY_HI), (0.25, BODY), (1, lit(BODY, 0.7))]))
    # garde-boue arrière / support de plaque
    def hugger():
        poly(c, [(X(-150), Y(320)), (X(-205), Y(260)), (X(-195), Y(245)), (X(-135), Y(300))])
    piece(c, hugger, BODY, lw=3)
    P.rrect(c, X(-232), Y(268), 22, 56, 4); c.set_source_rgb(0.98, 0.82, 0.1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()
    # feu arrière (lame rouge)
    c.move_to(X(-150), Y(362)); c.line_to(X(-80), Y(378)); c.set_source_rgb(*TAIL); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    glow(c, X(-150), Y(362), 110, TAIL, 0.5)
    # flèche de flanc sculptée
    c.move_to(X(-110), Y(330)); c.curve_to(X(40), Y(320), X(180), Y(300), X(300), Y(230))
    c.set_source_rgba(1, 1, 1, 0.09); c.set_line_width(4); c.stroke()
    c.move_to(X(-60), Y(300)); c.curve_to(X(60), Y(280), X(160), Y(255), X(260), Y(212))
    c.set_source_rgba(0, 0, 0, 0.4); c.set_line_width(3); c.stroke()
    # plancher pilote (repose-pieds plat puis partie inclinée devant) + tunnel central
    def floor():
        poly(c, [(X(290), Y(262)), (X(470), Y(262)), (X(545), Y(305)), (X(560), Y(285)), (X(520), Y(200)), (X(470), Y(150)), (X(300), Y(150)), (X(255), Y(200))])
    piece(c, floor, vgrad(Y(305), Y(150), [(0, BODY_HI), (0.15, BODY), (1, lit(BODY, 0.6))]))
    c.move_to(X(292), Y(258)); c.line_to(X(470), Y(258)); c.line_to(X(543), Y(300)); c.set_source_rgb(0.32, 0.32, 0.36); c.set_line_width(5); c.stroke()
    # tablier avant (côté jambes) + carénage avant pointu, d'un seul bloc
    def front_body():
        smooth(c, [(X(545), Y(305)), (X(520), Y(430)), (X(545), Y(560)), (X(640), Y(530)), (X(720), Y(430)), (X(760), Y(385)),
                   (X(720), Y(330)), (X(660), Y(250)), (X(580), Y(190)), (X(540), Y(220))], tension=0.4)
    piece(c, front_body, hgrad(X(520), X(760), [(0, lit(BODY, 0.75)), (0.5, BODY_HI), (1, BODY)]))
    c.move_to(X(560), Y(540)); c.curve_to(X(620), Y(470), X(680), Y(420), X(735), Y(385)); c.set_source_rgba(1, 1, 1, 0.1); c.set_line_width(4); c.stroke()
    # optique (lame LED) + halo devant
    c.move_to(X(680), Y(420)); c.line_to(X(740), Y(388)); c.set_source_rgba(*HEAD, 0.95); c.set_line_width(9); c.stroke()
    glow(c, X(760), Y(390), 160, HEAD, 0.4)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    g = cairo.LinearGradient(X(740), 0, X(1100), 0); g.add_color_stop_rgba(0, *HEAD, 0.22); g.add_color_stop_rgba(1, *HEAD, 0)
    poly(c, [(X(740), Y(400)), (X(1100), Y(470)), (X(1100), Y(60)), (X(740), Y(370))]); c.set_source(g); c.fill()
    c.restore()
    # clignotant
    P.rrect(c, X(655), Y(455), 30, 12, 5); c.set_source_rgb(0.9, 0.55, 0.15); c.fill()
    # bulle haute teintée
    def bulle():
        poly(c, [(X(560), Y(555)), (X(640), Y(525)), (X(595), Y(700)), (X(560), Y(705))])
    c.save(); bulle(); c.set_source(vgrad(Y(705), Y(525), [(0, (0.3, 0.35, 0.55, 0.35)), (1, (0.08, 0.08, 0.14, 0.6))])); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(3); c.stroke(); c.restore()


def seat_side(c, ox, y0):
    def X(v):
        return ox + v

    def Y(v):
        return y0 - v
    # selle à deux niveaux : passager plus haut, butée lombaire pour le pilote
    def seat():
        smooth(c, [(X(-120), Y(395)), (X(80), Y(428)), (X(185), Y(436)), (X(215), Y(470)), (X(250), Y(440)),
                   (X(400), Y(410)), (X(450), Y(395)), (X(430), Y(375)), (X(200), Y(385)), (X(-110), Y(375))], tension=0.35)
    piece(c, seat, vgrad(Y(470), Y(375), [(0, (0.16, 0.15, 0.17)), (1, (0.05, 0.05, 0.06))]))
    # surpiqûres bronze
    c.move_to(X(-90), Y(400)); c.curve_to(X(40), Y(420), X(150), Y(425), X(195), Y(430))
    c.move_to(X(260), Y(425)); c.curve_to(X(330), Y(412), X(390), Y(402), X(430), Y(392))
    c.set_dash([8, 6]); c.set_source_rgba(*BRONZE, 0.7); c.set_line_width(2); c.stroke(); c.set_dash([])


def shot_profile_scene(scene):
    def f(c, t):
        bob = 4 * bass(t) + 1.5 * math.sin(t * 8)
        P._SCENE = scene
        RT.shot_window_scene(c, t, 1)
        # chaussée au premier plan, qui file vers la gauche
        c.rectangle(0, 1430, W, H - 1430); c.set_source(vgrad(1430, H, [(0, (0.11, 0.09, 0.15)), (1, (0.04, 0.035, 0.06))])); c.fill()
        c.rectangle(0, 1430, W, 10); c.set_source_rgb(0.2, 0.17, 0.25); c.fill()
        for k_ in range(6):
            x = (k_ * 260 - t * 1500) % 1560 - 240
            c.rectangle(x, 1760, 140, 12); c.set_source_rgba(1, 1, 0.9, 0.55); c.fill()
        for k_ in range(10):  # reflets mouillés des lumières
            x = (k_ * 137 - t * 1500) % 1370 - 140
            c.rectangle(x, 1470 + (k_ * 53) % 250, 90, 4); c.set_source_rgba(*S.WARM[k_ % 4], 0.25); c.fill()
        draw_profile_scooter(c, t, 170, 1700, bob)
    return f


def draw_profile_scooter(c, t, ox, gy, bob):
    y0 = gy - bob

    def X(v):
        return ox + v

    def Y(v):
        return y0 - v
    pd, pg = DRV.pose(t), GRL.pose(t)
    nd, ng = pd["nod"] * 6, pg["nod"] * 6
    tmax_side(c, t, ox, gy, bob, "back")
    # --- bras gauche (côté loin) du pilote, vers la poignée gauche : derrière la carrosserie
    tmax_side(c, t, ox, gy, bob, "body")
    seat_side(c, ox, y0)
    # ---- passagère (assise plus haut, derrière) ----
    hip_g = (X(120), Y(445))
    sh_g = (X(170) + pg["lean"] * 0.2, Y(700) + ng)
    # buste
    def torso_g():
        smooth(c, [(hip_g[0] - 70, hip_g[1] + 10), (hip_g[0] - 80, hip_g[1] - 120), (sh_g[0] - 62, sh_g[1] + 30), (sh_g[0] - 20, sh_g[1] - 10),
                   (sh_g[0] + 50, sh_g[1] + 5), (sh_g[0] + 75, sh_g[1] + 100), (hip_g[0] + 85, hip_g[1] - 40), (hip_g[0] + 70, hip_g[1] + 10)], tension=0.4)
    piece(c, torso_g, hgrad(hip_g[0] - 80, hip_g[0] + 90, [(0, lit(BLACK_G, 0.75)), (0.5, lit(BLACK_G, 1.15, 0.03)), (1, lit(BLACK_G, 0.85))]))
    # ---- pilote ----
    hip_d = (X(230), Y(475))
    sh_d = (X(285) + pd["lean"] * 0.2, Y(750) + nd)
    knee_d = (X(455), Y(510))
    heel_d, toe_d = (X(468), Y(272)), (X(552), Y(318))
    def torso_d():
        smooth(c, [(hip_d[0] - 75, hip_d[1] + 10), (hip_d[0] - 70, hip_d[1] - 140), (sh_d[0] - 70, sh_d[1] + 30), (sh_d[0] - 25, sh_d[1] - 12),
                   (sh_d[0] + 55, sh_d[1] + 5), (sh_d[0] + 80, sh_d[1] + 110), (hip_d[0] + 85, hip_d[1] - 50), (hip_d[0] + 75, hip_d[1] + 10)], tension=0.4)
    piece(c, torso_d, hgrad(hip_d[0] - 80, hip_d[0] + 90, [(0, lit(BLACK_D, 0.75)), (0.5, lit(BLACK_D, 1.2, 0.03)), (1, lit(BLACK_D, 0.85))]))
    c.move_to(sh_d[0] + 50, sh_d[1] + 20); c.curve_to(sh_d[0] + 70, sh_d[1] + 120, hip_d[0] + 80, hip_d[1] - 100, hip_d[0] + 78, hip_d[1] - 20)
    c.set_source_rgb(0.5, 0.5, 0.55); c.set_line_width(3); c.stroke()  # zip
    # cuisse (posée sur la selle, du volume) -> genou -> tibia -> pied à plat sur le plancher incliné
    taper(c, hip_d, knee_d, 96, 72, JEAN, bulge=0.12)
    taper(c, knee_d, (heel_d[0] + 22, heel_d[1] - 30), 66, 50, JEAN)
    shoe(c, heel_d, toe_d, SHOE_D, h=30)
    # bras gauche (côté caméra) : épaule -> coude -> poignée
    grip = (X(560), Y(600))
    el_d = (X(420), Y(600) + nd * 0.5)
    taper(c, (sh_d[0] + 10, sh_d[1] + 40), el_d, 62, 54, BLACK_D)
    taper(c, el_d, (grip[0] - 30, grip[1] + 5), 54, 44, BLACK_D)
    # guidon / poignée + rétro
    c.move_to(X(520), Y(565)); c.line_to(X(590), Y(610)); c.set_source_rgb(*INK); c.set_line_width(18); c.stroke()
    c.move_to(X(560), Y(600)); c.line_to(X(610), Y(780)); c.set_source_rgb(*INK); c.set_line_width(12); c.stroke()
    c.move_to(X(560), Y(600)); c.line_to(X(610), Y(780)); c.set_source_rgb(0.22, 0.22, 0.25); c.set_line_width(6); c.stroke()
    def mir():
        smooth(c, [(X(570), Y(790)), (X(610), Y(815)), (X(680), Y(805)), (X(675), Y(770)), (X(615), Y(765))])
    piece(c, mir, hgrad(X(570), X(680), [(0, BODY_HI), (1, BODY)]), lw=3)
    glove(c, (grip[0] - 34, grip[1] + 6), math.atan2(grip[1] - el_d[1], grip[0] - el_d[0]) * 0.4, 62)
    # ---- passagère, côté caméra : cuisse sur la selle haute, pied sur le repose-pied, bras autour du pilote ----
    knee_g = (X(285), Y(500))
    foot_g = (X(215), Y(300))
    taper(c, hip_g, knee_g, 92, 70, JEAN, bulge=0.12)
    taper(c, knee_g, (foot_g[0] + 8, foot_g[1] - 18), 64, 48, JEAN)
    # repose-pied passager (déplié)
    P.rrect(c, X(150), Y(292), 110, 16, 6); c.set_source_rgb(0.2, 0.2, 0.23); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()
    shoe(c, (foot_g[0] - 50, foot_g[1] + 6), (foot_g[0] + 42, foot_g[1] + 6), SHOE_G, h=28)
    # bras : épaule -> coude -> main posée sur la hanche du pilote (main ouverte, détendue, gantée)
    el_g = (X(240), Y(580) + ng * 0.5)
    hand_g = (X(300), Y(545))
    taper(c, (sh_g[0] + 10, sh_g[1] + 40), el_g, 58, 50, BLACK_G)
    taper(c, el_g, hand_g, 50, 42, BLACK_G)
    MA.main_relax(c, (hand_g[0] + 4, hand_g[1] + 2), 0.15, 58, GLOVE)
    # ---- cols montants (le cou part du buste, sous le casque) ----
    for sh, kk, col in ((sh_g, 0.5, BLACK_G), (sh_d, 0.54, BLACK_D)):
        def neck(sh=sh, kk=kk):
            P.rrect(c, sh[0] - 30, sh[1] - 60, 70, 80, 18)
        piece(c, neck, lit(col, 1.3, 0.04), lw=3, shadow=False)
    # ---- têtes (casques), visages tournés vers la caméra ----
    head_front(c, GRL, t, sh_g[0] + 5, sh_g[1] - 105, 0.5)
    head_front(c, DRV, t, sh_d[0] + 10, sh_d[1] - 115, 0.54)


# ---------------------------------------------------------------- liste des plans (change tous les 16 temps)
P.VAPES[:] = []  # pas de vapoteuse sur le scooter
PROFILS = ["markthal", "port", "willems"]
SH = {"D": shot_back, "F": shot_front}
for i, sc in enumerate(PROFILS):
    SH[f"P{i}"] = shot_profile_scene(sc)


def _grain(fn):
    def g(c, t):
        fn(c, t)
    return g


base = ["D", "P", "F", "P"]
DURB = {"D": 16, "P": 16, "F": 12}
cuts, _b = [], 0
for _i in range(200):
    _b += 16 if _i == 0 else DURB[base[_i % len(base)]]
    if _b >= len(S.BEATS) - 8:
        break
    cuts.append(S.BEATS[_b])
SEQ, npro = [], 0
for i in range(len(cuts) + 1):
    kd = base[i % len(base)]
    if kd == "P":
        SEQ.append(f"P{npro % len(PROFILS)}"); npro += 1
    else:
        SEQ.append(kd)
P.SHOTS = {k: _grain(v) for k, v in SH.items()}
P.cuts, P.SEQ = cuts, SEQ
P.DIRS = [1 if i % 2 == 0 else -1 for i in range(len(cuts))]
P.STILLS = set(int(x) for x in sys.argv[3].split(",")) if len(sys.argv) > 3 else set()
print("Plans scooter :", " ".join(SEQ), file=sys.stderr)

if __name__ == "__main__":
    P.render()
