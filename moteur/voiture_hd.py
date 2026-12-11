"""Voiture HD (11 déc. 2026, demande de Noë : « retravaille le décor de la voiture, on augmente la qualité »).

Nouvelle version du décor intérieur du SUV, SANS toucher à cut.py / pov.py (les vidéos déjà faites restent identiques).
On importe cut.py tel quel, puis on remplace seulement les plans « intérieur » (I) et « rétro » (M) :
  - toit panoramique vitré + ciel de toit en alcantara, pare-soleils, plafonnier, rétro sans cadre ;
  - montants avec volume, haut-parleurs, joints de porte ;
  - planche de bord en couches (cuir surpiqué, filet d'ambiance, aérateurs à ailettes, écran géant galbé en verre
    avec carte GPS, compteurs et lecteur) ;
  - volant en volume ;
  - sièges sculptés (bourrelets, capitonnage losange, passepoils, jonc lumineux) ;
  - console centrale avec accoudoir surpiqué, aérateurs arrière et mini-écran clim ;
  - fines gouttes sur le pare-brise, reflet de l'écran dans la vitre, grain papier découpé sur toute l'image.
Charte de Noë : persos tout en noir (vêtements forcés en noir), poings = forme pleine + 2-3 petits plis.

Usage (comme cut.py) : python3 moteur/voiture_hd.py sortie.mp4 60   (dans un dossier avec drive.npz + extract.wav)
"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cairo
import numpy as np
import cut as M

P, S = M.P, M.S
from scene import glow, frame_val, INK, W, H

AMB1, AMB2 = P.AMB1, P.AMB2
JOUR = getattr(M.RT, "JOUR", False)

# ---- charte : persos tout en noir ----
M.DRV.coat = M.DRV_COLS["noir"]
M.GRL.coat = (0.12, 0.115, 0.14)


# ---------------------------------------------------------------- outils
def lit(col, f, add=0.0):
    return tuple(min(1.0, max(0.0, v * f + add)) for v in col)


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


def soft_shadow(c, build, dx=8, dy=10, a=0.42, n=4, spread=5):
    """Ombre portée de papier découpé, légèrement floue (plusieurs passes)."""
    for i in range(n):
        c.save(); c.translate(dx + (i - n / 2) * spread * 0.4, dy + i * spread * 0.5)
        build(); c.set_source_rgba(0, 0, 0, a / n * 1.6); c.fill(); c.restore()


def path_poly(c, pts, close=True):
    c.move_to(*pts[0])
    for p in pts[1:]:
        c.line_to(*p)
    if close:
        c.close_path()


def stitch(c, pts, col=(0.55, 0.5, 0.6), a=0.55, lw=2.0, dash=(9, 7)):
    c.save(); path_poly(c, pts, close=False)
    c.set_dash(list(dash)); c.set_line_width(lw); c.set_source_rgba(*col, a); c.stroke(); c.restore()


def bass(t):
    return frame_val(S.BASS, t)


# ---- grain papier (calculé une fois) ----
_rng = np.random.default_rng(11)
_n = (_rng.normal(0, 1, (H // 2, W // 2)) * 18 + 128).clip(0, 255).astype(np.uint8)
_g = np.zeros((H // 2, W // 2, 4), np.uint8)
_g[..., 0] = _g[..., 1] = _g[..., 2] = _n; _g[..., 3] = 255
GRAIN = cairo.ImageSurface.create_for_data(memoryview(_g), cairo.FORMAT_ARGB32, W // 2, H // 2)


def paper_grain(c, a=0.10):
    c.save(); c.scale(2, 2); c.set_operator(cairo.OPERATOR_OVERLAY)
    c.set_source_surface(GRAIN, 0, 0); c.get_source().set_filter(cairo.FILTER_NEAREST); c.paint_with_alpha(a); c.restore()


# ---- gouttes fixes sur le pare-brise ----
_dr = random.Random(5)
DROPS = [(_dr.uniform(140, 940), _dr.uniform(320, 980), _dr.uniform(2.0, 5.5)) for _ in range(70)]


# ---------------------------------------------------------------- géométrie de l'habitacle
WS_TOP = lambda x: 300 - 152 * (x / W) * (1 - x / W) * 1.0  # bord haut du pare-brise (approx. de la courbe de pov)


def dash_y(x, off=0.0):
    """Bord haut de la planche de bord (même galbe que la vue d'origine) + décalage vers le bas."""
    return 1010 + off - 195 * (x / W) * (1 - x / W)


def curve_pts(off, x0=0, x1=W, n=40):
    return [(x0 + (x1 - x0) * i / n, dash_y(x0 + (x1 - x0) * i / n, off)) for i in range(n + 1)]


def windshield_path(c):
    c.move_to(120, 300); c.curve_to(400, 250, 680, 250, 960, 300); c.line_to(1080, 1020); c.line_to(0, 1020); c.close_path()


# ---------------------------------------------------------------- pare-brise
def draw_windshield(c, t):
    c.save(); windshield_path(c); c.clip()
    P.draw_outside_forward(c, t)
    # reflet de l'écran et de la planche dans le bas de la vitre
    c.rectangle(0, 880, W, 140)
    c.set_source(vgrad(880, 1010, [(0, (0.6, 0.7, 1, 0)), (1, (0.65, 0.75, 1, 0.10))])); c.fill()
    c.save(); c.translate(0, 0)
    P.rrect(c, 170, 930, 740, 40, 16); c.set_source_rgba(0.75, 0.82, 1, 0.05 + 0.03 * bass(t)); c.fill()
    c.restore()
    # reflets obliques du verre
    for k in range(3):
        x = 220 + k * 290 + 40 * math.sin(t * 0.5 + k)
        c.move_to(x, 290); c.line_to(x + 70, 290); c.line_to(x - 150, 1010); c.line_to(x - 220, 1010); c.close_path()
        c.set_source_rgba(1, 1, 1, 0.03); c.fill()
    # fines gouttes (seulement la nuit)
    if not JOUR:
        for (x, y, r) in DROPS:
            c.arc(x, y, r, 0, 2 * math.pi); c.set_source_rgba(0, 0, 0, 0.18); c.fill()
            c.arc(x - r * 0.3, y - r * 0.35, r * 0.38, 0, 2 * math.pi); c.set_source_rgba(1, 0.95, 0.9, 0.35); c.fill()
    # légère brume sur les bords de la vitre
    g = cairo.RadialGradient(540, 640, 300, 540, 640, 720)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.02, 0.01, 0.05, 0.35)
    c.set_source(g); c.paint()
    c.restore()


# ---------------------------------------------------------------- toit, pare-soleils, plafonnier, rétro
def draw_roof(c, t):
    # forme du ciel de toit (au-dessus du pare-brise)
    def roof():
        c.move_to(0, 0); c.line_to(W, 0); c.line_to(W, 330); c.line_to(960, 300); c.curve_to(680, 250, 400, 250, 120, 300)
        c.line_to(0, 330); c.close_path()
    roof(); c.set_source(vgrad(0, 330, [(0, (0.09, 0.08, 0.11)), (0.6, (0.13, 0.115, 0.15)), (1, (0.08, 0.07, 0.1))])); c.fill()
    # toit panoramique vitré : ciel étoilé + reflet
    c.save()
    c.move_to(70, 0); c.line_to(W - 70, 0); c.line_to(W - 130, 120); c.curve_to(700, 150, 380, 150, 130, 120); c.close_path()
    c.clip_preserve()
    c.set_source(vgrad(0, 150, [(0, (0.02, 0.02, 0.06)), (1, (0.07, 0.05, 0.14))])); c.fill()
    if JOUR:
        c.set_source(vgrad(0, 150, [(0, (0.45, 0.62, 0.85)), (1, (0.7, 0.8, 0.9))])); c.paint_with_alpha(0.8)
    else:
        sr = random.Random(9)
        for _ in range(28):
            x, y = sr.uniform(80, W - 80), sr.uniform(5, 130)
            tw = 0.5 + 0.5 * math.sin(t * sr.uniform(1, 3) + x)
            c.arc(x, y, sr.uniform(0.8, 2.0), 0, 2 * math.pi); c.set_source_rgba(1, 1, 0.95, 0.25 + 0.5 * tw); c.fill()
    c.move_to(260, 0); c.line_to(420, 0); c.line_to(300, 140); c.line_to(140, 140); c.close_path()
    c.set_source_rgba(1, 1, 1, 0.05); c.fill()
    c.restore()
    # cadre du toit vitré (joint + filet d'ambiance)
    c.move_to(70, 0); c.line_to(130, 120); c.curve_to(380, 150, 700, 150, W - 130, 120); c.line_to(W - 70, 0)
    c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    P.amb_strip(c, [(140, 132), (540, 162), (940, 132)], t, 3)
    # couture du ciel de toit
    stitch(c, [(110, 215), (300, 190), (540, 182), (780, 190), (970, 215)], col=(0.5, 0.45, 0.55), a=0.35)
    P.amb_strip(c, [(60, 238), (540, 183), (1020, 238)], t, 4)
    # pare-soleils repliés contre le toit (suivent le haut du pare-brise)
    for x0, x1 in ((150, 455), (625, 930)):
        def visor(x0=x0, x1=x1):
            n = 14
            top = [(x0 + (x1 - x0) * i / n, WS_TOP(x0 + (x1 - x0) * i / n) - 46) for i in range(n + 1)]
            bot = [(x, y + 40) for x, y in reversed(top)]
            c.move_to(*top[0])
            for p in top[1:]:
                c.line_to(*p)
            for p in bot:
                c.line_to(*p)
            c.close_path()
        soft_shadow(c, visor, 4, 6, 0.35, 3, 3)
        visor(); c.set_source(vgrad(240, 300, [(0, (0.17, 0.155, 0.19)), (1, (0.1, 0.09, 0.12))])); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
        n = 14
        stitch(c, [(x0 + 14 + (x1 - x0 - 28) * i / n, WS_TOP(x0 + 14 + (x1 - x0 - 28) * i / n) - 36) for i in range(n + 1)],
               col=(0.55, 0.5, 0.6), a=0.4, lw=1.6, dash=(6, 5))
    # plafonnier : console de toit + 2 liseuses éteintes + diode
    def cons():
        P.rrect(c, 470, 196, 140, 60, 22)
    soft_shadow(c, cons, 3, 5, 0.4, 3, 3)
    cons(); c.set_source(vgrad(196, 256, [(0, (0.2, 0.19, 0.23)), (1, (0.08, 0.075, 0.1))])); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    for lx in (500, 580):
        c.arc(lx, 222, 12, 0, 2 * math.pi); c.set_source_rgb(0.32, 0.31, 0.36); c.fill()
        c.arc(lx - 3, 219, 5, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.25); c.fill()
    glow(c, 540, 244, 9, AMB2, 0.7)


def draw_mirror_small(c, t):
    """Rétro intérieur sans cadre (plan intérieur)."""
    c.move_to(540, 252); c.line_to(540, 300); c.set_source_rgb(*INK); c.set_line_width(14); c.stroke()
    P.rrect(c, 520, 284, 40, 30, 8); c.set_source_rgb(0.1, 0.09, 0.12); c.fill()
    def mir():
        P.rrect(c, 400, 296, 280, 82, 34)
    soft_shadow(c, mir, 5, 7, 0.45, 3, 3)
    mir(); c.set_source_rgb(0.62, 0.62, 0.68); c.fill()                          # liseré chromé
    P.rrect(c, 405, 300, 270, 74, 30); c.set_source_rgb(0.06, 0.05, 0.09); c.fill()
    c.save(); P.rrect(c, 409, 303, 262, 68, 27); c.clip()
    c.set_source(vgrad(303, 371, [(0, (0.12, 0.09, 0.2)), (1, (0.05, 0.04, 0.08))])); c.paint()
    # lunette arrière dans le rétro + lumières qui filent
    P.rrect(c, 450, 312, 180, 36, 10); c.set_source_rgb(0.1, 0.07, 0.22); c.fill()
    for i in range(6):
        x = 450 + ((i * 47 + t * 160) % 180)
        glow(c, x, 330 + (i * 7) % 12, 13, S.WARM[i % 4], 0.6)
    c.move_to(430, 300); c.line_to(470, 300); c.line_to(440, 372); c.line_to(400, 372); c.close_path()
    c.set_source_rgba(1, 1, 1, 0.08); c.fill()
    c.restore()
    P.rrect(c, 400, 296, 280, 82, 34); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()


# ---------------------------------------------------------------- montants
def draw_pillars(c, t):
    for side, pts in ((-1, [(0, 300), (125, 300), (40, 1020), (0, 1040)]), (1, [(W, 300), (955, 300), (1040, 1020), (W, 1040)])):
        def pil(pts=pts):
            path_poly(c, pts)
        soft_shadow(c, pil, 6 * -side, 4, 0.4, 3, 4)
        pil()
        x_in = 125 if side < 0 else 955
        g = hgrad(0 if side < 0 else W, x_in, [(0, (0.04, 0.035, 0.06)), (0.75, (0.12, 0.11, 0.15)), (1, (0.2, 0.185, 0.24))])
        c.set_source(g); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
        # liseré de lumière sur l'arête intérieure (reflet de la ville)
        a, b = pts[1], pts[2]
        c.move_to(a[0] + 6 * side, a[1] + 10); c.line_to(b[0] + 5 * side, b[1] - 20)
        c.set_source_rgba(0.75, 0.7, 1, 0.18); c.set_line_width(3); c.stroke()
        # haut-parleur (tweeter) en bas du montant
        tx, ty = (48, 930) if side < 0 else (W - 48, 930)
        c.arc(tx, ty, 22, 0, 2 * math.pi); c.set_source_rgb(0.5, 0.5, 0.56); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
        c.arc(tx, ty, 17, 0, 2 * math.pi); c.set_source_rgb(0.05, 0.05, 0.07); c.fill()
        for i in range(-2, 3):
            for j in range(-2, 3):
                if i * i + j * j <= 5:
                    c.new_sub_path(); c.arc(tx + i * 6, ty + j * 6, 1.5, 0, 2 * math.pi)
        c.set_source_rgba(0.6, 0.6, 0.7, 0.6); c.fill()
        c.arc(tx, ty, 22, 0, 2 * math.pi); c.set_source_rgba(*(AMB1 if side < 0 else AMB2), 0.25 + 0.4 * bass(t)); c.set_line_width(2); c.stroke()


# ---------------------------------------------------------------- planche de bord
def draw_dashboard(c, t):
    top = curve_pts(0)
    def dash():
        path_poly(c, top, close=False); c.line_to(W, 1340); c.line_to(0, 1340); c.close_path()
    soft_shadow(c, dash, 0, -6, 0.35, 3, 3)
    dash(); c.set_source(vgrad(950, 1340, [(0, (0.17, 0.15, 0.2)), (0.12, (0.11, 0.095, 0.13)), (0.5, (0.07, 0.06, 0.09)),
                                           (1, (0.035, 0.03, 0.05))])); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    # reflet doux sur le dessus de la planche
    path_poly(c, curve_pts(4, 60, W - 60), close=False)
    c.set_source_rgba(0.85, 0.8, 1, 0.12); c.set_line_width(5); c.stroke()
    stitch(c, curve_pts(20, 30, W - 30), col=(0.62, 0.55, 0.65), a=0.5)
    # bandeau décor (bois sombre à pores ouverts) + filet d'ambiance
    b0, b1 = curve_pts(36), curve_pts(62)
    path_poly(c, b0, close=False)
    for p in reversed(b1):
        c.line_to(*p)
    c.close_path()
    c.save(); c.clip_preserve()
    c.set_source(vgrad(940, 1000, [(0, (0.2, 0.13, 0.1)), (1, (0.11, 0.07, 0.06))])); c.fill()
    gr = random.Random(4)
    for i in range(16):
        yo = 38 + i * 1.6
        pts = [(x, y + 1.2 * math.sin(x / (40 + gr.uniform(0, 30)) + i)) for x, y in curve_pts(yo, n=60)]
        path_poly(c, pts, close=False); c.set_source_rgba(0, 0, 0, 0.18 + 0.12 * (i % 3 == 0)); c.set_line_width(1); c.stroke()
    c.restore()
    P.amb_strip(c, [(10, dash_y(10, 66)), (540, dash_y(540, 66)), (W - 10, dash_y(W - 10, 66))], t, 4)
    # écran géant galbé (verre) posé sur la planche
    sx0, sx1 = 110, 970
    st, sb = 84, 254
    def screen():
        path_poly(c, curve_pts(st, sx0, sx1), close=False)
        for p in reversed(curve_pts(sb, sx0, sx1)):
            c.line_to(*p)
        c.close_path()
    soft_shadow(c, screen, 0, 8, 0.5, 3, 4)
    screen(); c.set_source_rgb(0.5, 0.5, 0.56); c.set_line_width(9); c.stroke_preserve()
    c.set_source_rgb(0.015, 0.015, 0.03); c.fill()
    c.save(); screen(); c.clip()
    draw_screen_ui(c, t, sx0, sx1, st, sb)
    # reflet de verre en diagonale
    c.move_to(330, 900); c.line_to(430, 900); c.line_to(330, 1300); c.line_to(230, 1300); c.close_path()
    c.set_source_rgba(1, 1, 1, 0.045); c.fill()
    c.restore()
    screen(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    # aérateur fin pleine largeur sous l'écran
    v0, v1 = curve_pts(266, 140, 940), curve_pts(292, 140, 940)
    path_poly(c, v0, close=False)
    for p in reversed(v1):
        c.line_to(*p)
    c.close_path(); c.set_source_rgb(0.03, 0.03, 0.045); c.fill_preserve()
    c.set_source_rgb(0.55, 0.55, 0.62); c.set_line_width(3); c.stroke()
    for k in range(1, 4):
        path_poly(c, curve_pts(266 + k * 6.5, 146, 934), close=False)
        c.set_source_rgba(0.45, 0.45, 0.52, 0.8); c.set_line_width(1.6); c.stroke()
    for xv in np.linspace(180, 900, 13):
        c.move_to(xv, dash_y(xv, 268)); c.line_to(xv, dash_y(xv, 290)); c.set_source_rgba(0.5, 0.5, 0.58, 0.7); c.set_line_width(2); c.stroke()
    P.amb_strip(c, [(150, dash_y(150, 300)), (540, dash_y(540, 300)), (930, dash_y(930, 300))], t, 3)
    # contre-portes visibles à gauche et à droite (filet + poignée)
    for side in (-1, 1):
        x0 = 0 if side < 0 else W
        pts = [(x0, 1040), (x0 - side * 70, 1030), (x0 - side * 80, 1340), (x0, 1340)]
        path_poly(c, pts); c.set_source(vgrad(1030, 1340, [(0, (0.14, 0.12, 0.17)), (1, (0.04, 0.035, 0.06))])); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
        P.amb_strip(c, [(x0 - side * 6, 1070), (x0 - side * 66, 1062)], t, 3)


def draw_screen_ui(c, t, sx0, sx1, st, sb):
    yt = lambda x: dash_y(x, st)
    yb = lambda x: dash_y(x, sb)
    # fond légèrement bleuté
    c.set_source(vgrad(1000, 1220, [(0, (0.03, 0.035, 0.07)), (1, (0.01, 0.01, 0.025))])); c.paint()
    # --- compteur (gauche) ---
    cx, cy = 225, dash_y(225, 168)
    for r, a in ((62, 0.25), (48, 0.15)):
        c.arc(cx, cy, r, math.pi * 0.75, math.pi * 2.25); c.set_source_rgba(*AMB2, a); c.set_line_width(5); c.stroke()
    sp = 0.55 + 0.08 * math.sin(t * 0.7)
    c.arc(cx, cy, 62, math.pi * 0.75, math.pi * (0.75 + 1.5 * sp)); c.set_source_rgb(*AMB1); c.set_line_width(7); c.stroke()
    for i in range(11):
        a = math.pi * (0.75 + 1.5 * i / 10)
        c.move_to(cx + 70 * math.cos(a), cy + 70 * math.sin(a)); c.line_to(cx + 78 * math.cos(a), cy + 78 * math.sin(a))
    c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(2); c.stroke()
    c.select_font_face(S.FONT_TITLE); c.set_font_size(34)
    txt = str(int(48 + 6 * math.sin(t * 0.7)))
    e = c.text_extents(txt); c.move_to(cx - e.width / 2 - e.x_bearing, cy + 12); c.set_source_rgb(1, 1, 1); c.show_text(txt)
    c.select_font_face(S.FONT_SUB); c.set_font_size(15); e = c.text_extents("km/h")
    c.move_to(cx - e.width / 2, cy + 34); c.set_source_rgba(1, 1, 1, 0.55); c.show_text("km/h")
    # --- carte GPS (centre) ---
    mx0, mx1 = 330, 640
    c.save()
    c.rectangle(mx0, 0, mx1 - mx0, H); c.clip()
    c.set_source(vgrad(1000, 1200, [(0, (0.06, 0.08, 0.15)), (1, (0.03, 0.04, 0.09))])); c.paint()
    off = (t * 30) % 60
    c.set_line_width(5); c.set_source_rgba(0.25, 0.3, 0.45, 0.8)
    for i in range(-2, 8):
        x = mx0 + i * 60 - off * 0.3
        c.move_to(x, 900); c.line_to(x + 90, 1300); c.stroke()
    for i in range(-1, 6):
        y = 960 + i * 55 + off
        c.move_to(mx0, y); c.line_to(mx1, y - 40); c.stroke()
    c.set_source_rgba(0.2, 0.45, 0.55, 0.35); P.rrect(c, mx0 + 190, dash_y(520, 120), 70, 50, 10); c.fill()  # parc / Seine
    # itinéraire lumineux
    rx = 485
    pts = [(rx, dash_y(rx, 250)), (rx, dash_y(rx, 180)), (rx + 40, dash_y(rx, 140)), (rx + 40, dash_y(rx, 95))]
    for wdt, a in ((16, 0.15), (8, 0.45), (4, 1)):
        path_poly(c, pts, close=False); c.set_source(vgrad(1000, 1200, [(0, (*AMB2, a)), (1, (*AMB1, a))]))
        c.set_line_width(wdt); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    ax, ay = rx, dash_y(rx, 215)
    c.move_to(ax, ay - 14); c.line_to(ax + 11, ay + 10); c.line_to(ax, ay + 4); c.line_to(ax - 11, ay + 10); c.close_path()
    c.set_source_rgb(1, 1, 1); c.fill()
    c.restore()
    # séparateurs fins
    for x in (mx0 - 8, mx1 + 8):
        c.move_to(x, yt(x) + 18); c.line_to(x, yb(x) - 18); c.set_source_rgba(1, 1, 1, 0.12); c.set_line_width(2); c.stroke()
    # --- lecteur (droite) ---
    px = 668
    py = dash_y(px, 112)
    g = cairo.LinearGradient(px, py, px + 96, py + 96)
    g.add_color_stop_rgb(0, 0.95, 0.3, 0.65); g.add_color_stop_rgb(1, 0.25, 0.12, 0.85)
    P.rrect(c, px, py, 96, 96, 14); c.set_source(g); c.fill()
    c.arc(px + 48, py + 48, 22, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.25); c.fill()
    c.arc(px + 48, py + 48, 6, 0, 2 * math.pi); c.set_source_rgba(0, 0, 0, 0.5); c.fill()
    tx = px + 112
    c.select_font_face(S.FONT_TITLE); fs = 24
    c.set_font_size(fs)
    while c.text_extents(S.MORCEAU).width > 165 and fs > 13:
        fs -= 1; c.set_font_size(fs)
    c.move_to(tx, py + 30); c.set_source_rgb(1, 1, 1); c.show_text(S.MORCEAU)
    c.select_font_face(S.FONT_SUB); c.set_font_size(17); c.move_to(tx, py + 56); c.set_source_rgba(1, 1, 1, 0.65); c.show_text(S.ARTISTE)
    P.rrect(c, tx, py + 72, 160, 5, 2.5); c.set_source_rgba(1, 1, 1, 0.2); c.fill()
    P.rrect(c, tx, py + 72, 160 * (0.25 + t / P.DUR * 0.6), 5, 2.5); c.set_source_rgb(*AMB1); c.fill()
    # égaliseur
    for i in range(10):
        v = frame_val(S.ENV, t - i * 0.02) * 0.6 + bass(t) * 0.4 * (1 - i / 10) + 0.15 * abs(math.sin(t * 7 + i))
        hgt = 6 + 36 * min(1, v)
        x = tx + i * 16
        y0 = py + 122
        g = cairo.LinearGradient(0, y0 - hgt, 0, y0); g.add_color_stop_rgb(0, *AMB1); g.add_color_stop_rgb(1, *AMB2)
        P.rrect(c, x, y0 - hgt, 10, hgt, 3); c.set_source(g); c.fill()


# ---------------------------------------------------------------- volant
def draw_wheel(c, t):
    wx, wy = 290, 1292
    c.save(); c.translate(wx, wy); c.scale(1.0, 0.5)
    # ombre
    c.arc(8, 24, 214, 0, 2 * math.pi); c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(40); c.stroke()
    # jante en volume
    c.arc(0, 0, 210, 0, 2 * math.pi); c.set_source_rgb(*INK); c.set_line_width(44); c.stroke()
    c.arc(0, 0, 210, 0, 2 * math.pi); c.set_source_rgb(0.09, 0.08, 0.11); c.set_line_width(36); c.stroke()
    c.arc(0, -3, 210, math.pi * 1.08, math.pi * 1.92); c.set_source_rgba(0.75, 0.7, 0.85, 0.28); c.set_line_width(8); c.stroke()
    c.arc(0, 0, 222, math.pi * 1.15, math.pi * 1.45); c.set_source_rgba(*AMB1, 0.35); c.set_line_width(3); c.stroke()
    c.arc(0, 0, 222, math.pi * 1.55, math.pi * 1.85); c.set_source_rgba(*AMB2, 0.35); c.set_line_width(3); c.stroke()
    # coutures de la jante
    c.save(); c.set_dash([6, 6]); c.arc(0, 0, 196, math.pi * 1.1, math.pi * 1.9)
    c.set_source_rgba(0.6, 0.55, 0.65, 0.5); c.set_line_width(2); c.stroke(); c.restore()
    # branches
    for a in (0, math.pi, math.pi / 2):
        c.move_to(55 * math.cos(a), 55 * math.sin(a)); c.line_to(195 * math.cos(a), 195 * math.sin(a))
        c.set_source_rgb(*INK); c.set_line_width(36); c.stroke()
        c.move_to(55 * math.cos(a), 55 * math.sin(a)); c.line_to(195 * math.cos(a), 195 * math.sin(a))
        c.set_source_rgb(0.15, 0.14, 0.18); c.set_line_width(28); c.stroke()
        c.move_to(60 * math.cos(a), 60 * math.sin(a) - 8); c.line_to(190 * math.cos(a), 190 * math.sin(a) - 8)
        c.set_source_rgba(0.7, 0.7, 0.8, 0.18); c.set_line_width(4); c.stroke()
    # moyeu
    c.arc(0, 0, 70, 0, 2 * math.pi); c.set_source_rgb(*INK); c.fill()
    c.arc(0, 0, 64, 0, 2 * math.pi); c.set_source(cairo.RadialGradient(-18, -22, 6, 0, 0, 70)); c.get_source().add_color_stop_rgb(0, 0.26, 0.25, 0.3)
    c.get_source().add_color_stop_rgb(1, 0.08, 0.075, 0.1); c.fill()
    c.arc(0, 0, 22, 0, 2 * math.pi); c.set_source_rgb(0.6, 0.6, 0.66); c.set_line_width(3); c.stroke()
    c.restore()


# ---------------------------------------------------------------- sièges
def seat_path(c, x, y, w, h):
    r = 0.2 * w
    c.move_to(x + 0.03 * w, y + h)
    c.curve_to(x + 0.02 * w, y + 0.55 * h, x + 0.045 * w, y + 0.36 * h, x + 0.005 * w, y + r + 70)   # taille légèrement cintrée
    c.curve_to(x - 0.01 * w, y + r, x + 0.02 * w, y + 8, x + r, y)                                     # épaule gauche
    c.curve_to(x + 0.4 * w, y - 14, x + 0.6 * w, y - 14, x + w - r, y)                                  # haut légèrement bombé
    c.curve_to(x + 0.98 * w, y + 8, x + 1.01 * w, y + r, x + 0.995 * w, y + r + 70)                    # épaule droite
    c.curve_to(x + 0.955 * w, y + 0.36 * h, x + 0.98 * w, y + 0.55 * h, x + 0.97 * w, y + h)
    c.close_path()


def draw_seat(c, x, y, w, h, t, rim):
    soft_shadow(c, lambda: seat_path(c, x, y, w, h), 10, 14, 0.5, 4, 5)
    # cuir de base : bourrelets plus sombres sur les bords
    seat_path(c, x, y, w, h)
    c.set_source(hgrad(x, x + w, [(0, (0.05, 0.04, 0.06)), (0.12, (0.13, 0.11, 0.15)), (0.22, (0.1, 0.085, 0.12)),
                                  (0.5, (0.115, 0.1, 0.135)), (0.78, (0.1, 0.085, 0.12)), (0.88, (0.13, 0.11, 0.15)),
                                  (1, (0.05, 0.04, 0.06))]))
    c.fill_preserve()
    c.set_source(vgrad(y, y + 600, [(0, (1, 0.95, 1, 0.10)), (0.25, (1, 1, 1, 0)), (1, (0, 0, 0, 0.45))])); c.fill()
    c.save(); seat_path(c, x, y, w, h); c.clip()
    # panneau central capitonné losange
    px0, px1 = x + 0.22 * w, x + 0.78 * w
    py0 = y + 112
    P.rrect(c, px0, py0, px1 - px0, h, 26)
    c.set_source(vgrad(py0, py0 + 600, [(0, (0.14, 0.12, 0.165)), (1, (0.06, 0.05, 0.075))])); c.fill()
    c.save(); P.rrect(c, px0, py0, px1 - px0, h, 26); c.clip()
    step = 44
    for i in range(-14, 16):
        x0 = px0 + i * step
        c.move_to(x0, py0); c.line_to(x0 + 700, py0 + 700)
        c.move_to(x0, py0); c.line_to(x0 - 700, py0 + 700)
    c.set_source_rgba(0, 0, 0, 0.42); c.set_line_width(2.6); c.stroke()
    for i in range(-14, 16):
        x0 = px0 + i * step + 2
        c.move_to(x0, py0 + 2); c.line_to(x0 + 700, py0 + 702)
        c.move_to(x0, py0 + 2); c.line_to(x0 - 700, py0 + 702)
    c.set_source_rgba(1, 0.95, 1, 0.06); c.set_line_width(1.5); c.stroke()
    # perforations au centre des losanges
    for i in range(-2, 14):
        for j in range(0, 16):
            cx = px0 + i * step + (j % 2) * step / 2
            cy = py0 + j * step / 2 + step / 2
            if px0 < cx < px1 and cy < H:
                c.new_sub_path(); c.arc(cx, cy, 1.8, 0, 2 * math.pi)
    c.set_source_rgba(0, 0, 0, 0.35); c.fill()
    c.restore()
    # passepoils entre panneau et bourrelets
    for xx in (px0, px1):
        c.move_to(xx, py0 + 20); c.line_to(xx, H)
        c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
        c.move_to(xx + 3, py0 + 24); c.line_to(xx + 3, H)
        c.set_source_rgba(0.8, 0.75, 0.9, 0.12); c.set_line_width(2); c.stroke()
    # crête des bourrelets (reflet)
    for xx in (x + 0.12 * w, x + 0.88 * w):
        c.move_to(xx, y + 150); c.line_to(xx, H); c.set_source_rgba(1, 1, 1, 0.07); c.set_line_width(10); c.stroke()
    # bandeau haut (épaules) + jonc métal lumineux
    c.move_to(x, y + 92); c.curve_to(x + 0.3 * w, y + 80, x + 0.7 * w, y + 80, x + w, y + 92)
    c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    stitch(c, [(x + 30, y + 104), (x + 0.3 * w, y + 94), (x + 0.7 * w, y + 94), (x + w - 30, y + 104)], col=(0.6, 0.55, 0.65), a=0.45)
    jy = y + 60
    P.rrect(c, x + 0.3 * w, jy, 0.4 * w, 9, 4.5); c.set_source(hgrad(x + 0.3 * w, x + 0.7 * w, [(0, (0.4, 0.4, 0.46)), (0.5, (0.85, 0.85, 0.92)),
                                                                                              (1, (0.4, 0.4, 0.46))])); c.fill()
    glow(c, x + 0.5 * w, jy + 4, 0.25 * w, rim, 0.18 + 0.15 * bass(t))
    c.restore()
    # liseré d'ambiance sur le bord du siège (côté console), puis contour encre
    seat_path(c, x, y, w, h); c.set_source_rgba(*rim, 0.22); c.set_line_width(10); c.stroke()
    seat_path(c, x, y, w, h); c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()


# ---------------------------------------------------------------- console centrale
def draw_console(c, t):
    def body():
        path_poly(c, [(470, 1360), (630, 1360), (720, H + 10), (380, H + 10)])
    soft_shadow(c, body, 0, 10, 0.5, 3, 4)
    body(); c.set_source(vgrad(1360, H, [(0, (0.1, 0.09, 0.12)), (1, (0.04, 0.035, 0.05))])); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    # accoudoir surpiqué
    def arm():
        P.rrect(c, 455, 1330, 190, 120, 34)
    soft_shadow(c, arm, 0, 8, 0.45, 3, 3)
    arm(); c.set_source(vgrad(1330, 1450, [(0, (0.2, 0.18, 0.23)), (0.4, (0.13, 0.115, 0.15)), (1, (0.07, 0.06, 0.09))])); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    c.save(); c.set_dash([8, 6]); P.rrect(c, 468, 1343, 164, 94, 26); c.set_source_rgba(0.62, 0.55, 0.65, 0.5); c.set_line_width(2); c.stroke(); c.restore()
    c.move_to(480, 1342); c.line_to(620, 1342); c.set_source_rgba(1, 1, 1, 0.1); c.set_line_width(4); c.stroke()
    P.amb_strip(c, [(470, 1462), (630, 1462)], t, 3)
    # aérateurs arrière (pour nous, à l'arrière)
    for vx in (488, 562):
        P.rrect(c, vx, 1500, 50, 34, 8); c.set_source_rgb(0.03, 0.03, 0.045); c.fill_preserve()
        c.set_source_rgb(0.55, 0.55, 0.62); c.set_line_width(3); c.stroke()
        for k in range(1, 4):
            c.move_to(vx + 5, 1500 + k * 8.5); c.line_to(vx + 45, 1500 + k * 8.5)
        c.set_source_rgba(0.5, 0.5, 0.58, 0.8); c.set_line_width(1.6); c.stroke()
    # mini-écran clim arrière
    P.rrect(c, 486, 1560, 128, 60, 10); c.set_source_rgb(0.015, 0.015, 0.03); c.fill_preserve()
    c.set_source_rgb(0.4, 0.4, 0.46); c.set_line_width(2.5); c.stroke()
    c.select_font_face(S.FONT_SUB); c.set_font_size(20)
    for x, txt, col in ((496, "21°", AMB1), (562, "21°", AMB2)):
        c.move_to(x, 1597); c.set_source_rgb(*col); c.show_text(txt)
    glow(c, 550, 1590, 60, (0.6, 0.75, 1), 0.12)
    c.move_to(486, 1660); c.line_to(614, 1660); c.set_source_rgba(1, 1, 1, 0.05); c.set_line_width(2); c.stroke()


# ---------------------------------------------------------------- mains (charte : poing plein + 2-3 petits plis)
import mains as MA
_LAST = {"dir": -math.pi / 2}
_limb0 = M.limb


def limb_rec(c, a, b, col, w):
    """Comme cut.limb, mais retient la direction de l'avant-bras pour orienter la main."""
    _LAST["dir"] = math.atan2(b[1] - a[1], b[0] - a[0])
    _limb0(c, a, b, col, w)


def mitt_hd(c, x, y, r, col=(0.97, 0.97, 0.97)):
    """Poing de la bibliothèque commune mains.py (silhouette unique, 3 petits plis, pouce par-dessus),
    orienté dans le prolongement de l'avant-bras ; remplace la boule de cut.py."""
    ang = _LAST["dir"]
    size = 2.5 * r
    wx, wy = x - math.cos(ang) * size * 0.05, y - math.sin(ang) * size * 0.05  # poignet au bout du bras : la montre reste sur le poignet
    MA.main_poing(c, (wx, wy), ang, size, col, mirror=math.cos(ang) < 0, ow=20)


M.limb = limb_rec
M.mitt = mitt_hd


# ---------------------------------------------------------------- plan intérieur complet
def shot_interior_hd(c, t):
    draw_windshield(c, t)
    draw_roof(c, t)
    draw_pillars(c, t)
    draw_mirror_small(c, t)
    draw_dashboard(c, t)
    draw_wheel(c, t)
    bob = 4 * bass(t)
    p_d = P.DRIVER.draw(c, t, bob)
    p_p = P.PASS.draw(c, t, bob)
    draw_seat(c, 30, 1250, 470, 800, t, AMB1)
    draw_seat(c, 600, 1330, 470, 700, t, AMB2)
    draw_console(c, t)
    P.DRIVER.arms(c, t, p_d, bob, wheel=(330, 1180))
    P.PASS.arms(c, t, p_p, bob)
    P.vape_clouds(c, t, P.DRIVER, p_d, bob)


# ---------------------------------------------------------------- plan rétro
def shot_mirror_hd(c, t):
    # vue avant derrière le rétro (la ville remplit le pare-brise)
    c.save(); c.translate(540, 900); c.scale(1.45, 1.45); c.translate(-540, -700)
    P.draw_outside_forward(c, t)
    c.restore()
    if not JOUR:
        for (x, y, r) in DROPS[::3]:
            yy = 440 + (y - 320) * 1.3
            c.arc(x, yy, r * 1.3, 0, 2 * math.pi); c.set_source_rgba(0, 0, 0, 0.14); c.fill()
            c.arc(x - r * 0.4, yy - 5, r * 0.5, 0, 2 * math.pi); c.set_source_rgba(1, 0.95, 0.9, 0.22); c.fill()
    # ciel de toit
    def roof():
        c.move_to(0, 0); c.line_to(W, 0); c.line_to(W, 430); c.curve_to(760, 380, 320, 380, 0, 430); c.close_path()
    soft_shadow(c, roof, 0, 8, 0.4, 3, 4)
    roof(); c.set_source(vgrad(0, 430, [(0, (0.08, 0.07, 0.1)), (0.7, (0.14, 0.125, 0.16)), (1, (0.09, 0.08, 0.11))])); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    stitch(c, [(30, 395), (300, 362), (540, 356), (780, 362), (1050, 395)], col=(0.5, 0.45, 0.55), a=0.35)
    P.amb_strip(c, [(40, 340), (540, 300), (1040, 340)], t, 6)
    # pare-soleils sur les côtés
    for side in (-1, 1):
        x0 = 0 if side < 0 else W
        def vis(x0=x0, side=side):
            path_poly(c, [(x0, 410), (x0 - side * 300, 392), (x0 - side * 290, 470), (x0, 492)])
        soft_shadow(c, vis, 0, 7, 0.4, 3, 3)
        vis(); c.set_source(vgrad(390, 495, [(0, (0.18, 0.165, 0.2)), (1, (0.09, 0.08, 0.11))])); c.fill_preserve()
        c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
        stitch(c, [(x0 - side * 10, 424), (x0 - side * 280, 406)], col=(0.55, 0.5, 0.6), a=0.4, lw=1.6, dash=(6, 5))
    sw = 0.02 * math.sin(t * 2.1) + 0.012 * bass(t)
    c.save(); c.translate(540, 470); c.rotate(sw)
    # pied + boîtier capteur derrière le rétro
    c.move_to(0, -80); c.line_to(0, 70); c.set_source_rgb(*INK); c.set_line_width(34); c.stroke()
    P.rrect(c, -70, -10, 140, 90, 24); c.set_source_rgb(0.1, 0.09, 0.12); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    mx, my, mw, mh = -470, 60, 940, 560
    def frame():
        P.rrect(c, mx - 16, my - 16, mw + 32, mh + 32, 116)
    soft_shadow(c, frame, 12, 18, 0.55, 4, 6)
    frame(); c.set_source(vgrad(my - 16, my + mh + 16, [(0, (0.3, 0.29, 0.34)), (0.5, (0.12, 0.11, 0.14)), (1, (0.22, 0.21, 0.25))])); c.fill_preserve()  # liseré sombre satiné (pas un cadre de tél)
    c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    P.rrect(c, mx - 4, my - 4, mw + 8, mh + 8, 104); c.set_source_rgb(0.03, 0.025, 0.05); c.fill()
    P.rrect(c, mx - 13, my - 13, mw + 26, mh + 26, 113); c.set_source_rgba(1, 1, 1, 0.14); c.set_line_width(2); c.stroke()
    c.save(); P.rrect(c, mx, my, mw, mh, 100); c.clip()
    # reflet : habitacle arrière, ciel de toit, lunette arrière avec la ville qui file
    c.set_source(vgrad(my, my + mh, [(0, (0.09, 0.08, 0.12)), (0.45, (0.13, 0.1, 0.17)), (1, (0.06, 0.05, 0.08))])); c.paint()
    lx0, lx1, ly0, ly1 = mx + 110, mx + mw - 110, my + 30, my + 270
    def rear_win():
        c.move_to(lx0 + 40, ly0); c.line_to(lx1 - 40, ly0); c.curve_to(lx1, ly0, lx1 + 20, ly1 - 30, lx1 + 30, ly1)
        c.line_to(lx0 - 30, ly1); c.curve_to(lx0 - 20, ly1 - 30, lx0, ly0, lx0 + 40, ly0); c.close_path()
    rear_win()
    if JOUR:
        c.set_source(vgrad(ly0, ly1, [(0, (0.55, 0.72, 0.88)), (1, (0.85, 0.82, 0.75))])); c.fill()
    else:
        c.set_source(vgrad(ly0, ly1, [(0, (0.05, 0.03, 0.14)), (0.7, (0.12, 0.07, 0.24)), (1, (0.2, 0.1, 0.25))])); c.fill()
        c.save(); rear_win(); c.clip()
        # silhouettes d'immeubles qui s'éloignent + lumières qui filent
        for i in range(10):
            x = lx0 - 60 + ((i * 113 - t * 140) % (lx1 - lx0 + 120))
            hh = 50 + (i * 41) % 120
            c.rectangle(x, ly1 - hh, 60 + (i * 17) % 40, hh); c.set_source_rgb(0.07, 0.05, 0.13); c.fill()
            for j in range(3):
                c.rectangle(x + 10 + j * 16, ly1 - hh + 14, 7, 9); c.set_source_rgba(1, 0.8, 0.45, 0.55 * ((i + j) % 2)); c.fill()
        for i in range(16):
            x = lx0 + ((i * 83 - t * 420) % (lx1 - lx0))
            glow(c, x, ly0 + 150 + (i * 29) % 100, 24, S.WARM[i % 4], 0.75)
        # phares de la voiture derrière nous
        for dx in (-60, 60):
            glow(c, dx, ly1 - 20, 40, (0.95, 0.95, 1), 0.45)
        c.restore()
    rear_win(); c.set_source_rgb(0.03, 0.025, 0.05); c.set_line_width(14); c.stroke()
    P.amb_strip(c, [(mx + 40, my + 310), (mx + mw - 40, my + 296)], t, 5)
    # appuie-têtes arrière (côtés) dans le reflet
    for hx in (mx + 70, mx + mw - 170):
        P.rrect(c, hx, my + 330, 100, 120, 36); c.set_source(vgrad(my + 330, my + 450, [(0, (0.16, 0.14, 0.19)), (1, (0.07, 0.06, 0.09))])); c.fill()
    M.DRV.draw_face(c, t, -215, my + 270, 0.86)
    M.GRL.draw_face(c, t, 215, my + 285, 0.84)
    # verre : reflet oblique + bords légèrement teintés (anti-éblouissement)
    c.move_to(mx + 60, my); c.line_to(mx + 210, my); c.line_to(mx + 40, my + mh); c.line_to(mx - 110, my + mh); c.close_path()
    c.set_source_rgba(1, 1, 1, 0.07); c.fill()
    c.move_to(mx + 250, my); c.line_to(mx + 290, my); c.line_to(mx + 120, my + mh); c.line_to(mx + 80, my + mh); c.close_path()
    c.set_source_rgba(1, 1, 1, 0.04); c.fill()
    g = cairo.RadialGradient(0, my + mh / 2, 300, 0, my + mh / 2, 620)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0.05, 0.03, 0.12, 0.45)
    c.set_source(g); c.paint()
    c.restore()
    c.restore()
    # planche de bord en bas : écran allumé + aérateur + filet d'ambiance
    def dash():
        c.move_to(0, 1400); c.curve_to(300, 1330, 780, 1330, W, 1400); c.line_to(W, H); c.line_to(0, H); c.close_path()
    soft_shadow(c, dash, 0, -8, 0.4, 3, 4)
    dash(); c.set_source(vgrad(1330, H, [(0, (0.17, 0.15, 0.2)), (0.12, (0.1, 0.085, 0.12)), (1, (0.03, 0.025, 0.04))])); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(6); c.stroke()
    c.move_to(60, 1398); c.curve_to(300, 1340, 780, 1340, W - 60, 1398); c.set_source_rgba(0.85, 0.8, 1, 0.12); c.set_line_width(5); c.stroke()
    stitch(c, [(30, 1415), (300, 1368), (540, 1358), (780, 1368), (1050, 1415)], col=(0.62, 0.55, 0.65), a=0.5)
    # bandeau bois + filet d'ambiance
    c.move_to(0, 1440); c.curve_to(300, 1375, 780, 1375, W, 1440); c.line_to(W, 1472); c.curve_to(780, 1407, 300, 1407, 0, 1472); c.close_path()
    c.set_source(vgrad(1380, 1470, [(0, (0.2, 0.13, 0.1)), (1, (0.11, 0.07, 0.06))])); c.fill()
    P.amb_strip(c, [(10, 1480), (540, 1416), (1070, 1480)], t, 5)
    # écran géant vu d'en haut : bord supérieur lumineux + bout de l'interface
    def scr():
        c.move_to(130, 1560); c.curve_to(400, 1500, 680, 1500, 950, 1560); c.line_to(950, 1700); c.curve_to(680, 1640, 400, 1640, 130, 1700); c.close_path()
    soft_shadow(c, scr, 0, 8, 0.5, 3, 4)
    scr(); c.set_source_rgb(0.5, 0.5, 0.56); c.set_line_width(9); c.stroke_preserve()
    c.set_source(vgrad(1500, 1700, [(0, (0.04, 0.05, 0.1)), (1, (0.01, 0.01, 0.025))])); c.fill()
    c.save(); scr(); c.clip()
    for i in range(10):  # égaliseur du lecteur, en bas à droite
        v = frame_val(S.ENV, t - i * 0.02) * 0.6 + bass(t) * 0.4 * (1 - i / 10) + 0.15 * abs(math.sin(t * 7 + i))
        hgt = 8 + 50 * min(1, v)
        g = cairo.LinearGradient(0, 1640 - hgt, 0, 1640); g.add_color_stop_rgb(0, *AMB1); g.add_color_stop_rgb(1, *AMB2)
        P.rrect(c, 700 + i * 20, 1640 - hgt, 12, hgt, 3); c.set_source(g); c.fill()
    for wdt, a in ((14, 0.15), (7, 0.45), (3.5, 1)):  # itinéraire GPS
        c.move_to(470, 1660); c.line_to(470, 1600); c.line_to(510, 1570); c.line_to(510, 1520)
        c.set_source(vgrad(1520, 1660, [(0, (*AMB2, a)), (1, (*AMB1, a))])); c.set_line_width(wdt); c.stroke()
    c.arc(260, 1612, 46, math.pi * 0.75, math.pi * 1.9); c.set_source_rgb(*AMB1); c.set_line_width(6); c.stroke()
    c.move_to(330, 1500); c.line_to(410, 1500); c.line_to(330, 1720); c.line_to(250, 1720); c.close_path()
    c.set_source_rgba(1, 1, 1, 0.045); c.fill()
    c.restore()
    scr(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    glow(c, 540, 1560, 300, (0.6, 0.6, 1), 0.07)
    # aérateur fin sous l'écran
    c.move_to(170, 1740); c.curve_to(400, 1690, 680, 1690, 910, 1740); c.line_to(910, 1766); c.curve_to(680, 1716, 400, 1716, 170, 1766); c.close_path()
    c.set_source_rgb(0.03, 0.03, 0.045); c.fill_preserve(); c.set_source_rgb(0.55, 0.55, 0.62); c.set_line_width(3); c.stroke()
    P.amb_strip(c, [(180, 1785), (540, 1735), (900, 1785)], t, 3)


def shot_interior_lit_hd(c, t):
    shot_interior_hd(c, t); M.cabin_light(c, t, 1.0, True); paper_grain(c)


def shot_mirror_lit_hd(c, t):
    shot_mirror_hd(c, t); M.cabin_light(c, t, 0.55, False); paper_grain(c)


P.SHOTS["I"] = shot_interior_lit_hd
P.SHOTS["M"] = shot_mirror_lit_hd

if __name__ == "__main__":
    P.render()
