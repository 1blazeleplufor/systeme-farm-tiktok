"""Scénario « snack » : un snack / kebab de quartier ouvert la nuit (Paris, 2h14). Le gars aux écouteurs est attablé en terrasse.

Même entrées que parking.py (drive.npz, extract.wav) et même sortie (video.mp4).
Usage : python snack.py video.mp4 <durée> [--shots | --still t1,t2 | --planche sortie.png]
"""
import cairo, math, os, random, sys
import numpy as np
import solo as S
import parking as K
import persos as PS
from parking import W, H, INK, fv, beat_phase, ease, circle, ell, piece, limb, glow, lit
from parking import rrect as _rrect
from persos import BLACKS, ACCENTS, SKINS, HAIRCOLS, chain

WW, WH = 2200, 2400
def rrect(c, x, y, w, h, r=6):
    _rrect(c, x, y, w, h, r)


FONT = "Archivo Black"
FONT2 = "DejaVu Sans"
PS.RIM.update(l=(0.72, 0.45, 1.0), r=(1.0, 0.62, 0.32))

# ------------------------------------------------------------------ géométrie du lieu
GX0, GX1, GY0, GY1 = 740, 1560, 1150, 1522        # vitrine (verre)
WALL_BASE = 1580                                   # pied de façade (début du trottoir)
KERB = 1995
BX, BTOP, BBOT = 1075, 1300, 1470                  # broche
COUNTER_Y = 1470
DOOR = (480, 710)
CLOCK = (1236, 1398, 22)                           # v5 : horloge à droite de la broche, sous le bandeau (visible en F)
LAMP_X = 2120                                      # v5 : un peu plus à droite (les potes de droite sont écartés)
HEATER_X = 1514
HEATER_HEAD = 1150                                 # v5 : chauffage parasol à taille réelle (~2,2 m) : tête bien au-dessus de celle du hero
FAN = (1770, 1262)

BGA = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW, WH)
BGB = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW, WH)


# ------------------------------------------------------------------ petits outils
def txt(c, s, x, y, size, col, align="c", font=FONT, bold=False, alpha=1.0):
    c.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    e = c.text_extents(s)
    xx = x - e.x_advance / 2 if align == "c" else x - e.x_advance if align == "r" else x
    c.move_to(xx, y); c.set_source_rgba(*col, alpha); c.show_text(s)
    return e.x_advance


def vgrad(c, x, y0, w, y1, stops):
    g = cairo.LinearGradient(0, y0, 0, y1)
    for o, col in stops:
        g.add_color_stop_rgba(o, *col) if len(col) == 4 else g.add_color_stop_rgb(o, *col)
    return g


def flick(t, seed=0, rate=0.5):
    """Néon qui grésille de temps en temps (1 = plein feu)."""
    n = math.floor(t * rate + seed)
    r = random.Random(n * 977 + int(seed * 100))
    if r.random() < 0.18:
        u = (t * rate + seed) % 1.0
        return 0.55 + 0.45 * (1 if math.sin(u * 90) > 0 else 0)
    return 1.0


# ------------------------------------------------------------------ décor statique
def stone(c, x, y, w, h, base=(0.3, 0.27, 0.4)):
    piece(c, lambda: c.rectangle(x, y, w, h), base, lw=3, shadow=False)


def window_up(c, cx, y0, w, h, lit_=False, kind=0, seed=0):
    """Fenêtre haussmannienne : encadrement en pierre, deux battants, petits carreaux ; allumée ou éteinte."""
    r = random.Random(seed)
    piece(c, lambda: c.rectangle(cx - w / 2 - 9, y0 - 14, w + 18, h + 16), (0.36, 0.33, 0.46), lw=3, shadow=False)
    c.rectangle(cx - w / 2 - 14, y0 - 22, w + 28, 10); c.set_source_rgb(0.42, 0.39, 0.52); c.fill()          # linteau
    c.rectangle(cx - w / 2 - 14, y0 - 22, w + 28, 10); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    if lit_:
        g = vgrad(c, 0, y0, 0, y0 + h, [(0, (1, 0.82, 0.5)), (1, (0.95, 0.58, 0.3))])
    else:
        g = vgrad(c, 0, y0, 0, y0 + h, [(0, (0.07, 0.08, 0.2)), (1, (0.12, 0.1, 0.24))])
    c.rectangle(cx - w / 2, y0, w, h); c.set_source(g); c.fill()
    if lit_:
        if kind == 0:                                           # rideaux tirés à moitié
            for sx in (-1, 1):
                c.move_to(cx + sx * w / 2, y0); c.line_to(cx + sx * (w / 2 - 28), y0); c.curve_to(cx + sx * (w / 2 - 22), y0 + h * 0.4, cx + sx * (w / 2 - 34), y0 + h * 0.7, cx + sx * (w / 2 - 20), y0 + h)
                c.line_to(cx + sx * w / 2, y0 + h); c.close_path(); c.set_source_rgba(0.55, 0.25, 0.3, 0.9); c.fill()
        elif kind == 1:                                         # store à moitié baissé
            c.rectangle(cx - w / 2, y0, w, h * 0.45); c.set_source_rgba(0.85, 0.72, 0.55, 0.95); c.fill()
            for k in range(1, 6):
                c.move_to(cx - w / 2, y0 + k * h * 0.075); c.line_to(cx + w / 2, y0 + k * h * 0.075)
            c.set_source_rgba(0.5, 0.35, 0.2, 0.5); c.set_line_width(2); c.stroke()
        else:                                                   # plante sur le rebord
            for k in range(5):
                ell(c, cx - 22 + k * 11, y0 + h - 22 - (k % 2) * 9, 7, 16, (k - 2) * 0.25); c.set_source_rgb(0.12, 0.4, 0.24); c.fill()
    else:
        c.move_to(cx - w / 2 + 6, y0 + h * 0.45); c.line_to(cx - w * 0.05, y0 + 4); c.line_to(cx + w * 0.1, y0 + 4); c.line_to(cx - w / 2 + 6, y0 + h * 0.7)
        c.set_source_rgba(0.6, 0.55, 0.95, 0.07); c.fill()
    c.move_to(cx, y0); c.line_to(cx, y0 + h); c.move_to(cx - w / 2, y0 + h * 0.62); c.line_to(cx + w / 2, y0 + h * 0.62)
    c.move_to(cx - w / 4, y0); c.line_to(cx - w / 4, y0 + h * 0.62); c.move_to(cx + w / 4, y0); c.line_to(cx + w / 4, y0 + h * 0.62)
    c.set_source_rgba(0.04, 0.03, 0.09, 0.85); c.set_line_width(4); c.stroke()
    c.rectangle(cx - w / 2, y0, w, h); c.set_source_rgb(*INK); c.set_line_width(3.5); c.stroke()
    piece(c, lambda: c.rectangle(cx - w / 2 - 14, y0 + h, w + 28, 12), (0.4, 0.37, 0.5), lw=3, shadow=False)


def railing(c, x0, x1, y, h=30, col=(0.04, 0.03, 0.08)):
    """Garde-corps en fer forgé : lisses, barreaux, petites volutes."""
    c.rectangle(x0, y, x1 - x0, 4); c.rectangle(x0, y + h - 4, x1 - x0, 4); c.set_source_rgb(*col); c.fill()
    c.set_source_rgb(*col); c.set_line_width(3)
    x = x0 + 6
    while x < x1:
        c.move_to(x, y); c.line_to(x, y + h); x += 13
    c.stroke()
    x = x0 + 20
    while x < x1 - 20:
        circle(c, x + 6.5, y + h / 2, 7); x += 52
    c.set_line_width(2.5); c.stroke()
    c.rectangle(x0, y + h, x1 - x0, 8); c.set_source_rgb(0.3, 0.27, 0.4); c.fill()             # dalle du balcon
    c.rectangle(x0, y + h, x1 - x0, 8); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    c.rectangle(x0, y + h + 8, x1 - x0, 5); c.set_source_rgba(0, 0, 0, 0.35); c.fill()


def build_top(c):
    # ciel
    c.set_source(vgrad(c, 0, 0, 0, 500, [(0, (0.03, 0.03, 0.1)), (0.55, (0.1, 0.07, 0.25)), (1, (0.4, 0.21, 0.4))]))
    c.rectangle(0, 0, WW, 520); c.fill()
    r = random.Random(14)
    for _ in range(70):
        c.set_source_rgba(1, 1, 1, r.uniform(0.12, 0.55)); circle(c, r.uniform(0, WW), r.uniform(0, 300), r.uniform(1, 2.3)); c.fill()
    glow(c, 330, 170, 240, (0.95, 0.9, 1), 0.22)
    piece(c, lambda: circle(c, 330, 170, 54), (0.97, 0.95, 0.88), lw=3, shadow=False)
    # cheminées
    for cx_, h_ in ((560, 110), (1190, 100), (1720, 120), (2000, 95)):
        piece(c, lambda: c.rectangle(cx_ - 40, 345 - h_, 80, h_ + 10), (0.3, 0.17, 0.22), lw=3, shadow=False)
        for yy in range(int(345 - h_ + 14), 345, 18):
            c.move_to(cx_ - 40, yy); c.line_to(cx_ + 40, yy)
        c.set_source_rgba(0.1, 0.04, 0.08, 0.5); c.set_line_width(2); c.stroke()
        piece(c, lambda: c.rectangle(cx_ - 48, 345 - h_ - 12, 96, 14), (0.4, 0.37, 0.5), lw=3, shadow=False)
        for dx in (-22, 22):
            piece(c, lambda dx=dx: rrect(c, cx_ + dx - 11, 345 - h_ - 52, 22, 42, 5), (0.55, 0.28, 0.2), lw=2.5, shadow=False)
    # toit mansardé en zinc
    piece(c, lambda: c.rectangle(-20, 345, WW + 40, 130), (0.19, 0.21, 0.33), lw=3.5, shadow=False)
    c.rectangle(-20, 335, WW + 40, 14); c.set_source_rgb(0.34, 0.37, 0.52); c.fill()
    c.rectangle(-20, 335, WW + 40, 14); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    for k in range(9):
        yy = 362 + k * 13
        c.move_to(-20, yy); c.line_to(WW + 20, yy)
    c.set_source_rgba(0.05, 0.05, 0.15, 0.45); c.set_line_width(2); c.stroke()
    for k in range(9):
        yy = 362 + k * 13
        for x in range(int(-20 + (k % 2) * 17), WW, 34):
            c.move_to(x, yy); c.line_to(x, yy + 13)
    c.set_source_rgba(0.05, 0.05, 0.15, 0.3); c.set_line_width(1.5); c.stroke()
    # lucarnes
    for i, cx_ in enumerate((330, 800, 1270, 1740)):
        piece(c, lambda: (c.move_to(cx_ - 56, 475), c.line_to(cx_ - 56, 395), c.line_to(cx_, 350), c.line_to(cx_ + 56, 395), c.line_to(cx_ + 56, 475), c.close_path()), (0.36, 0.33, 0.46), lw=3, shadow=False)
        c.rectangle(cx_ - 34, 400, 68, 75)
        c.set_source(vgrad(c, 0, 400, 0, 475, [(0, (1, 0.8, 0.46)), (1, (0.9, 0.55, 0.3))]) if i == 2 else vgrad(c, 0, 400, 0, 475, [(0, (0.07, 0.08, 0.2)), (1, (0.12, 0.1, 0.24))]))
        c.fill()
        c.move_to(cx_, 400); c.line_to(cx_, 475); c.set_source_rgba(0.04, 0.03, 0.09, 0.85); c.set_line_width(4); c.stroke()
        c.rectangle(cx_ - 34, 400, 68, 75); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
        c.move_to(cx_ - 56, 395); c.line_to(cx_, 350); c.line_to(cx_ + 56, 395); c.set_source_rgb(0.5, 0.52, 0.68); c.set_line_width(5); c.stroke()
    # corniche
    piece(c, lambda: c.rectangle(-20, 475, WW + 40, 26), (0.4, 0.37, 0.5), lw=3, shadow=False)
    for x in range(10, WW, 40):
        piece(c, lambda x=x: c.rectangle(x, 501, 18, 14), (0.33, 0.3, 0.44), lw=2, shadow=False)


def build_facade(c):
    c.set_source(vgrad(c, 0, 500, 0, 1580, [(0, (0.3, 0.26, 0.4)), (1, (0.22, 0.2, 0.32))]))
    c.rectangle(-20, 500, WW + 40, 1100); c.fill()
    for y in range(520, 1000, 32):                                   # pierre de taille : joints horizontaux
        c.move_to(-20, y); c.line_to(WW + 20, y)
    c.set_source_rgba(0.1, 0.07, 0.2, 0.28); c.set_line_width(2); c.stroke()
    rr_ = random.Random(3)
    for y in range(520, 1000, 32):
        for x in range(rr_.randint(0, 120), WW, 170):
            c.move_to(x, y); c.line_to(x, y + 32)
    c.set_source_rgba(0.1, 0.07, 0.2, 0.2); c.set_line_width(2); c.stroke()
    cols = [130 + k * 235 for k in range(9)]
    lit_ = {1: 0, 4: 1, 6: 2, 13: 0, 17: 1, 21: 0, 24: 2}
    idx = 0
    for f, fy in enumerate((520, 676, 832)):
        for k, cx_ in enumerate(cols):
            on = idx in lit_
            window_up(c, cx_, fy, 92, 112, on, lit_.get(idx, 0), seed=idx)
            idx += 1
        if f == 0:                                                   # balconnets du 4e
            for cx_ in cols:
                railing(c, cx_ - 62, cx_ + 62, fy + 126, 24)
    railing(c, -20, WW + 20, 800, 30)                               # balcon filant
    railing(c, -20, WW + 20, 956, 30)                               # balcon filant du 2e
    for x in (62, 2138):                                            # descentes d'eau en zinc
        c.rectangle(x - 9, 500, 18, 1080); c.set_source_rgb(0.4, 0.42, 0.55); c.fill()
        c.rectangle(x - 9, 500, 18, 1080); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
        c.rectangle(x - 3, 500, 5, 1080); c.set_source_rgba(1, 1, 1, 0.18); c.fill()
        for y in range(560, 1580, 160):
            c.rectangle(x - 13, y, 26, 8); c.set_source_rgb(0.3, 0.32, 0.45); c.fill()
    # la lumière du lampadaire et de l'enseigne sur la pierre
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, LAMP_X, 1140, 620, (1, 0.8, 0.5), 0.16)
    glow(c, 1150, 1040, 760, (1, 0.35, 0.3), 0.13)
    c.restore()


def build_shopfront(c):
    # soubassement et façade commerciale (vert-noir)
    c.rectangle(-20, 950, WW + 40, 640); c.set_source(vgrad(c, 0, 950, 0, 1590, [(0, (0.06, 0.12, 0.12)), (1, (0.04, 0.08, 0.09))])); c.fill()
    c.rectangle(-20, 940, WW + 40, 16); c.set_source_rgb(0.45, 0.4, 0.55); c.fill()
    c.rectangle(-20, 940, WW + 40, 16); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    for x in (0, 450, 730, 1580, 1960):                                # pilastres
        piece(c, lambda x=x: c.rectangle(x - 16, 960, 32, 620), (0.1, 0.19, 0.18), lw=3, shadow=False)
        c.rectangle(x - 10, 960, 5, 620); c.set_source_rgba(1, 1, 1, 0.08); c.fill()
    # caisson d'enseigne (lettres dessinées en dynamique)
    piece(c, lambda: rrect(c, 800, 982, 700, 104, 14), (0.05, 0.03, 0.07), lw=4, shadow=True)
    rrect(c, 812, 994, 676, 80, 9); c.set_source_rgb(0.085, 0.045, 0.09); c.fill()


def build_interior(c):
    """Intérieur de la vitrine (derrière le cuistot) : mur carrelé chaud, bandeau menu, frigo, étagère, horloge."""
    c.save(); c.rectangle(GX0, GY0, GX1 - GX0, GY1 - GY0); c.clip()
    c.set_source(vgrad(c, 0, GY0, 0, GY1, [(0, (1.0, 0.86, 0.6)), (0.5, (0.96, 0.76, 0.5)), (1, (0.8, 0.52, 0.34))]))
    c.paint()
    c.set_source_rgba(0.55, 0.32, 0.18, 0.35); c.set_line_width(1.8)                     # carrelage
    for x in range(GX0, GX1, 38):
        c.move_to(x, GY0); c.line_to(x, GY1)
    for y in range(GY0, GY1, 38):
        c.move_to(GX0, y); c.line_to(GX1, y)
    c.stroke()
    # bandeau LED du plafond
    c.rectangle(GX0, GY0 + 100, GX1 - GX0, 10); c.set_source_rgb(1, 1, 0.92); c.fill()
    glow(c, 1150, GY0 + 110, 420, (1, 0.95, 0.75), 0.25)
    # bandeau menu rétro-éclairé
    for i, (name, price) in enumerate((("KEBAB", "7€"), ("TACOS", "8€"))):
        x = 1158 + i * 138                                   # 2e case finie avant le montant de la vitrine (x=1440) : « TACOS 8€ » entier
        piece(c, lambda x=x: rrect(c, x, 1296, 132, 48, 7), (0.1, 0.06, 0.08), lw=3, shadow=False)
        rrect(c, x + 5, 1301, 122, 38, 5); c.set_source_rgb(0.75, 0.15, 0.17) if i != 1 else c.set_source_rgb(0.9, 0.55, 0.14); c.fill()
        txt(c, f"{name} {price}", x + 66, 1328, 20, (1, 0.97, 0.88), font=FONT)
    # v5 : petit frigo vitré à canettes (à gauche, derrière le cuistot) : on en voit un bout dans le plan F
    sx0, sx1, sy0 = 744, 806, 1368
    piece(c, lambda: c.rectangle(sx0, sy0, sx1 - sx0, GY1 - sy0), (0.6, 0.63, 0.7), lw=3, shadow=False)
    c.rectangle(sx0 + 5, sy0 + 6, sx1 - sx0 - 10, GY1 - sy0 - 10); c.set_source(vgrad(c, 0, sy0, 0, GY1, [(0, (0.85, 0.95, 1)), (1, (0.55, 0.72, 0.9))])); c.fill()
    rr0 = random.Random(4)
    for row in range(3):
        y = sy0 + 10 + row * 34
        c.rectangle(sx0 + 5, y + 28, sx1 - sx0 - 10, 3); c.set_source_rgba(0.3, 0.4, 0.55, 0.8); c.fill()
        for k in range(3):
            col = rr0.choice([(0.8, 0.12, 0.15), (0.15, 0.3, 0.7), (0.95, 0.75, 0.1), (0.14, 0.5, 0.3), (0.5, 0.2, 0.6)])
            piece(c, lambda k=k, y=y, col=col: rrect(c, sx0 + 9 + k * 16, y + 2, 12, 26, 3), col, lw=1.6, shadow=False)
            c.rectangle(sx0 + 10.5 + k * 16, y + 12, 9, 4); c.set_source_rgba(1, 1, 1, 0.7); c.fill()
    c.rectangle(sx0 + 7, sy0 + 8, 5, GY1 - sy0 - 14); c.set_source_rgba(1, 1, 1, 0.3); c.fill()
    glow(c, (sx0 + sx1) / 2, sy0 + 60, 60, (0.8, 0.95, 1), 0.25)
    # étagère à bouteilles (gauche)
    c.rectangle(752, 1352, 92, 7); c.set_source_rgb(0.3, 0.2, 0.16); c.fill()
    for i, col in enumerate(((0.78, 0.12, 0.14), (0.96, 0.93, 0.82), (0.9, 0.5, 0.12), (0.78, 0.12, 0.14), (0.96, 0.93, 0.82))):
        piece(c, lambda i=i: rrect(c, 757 + i * 17, 1310, 13, 42, 4), col, lw=2, shadow=False)
        c.rectangle(759 + i * 17, 1300, 9, 12); c.set_source_rgb(*lit(col, 0.7)); c.fill()
    # horloge à 2h14
    cx_, cy_, r_ = CLOCK
    piece(c, lambda: circle(c, cx_, cy_, r_ + 5), (0.08, 0.08, 0.1), lw=3, shadow=True)
    piece(c, lambda: circle(c, cx_, cy_, r_), (0.97, 0.96, 0.9), lw=2, shadow=False)
    for k in range(12):
        a = k * math.pi / 6
        c.move_to(cx_ + math.sin(a) * (r_ - 7), cy_ - math.cos(a) * (r_ - 7)); c.line_to(cx_ + math.sin(a) * (r_ - 2), cy_ - math.cos(a) * (r_ - 2))
    c.set_source_rgb(*INK); c.set_line_width(2.6); c.stroke()
    ah = math.radians((2 + 14 / 60) * 30); am = math.radians(14 * 6)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(cx_, cy_); c.line_to(cx_ + math.sin(ah) * (r_ * 0.5), cy_ - math.cos(ah) * (r_ * 0.5)); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    c.move_to(cx_, cy_); c.line_to(cx_ + math.sin(am) * (r_ * 0.78), cy_ - math.cos(am) * (r_ * 0.78)); c.set_line_width(3.4); c.stroke()
    circle(c, cx_, cy_, 3.5); c.fill()
    # frigo à canettes
    fx0, fx1 = 1462, 1550
    piece(c, lambda: c.rectangle(fx0, 1308, fx1 - fx0, 214), (0.62, 0.65, 0.72), lw=3, shadow=False)
    c.rectangle(fx0 + 6, 1316, fx1 - fx0 - 12, 198); c.set_source(vgrad(c, 0, 1316, 0, 1514, [(0, (0.82, 0.93, 1)), (1, (0.55, 0.72, 0.9))])); c.fill()
    pals = [(0.8, 0.12, 0.15), (0.15, 0.3, 0.7), (0.85, 0.82, 0.78), (0.95, 0.75, 0.1), (0.14, 0.5, 0.3), (0.5, 0.2, 0.6)]
    rr_ = random.Random(8)
    for row in range(5):
        y = 1326 + row * 38
        c.rectangle(fx0 + 6, y + 31, fx1 - fx0 - 12, 3); c.set_source_rgba(0.3, 0.4, 0.55, 0.8); c.fill()
        for k in range(5):
            col = pals[rr_.randrange(6)]
            x = fx0 + 11 + k * 15.5
            piece(c, lambda x=x, y=y: rrect(c, x, y + 3, 12, 28, 3), col, lw=1.6, shadow=False)
            c.rectangle(x + 1.5, y + 14, 9, 5); c.set_source_rgba(1, 1, 1, 0.7); c.fill()
    c.rectangle(fx0 + 8, 1318, 7, 194); c.set_source_rgba(1, 1, 1, 0.3); c.fill()
    c.restore()


def build_back():
    c = cairo.Context(BGA)
    build_top(c); build_facade(c); build_shopfront(c)
    # menu mural (extérieur, à gauche de la porte)
    mx0, my0, mw, mh = 120, 1160, 270, 330
    piece(c, lambda: rrect(c, mx0 - 12, my0 - 12, mw + 24, mh + 24, 10), (0.04, 0.03, 0.06), lw=4, shadow=True)
    c.rectangle(mx0, my0, mw, mh); c.set_source(vgrad(c, 0, my0, 0, my0 + mh, [(0, (1, 0.86, 0.55)), (1, (0.95, 0.7, 0.4))])); c.fill()
    c.rectangle(mx0, my0, mw, 52); c.set_source_rgb(0.72, 0.12, 0.15); c.fill()
    txt(c, "MENU", mx0 + mw / 2, my0 + 40, 36, (1, 0.96, 0.85))
    items = (("KEBAB", "7,00"), ("GALETTE", "7,50"), ("TACOS", "8,00"), ("BURGER", "8,00"), ("FRITES", "3,00"), ("BOISSON", "2,00"))
    for i, (n, p_) in enumerate(items):
        y = my0 + 92 + i * 44
        txt(c, n, mx0 + 18, y, 26, (0.16, 0.07, 0.07), "l", FONT2, True)
        txt(c, p_ + " €", mx0 + mw - 16, y, 26, (0.55, 0.08, 0.1), "r", FONT2, True)
        c.move_to(mx0 + 14, y + 10); c.line_to(mx0 + mw - 14, y + 10); c.set_source_rgba(0.4, 0.2, 0.1, 0.4); c.set_line_width(1.8); c.set_dash([6, 5]); c.stroke(); c.set_dash([])
    # pastille « formule » ronde
    piece(c, lambda: circle(c, mx0 + mw - 22, my0 + mh + 22, 38), (0.95, 0.75, 0.12), lw=3, shadow=True)      # v5 : rentrée sous le menu (plus coupée au bord du plan W)
    txt(c, "8€", mx0 + mw - 22, my0 + mh + 34, 30, (0.4, 0.05, 0.08))
    glow(c, mx0 + mw / 2, my0 + mh / 2, 300, (1, 0.7, 0.4), 0.16)
    # porte vitrée
    d0, d1 = DOOR
    piece(c, lambda: c.rectangle(d0 - 14, 1128, d1 - d0 + 28, WALL_BASE - 1128), (0.05, 0.05, 0.08), lw=4, shadow=False)
    c.rectangle(d0, 1146, d1 - d0, 340); c.set_source(vgrad(c, 0, 1146, 0, 1486, [(0, (1, 0.86, 0.6)), (1, (0.9, 0.58, 0.34))])); c.fill()
    # intérieur vu à travers la porte : comptoir, tabourets, suspensions
    c.rectangle(d0, 1420, d1 - d0, 66); c.set_source_rgba(0.55, 0.3, 0.18, 0.7); c.fill()
    c.rectangle(d0, 1416, d1 - d0, 8); c.set_source_rgba(0.9, 0.9, 0.95, 0.8); c.fill()
    for sx_ in (d0 + 58, d1 - 58):
        c.move_to(sx_, 1146); c.line_to(sx_, 1226); c.set_source_rgba(0.2, 0.1, 0.1, 0.8); c.set_line_width(3); c.stroke()
        piece(c, lambda sx_=sx_: (c.move_to(sx_ - 26, 1252), c.curve_to(sx_ - 22, 1214, sx_ + 22, 1214, sx_ + 26, 1252), c.close_path()), (0.12, 0.08, 0.1), lw=2.5, shadow=False)
        glow(c, sx_, 1256, 46, (1, 0.95, 0.7), 0.7)
    for sx_ in (d0 + 52, d1 - 52):
        piece(c, lambda sx_=sx_: ell(c, sx_, 1396, 22, 7), (0.2, 0.1, 0.1), lw=2.5, shadow=False)
        c.move_to(sx_ - 12, 1398); c.line_to(sx_ - 18, 1486); c.move_to(sx_ + 12, 1398); c.line_to(sx_ + 18, 1486)
        c.set_source_rgba(0.2, 0.1, 0.1, 0.9); c.set_line_width(5); c.stroke()
    c.rectangle(d0, 1486, d1 - d0, WALL_BASE - 1486); c.set_source_rgb(0.08, 0.1, 0.12); c.fill()
    c.rectangle(d0, 1146, d1 - d0, 340); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    c.move_to((d0 + d1) / 2, 1146); c.line_to((d0 + d1) / 2, 1486); c.set_source_rgba(0.04, 0.03, 0.09, 0.9); c.set_line_width(7); c.stroke()
    for xx in (d1 - 38, d1 - 20):                                                 # poignées
        piece(c, lambda xx=xx: rrect(c, xx - 4, 1380, 8, 70, 4), (0.78, 0.8, 0.86), lw=2, shadow=False)
    c.rectangle(d0 + 8, 1150, 5, 330); c.set_source_rgba(1, 1, 1, 0.22); c.fill()
    build_interior(c)
    # sol : on peint aussi le trottoir derrière tout (le premier plan est dans BGB)


def build_front():
    c = cairo.Context(BGB)
    # --- plinthe sous la vitrine
    piece(c, lambda: c.rectangle(GX0 - 14, GY1, GX1 - GX0 + 28, WALL_BASE - GY1), (0.07, 0.09, 0.1), lw=3.5, shadow=False)
    for x in range(GX0 - 10, GX1 + 14, 40):
        c.move_to(x, GY1 + 2); c.line_to(x, WALL_BASE)
    for y in (GY1 + 28,):
        c.move_to(GX0 - 14, y); c.line_to(GX1 + 14, y)
    c.set_source_rgba(0.3, 0.38, 0.4, 0.25); c.set_line_width(2); c.stroke()
    c.rectangle(GX0 - 14, GY1 - 4, GX1 - GX0 + 28, 14); c.set_source_rgb(0.5, 0.52, 0.6); c.fill()
    c.rectangle(GX0 - 14, GY1 - 4, GX1 - GX0 + 28, 14); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    # --- comptoir-vitrine réfrigérée (devant le cuistot)
    cy0 = COUNTER_Y
    x0, x1 = GX0, 1440
    piece(c, lambda: c.rectangle(x0, cy0, x1 - x0, GY1 - cy0), (0.64, 0.68, 0.76), lw=3.5, shadow=False)
    c.rectangle(x0 + 6, cy0 + 12, x1 - x0 - 12, GY1 - cy0 - 18); c.set_source(vgrad(c, 0, cy0 + 12, 0, GY1, [(0, (0.82, 0.92, 1)), (1, (0.52, 0.66, 0.84))])); c.fill()
    bacs = [(0.25, 0.62, 0.25), (0.85, 0.2, 0.18), (0.95, 0.88, 0.7), (0.7, 0.3, 0.45), (0.5, 0.75, 0.3), (0.96, 0.7, 0.2), (0.88, 0.3, 0.2), (0.8, 0.85, 0.7), (0.2, 0.55, 0.25), (0.95, 0.5, 0.2)]
    n = 10
    bw = (x1 - x0 - 24) / n
    for i in range(n):
        bx_ = x0 + 12 + i * bw
        piece(c, lambda bx_=bx_: rrect(c, bx_ + 2, cy0 + 26, bw - 4, 24, 4), (0.78, 0.8, 0.86), lw=2, shadow=False)
        col = bacs[i]
        c.save(); rrect(c, bx_ + 5, cy0 + 22, bw - 10, 22, 6); c.clip()
        c.set_source_rgb(*col); c.paint()
        for k in range(8):
            circle(c, bx_ + 9 + (k * 7.3) % (bw - 16), cy0 + 28 + (k * 5) % 12, 5.5); c.set_source_rgb(*lit(col, 1.18, 0.04)); c.fill()
        c.restore()
    c.rectangle(x0 + 6, cy0 + 12, x1 - x0 - 12, 6); c.set_source_rgba(1, 1, 1, 0.45); c.fill()
    # plan de travail en inox + plateaux
    piece(c, lambda: c.rectangle(x0 - 6, cy0 - 12, x1 - x0 + 12, 14), (0.78, 0.8, 0.88), lw=3, shadow=False)
    # plancha (à droite de la broche)
    piece(c, lambda: (c.move_to(1108, cy0 - 12), c.line_to(1232, cy0 - 12), c.line_to(1240, cy0 - 26), c.line_to(1100, cy0 - 26), c.close_path()), (0.2, 0.2, 0.25), lw=3, shadow=False)
    for k, (dx, col) in enumerate(((0, (0.95, 0.85, 0.5)), (24, (0.7, 0.32, 0.18)), (50, (0.95, 0.85, 0.5)), (80, (0.6, 0.25, 0.14)), (104, (0.95, 0.8, 0.45)))):
        ell(c, 1118 + dx, cy0 - 22, 11, 5); c.set_source_rgb(*col); c.fill()
    # --- montants, reflets du verre
    for x in (GX0 - 4, GX1 + 4, 1448):
        c.rectangle(x - 8, GY0 - 6, 16, GY1 - GY0 + 10); c.set_source_rgb(0.11, 0.13, 0.15); c.fill()
        c.rectangle(x - 8, GY0 - 6, 16, GY1 - GY0 + 10); c.set_source_rgb(*INK); c.set_line_width(2.5); c.stroke()
    c.rectangle(GX0 - 12, GY0 - 6, GX1 - GX0 + 24, 12); c.set_source_rgb(0.11, 0.13, 0.15); c.fill()
    for (a, b, w_) in ((820, 900, 90), (1250, 1290, 40), (1380, 1440, 70)):
        c.move_to(a, GY0); c.line_to(a + w_, GY0); c.line_to(b + w_ - 90 + 60, GY1); c.line_to(b - 90 + 60 - w_ + 90, GY1); c.close_path()
        c.set_source_rgba(1, 1, 1, 0.06); c.fill()
    # --- store (auvent) rayé + lambrequin festonné
    ax0, ax1, ay0, ay1 = 770, 1530, 1100, 1236
    for k in range(20):
        a0 = ax0 + k * (ax1 - ax0) / 20; a1 = ax0 + (k + 1) * (ax1 - ax0) / 20
        b0 = ax0 - 28 + k * (ax1 - ax0 + 56) / 20; b1 = ax0 - 28 + (k + 1) * (ax1 - ax0 + 56) / 20
        c.move_to(a0, ay0); c.line_to(a1, ay0); c.line_to(b1, ay1); c.line_to(b0, ay1); c.close_path()
        c.set_source_rgb(0.62, 0.12, 0.17) if k % 2 == 0 else c.set_source_rgb(0.93, 0.87, 0.74); c.fill()
    g = cairo.LinearGradient(0, ay0, 0, ay1)
    g.add_color_stop_rgba(0, 0, 0, 0.1, 0.35); g.add_color_stop_rgba(1, 1, 0.8, 0.5, 0.18)
    c.move_to(ax0, ay0); c.line_to(ax1, ay0); c.line_to(ax1 + 28, ay1); c.line_to(ax0 - 28, ay1); c.close_path(); c.set_source(g); c.fill()
    c.move_to(ax0, ay0); c.line_to(ax1, ay0); c.line_to(ax1 + 28, ay1); c.line_to(ax0 - 28, ay1); c.close_path(); c.set_source_rgb(*INK); c.set_line_width(3.5); c.stroke()
    nv = 20
    for k in range(nv):                                                                   # lambrequin festonné
        x0_ = ax0 - 28 + k * (ax1 - ax0 + 56) / nv; w_ = (ax1 - ax0 + 56) / nv
        c.move_to(x0_, ay1); c.line_to(x0_ + w_, ay1); c.line_to(x0_ + w_, ay1 + 20); c.curve_to(x0_ + w_, ay1 + 44, x0_, ay1 + 44, x0_, ay1 + 20); c.close_path()
        c.set_source_rgb(0.62, 0.12, 0.17) if k % 2 == 0 else c.set_source_rgb(0.93, 0.87, 0.74); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(2.8); c.stroke()
    c.rectangle(ax0 - 28, ay1 - 3, ax1 - ax0 + 56, 8); c.set_source_rgb(0.3, 0.06, 0.1); c.fill()
    c.save(); c.rectangle(ax0 - 28, ay1 + 8, ax1 - ax0 + 56, 90); c.clip()                # ombre du store sur la vitre
    g = cairo.LinearGradient(0, ay1 + 20, 0, ay1 + 90); g.add_color_stop_rgba(0, 0.1, 0.03, 0.05, 0.4); g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.rectangle(GX0, ay1 + 20, GX1 - GX0, 70); c.set_source(g); c.fill(); c.restore()
    # --- tuyau de l'extracteur + enseigne drapeau + fenêtre de droite
    fx, fy = FAN
    piece(c, lambda: circle(c, fx, fy, 56), (0.5, 0.53, 0.62), lw=3.5, shadow=True)
    piece(c, lambda: circle(c, fx, fy, 44), (0.12, 0.12, 0.17), lw=3, shadow=False)
    for k in range(8):
        a = k * math.pi / 4 + 0.2
        c.move_to(fx, fy); c.line_to(fx + 40 * math.cos(a), fy + 40 * math.sin(a))
    c.set_source_rgba(0.6, 0.62, 0.72, 0.8); c.set_line_width(5); c.stroke()
    circle(c, fx, fy, 9); c.set_source_rgb(0.5, 0.53, 0.62); c.fill()
    piece(c, lambda: c.rectangle(1590, 1000, 100, 360), (0.05, 0.03, 0.07), lw=4, shadow=True)       # support du drapeau
    c.rectangle(1560, 1022, 36, 8); c.rectangle(1560, 1330, 36, 8); c.set_source_rgb(0.2, 0.2, 0.26); c.fill()
    wx0, wy0 = 1850, 1215
    piece(c, lambda: c.rectangle(wx0 - 8, wy0 - 8, 164, 300), (0.1, 0.19, 0.18), lw=3, shadow=False)
    c.rectangle(wx0, wy0, 148, 284); c.set_source(vgrad(c, 0, wy0, 0, wy0 + 284, [(0, (0.9, 0.62, 0.34)), (1, (0.55, 0.32, 0.22))])); c.fill()
    for k in range(14):                                                                   # store vénitien
        c.move_to(wx0, wy0 + 8 + k * 20); c.line_to(wx0 + 148, wy0 + 8 + k * 20)
    c.set_source_rgba(0.25, 0.1, 0.08, 0.6); c.set_line_width(2.5); c.stroke()
    c.rectangle(wx0, wy0, 148, 284); c.set_source_rgb(*INK); c.set_line_width(3.5); c.stroke()
    # --- trottoir
    sw0 = WALL_BASE
    c.rectangle(-20, sw0, WW + 40, KERB - sw0)
    c.set_source(vgrad(c, 0, sw0, 0, KERB, [(0, (0.21, 0.19, 0.28)), (0.5, (0.15, 0.13, 0.22)), (1, (0.1, 0.09, 0.17))])); c.fill()
    c.rectangle(-20, sw0, WW + 40, 14); c.set_source_rgba(0, 0, 0, 0.4); c.fill()
    y = sw0
    k = 0
    while y < KERB:                                                                       # dalles : joints horizontaux, de plus en plus larges
        c.move_to(-20, y); c.line_to(WW + 20, y)
        y += 26 + k * 3.2; k += 1
    c.set_source_rgba(0.04, 0.03, 0.1, 0.5); c.set_line_width(2.4); c.stroke()
    for i in range(-16, 40):                                                              # joints verticaux en perspective
        x0_ = 1100 + (i - 12) * 160
        c.move_to(1100 + (x0_ - 1100) * 0.55, sw0); c.line_to(1100 + (x0_ - 1100) * 1.35, KERB)
    c.set_source_rgba(0.04, 0.03, 0.1, 0.4); c.set_line_width(2.2); c.stroke()
    c.save(); c.rectangle(-20, sw0, WW + 40, KERB - sw0); c.clip()
    c.set_operator(cairo.OPERATOR_ADD)
    for (gx, gy, gr, col, a) in ((1150, 1700, 780, (1, 0.74, 0.4), 0.22), (1150, 1620, 520, (1, 0.35, 0.3), 0.10), (595, 1700, 300, (1, 0.8, 0.5), 0.13), (240, 1620, 330, (1, 0.72, 0.4), 0.10),
                                 (LAMP_X, 1720, 520, (1, 0.82, 0.5), 0.15)):
        c.save(); c.translate(gx, gy); c.scale(1, 0.4); glow(c, 0, 0, gr, col, a); c.restore()
    r_ = random.Random(5)
    for _ in range(18):                                                                   # flaques : sombres au centre, bord haut qui renvoie la lumière de la vitrine
        x, yy = r_.uniform(60, WW - 60), r_.uniform(1720, 1960)
        rx_, ry_ = r_.uniform(60, 170), r_.uniform(8, 18)
        c.save(); c.set_operator(cairo.OPERATOR_OVER)
        c.save(); c.translate(x, yy); c.scale(1, ry_ / rx_)
        g = cairo.RadialGradient(0, 0, 0, 0, 0, rx_); g.add_color_stop_rgba(0, 0.03, 0.02, 0.1, 0.32); g.add_color_stop_rgba(0.8, 0.03, 0.02, 0.1, 0.2); g.add_color_stop_rgba(1, 0.03, 0.02, 0.1, 0)
        c.arc(0, 0, rx_, 0, 2 * math.pi); c.set_source(g); c.fill(); c.restore()
        c.save(); c.translate(x, yy); c.scale(1, ry_ / rx_); c.arc(0, 0, rx_ * 0.82, math.pi * 1.15, math.pi * 1.85); c.restore()
        warm = max(0.0, 1 - abs(x - 1150) / 1100)
        c.set_source_rgba(1, 0.72 + 0.1 * (1 - warm), 0.45 + 0.3 * (1 - warm), 0.10 + 0.14 * warm); c.set_line_width(3); c.stroke()
        c.restore()
    c.restore()
    # --- bordure de trottoir + caniveau + route
    piece(c, lambda: c.rectangle(-20, KERB, WW + 40, 34), (0.46, 0.45, 0.55), lw=3.5, shadow=False)
    c.rectangle(-20, KERB, WW + 40, 8); c.set_source_rgba(1, 1, 1, 0.2); c.fill()
    c.rectangle(-20, KERB + 34, WW + 40, WH - KERB - 34); c.set_source(vgrad(c, 0, KERB + 34, 0, WH, [(0, (0.07, 0.06, 0.12)), (1, (0.03, 0.03, 0.07))])); c.fill()
    c.rectangle(-20, KERB + 34, WW + 40, 22); c.set_source_rgba(0.5, 0.4, 0.6, 0.15); c.fill()
    c.save(); c.rectangle(-20, KERB + 56, WW + 40, WH - KERB - 56); c.clip(); c.set_operator(cairo.OPERATOR_ADD)       # reflets des lumières sur la chaussée mouillée
    rr2 = random.Random(31)
    for (rx, rw, col, a, ln) in ((1150, 420, (1, 0.3, 0.28), 0.12, 330), (1020, 200, (1, 0.7, 0.4), 0.15, 360), (1380, 220, (1, 0.72, 0.4), 0.12, 330), (HEATER_X, 110, (1, 0.5, 0.2), 0.14, 280),
                                 (LAMP_X, 130, (1, 0.85, 0.5), 0.2, 400), (595, 160, (0.3, 0.9, 1), 0.09, 260), (250, 200, (1, 0.7, 0.4), 0.08, 260)):
        # reflet sur le bitume mouillé : traînée verticale faite de petits traits horizontaux (ondulations), plus de tache floue
        c.save(); c.translate(rx, KERB + 70); c.scale(1, 0.5); glow(c, 0, 0, rw * 0.45, col, a * 0.5); c.restore()
        y_ = KERB + 62
        while y_ < KERB + 62 + ln:
            u = (y_ - KERB - 62) / ln
            hw_ = rw * 0.28 * (1 - 0.55 * u) * (0.6 + 0.4 * abs(math.sin(y_ * 0.21 + rx)))
            xo = rr2.uniform(-1, 1) * rw * 0.05
            aa = a * 1.5 * (1 - u) ** 1.5
            gd = cairo.LinearGradient(rx + xo - hw_, 0, rx + xo + hw_, 0)                    # trait aux bouts fondus (pas d'effet code-barres)
            gd.add_color_stop_rgba(0, *col, 0); gd.add_color_stop_rgba(0.5, *col, aa); gd.add_color_stop_rgba(1, *col, 0)
            c.rectangle(rx + xo - hw_, y_, 2 * hw_, 4); c.set_source(gd); c.fill()
            y_ += 10 + 6 * u
    c.restore()


build_back(); build_front()


# ------------------------------------------------------------------ éléments dynamiques
def neon_sign(c, t):
    """Enseigne « SNACK » + « OUVERT » + enseigne drapeau « KEBAB » (néon qui grésille un peu)."""
    f = flick(t, 0.3, 0.4)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, 1150, 1040, 520, (1, 0.3, 0.28), 0.22 * f)
    c.restore()
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(84)
    word = "SNACK"
    e = c.text_extents(word)
    c.save(); c.translate(1150 - e.x_advance / 2 - e.x_bearing * 0, 1058)
    c.text_path(word)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(1, 0.25, 0.22, 0.35 * f); c.set_line_width(16); c.stroke_preserve()
    c.set_source_rgba(1, 0.4, 0.3, 0.8 * f); c.set_line_width(7); c.stroke_preserve()
    c.set_source_rgb(1, 0.9, 0.82 if f > 0.8 else 0.6); c.fill()
    c.restore()
    txt(c, "KEBAB · TACOS · BURGERS", 1150, 1076, 17, (1, 0.8, 0.6), font=FONT2, bold=True, alpha=0.85 * f)
    # enseigne drapeau
    f2 = flick(t, 4.1, 0.3)
    c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, 1640, 1180, 240, (1, 0.35, 0.25), 0.2 * f2); c.restore()
    for i, ch in enumerate("KEBAB"):
        yy = 1058 + i * 62
        piece(c, lambda yy=yy: rrect(c, 1604, yy - 48, 72, 56, 8), (0.1, 0.04, 0.07), lw=2.5, shadow=False)
        c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(46)
        ex = c.text_extents(ch)
        c.move_to(1636 - ex.x_advance / 2, yy - 6); c.text_path(ch)
        c.set_source_rgba(1, 0.4, 0.3, 0.75 * f2); c.set_line_width(5); c.stroke_preserve(); c.set_source_rgb(1, 0.92, 0.82); c.fill()
    # OUVERT sur la porte (tube bleu-vert)
    f3 = flick(t, 9.7, 0.35)
    ox, oy = (DOOR[0] + DOOR[1]) / 2, 1182
    c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, ox, oy, 190, (0.2, 0.9, 1), 0.28 * f3); c.restore()
    piece(c, lambda: rrect(c, ox - 98, oy - 28, 196, 52, 12), (0.04, 0.05, 0.1), lw=3, shadow=False)
    rrect(c, ox - 90, oy - 21, 180, 38, 9); c.set_source_rgba(0.3, 1, 0.95, 0.9 * f3); c.set_line_width(3.2); c.stroke()
    txt(c, "OUVERT", ox, oy + 8, 30, (0.75, 1, 0.98), font=FONT, alpha=f3)


def broche(c, t):
    bx, top, bot = BX, BTOP, BBOT
    # panneau chauffant derrière la viande
    piece(c, lambda: c.rectangle(bx - 72, top - 6, 144, bot - top + 8), (0.12, 0.06, 0.06), lw=3, shadow=False)
    for k in range(9):
        yy = top + 10 + k * 18.5
        c.rectangle(bx - 66, yy, 132, 8); c.set_source_rgb(1, 0.5 + 0.1 * math.sin(t * 6 + k), 0.12); c.fill()
    glow(c, bx, (top + bot) / 2, 160, (1, 0.45, 0.1), 0.35)
    # tige + plateau
    c.rectangle(bx - 3, top - 22, 6, bot - top + 30); c.set_source_rgb(0.75, 0.77, 0.84); c.fill()

    def hw(u):
        return 24 + 38 * (1 - u) ** 0.75 * (1 + 0.1 * math.sin(u * 9))

    def cone():
        n = 28
        c.move_to(bx - hw(0), top)
        for i in range(n + 1):
            u = i / n; c.line_to(bx - hw(u), top + (bot - 14 - top) * u)
        for i in range(n, -1, -1):
            u = i / n; c.line_to(bx + hw(u), top + (bot - 14 - top) * u)
        c.close_path()
    c.save(); c.translate(7, 8); cone(); c.set_source_rgba(0, 0, 0, 0.3); c.fill(); c.restore()
    cone()
    g = cairo.LinearGradient(bx - 64, 0, bx + 64, 0)
    g.add_color_stop_rgb(0, 0.32, 0.14, 0.07); g.add_color_stop_rgb(0.3, 0.75, 0.42, 0.2); g.add_color_stop_rgb(0.55, 0.88, 0.55, 0.26); g.add_color_stop_rgb(1, 0.38, 0.17, 0.08)
    c.set_source(g); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3.5); c.stroke()
    c.save(); cone(); c.clip()
    ang0 = t * 0.9
    r_ = random.Random(21)
    for j in range(46):                                                              # morceaux de viande qui tournent avec la broche
        u = (j * 0.173 + r_.random() * 0.05) % 1.0
        a = ang0 + r_.uniform(0, 2 * math.pi)
        cs = math.cos(a)
        if cs < 0.05:
            continue
        x = bx + hw(u) * math.sin(a)
        y = top + (bot - 14 - top) * u
        w_ = 15 * cs + 3
        col = r_.choice([(0.92, 0.62, 0.3), (0.55, 0.26, 0.12), (0.8, 0.46, 0.2), (0.38, 0.16, 0.08), (0.96, 0.75, 0.42)])
        ell(c, x, y, w_, 7.5, r_.uniform(-0.2, 0.2)); c.set_source_rgba(*col, 0.9); c.fill()
    for k in range(10):                                                              # couches : arcs de cercle
        u = (k + 0.5) / 10
        yy = top + (bot - 14 - top) * u
        c.move_to(bx - hw(u), yy); c.curve_to(bx - hw(u) * 0.4, yy + 7, bx + hw(u) * 0.4, yy + 7, bx + hw(u), yy)
    c.set_source_rgba(0.2, 0.07, 0.03, 0.45); c.set_line_width(2.2); c.stroke()
    g = cairo.LinearGradient(bx - 64, 0, bx + 64, 0)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.3); g.add_color_stop_rgba(0.28, 1, 0.9, 0.7, 0.28); g.add_color_stop_rgba(0.42, 1, 1, 1, 0); g.add_color_stop_rgba(0.8, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.3)
    c.set_source(g); c.paint()
    c.restore()
    cone(); c.set_source_rgb(*INK); c.set_line_width(3.5); c.stroke()
    piece(c, lambda: ell(c, bx, top - 4, 22, 7), (0.7, 0.72, 0.8), lw=2.5, shadow=False)                          # plateau du haut
    piece(c, lambda: ell(c, bx, bot - 10, 52, 12), (0.68, 0.7, 0.78), lw=3, shadow=False)                           # bac à jus
    c.rectangle(bx - 52, bot - 10, 104, 12); c.set_source_rgb(0.6, 0.62, 0.7); c.fill()
    for k in range(3):                                                                # gouttes de jus
        u = ((t * 0.7 + k * 0.33) % 1.0)
        circle(c, bx + (k - 1) * 14, bot - 90 + u * 70, 2.8 - u); c.set_source_rgba(1, 0.65, 0.2, 0.9 * (1 - u * 0.4)); c.fill()


def puff(c, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(0.55, *col, a * 0.55); g.add_color_stop_rgba(1, *col, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2 * math.pi); c.fill()


def steam(c, x, y, t, seed=0, n=9, up=150, spread=40, r0=14, col=(0.88, 0.86, 0.96), a0=0.34, speed=0.22):
    """Fumée / buée qui monte en panache, bords doux (déterministe : marche aussi pour les images fixes)."""
    for i in range(n):
        u = (t * speed + i / n + seed) % 1.0
        xx = x + spread * (math.sin(u * 5 + i * 1.7 + seed * 3) * (0.3 + u * 0.7)) + spread * 0.4 * u
        yy = y - u * up
        r = r0 * 1.6 + u * r0 * 3.2
        a = a0 * math.sin(u * math.pi) ** 0.8
        puff(c, xx, yy, r, col, a)


def interior_dyn(c, t):
    broche(c, t)
    # plancha : fumée + reflets
    # v5 : la plancha fume pour de vrai (Nora) : une fumée grise qui se lit sur le carrelage clair, puis un voile blanc
    steam(c, 1172, COUNTER_Y - 30, t, 0.3, 9, 170, 24, 11, (0.42, 0.36, 0.36), 0.3, 0.3)
    steam(c, 1172, COUNTER_Y - 30, t, 0.45, 9, 150, 22, 9, (0.98, 0.98, 1.0), 0.6, 0.3)
    c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, 1170, COUNTER_Y - 24, 70, (1, 0.5, 0.2), 0.3); c.restore()


def sign_dyn(c, t):
    neon_sign(c, t)


def smoke_outside(c, t):
    fx, fy = FAN
    steam(c, fx, fy - 40, t, 0.0, 12, 330, 70, 22, (0.82, 0.78, 0.95), 0.3, 0.12)
    steam(c, 560, 235, t, 0.5, 8, 160, 30, 12, (0.8, 0.76, 0.92), 0.22, 0.1)


def lamp_post(c, t):
    x = LAMP_X
    base_y = KERB - 8
    c.save(); c.translate(x, base_y); c.scale(1, 0.2); glow(c, 0, 0, 90, (0, 0, 0), 0.5); c.restore()
    col, hi = (0.07, 0.17, 0.15), (0.2, 0.42, 0.36)
    piece(c, lambda: (c.move_to(x - 38, base_y), c.curve_to(x - 28, base_y - 40, x - 16, base_y - 70, x - 12, base_y - 120), c.line_to(x + 12, base_y - 120), c.curve_to(x + 16, base_y - 70, x + 28, base_y - 40, x + 38, base_y), c.close_path()), col, lw=3.5, shadow=False)
    piece(c, lambda: c.rectangle(x - 9, 1200, 18, base_y - 120 - 1200), col, lw=3, shadow=False)
    for yy in (1230, base_y - 140):
        piece(c, lambda yy=yy: rrect(c, x - 16, yy, 32, 12, 5), hi, lw=2.5, shadow=False)
    c.rectangle(x - 4, 1210, 3, 600); c.set_source_rgba(1, 1, 1, 0.14); c.fill()
    piece(c, lambda: (c.move_to(x - 30, 1204), c.line_to(x + 30, 1204), c.line_to(x + 22, 1178), c.line_to(x - 22, 1178), c.close_path()), col, lw=3, shadow=False)
    f = 0.9 + 0.1 * math.sin(t * 13) * (1 if int(t * 0.7) % 5 == 0 else 0.2)
    piece(c, lambda: (c.move_to(x - 24, 1178), c.line_to(x + 24, 1178), c.line_to(x + 34, 1100), c.line_to(x - 34, 1100), c.close_path()), (1, 0.9, 0.62), lw=3, shadow=False)
    piece(c, lambda: (c.move_to(x - 40, 1100), c.line_to(x + 40, 1100), c.line_to(x, 1062), c.close_path()), col, lw=3, shadow=False)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, x, 1140, 250, (1, 0.82, 0.5), 0.5 * f)
    c.save(); c.translate(x, 1780); c.scale(1, 0.22); glow(c, 0, 0, 380, (1, 0.8, 0.45), 0.2 * f); c.restore()
    c.restore()


def heater(c, t):
    """Chauffage parasol à gaz, à taille réelle (v5) : ~2,2 m, la tête rougeoyante bien au-dessus de la tête du hero assis."""
    x = HEATER_X
    base = 1888
    hy = HEATER_HEAD                                                                  # haut de la grille chauffante
    c.save(); c.translate(x, base + 6); c.scale(1, 0.2); glow(c, 0, 0, 110, (0, 0, 0), 0.5); c.restore()
    piece(c, lambda: ell(c, x, base, 38, 11), (0.22, 0.23, 0.29), lw=3, shadow=False)          # socle plus petit : il ne touche aucun pied de table
    piece(c, lambda: rrect(c, x - 7, hy + 20, 14, base - hy - 20), (0.42, 0.44, 0.52), lw=3, shadow=False)
    piece(c, lambda: rrect(c, x - 22, 1700, 44, 170, 10), (0.34, 0.36, 0.44), lw=3, shadow=False)          # carter de la bouteille
    c.rectangle(x - 5, hy + 20, 4, base - hy - 20); c.set_source_rgba(1, 1, 1, 0.16); c.fill()
    fl = 0.85 + 0.15 * math.sin(t * 11 + 1.3)
    # grille chauffante qui rougeoie sous le réflecteur
    piece(c, lambda: rrect(c, x - 30, hy, 60, 26, 8), (0.18, 0.18, 0.22), lw=3, shadow=False)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    for k in range(6):
        c.move_to(x - 24, hy + 5 + k * 3.6); c.line_to(x + 24, hy + 5 + k * 3.6)
    c.set_source_rgba(1, 0.5, 0.15, 0.95 * fl); c.set_line_width(2.4); c.stroke()
    c.restore()
    ry = hy - 6                                                                       # réflecteur en chapeau, plus large
    refl = lambda: (c.move_to(x - 92, ry), c.curve_to(x - 80, ry - 74, x + 80, ry - 74, x + 92, ry), c.line_to(x + 74, ry + 5), c.curve_to(x + 36, ry - 10, x - 36, ry - 10, x - 74, ry + 5), c.close_path())
    piece(c, refl, (0.3, 0.32, 0.4), lw=3.5, shadow=False)
    c.save(); refl(); c.clip()
    g = cairo.LinearGradient(x - 92, 0, x + 92, 0); g.add_color_stop_rgba(0, 0.9, 0.7, 1, 0.45); g.add_color_stop_rgba(0.3, 1, 1, 1, 0.0); g.add_color_stop_rgba(1, 1, 0.6, 0.3, 0.4)
    c.set_source(g); c.paint(); c.restore()
    piece(c, lambda: rrect(c, x - 8, ry - 64, 16, 14, 5), (0.22, 0.23, 0.29), lw=2.5, shadow=False)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, x, hy + 40, 190, (1, 0.5, 0.15), 0.32 * fl)
    c.save(); c.translate(x, 1850); c.scale(1, 0.22); glow(c, 0, 0, 300, (1, 0.5, 0.18), 0.18 * fl); c.restore()
    c.restore()


def light_over(c, t):
    """Lumières ajoutées par-dessus les gens : reflets chauds de la vitrine, néon rose, chauffage, lampadaire.
    v5 : la vitrine éclaire vraiment les persos de la terrasse (Jade), le chauffage réchauffe l'épaule du hero de son côté,
    le lampadaire touche le pote à la casquette (Nora)."""
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    f = flick(t, 0.3, 0.4)
    glow(c, 1150, 1640, 560, (1, 0.68, 0.35), 0.09)
    glow(c, 1150, 1500, 700, (1, 0.35, 0.3), 0.05 * f)
    glow(c, 1300, 1560, 230, (1, 0.7, 0.42), 0.07)                         # le hero, juste devant la vitrine
    fl = 0.85 + 0.15 * math.sin(t * 11 + 1.3)
    glow(c, HEATER_X - 30, HEATER_HEAD + 330, 230, HEAT, 0.13 * fl)        # cône orange du chauffage vers l'épaule du hero
    glow(c, HEATER_X, 1700, 300, HEAT, 0.07)
    glow(c, LAMP_X - 110, 1520, 260, LAMPC, 0.08)                          # lampadaire sur la table de droite
    c.restore()


# ------------------------------------------------------------------ mobilier et accessoires
def chair_behind(c):
    """Chaise bistrot en rotin (dossier + pieds), origine = milieu de l'assise (y=0). À dessiner avant le perso."""
    wood = (0.33, 0.19, 0.1)
    for sx in (-1, 1):                                                       # pieds arrière
        c.move_to(sx * 112, 6); c.line_to(sx * 126, 176)
    c.set_source_rgb(*INK); c.set_line_width(13); c.stroke()
    for sx in (-1, 1):
        c.move_to(sx * 112, 6); c.line_to(sx * 126, 176)
    c.set_source_rgb(*wood); c.set_line_width(7); c.stroke()
    piece(c, lambda: (c.move_to(-122, 8), c.line_to(-130, -318), c.curve_to(-70, -352, 70, -352, 130, -318), c.line_to(122, 8), c.close_path()), (0.26, 0.15, 0.09), lw=3.5, shadow=True)
    c.save(); c.move_to(-122, 8); c.line_to(-130, -318); c.curve_to(-70, -352, 70, -352, 130, -318); c.line_to(122, 8); c.close_path(); c.clip()
    for k in range(-14, 16):                                                 # cannage
        c.move_to(k * 18 - 160, -360); c.line_to(k * 18 + 60, 20)
        c.move_to(k * 18 + 160, -360); c.line_to(k * 18 - 60, 20)
    c.set_source_rgba(0.62, 0.4, 0.2, 0.5); c.set_line_width(2.2); c.stroke()
    c.restore()
    c.move_to(-130, -318); c.curve_to(-70, -352, 70, -352, 130, -318); c.set_source_rgb(*wood); c.set_line_width(12); c.stroke()
    c.move_to(-130, -318); c.curve_to(-70, -352, 70, -352, 130, -318); c.set_source_rgba(1, 0.8, 0.5, 0.35); c.set_line_width(3); c.stroke()
    for sx in (-1, 1):
        c.move_to(sx * 128, -318); c.line_to(sx * 120, 8); c.set_source_rgb(*wood); c.set_line_width(11); c.stroke()


def chair_front(c):
    """Bord avant de l'assise (par-dessus les cuisses)."""
    pass


def table_back(c, tx, ty, w, floor_y):
    """v5 : ombre au sol + pieds ARRIÈRE de la table, dessinés AVANT les gens assis (ils sont derrière leurs tibias)."""
    d = 62
    c.save(); c.translate(tx, floor_y + 4); c.scale(1, 0.12); glow(c, 0, 0, w * 0.7, (0, 0, 0), 0.5); c.restore()
    for col, lw in ((INK, 14), ((0.09, 0.09, 0.13), 7)):
        for sx in (-1, 1):
            c.move_to(tx + sx * (w * 0.43 - 24), ty - d / 2 + 10); c.line_to(tx + sx * (w * 0.43 - 18), floor_y - 36)
        c.set_source_rgb(*col); c.set_line_width(lw); c.stroke()


def table(c, tx, ty, w, floor_y, top=(0.9, 0.87, 0.8)):
    """Table de terrasse en formica, vue de face légèrement plongeante. (tx, ty) = centre du plateau.
    v5 : seuls les pieds AVANT sont ici (les arrière sont dans table_back) ; ils tombent aux coins, en dehors des baskets,
    jusqu'au sol (plus bas que les semelles) : aucun pied de table ne recouvre une chaussure."""
    d = 62
    lw_ = (0.09, 0.09, 0.13)
    for col, lw in ((INK, 14), (lw_, 7)):
        for sx in (-1, 1):
            c.move_to(tx + sx * (w / 2 - 24), ty + 12); c.line_to(tx + sx * (w / 2 - 14), floor_y + 20)
        c.set_source_rgb(*col); c.set_line_width(lw); c.stroke()
    for sx in (-1, 1):                                                       # patin au sol
        ell(c, tx + sx * (w / 2 - 14), floor_y + 21, 9, 3.5); c.set_source_rgb(*INK); c.fill()
    top_poly = lambda: (c.move_to(tx - w * 0.43, ty - d / 2), c.line_to(tx + w * 0.43, ty - d / 2), c.line_to(tx + w / 2, ty + d / 2), c.line_to(tx - w / 2, ty + d / 2), c.close_path())
    piece(c, lambda: (c.move_to(tx - w / 2, ty + d / 2), c.line_to(tx + w / 2, ty + d / 2), c.line_to(tx + w / 2 - 4, ty + d / 2 + 14), c.line_to(tx - w / 2 + 4, ty + d / 2 + 14), c.close_path()), (0.7, 0.66, 0.6), lw=3, shadow=False)
    piece(c, top_poly, top, lw=3.5, shadow=True)
    c.save(); top_poly(); c.clip()
    g = cairo.LinearGradient(tx - w / 2, 0, tx + w / 2, 0); g.add_color_stop_rgba(0, 0.9, 0.5, 1, 0.18); g.add_color_stop_rgba(0.5, 1, 0.8, 0.5, 0.2); g.add_color_stop_rgba(1, 1, 0.6, 0.3, 0.2)
    c.set_source(g); c.paint(); c.restore()
    c.move_to(tx - w * 0.43 + 8, ty - d / 2 + 8); c.line_to(tx + w * 0.43 - 8, ty - d / 2 + 8); c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(3); c.stroke()


def can(c, x, y, col, h=62, band=(0.95, 0.95, 0.95)):
    """Canette générique (aucun texte, bande de couleur), (x, y) = base posée."""
    w = 29
    piece(c, lambda: rrect(c, x - w / 2, y - h, w, h, 6), col, lw=2.6, shadow=True)
    c.save(); rrect(c, x - w / 2, y - h, w, h, 6); c.clip()
    c.rectangle(x - w / 2, y - h * 0.62, w, h * 0.2); c.set_source_rgb(*band); c.fill()
    c.rectangle(x - w / 2, y - h * 0.74, w, 3); c.rectangle(x - w / 2, y - h * 0.36, w, 3); c.set_source_rgba(*lit(col, 0.55), 0.9); c.fill()
    c.rectangle(x - w / 2, y - h, w, 7); c.set_source_rgb(0.72, 0.74, 0.8); c.fill()
    c.rectangle(x - w / 2, y - 7, w, 7); c.set_source_rgb(0.62, 0.64, 0.7); c.fill()
    g = cairo.LinearGradient(x - w / 2, 0, x + w / 2, 0); g.add_color_stop_rgba(0, 1, 1, 1, 0.38); g.add_color_stop_rgba(0.3, 1, 1, 1, 0.0); g.add_color_stop_rgba(1, 0, 0, 0, 0.3)
    c.set_source(g); c.paint(); c.restore()
    ell(c, x, y - h + 1, w / 2 - 2, 3.6); c.set_source_rgb(0.82, 0.84, 0.9); c.fill()
    ell(c, x + 3, y - h + 1, 4.5, 1.8); c.set_source_rgb(0.4, 0.42, 0.5); c.fill()


def barquette(c, x, y, w=124, h=42, fries=True):
    """Barquette alu de frites. (x, y) = centre du fond posé."""
    if fries:
        r = random.Random(int(x) % 97)
        c.save()                                    # v5 : les frites restent DANS la barquette (plus de frites collées sur la paroi, dehors)
        c.rectangle(x - w, y - h - 140, 2 * w, 140)
        c.move_to(x - w / 2, y - h); c.line_to(x + w / 2, y - h); c.line_to(x + w / 2 - 14, y); c.line_to(x - w / 2 + 14, y); c.close_path()
        c.clip()
        for i in range(34):
            fx = x + r.uniform(-w * 0.44, w * 0.44); fy = y - h - r.uniform(2, 26)
            ang = r.uniform(-0.45, 0.45)
            c.save(); c.translate(fx, fy); c.rotate(ang)
            piece(c, lambda: c.rectangle(-4.5, -4, 9, 34 + r.uniform(0, 12)), (0.98, 0.8, 0.25) if i % 3 else (0.9, 0.66, 0.18), lw=1.8, shadow=False)
            c.restore()
        c.restore()
    piece(c, lambda: (c.move_to(x - w / 2, y - h), c.line_to(x + w / 2, y - h), c.line_to(x + w / 2 - 14, y), c.line_to(x - w / 2 + 14, y), c.close_path()), (0.74, 0.76, 0.84), lw=3, shadow=True)
    for k in range(-3, 4):
        c.move_to(x + k * w * 0.125, y - h + 4); c.line_to(x + k * w * 0.1, y - 3)
    c.set_source_rgba(0.35, 0.37, 0.48, 0.6); c.set_line_width(2.4); c.stroke()
    piece(c, lambda: rrect(c, x - w / 2 - 5, y - h - 5, w + 10, 9, 4), (0.86, 0.88, 0.95), lw=2.5, shadow=False)
    c.move_to(x - w / 2 + 6, y - h + 8); c.line_to(x - w / 2 + 16, y - 6); c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(3); c.stroke()


def durum(c, x, y, ang=-0.12):
    """Dürüm / sandwich kebab dans son papier (garniture qui dépasse). (x, y) = base."""
    c.save(); c.translate(x, y); c.rotate(ang)
    piece(c, lambda: (c.move_to(-30, 0), c.line_to(-36, -92), c.curve_to(-20, -108, 20, -108, 36, -92), c.line_to(30, 0), c.close_path()), (0.95, 0.9, 0.78), lw=3, shadow=True)
    c.save(); c.move_to(-30, 0); c.line_to(-36, -92); c.curve_to(-20, -108, 20, -108, 36, -92); c.line_to(30, 0); c.close_path(); c.clip()
    c.rectangle(-40, -60, 80, 60); c.set_source_rgb(0.85, 0.78, 0.62); c.fill()
    for k in range(5):
        c.move_to(-40, -50 + k * 12); c.line_to(40, -58 + k * 12)
    c.set_source_rgba(0.4, 0.3, 0.2, 0.35); c.set_line_width(2); c.stroke(); c.restore()
    for k, col in enumerate(((0.35, 0.65, 0.25), (0.85, 0.22, 0.2), (0.9, 0.75, 0.55), (0.35, 0.65, 0.25))):
        piece(c, lambda k=k: ell(c, -22 + k * 15, -100 - (k % 2) * 6, 11, 14, (k - 1.5) * 0.4), col, lw=2, shadow=False)
    c.restore()


def bottle(c, x, y, col, h=70):
    """Bouteille de sauce souple (ketchup, mayo, samouraï…), sans étiquette."""
    piece(c, lambda: (c.move_to(x - 15, y), c.line_to(x - 15, y - h * 0.62), c.curve_to(x - 15, y - h * 0.8, x - 6, y - h * 0.82, x - 5, y - h * 0.9), c.line_to(x + 5, y - h * 0.9), c.curve_to(x + 6, y - h * 0.82, x + 15, y - h * 0.8, x + 15, y - h * 0.62), c.line_to(x + 15, y), c.close_path()), col, lw=2.6, shadow=True)
    piece(c, lambda: (c.move_to(x - 5, y - h * 0.9), c.line_to(x + 5, y - h * 0.9), c.line_to(x + 2, y - h), c.line_to(x - 2, y - h), c.close_path()), lit(col, 0.7), lw=2.2, shadow=False)
    c.rectangle(x - 11, y - h * 0.5, 5, h * 0.35); c.set_source_rgba(1, 1, 1, 0.38); c.fill()


def napkins(c, x, y):
    piece(c, lambda: rrect(c, x - 24, y - 44, 48, 44, 5), (0.74, 0.77, 0.86), lw=2.6, shadow=True)
    for k in range(-2, 3):
        c.move_to(x + k * 8, y - 44); c.line_to(x + k * 8 + 3, y - 62)
    c.set_source_rgba(0.98, 0.98, 0.95, 1); c.set_line_width(8); c.stroke()
    c.rectangle(x - 18, y - 24, 36, 4); c.set_source_rgba(0.2, 0.2, 0.3, 0.5); c.fill()


def seated_legs_s(c, p, shade=1.0):
    """v5 (bloquants 1 et 2 de Nora, retour n°1 de Noë) : copie locale des jambes assises, pour le snack seulement.
    Cuisse en raccourci posée SUR l'assise (cachée par le plateau), genou au bord de l'assise, tibia VERTICAL,
    pied à plat juste sous son genou, à l'écart des hanches. Chaque perso garde ses pieds dans sa zone :
    rien ne se croise avec le voisin, rien ne traverse la chaise ni la table."""
    pants = lit(p["pants"], shade)
    c.save(); c.translate(0, 202); c.scale(1, 0.16); glow(c, 0, 0, 120, (0, 0, 0), 0.4); c.restore()
    for sx in (-1, 1):
        knee, ank = (sx * 58, 22), (sx * 60, 166)
        PS.chain(c, [(knee, ank, 58, 50)], lit(pants, 0.92))
        PS.chain(c, [((ank[0], ank[1] - 6), (ank[0], ank[1] + 4), 52, 52)], lit(pants, 0.8), 3)        # bas resserré
        PS.folds(c, [((sx * 44, 80), (sx * 60, 92), (sx * 76, 82))], (0, 0, 0), 0.3, 3)
        piece(c, lambda knee=knee: ell(c, knee[0], knee[1] - 10, 44, 28), lit(pants, 1.06, 0.006), lw=3, shadow=False)   # genou au bord de l'assise
        PS.sneaker(c, ank[0] + sx * 4, 194, sx, p["shoes"])                                               # pied à plat


def seated_person(c, p, t, shade=1.0):
    old_rim = dict(PS.RIM)
    PS.RIM.update(p.get("rim", {}))                          # v5 : lumière du bord selon les vraies sources autour de CE perso
    c.save(); c.translate(p["x"], p["y"]); c.scale(p["s"], p["s"])
    chair_behind(c)
    c.save(); c.translate(0, 262)
    PS.person(c, dict(p, x=0, y=0, s=1.0), t, shade, legs=False)
    c.restore()
    seated_legs_s(c, p, shade)
    c.restore()
    PS.RIM.clear(); PS.RIM.update(old_rim)


# ------------------------------------------------------------------ mains (9 déc., retour de Noë : mains tordues, tél / clope mal tenus)
# Toutes les mains du snack passent par moteur/mains.py (bibliothèque commune, non modifiée ici).
# Repère mains.py : origine = poignet, +x = vers les doigts, côté pouce = -y, size = poignet -> bout du majeur.
import mains as MN

HAND = 74                 # longueur poignet -> bout du majeur, en unités « perso » (tête R = 64)
_ELBOWS = {}              # coude de chaque bras, noté par person_s (role -> {sx: (x, y)}), pour orienter les mains dessinées après coup


def _fdir(el, hd):
    a = math.atan2(hd[1] - el[1], hd[0] - el[0])
    return a, (math.cos(a), math.sin(a))


def _clamp_h(a, lim):
    """Ramène l'angle de la main près de l'horizontale (poignet qui plie, objet tenu droit)."""
    if math.cos(a) >= 0:
        d = math.atan2(math.sin(a), math.cos(a))
        return max(-lim, min(lim, d))
    d = math.atan2(math.sin(a - math.pi), math.cos(a - math.pi))
    return math.pi + max(-lim, min(lim, d))


def _upright(size, ang, mirror, fn, at=(58, 0)):
    """Callback d'objet pour mains.py : fn(c) dessine l'objet dans les axes du perso (droit), centré sur le point `at` de la main."""
    k = size / 100.0

    def cb(c):
        c.translate(*at); c.scale(1 / k, (-1 if mirror else 1) / k); c.rotate(-ang)
        fn(c)
    return cb


def _wrist(el, hd, off=4):
    """Poignet : au bout de la manche (la manche, plus large, fait le revers autour)."""
    a, d = _fdir(el, hd)
    return (hd[0] + d[0] * off, hd[1] + d[1] * off), a


def main_tient(c, el, hd, skin, fn, ow=29, size=HAND, lim=0.45, mirror=None):
    """Poing autour d'un objet vertical (canette…) : doigts enroulés devant, pouce derrière, objet tenu droit."""
    w, a = _wrist(el, hd)
    a = _clamp_h(a, lim)
    mirror = math.cos(a) < 0 if mirror is None else mirror       # pouce en haut, des deux côtés
    k = size / 100.0
    MN.main_poing(c, w, a, size, skin, mirror, objet=_upright(size, a, mirror, fn), ow=ow / k)
    _plis_doigts(c, w, a, size, skin, mirror, ow / k)


def _plis_doigts(c, w, a, size, skin, mirror, ow_local):
    """10 déc. (Jade : poings « moufle » au tél et à la canette). Prolonge vers la paume les 3 plis courts du poing de
    mains.py : les doigts repliés se lisent (charte : 2-3 plis doux, jamais un contour par doigt). mains.py n'est pas modifié."""
    xe = max(58 + ow_local / 2 + 2, 66)
    lw = MN._lw(size)
    MN._frame(c, w, a, size, mirror)
    for y in (-9.5, 0.5, 10.5):
        MN._crease(c, [(xe - 7, y + 0.8), (xe - 19, y + 1.6)], skin, lw, 0.55, 0.62)
    MN._crease(c, [(xe - 1, -14), (xe - 5, -12)], skin, lw, 0.5, 0.62)      # jointure de l'index sous le pouce
    c.restore()


def main_libre(c, el, hd, skin, size=HAND, curl=0.4):
    """Main détendue au bout de l'avant-bras, vue de dos, pouce vers le milieu du corps."""
    w, a = _wrist(el, hd, 2)
    thumb = (math.sin(a), -math.cos(a))                           # direction du pouce (-y local) sans miroir
    mirror = (thumb[0] * (0 - w[0])) < 0
    MN.main_relax(c, w, a, size, skin, mirror, curl)


def main_pince(c, wrist, ang, size, skin, mirror=False, objet=None, ink=MN.INK):
    """Variante locale (snack) : main vue côté pouce, un petit objet (frite) pincé entre le pouce et l'index.
    Majeur, annulaire et auriculaire repliés. objet(c) est dessiné centré sur le point de pince (76, -26)."""
    lw = MN._lw(size)
    MN._frame(c, wrist, ang, size, mirror)
    shade = lit(skin, 0.8)
    MN._capsule(c, [(42, 9), (55, 12), (51, 19)], 10, shade, ink, lw * 0.8)          # auriculaire replié
    MN._capsule(c, [(41, 3), (57, 6), (54, 13)], 10.5, lit(skin, 0.86), ink, lw * 0.8)  # annulaire replié
    MN._capsule(c, [(44, -3), (61, -2), (59, 6)], 11, lit(skin, 0.9), ink, lw * 0.8)   # majeur replié

    def palm():
        MN._smooth(c, [(0, -13), (26, -15), (46, -13), (50, 0), (46, 12), (24, 14), (0, 12)])
    palm(); c.set_source_rgb(*ink); c.set_line_width(2 * lw); c.stroke_preserve(); c.set_source_rgb(*skin); c.fill()
    c.save(); palm(); c.clip(); g = cairo.LinearGradient(0, -14, 0, 14)
    g.add_color_stop_rgba(0, *lit(skin, 1.1), 0.5); g.add_color_stop_rgba(1, *shade, 0.8); c.set_source(g); c.paint(); c.restore()
    MN._capsule(c, [(44, -9), (64, -13), (77, -22)], 11, lit(skin, 0.97), ink, lw * 0.8)  # index qui se recourbe vers le pouce
    c.move_to(62, -18); c.line_to(64, -8); c.set_source_rgba(*lit(skin, 0.6), 0.6); c.set_line_width(lw * 0.55); c.stroke()
    if objet is not None:
        c.save(); objet(c); c.restore()
    MN._capsule(c, [(8, -8), (34, -20), (70, -29)], 12.5, skin, ink, lw * 0.8)          # pouce qui vient pincer
    c.restore()


def hand_overlay(c, p, hand, sx, prop=None, t=0.0):
    """Redessine l'objet tenu puis la main autour (les doigts devant l'objet, jamais transpercé).
    9 déc. : poing de mains.py autour de l'objet ; prop(c, x, y) est dessiné centré sur la prise."""
    c.save(); c.translate(p["x"], p["y"]); c.scale(p["s"], p["s"]); c.translate(0, 262)
    el = _ELBOWS.get(p["role"], {}).get(sx, (hand[0] + sx * 60, hand[1] + 40))
    if prop is frite:                                              # frite pincée entre pouce et index
        w, a = _wrist(el, hand, 2)
        a = -1.95                                                  # 10 déc. : doigts vers le haut et le dehors : la frite reste À CÔTÉ du visage, jamais devant
        # 10 déc. (Nora : doigts en pilules sur la variante locale) : pince commune de mains.py, la frite part de la pince
        def _frite_pincee(cc):
            piece(cc, lambda: rrect(cc, 80, -6, 62, 11, 3), (0.98, 0.8, 0.25), lw=2, shadow=False)
            cc.rectangle(86, -3, 50, 3); cc.set_source_rgba(1, 1, 1, 0.35); cc.fill()
        MN.main_pince(c, w, a, HAND * 0.95, p["skin"], False, objet=_frite_pincee)
    elif prop:
        main_tient(c, el, hand, p["skin"], lambda cc: prop(cc, 0, 0))
    else:
        main_libre(c, el, hand, p["skin"])
    c.restore()


# ------------------------------------------------------------------ cast
def person_p(role, x, y, s, skin, hair, hc, fit, outfit, shoes, hat=None, hatcol="noir", pants=0, beard=None, **kw):
    p = dict(role=role, x=x, y=y, s=s, turn=0.0, seed=(x * 0.37 + y * 0.11) % 9, outfit=outfit, fit=BLACKS[fit], pants=BLACKS[pants],
             shoes=ACCENTS[shoes], skin=SKINS[skin], hair=hair, hc=HAIRCOLS[hc], hat=hat, hatcol=hatcol, beard=beard, stripe=None)
    p.update(kw)
    return p


# v5 : tables plus larges (Jade : « toutes petites, ça fait maquette ») ; leurs pieds tombent en dehors des baskets.
T1 = dict(x=1300, y=1688, w=350)
T2 = dict(x=1827, y=1684, w=560)
FLOOR = 1874
WARM = (1.0, 0.66, 0.36)                     # lumière de la vitrine
HEAT = (1.0, 0.5, 0.2)                       # chauffage parasol
LAMPC = (1.0, 0.8, 0.48)                     # lampadaire

# v5 : canette dans la main DROITE (côté gauche de l'image) et téléphone dans la GAUCHE, comme le demande le brief.
# Liseré : vitrine chaude derrière lui à gauche, chauffage orange à droite (il n'est plus « noir sur noir »).
HERO = person_p("listener", 1300, 1700, 0.95, "foncee", "taper", "noir", 1, "coupevent", "blanc", beard=None, snack="hero",       # sans barbe rasée (aplat sombre sous le nez)
                hand_l=(-138, -324), hand_r=(58, -334), phone_hand=True, phone_side=1,
                rim=dict(l=WARM, r=HEAT, k=0.62))
COOK = person_p("cook", 880, 1700, 0.62, "metisse", "taper", "noir", 3, "sweat", "noir", hat="casquette", hatcol="noir", snack="chef", beard="bouc", knife=92)      # bouc net au lieu du « mal rasé » (aplat sombre)
TALK = person_p("talker", 500, 1800, 0.92, "ebene", "buzz", "noir", 0, "doudoune", "orange", hat="bonnet", hatcol="vert", view="profil", facing=1, pants=2, seed=(500 * 0.37 + 1800 * 0.11) % 9)      # CLOP décalé de 46 px à droite (baskets qui se touchaient), même animation qu'avant
CLOP = person_p("clope", 706, 1782, 0.9, "metisse", "taper", "brun", 4, "survet", "blanc", view="profil", facing=-1, beard="courte", stripe="blanc", pants=1, seed=(660 * 0.37 + 1782 * 0.11) % 9)
# v5 : les deux potes écartés (dossiers qui ne se touchent plus), liseré chaud côté vitrine (plus de violet) et côté lampadaire.
PH3 = person_p("phone", 1680, 1696, 0.93, "ebene", "tresses", "noir", 2, "doudoune", "rouge", hat=None, snack="phoneback", no_hands=True,
               rim=dict(l=WARM, r=LAMPC, k=0.5))
LAU4 = person_p("laugher", 1975, 1696, 0.93, "foncee", "boucles_mi", "noir", 3, "survet", "blanc", hat="casquette_dos", hatcol="beige", stripe="noir", snack="laugher4",
                hand_l=(-86, -440), hand_r=(110, -322), elbow_l=(-128, -360), seated_dir=1, rim=dict(l=WARM, r=LAMPC, k=0.55))

_pose0 = PS.pose


def blink_ok(t, seed):
    return PS.blink_on(t, seed)


MSG_PERIOD, MSG_T0, MSG_LEN, BUZZ_LEN = 8.0, 1.5, 3.0, 0.8


def message(t):
    """v5 (Jade : « il faut qu'il se passe UNE chose ») : un message arrive sur le téléphone du hero.
    Renvoie (lu, buzz) : lu = 1 pendant qu'il le lit, buzz = 1 au moment où ça vibre."""
    ph = t % MSG_PERIOD
    on = ease((ph - MSG_T0) / 0.25) - ease((ph - MSG_T0 - MSG_LEN) / 0.4)
    buzz = 1.0 if MSG_T0 <= ph < MSG_T0 + BUZZ_LEN else 0.0
    return on, buzz


def glance(t, seed):
    """v5 : le pote au téléphone lève les yeux vers son pote qui rigole (regard entre potes), puis retourne à l'écran."""
    ph = (t + seed) % 7.0
    return ease((ph - 2.0) / 0.3) - ease((ph - 5.5) / 0.3)


def pose2(p, t):
    sn = p.get("snack")
    if sn == "hero":
        q = _pose0(dict(p, phone_hand=False), t)
        q["arms"] = {-1: ("tient", p["hand_l"]), 1: ("tient", p["hand_r"])}
        q["tilt"] = q["tilt"] * 0.6 + 0.02
        lu, _ = message(t)
        if lu > 0.5:                                            # il ouvre les yeux, regarde l'écran, petit sourire en coin
            q.update(eyes=0.0 if blink_ok(t, p["seed"]) else 1.0, gx=0.55, gy=0.85, smile=0.75, brow=0.35, mouth=0.0)
            q["tilt"] += 0.05
        return q
    if sn == "chef":
        q = _pose0(dict(p, role="cook"), t)
        a = t * 5.0 + p["seed"]
        # v5 : la main du couteau est sortie devant (on voit l'avant-bras en raccourci), plus collée à l'épaule
        q["arms"] = {-1: ("tient", (-118, -348)), 1: ("tient", (196 + 14 * math.sin(a), -428 + 14 * math.sin(a * 1.3)))}
        q["prop"] = "couteau"
        return q
    if sn == "phoneback":
        q = _pose0(dict(p, role="listen2"), t)
        q["arms"] = {-1: ("tient", (-26, -366)), 1: ("tient", (26, -366))}             # mêmes points que les mains de phone_overlay
        g = glance(t, p["seed"])
        q.update(gy=0.9 * (1 - g) - 0.15 * g, gx=0.95 * g, tilt=0.09 * (1 - g) - 0.04 * g, smile=0.35 + 0.55 * g, mouth=0.25 * g,
                 eyes=0.0 if blink_ok(t, p["seed"]) else 1.0)
        return q
    if sn == "laugher4":
        q = _pose0(dict(p, role="laugher"), t)
        q["arms"] = {-1: ("tient", p["hand_l"]), 1: ("tient", p["hand_r"])}
        q.update(eyes=1.0, gx=-0.9, gy=0.1)                   # il rit les yeux ouverts, tourné vers son pote, une frite à la main
        return q
    return _pose0(p, t)


PS.pose = pose2


# ------------------------------------------------------------------ perso de face : copie locale (lumière du bras, couteau)
def person_s(c, p, t, shade=1.0, legs=True):
    """Copie locale de persos.person (snack seulement) : même dessin, mais lumière du bras harmonisée
    (plus d'« anneau au coude ») et couteau du cuistot qui atteint la broche."""
    q = PS.pose(p, t)
    s = p.get("s", 1.0)
    c.save(); c.translate(p.get("x", 0), p.get("y", 0)); c.scale(s, s)
    if p.get("view") == "profil":
        c.restore()
        return PS.person_profile(c, p, t, shade)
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
            PS.chain(c, [(hip, knee, 66, 58), (knee, ank, 58, 50)], pants)
            if p.get("stripe"):
                c.move_to(sx * 66, -258); c.line_to(knee[0] + sx * 26, knee[1]); c.line_to(ank[0] + sx * 22, ank[1] - 10)
                c.set_source_rgba(*ACCENTS.get(p["stripe"], (1, 1, 1)), 0.9); c.set_line_width(5); c.stroke()
            PS.folds(c, [((sx * 20, -150), (sx * 40, -130), (sx * 62, -140)), ((sx * 22, -80), (sx * 44, -64), (sx * 64, -76))], (0, 0, 0), 0.3, 3)
            PS.chain(c, [((ank[0], ank[1] - 6), (ank[0], ank[1] + 4), 60, 60)], lit(pants, 0.85), 3)       # bas resserré
            if sx == 1 and q["kick"] > 0.25:                 # talon relevé : on voit le dessous de la basket
                piece(c, lambda: rrect(c, ank[0] - 26, ank[1] - 4, 52, 92, 22), lit(p["shoes"], 0.9), lw=3, shadow=False)
                piece(c, lambda: rrect(c, ank[0] - 21, ank[1] + 6, 42, 78, 18), (0.86, 0.86, 0.84), lw=2.5, shadow=False)
                for yy in range(14, 80, 12):
                    c.move_to(ank[0] - 15, ank[1] + yy); c.line_to(ank[0] + 15, ank[1] + yy)
                c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3); c.stroke()
            else:
                PS.sneaker(c, ank[0] + sx * 2, ank[1] + 32, sx, p["shoes"])
    # ---------- buste
    c.save(); c.translate(0, -262 + q["bounce"]); c.rotate(q["lean"]); c.translate(0, 262 - q["bounce"] * 0.5)
    SH = {-1: (-94 - bulk * 0.8, -440), 1: (94 + bulk * 0.8, -440)}
    L1, L2 = 114, 108
    front_fore, hands, outer_segs, uppers = [], {}, [], []
    elbows = _ELBOWS.setdefault(p["role"], {})                # 9 déc. : coudes notés pour orienter les mains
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
            el, hd = PS.ik(SH[sx], tg, L1, L2, side=sx)
            if el[1] < SH[sx][1] + 70:                     # coude trop haut (aile) : on le pose dehors et bas, l'avant-bras remonte
                el = (sx * (122 + bulk), -362)
            if p.get("elbow_l" if sx < 0 else "elbow_r"):   # v5 : coude imposé (main à la bouche : coude bas devant le buste, bras et avant-bras de même longueur)
                el, hd = p["elbow_l" if sx < 0 else "elbow_r"], tg
        upper = (SH[sx], el, sw[0], sw[1])
        elbows[sx] = el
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
    tp = lambda: PS.torso_path(c, bulk)
    c.save(); c.translate(5, 6); tp(); c.set_source_rgba(0, 0, 0, 0.3); c.fill(); c.restore()
    segs_all = uppers + outer_segs
    arms_path = lambda: [PS.seg_path(c, *sg) for sg in segs_all]
    PS.union(c, [tp, arms_path], fit)                            # un seul contour : buste + bras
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
        PS.folds(c, [((-80, -440), (-40, -400), (-70, -330)), ((70, -430), (30, -380), (60, -300)), ((-20, -360), (10, -340), (40, -360))], hi, 0.4, 4)
        c.move_to(0, -478); c.line_to(0, -262); c.set_source_rgba(0, 0, 0, 0.5); c.set_line_width(3); c.stroke()
    else:
        PS.folds(c, [((-70, -420), (-40, -400), (-20, -420)), ((40, -380), (60, -360), (86, -370))], hi, 0.3, 3)
    c.restore()
    # manches : un seul ton sur tout le bras. Hors du buste : plein. Sur le buste : fondu doux vers l'épaule
    # (l'ancienne coupe nette à y=-425 faisait une marche claire/sombre en travers du haut du bras).
    fade = cairo.LinearGradient(0, -466, 0, -414); fade.add_color_stop_rgba(0, 0, 0, 0, 0.0); fade.add_color_stop_rgba(1, 0, 0, 0, 1.0)

    sleeve_pat = cairo.LinearGradient(-110, 0, 110, 0)         # la manche reçoit le même modelé que le buste (côtés un peu plus sombres)
    for o_, a_ in ((0, 0.3), (0.3, 0.0), (0.72, 0.0), (1, 0.25)):
        sleeve_pat.add_color_stop_rgb(o_, *(v * (1 - a_) for v in sleeve))

    def sleeves():
        c.save(); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.rectangle(-600, -900, 1200, 1400); tp(); c.clip(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
        arms_path(); c.set_source(sleeve_pat); c.fill(); c.restore()
        c.save(); tp(); c.clip(); c.push_group(); arms_path(); c.set_source(sleeve_pat); c.fill(); c.pop_group_to_source(); c.mask(fade); c.restore()
    sleeves()
    c.save(); c.rectangle(-600, -418, 1200, 900); c.clip()
    arms_path(); c.set_source_rgba(*INK, 0.8); c.set_line_width(5); c.stroke(); c.restore()
    sleeves()                                                 # on remplit à nouveau : il ne reste que le bord extérieur du bras, plus d'arcs au coude
    PS.rim(c, tp, -110 - bulk - 25, 110 + bulk + 25, 1.3, 0.12)                    # liseré du buste seul (les bras ont le leur, plus bas)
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
    up_of = {(-1 if sg[0][0] < 0 else 1): sg for sg in uppers}
    for (sx, mode, fore, hd) in front_fore:                   # 1) avant-bras devant le buste, sans cerne au coude
        if back and mode == "poche":
            continue
        if fore is not None:
            PS.chain(c, [fore], sleeve_pat)
            upg, el_ = up_of[sx], fore[0]
            c.save(); circle(c, el_[0], el_[1], fore[2] / 2 + 6); c.clip()           # on efface l'arc d'encre du coude posé sur le haut du bras
            PS.seg_path(c, *upg); PS.seg_path(c, *fore); c.set_source(sleeve_pat); c.fill(); c.restore()
    for (sx, mode, fore, hd) in front_fore:                   # 2) même liseré sur le haut du bras ET l'avant-bras (une seule lumière par bras)
        if back and mode == "poche":
            continue
        upg = up_of[sx]
        fg = fore if fore is not None else next((sg for sg in outer_segs if sg[0] == upg[1]), None)
        segs_ = [upg] + ([fg] if fg else [])
        xs_ = [v for sg in segs_ for v in (sg[0][0], sg[1][0])]
        c.push_group()
        x_out, x_in = (min(xs_) - 30, max(xs_) + 30) if sx < 0 else (max(xs_) + 30, min(xs_) - 30)   # liseré du côté EXTÉRIEUR seulement
        x_mid = x_out + (x_in - x_out) * 0.26
        col_ = PS.RIM["l"] if sx < 0 else PS.RIM["r"]
        c.save(); [PS.seg_path(c, *sg) for sg in segs_]; c.clip(); c.set_operator(cairo.OPERATOR_ADD)
        g_ = cairo.LinearGradient(x_out, 0, x_mid, 0); g_.add_color_stop_rgba(0, *col_, PS.RIM["k"] * 1.2); g_.add_color_stop_rgba(0.35, *col_, PS.RIM["k"] * 0.42); g_.add_color_stop_rgba(1, *col_, 0)
        c.set_source(g_); c.paint(); c.restore()
        c.pop_group_to_source(); c.save(); c.set_operator(cairo.OPERATOR_ADD); c.mask(fade); c.restore()   # fondu vers l'épaule (pas de rond lumineux sur le buste)
    for (sx, mode, fore, hd) in front_fore:                   # 3) mains
        if back and mode == "poche":
            continue
        if mode == "poche":
            if outfit == "sweat":
                continue
            ell(c, hd[0], hd[1] + 6, 26, 14); c.set_source_rgba(0, 0, 0, 0.5); c.fill()           # main dans la poche du blouson
            continue
        if mode == "croise":
            continue
        hands[sx] = hd
        if p.get("no_hands"):                                 # mains dessinées ailleurs (par-dessus le téléphone) : pas de doublon
            continue
        if p.get("snack") in ("hero", "laugher4") or (q["prop"] == "couteau" and sx == 1):
            continue                                          # 9 déc. : ces mains sont dessinées une seule fois, avec l'objet qu'elles tiennent
        main_libre(c, elbows[sx], hd, skin)
    if outfit == "sweat" and not back and any(m == "poche" for (_, m, _, _) in front_fore):
        piece(c, pocket, lit(fit, 0.95), lw=2.6, shadow=False)
        for sx in (-1, 1):
            c.move_to(sx * 58, -338); c.curve_to(sx * 70, -314, sx * 80, -292, sx * 86, -270); c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(7); c.stroke()
    if any(m == "croise" for (_, m, _, _) in front_fore):     # bras croisés : manches qui se chevauchent
        for sx in (-1, 1):
            PS.chain(c, [((sx * 116, -352), (-sx * 64, -372 + sx * 14), sw[1], sw[2])], lit(fit, 1.1 if sx > 0 else 1.0))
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
            PS.draw_hand(c, h[0] + sx * 20, h[1] + 22, skin, sx, 21)
    elif pr in ("vape", "clope", "roulee") and 1 in hands and hands[1][1] > -455:
        h = hands[1]
        if pr == "vape":
            piece(c, lambda: rrect(c, h[0] - 10, h[1] - 62, 20, 62, 9), (0.15, 0.15, 0.2), lw=3, shadow=False)
            glow(c, h[0], h[1] - 62, 18, (0.5, 0.9, 1), 0.5)
        else:
            PS._cig(c, (h[0] - 2, h[1] - 6), (h[0] + 52, h[1] - 22), t, leaf=(pr == "roulee"))
        PS.draw_hand(c, h[0], h[1], skin, 1)                      # les doigts par-dessus : tenue, pas transpercée
    elif pr == "tel_oreille" and 1 in hands:
        piece(c, lambda: rrect(c, hands[1][0] - 22, hands[1][1] - 40, 30, 70, 8), (0.08, 0.08, 0.1), lw=2.5, shadow=False)
        PS.draw_hand(c, hands[1][0], hands[1][1], skin, 1)
    elif pr == "couteau" and 1 in hands:
        h = hands[1]
        kl = p.get("knife", 90)
        # v5 : vrai couteau à kebab : manche noir dans le poing, la lame part du manche (plus « tenue par la lame »)
        # 9 déc. : le manche traverse le poing (mains.py) ; la lame sort côté pouce, le talon du manche côté auriculaire.
        w_, a_ = _wrist(elbows[1], h, 4)
        a_ = max(-1.45, min(-1.2, a_))                         # poignet relevé : le poing est au-dessus du poignet
        m_ = True                                              # lame (côté pouce) tournée vers la broche, presque à plat
        k_ = HAND / 100.0

        def knife(cc):
            cc.translate(58, 0); cc.scale(1 / k_, 1 / k_)
            P = lambda u, v: (v, -18 - u)
            piece(cc, lambda: (cc.move_to(*P(0, -8)), cc.line_to(*P(kl, -12)), cc.line_to(*P(kl + 3, 5)), cc.line_to(*P(0, 8)), cc.close_path()), (0.82, 0.84, 0.88), lw=2.5, shadow=False)
            cc.move_to(*P(4, -4)); cc.line_to(*P(kl - 4, -8)); cc.set_source_rgba(1, 1, 1, 0.5); cc.set_line_width(2); cc.stroke()
            piece(cc, lambda: rrect(cc, -8.5, -20, 17, 56, 6), (0.08, 0.07, 0.08), lw=2.5, shadow=False)
        MN.main_poing(c, w_, a_, HAND, skin, m_, objet=knife, ow=17 / k_)
    # ---------- tête
    ball = q["ball"]
    if ball and ball[2]:
        PS._ball(c, ball[0], ball[1], t)
    R, hx, hy = 64, 0, -566
    c.save(); c.translate(hx, hy + 40); c.rotate(q["tilt"] + p.get("head_lean", 0.0)); c.translate(-hx, -(hy + 40))
    PS.headwear(c, p, hx, hy, R, False)
    if p.get("back"):
        for sx in (-1, 1):
            piece(c, lambda sx=sx: ell(c, hx + sx * R * 0.97, hy + R * 0.08, R * 0.15, R * 0.24), lit(skin, 0.85), lw=3, shadow=False)
        piece(c, lambda: PS.head_path(c, hx, hy, R), lit(skin, 0.85), lw=3.5, shadow=False)
        c.save(); PS.head_path(c, hx, hy, R); c.clip()
        c.move_to(hx - 2 * R, hy - 2 * R); c.line_to(hx + 2 * R, hy - 2 * R); c.line_to(hx + 2 * R, hy + R * 0.6)
        c.curve_to(hx + R * 0.5, hy + R * 0.95, hx - R * 0.5, hy + R * 0.95, hx - 2 * R, hy + R * 0.6); c.close_path()
        c.set_source_rgb(*p["hc"]); c.fill()
        for k in range(-5, 6):                                                     # texture de la coupe
            c.move_to(hx + k * R * 0.17, hy - R * 0.9); c.line_to(hx + k * R * 0.19, hy + R * 0.7)
        c.set_source_rgba(*lit(p["hc"], 1.0, 0.15), 0.3); c.set_line_width(2.5); c.stroke()
        c.restore()
        PS.rim(c, lambda: PS.head_path(c, hx, hy, R), hx - R, hx + R)
        if p.get("hat") == "capuche":
            PS.headwear(c, p, hx, hy, R, False)
            c.move_to(hx, hy - R * 1.42); c.line_to(hx, hy + R * 0.9); c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(4); c.stroke()
        elif p.get("hat") in ("bonnet", "casquette", "casquette_dos"):
            PS.headwear(c, p, hx, hy, R, True)
        if p["role"] == "listener":
            for sx in (-1, 1):
                c.move_to(hx + sx * R * 0.98, hy + R * 0.3); c.curve_to(hx + sx * R * 1.05, hy + R * 1.4, hx + sx * 40, -440, hx + sx * 30, -380)
                c.set_source_rgb(0.97, 0.97, 1); c.set_line_width(3); c.stroke()
    else:
        if p.get("hat") not in ("capuche",):
            PS.hair_back(c, p, hx, hy, R)
        PS.face(c, p, hx, hy, R, q["mouth"], q["eyes"], q["gx"], q["gy"], q["brow"], t, q["smile"])
        PS.face_details(c, p, hx, hy, R, q["mouth"], q["eyes"], q["gx"], q["gy"], q["brow"], q["smile"])
        if p.get("hat") is None:
            PS.hair_front(c, p, hx, hy, R, t)
        elif p.get("hat") in ("casquette", "casquette_dos") and p["hair"] != "boucles_mi":
            PS.hair_front(c, dict(p, hair="buzz"), hx, hy, R, t)
        PS.headwear(c, p, hx, hy, R, True)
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
            PS._cig(c, (14, -530), (h[0] + 36, h[1] - 8), t, leaf=(pr == "roulee"))
        PS.draw_hand(c, h[0], h[1], skin, 1)
    side = p.get("phone_side", -1)                            # v5 : main du téléphone au choix (hero : main gauche = côté droit de l'image)
    if p.get("phone_hand") and side in hands and not p.get("back"):
        m = -side                                              # m = 1 : dessin d'origine (main droite) ; m = -1 : en miroir
        ph_ = hands[side]
        lu, buzz = message(t)
        # 9 déc. : le tél est tenu par UNE main (mains.py) : paume contre le dos du tél, doigts enroulés sur la coque
        # (côté caméra), pouce côté écran. La prise est au bas du tél ; le tél suit la main.
        rot_ = -0.25 * m
        w_, af_ = _wrist(elbows[side], ph_, 4)
        mir_ = math.cos(af_) < 0
        ah_ = rot_ + (math.pi if mir_ else 0.0)
        G_ = MN._to_world(w_, ah_, HAND, mir_, (58, 0))
        Pc = (G_[0] + 24 * math.sin(rot_), G_[1] - 24 * math.cos(rot_))       # centre du tél, au-dessus de la prise
        tilt_ = q["tilt"] + p.get("head_lean", 0.0)
        def ear(sx):                                          # position réelle de l'écouteur (tête inclinée autour du cou)
            px_, py_ = sx * R * 0.98, -566 + R * 0.3 - (-526)
            ca, sa = math.cos(tilt_), math.sin(tilt_)
            return (px_ * ca - py_ * sa, -526 + px_ * sa + py_ * ca)
        y_split = (ph_[0] * 0.5 + 6 * m, -420)
        for sx in (-1, 1):                                    # les deux fils descendent du cou jusqu'au séparateur
            e = ear(sx)
            c.move_to(*e); c.curve_to(e[0] + sx * 6, e[1] + 60, sx * 22, -470, y_split[0], y_split[1])
            c.set_source_rgba(*INK, 0.8); c.set_line_width(5); c.stroke_preserve(); c.set_source_rgb(0.97, 0.97, 1); c.set_line_width(2.6); c.stroke()
        c.move_to(*y_split); c.curve_to(y_split[0] - 10 * m, -360, Pc[0] + 30 * m, Pc[1] - 76, Pc[0] + 4 * m, Pc[1] - 26)     # un seul fil jusqu'au téléphone
        c.set_source_rgba(*INK, 0.8); c.set_line_width(5); c.stroke_preserve(); c.set_source_rgb(0.97, 0.97, 1); c.set_line_width(2.6); c.stroke()
        circle(c, y_split[0], y_split[1], 5); c.set_source_rgb(0.95, 0.95, 0.97); c.fill()
        k_ = 1.0 + 0.9 * lu                                   # message reçu : l'écran s'allume plus fort et éclaire son visage
        c.save(); c.set_operator(cairo.OPERATOR_ADD)                    # halo de l'écran (tourné vers lui)
        glow(c, Pc[0] + 4 * m, Pc[1] - 16, 120, (0.55, 0.6, 1.0), 0.3 * k_)
        glow(c, 0, -520, 150, (0.5, 0.55, 1.0), 0.14 * k_)               # la lumière remonte sur son visage
        c.restore()
        bz_ = 3 * math.sin(t * 90) if buzz else 0

        def phone_cb(c):
            c.translate(Pc[0] + bz_ - G_[0], Pc[1] - G_[1]); c.rotate(rot_); c.scale(m, 1)
            piece(c, lambda: rrect(c, -22, -40, 44, 80, 9), (0.1, 0.1, 0.12), lw=3, shadow=False)   # dos du téléphone
            c.save(); rrect(c, -22, -40, 44, 80, 9); c.clip()
            g = cairo.LinearGradient(-22, 0, 22, 0); g.add_color_stop_rgba(0, 1, 1, 1, 0.12); g.add_color_stop_rgba(0.5, 1, 1, 1, 0); c.set_source(g); c.paint()
            c.restore()
            piece(c, lambda: rrect(c, -16, -34, 20, 24, 6), (0.16, 0.16, 0.19), lw=2, shadow=False)   # bloc photo
            for (lx, ly) in ((-10, -27), (-10, -17), (-1, -22)):
                circle(c, lx, ly, 3.6); c.set_source_rgb(0.04, 0.04, 0.06); c.fill()
            c.set_operator(cairo.OPERATOR_ADD)                                # liseré de lumière qui déborde autour de l'écran
            rrect(c, -23, -41, 46, 82, 10); c.set_source_rgba(0.55, 0.6, 1, 0.55 + 0.35 * lu); c.set_line_width(3 + 2 * lu); c.stroke()
        if buzz:                                              # il vibre : petits traits de vibration de part et d'autre
            for sx in (-1, 1):
                for k in range(2):
                    xx = Pc[0] + sx * (40 + 12 * k)
                    c.move_to(xx, Pc[1] - 32 + 6 * k); c.curve_to(xx + sx * 8, Pc[1] - 16, xx + sx * 8, Pc[1] + 8, xx, Pc[1] + 20 - 6 * k)
            c.set_source_rgba(0.85, 0.9, 1, 0.9); c.set_line_width(4); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        MN.main_poing(c, w_, ah_, HAND, skin, mir_, objet=_upright(HAND, ah_, mir_, phone_cb), ow=44 / (HAND / 100.0))
        _plis_doigts(c, w_, ah_, HAND, skin, mir_, 44 / (HAND / 100.0))
    if ball and not ball[2]:
        PS._ball(c, ball[0], ball[1], t)
    c.restore(); c.restore()
    if q["prop"] in ("vape", "clope") and p["role"] in ("vaper", "balcon"):
        PS.vape_cloud(c, p.get("x", 0) + 10 * s, p.get("y", 0) - 535 * s, t, p["seed"], s)


PS.person = person_s                                         # seated() de persos utilise la version locale (snack seulement)


# ------------------------------------------------------------------ perso de profil : copie locale (bras du fumeur, bloquant 4 de Nora)
# Dans persos.person_profile, quand la clope monte à la bouche, le coude reste à la taille : l'avant-bras va de la hanche
# à la bouche (plus long que le buste). Copie locale (persos.py n'est pas modifié) : le coude remonte à hauteur de poitrine,
# devant le torse, et le haut du bras et l'avant-bras ont la même longueur.
import inspect as _insp


def _elbow_smoke(SHp, hd, up, el0, L=100.0):
    """Coude du bras qui porte la clope : position de repos (el0) -> coude « vrai » (2 segments de longueur L) quand la main est à la bouche."""
    mouth = _WRIST_MOUTH                                              # 9 déc. : l'avant-bras s'arrête au poignet, la main monte à la bouche
    dx, dy = mouth[0] - SHp[0], mouth[1] - SHp[1]
    d = math.hypot(dx, dy)
    h = math.sqrt(max(0.0, L * L - d * d / 4))
    ux, uy = dx / d, dy / d
    tx, ty = SHp[0] + dx / 2 - uy * h, SHp[1] + dy / 2 + ux * h        # côté avant et bas (devant la poitrine)
    if tx < SHp[0]:
        tx, ty = SHp[0] + dx / 2 + uy * h, SHp[1] + dy / 2 - ux * h
    u = ease(up)
    return (el0[0] + (tx - el0[0]) * u, el0[1] + (ty - el0[1]) * u)


_src_pr = _insp.getsource(PS.person_profile)
_OLD_EL = "        el = (20 - 8 * up, -352 + 10 * up)\n"
assert _src_pr.count(_OLD_EL) == 1, "persos.person_profile a changé : revoir le bras du fumeur dans snack.py"
_src_pr = _src_pr.replace(_OLD_EL, "        el = _elbow_smoke(SHp, hd, up, (20, -352))\n")
_OLD_RIM = "seg_path(c, el, hd, 48, 42)), -30, 100, 1.1, 0.2)"
if _src_pr.count(_OLD_RIM) == 1:                 # v6 (bloquant Nora) : plus de coude beige, la manche garde la même teinte, liseré fin et discret
    _src_pr = _src_pr.replace(_OLD_RIM, "seg_path(c, el, hd, 48, 42)), -30, 100, 0.3, 0.12)")
_OLD_ARM = "lambda: seg_path(c, el, hd, 48, 42)], lit(fit, 1.05))"
if _src_pr.count(_OLD_ARM) == 1:                 # v6 : manche aussi noire que le buste (plus de manche lilas)
    _src_pr = _src_pr.replace(_OLD_ARM, "lambda: seg_path(c, el, hd, 48, 42)], lit(fit, 0.8))")
_OLD_TALK = "        el, hd = (22, -356), (92 + 22 * math.sin(a), -380 + 30 * math.sin(a * 0.7 + 1))\n"
if _src_pr.count(_OLD_TALK) == 1:                # v6 (gênant 3) : le bonnet vert garde la main dans la poche, plus de poing vide sous le coude du barbu
    _src_pr = _src_pr.replace(_OLD_TALK, "        el, hd = (14, -352), (36, -300 + 4 * math.sin(a))\n")
# 9 déc. (mains) : la clope n'est plus plantée dans une boule : main de profil de mains.py, clope entre index et majeur
# près du filtre ; à la bouche, la paume tournée vers le visage, le filtre aux lèvres. Le bout de l'avant-bras s'arrête
# au poignet (sous le menton) au lieu d'aller jusqu'à la bouche.
HAND_P = 74
_LIPS = (50, -523)                       # lèvres dans le repère du corps (tête de profil réduite à 0,85)
_A_MOUTH, _M_MOUTH = -1.05, True         # doigts vers le haut et l'avant, paume vers le visage
_o = MN._to_world((0, 0), _A_MOUTH, HAND_P, _M_MOUTH, (70, 7))
_WRIST_MOUTH = (_LIPS[0] - _o[0], _LIPS[1] - _o[1])


def _fumee(c, b, t):
    """Braise + filet de fumée (même dessin que persos._cig)."""
    glow(c, b[0], b[1], 18, (1, 0.45, 0.1), 0.8)
    c.move_to(*b)
    for k in range(1, 16):
        c.line_to(b[0] + 10 * math.sin(t * 2.2 + k * 0.55) * (k / 15) ** 0.8, b[1] - k * 13)
    c.set_source_rgba(0.9, 0.9, 0.95, 0.35); c.set_line_width(4); c.stroke()


def _main_profil(c, el, hd, skin, role, t, up=0.0):
    """Main du bras proche d'un perso de profil. Fumeur : main_clope (repos -> bouche) ; sinon main détendue qui pend."""
    a0, d = _fdir(el, hd)
    w0 = (hd[0] + d[0] * 4, hd[1] + d[1] * 4)
    if role not in ("clope", "vaper"):
        MN.main_relax(c, w0, a0, HAND_P, skin, False, 0.4)
        return
    u = ease(up)
    if u < 0.5:                                           # au repos : doigts vers le bas, clope vers l'avant ; en montant, les doigts passent devant
        a, mir = a0 - a0 * (u / 0.5), False
    else:                                                 # à la bouche : paume vers le visage, doigts vers le haut
        a, mir = _A_MOUTH - 0.4 * ((1 - u) / 0.5), True
    b = MN.main_clope(c, w0, a, HAND_P, skin, mir, t)
    _fumee(c, b, t)


_OLD_CIG = '    if role in ("clope", "vaper") and not hand_at_mouth:\n        _cig(c, (hd[0] + 4, hd[1] - 8), (hd[0] + 60, hd[1] - 20), t)\n'
_OLD_H1 = '    if role not in ("listen2", "laugher", "listener") and not hand_at_mouth:\n        draw_hand(c, hd[0], hd[1], skin, 1)\n'
_OLD_CIG2 = '    if hand_at_mouth:\n        _cig(c, (60, -526), (104, -540), t)\n'
_OLD_H2 = '        draw_hand(c, hd[0] * 0.98 + 4, hd[1], skin, 1)\n'
_OLD_MOUTH = 'mouth_h = (52, -522)'
for _o_ in (_OLD_CIG, _OLD_H1, _OLD_CIG2, _OLD_H2, _OLD_MOUTH):
    assert _src_pr.count(_o_) == 1, "persos.person_profile a changé : revoir les mains de profil dans snack.py"
_src_pr = _src_pr.replace(_OLD_CIG, "")
_src_pr = _src_pr.replace(_OLD_H1, _OLD_H1.replace("draw_hand(c, hd[0], hd[1], skin, 1)", 'MAIN_P(c, el, hd, skin, role, t, q.get("up", 0.0))'))
_src_pr = _src_pr.replace(_OLD_CIG2, "")
_src_pr = _src_pr.replace(_OLD_H2, '        MAIN_P(c, el, hd, skin, role, t, q.get("up", 0.0))\n')
_src_pr = _src_pr.replace(_OLD_MOUTH, "mouth_h = WRIST_MOUTH")
_ns_pr = dict(vars(PS)); _ns_pr["_elbow_smoke"] = _elbow_smoke
_ns_pr.update(MAIN_P=_main_profil, WRIST_MOUTH=_WRIST_MOUTH)
exec(compile(_src_pr, PS.__file__ + " (copie snack)", "exec"), _ns_pr)
PS.person_profile = _ns_pr["person_profile"]


def ground_light(p):
    return 1.0


def draw_standing(c, p, t):
    PS.person(c, p, t, 1.0)
    if p["role"] == "clope":
        pass


def hero_group(c, t):
    p = HERO
    table_back(c, T1["x"], T1["y"], T1["w"], FLOOR)
    seated_person(c, p, t)
    table(c, T1["x"], T1["y"], T1["w"], FLOOR)
    # objets sur la table (derrière : serviettes / sauces ; devant : barquette, dürüm). v5 : rangés autour des mains
    # (canette à gauche de l'image, téléphone à droite) pour que rien ne passe sur les mains.
    napkins(c, 1262, T1["y"] - 8)
    bottle(c, 1214, T1["y"] - 4, (0.82, 0.12, 0.12)); bottle(c, 1238, T1["y"] - 8, (0.96, 0.9, 0.7), 64)
    barquette(c, 1296, T1["y"] + 34)
    durum(c, 1418, T1["y"] + 30, 0.1)


def frite(c, x, y):
    """Une frite tenue entre les doigts (piquée dans la barquette), qui dépasse au-dessus de la main."""
    c.save(); c.translate(x - 4, y - 14); c.rotate(-0.35)
    piece(c, lambda: rrect(c, -5, -58, 10, 60, 3), (0.98, 0.8, 0.25), lw=2, shadow=False)
    c.rectangle(-2, -54, 3, 44); c.set_source_rgba(1, 1, 1, 0.35); c.fill()
    c.restore()


def phone_back(c, x, y, ang=-0.18):
    """Téléphone vu de dos (bloc photo) tenu devant soi : on ne voit pas l'écran."""
    c.save(); c.translate(x, y); c.rotate(ang)
    piece(c, lambda: rrect(c, -22, -40, 44, 80, 9), (0.1, 0.1, 0.12), lw=3, shadow=True)
    piece(c, lambda: rrect(c, -16, -34, 20, 24, 6), (0.16, 0.16, 0.19), lw=2, shadow=False)
    for (lx, ly) in ((-10, -27), (-10, -17), (-1, -22)):
        circle(c, lx, ly, 3.6); c.set_source_rgb(0.04, 0.04, 0.06); c.fill()
    c.restore()


def phone_overlay(c, p):
    """Les deux mains par-dessus le dos du téléphone (le téléphone est tenu, jamais transpercé)."""
    c.save(); c.translate(p["x"], p["y"]); c.scale(p["s"], p["s"]); c.translate(0, 262)
    # 9 déc. : tenu d'une main (main gauche de l'image) : paume contre le dos, doigts sur la coque, pouce côté écran ;
    # l'autre main fait défiler l'écran, cachée derrière le tél (on ne voit que son avant-bras qui y entre).
    els = _ELBOWS.get(p["role"], {})
    rot = -0.18
    w_, af_ = _wrist(els.get(-1, (-110, -330)), (-26, -366), 4)
    mir_ = math.cos(af_) < 0
    ah_ = rot + (math.pi if mir_ else 0.0)
    G_ = MN._to_world(w_, ah_, HAND, mir_, (58, 0))
    Pc = (G_[0] + 22 * math.sin(rot), G_[1] - 22 * math.cos(rot))
    c.save(); c.set_operator(cairo.OPERATOR_ADD)                    # l'écran (tourné vers lui) éclaire doucement mains et visage, comme pour le hero
    glow(c, Pc[0], -420, 100, (0.55, 0.6, 1.0), 0.15)               # v5 : lueur moins forte (le torse et les tresses ne paraissent plus délavés)
    glow(c, 0, -540, 120, (0.5, 0.55, 1.0), 0.08)
    c.restore()
    MN.main_poing(c, w_, ah_, HAND, p["skin"], mir_, ow=44 / (HAND / 100.0),
                  objet=_upright(HAND, ah_, mir_, lambda cc: phone_back(cc, Pc[0] - G_[0], Pc[1] - G_[1], rot)))
    _plis_doigts(c, w_, ah_, HAND, p["skin"], mir_, 44 / (HAND / 100.0))
    c.restore()


def scooter(c, x, y, s=1.0):
    """Scooter de livraison garé (de profil, regarde à droite), top-case sans marque. (x, y) = sol."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.save(); c.scale(1, 0.14); glow(c, 0, 0, 190, (0, 0, 0), 0.6); c.restore()
    dk = (0.13, 0.13, 0.18)
    for wx in (-96, 96):
        piece(c, lambda wx=wx: circle(c, wx, -46, 46), (0.06, 0.06, 0.08), lw=3.5, shadow=False)
        piece(c, lambda wx=wx: circle(c, wx, -46, 26), (0.58, 0.6, 0.68), lw=2.5, shadow=False)
        circle(c, wx, -46, 8); c.set_source_rgb(0.2, 0.2, 0.26); c.fill()
        for k in range(5):
            a = k * 2 * math.pi / 5 + 0.4
            c.move_to(wx, -46); c.line_to(wx + 24 * math.cos(a), -46 + 24 * math.sin(a))
        c.set_source_rgba(0.2, 0.2, 0.26, 0.9); c.set_line_width(4); c.stroke()
    piece(c, lambda: (c.move_to(-150, -64), c.curve_to(-160, -110, -136, -132, -100, -132), c.line_to(-30, -130), c.curve_to(-14, -110, -22, -80, -34, -62), c.close_path()), dk, lw=3.5, shadow=False)
    piece(c, lambda: (c.move_to(-40, -62), c.line_to(70, -62), c.line_to(76, -78), c.line_to(-30, -80), c.close_path()), lit(dk, 0.8), lw=3, shadow=False)
    piece(c, lambda: (c.move_to(62, -62), c.curve_to(64, -110, 70, -150, 84, -182), c.line_to(108, -184), c.curve_to(116, -140, 116, -100, 108, -62), c.close_path()), dk, lw=3.5, shadow=False)
    piece(c, lambda: rrect(c, -70, -150, 92, 20, 9), (0.06, 0.06, 0.08), lw=3, shadow=False)
    piece(c, lambda: rrect(c, -166, -214, 92, 88, 10), (0.1, 0.18, 0.2), lw=3.5, shadow=True)             # top-case
    c.rectangle(-164, -196, 88, 6); c.set_source_rgba(0.85, 0.9, 0.95, 0.55); c.fill()
    c.rectangle(-168, -212, 8, 84); c.set_source_rgb(0.85, 0.15, 0.15); c.fill()                              # catadioptre
    c.move_to(92, -184); c.line_to(84, -226); c.set_source_rgb(*INK); c.set_line_width(11); c.stroke()
    c.move_to(92, -184); c.line_to(84, -226); c.set_source_rgb(0.4, 0.4, 0.48); c.set_line_width(5); c.stroke()
    piece(c, lambda: rrect(c, 60, -236, 40, 14, 6), (0.08, 0.08, 0.1), lw=2.5, shadow=False)
    piece(c, lambda: circle(c, 112, -150, 14), (0.55, 0.58, 0.66), lw=2.5, shadow=False)          # v5 : phare éteint (scooter garé, sans conducteur)
    circle(c, 108, -154, 4); c.set_source_rgba(1, 1, 1, 0.45); c.fill()
    c.move_to(-70, -131); c.line_to(100, -184); c.set_source_rgba(1, 1, 1, 0.12); c.set_line_width(5); c.stroke()
    c.restore()


def world_bg(c, t):
    c.set_source_surface(BGA, 0, 0); c.paint()
    interior_dyn(c, t)
    PS.person(c, COOK, t, 1.0)
    c.set_source_surface(BGB, 0, 0); c.paint()
    sign_dyn(c, t)
    smoke_outside(c, t)


def ardoise(c, x, y, s=1.0):
    """Ardoise de trottoir en A (chevalet) avec la formule du jour à la craie. (x, y) = sol."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.save(); c.scale(1, 0.16); glow(c, 0, 0, 100, (0, 0, 0), 0.5); c.restore()
    for sx in (-1, 1):
        c.move_to(sx * 74, -4); c.line_to(sx * 58, -150)
    c.set_source_rgb(*INK); c.set_line_width(14); c.stroke()
    for sx in (-1, 1):
        c.move_to(sx * 74, -4); c.line_to(sx * 58, -150)
    c.set_source_rgb(0.5, 0.3, 0.16); c.set_line_width(8); c.stroke()
    piece(c, lambda: (c.move_to(-66, -6), c.line_to(-56, -168), c.line_to(56, -168), c.line_to(66, -6), c.close_path()), (0.5, 0.3, 0.16), lw=3.5, shadow=True)
    piece(c, lambda: (c.move_to(-56, -14), c.line_to(-48, -158), c.line_to(48, -158), c.line_to(56, -14), c.close_path()), (0.1, 0.13, 0.14), lw=2.5, shadow=False)
    txt(c, "FORMULE", 0, -128, 20, (0.98, 0.9, 0.5), font=FONT2, bold=True)
    txt(c, "KEBAB", 0, -100, 22, (0.95, 0.95, 0.95), font=FONT2, bold=True)
    txt(c, "+ FRITES", 0, -76, 20, (0.95, 0.95, 0.95), font=FONT2, bold=True)
    txt(c, "+ BOISSON", 0, -52, 19, (0.95, 0.95, 0.95), font=FONT2, bold=True)
    txt(c, "8€", 0, -26, 28, (0.98, 0.9, 0.5), font=FONT, bold=False)
    c.restore()


def bin_(c, x, y, s=1.0):
    """Poubelle de rue à sac transparent (anneau + sac plastique plein de déchets). (x, y) = sol."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.save(); c.scale(1, 0.18); glow(c, 0, 0, 70, (0, 0, 0), 0.5); c.restore()
    r = random.Random(7)
    piece(c, lambda: (c.move_to(-40, -150), c.curve_to(-52, -80, -46, -20, -34, -2), c.line_to(34, -2), c.curve_to(46, -20, 52, -80, 40, -150), c.close_path()), (0.75, 0.82, 0.9), lw=3, shadow=False)
    c.save(); c.move_to(-40, -150); c.curve_to(-52, -80, -46, -20, -34, -2); c.line_to(34, -2); c.curve_to(46, -20, 52, -80, 40, -150); c.close_path(); c.clip()
    for k in range(18):
        ell(c, r.uniform(-34, 34), r.uniform(-140, -14), r.uniform(8, 18), r.uniform(6, 13), r.uniform(0, 3)); c.set_source_rgba(*r.choice([(0.95, 0.9, 0.8), (0.8, 0.2, 0.2), (0.3, 0.3, 0.4), (0.95, 0.95, 0.95), (0.9, 0.7, 0.3)]), 0.9); c.fill()
    c.set_source_rgba(0.75, 0.85, 0.95, 0.28); c.paint(); c.restore()
    for yy in (-150, -2):
        c.move_to(-46, yy); c.line_to(46, yy)
    c.set_source_rgb(0.08, 0.2, 0.17); c.set_line_width(9); c.stroke()
    for k in range(-2, 3):
        c.move_to(k * 20, -150); c.line_to(k * 20 + 2, -2)
    c.set_source_rgba(0.08, 0.2, 0.17, 0.9); c.set_line_width(4); c.stroke()
    piece(c, lambda: ell(c, 0, -152, 46, 9), (0.1, 0.24, 0.2), lw=3, shadow=False)
    c.restore()


def world(blur, fg=True):
    def f(c, t):
        if blur:
            k = {1: 3, 2: 5}[blur]
            small = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW // k, WH // k)
            sc = cairo.Context(small); sc.scale(1 / k, 1 / k)
            world_bg(sc, t)
            c.save(); c.scale(k, k); c.set_source_surface(small, 0, 0); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.paint(); c.restore()
        else:
            world_bg(c, t)
        if not fg:                                        # v5, plan F : la caméra est collée à la vitrine, la terrasse est derrière elle
            ardoise(c, 866, 1792, 0.9)
            return
        lamp_post(c, t)
        scooter(c, 290, 1965, 0.9)                        # v5 : un peu plus petit, entier en L et hors du plan W
        ardoise(c, 866, 1792, 0.9)
        draw_standing(c, TALK, t); draw_standing(c, CLOP, t)
        heater(c, t)
        # table de droite : deux potes (v5 : pieds arrière de la table derrière leurs tibias, pieds avant aux coins)
        table_back(c, T2["x"], T2["y"], T2["w"], FLOOR)
        seated_person(c, PH3, t); seated_person(c, LAU4, t)
        table(c, T2["x"], T2["y"], T2["w"], FLOOR)
        napkins(c, 1752, T2["y"] - 4)
        bottle(c, 1790, T2["y"] - 6, (0.9, 0.5, 0.12), 66)
        barquette(c, 1846, T2["y"] + 32, 116, 40)
        can(c, 1918, T2["y"] + 8, (0.42, 0.2, 0.62), 62, (0.98, 0.62, 0.2))
        phone_overlay(c, PH3)
        hand_overlay(c, LAU4, LAU4["hand_r"], 1, lambda cc, x, y: can(cc, x, y + 36, (0.9, 0.42, 0.12), 66, (0.2, 0.2, 0.28)))
        hand_overlay(c, LAU4, LAU4["hand_l"], -1, frite)
        hero_group(c, t)
        hand_overlay(c, HERO, HERO["hand_l"], -1, lambda cc, x, y: can(cc, x, y + 38, (0.1, 0.52, 0.55), 70, (0.98, 0.84, 0.3)), t)
        light_over(c, t)
    return f


# v5 : cadrages resserrés (Jade : moins de trottoir vide en bas, plus de silhouettes coupées aux bords).
SHOTS = {
    "W": S.zoom_shot(world(0), 985, 1095, 0.95, 0.975, 0),
    "M": S.zoom_shot(world(1), 1300, 1480, 1.85, 2.0, -30),
    "C": S.zoom_shot(world(2), 1300, 1420, 3.2, 3.45, 20),
    "L": S.zoom_shot(world(0), 440, 1500, 1.55, 1.68, 40),
    "R": S.zoom_shot(world(0), 1830, 1455, 1.65, 1.78, -30),
    "F": S.zoom_shot(world(0, fg=False), 1020, 1310, 1.95, 2.03, 0),
}


# ------------------------------------------------------------------ bandeau titre : copie locale (snack seulement)
def caption_s(c, t):
    """Copie locale de parking.caption, même texte. v5 : le bandeau remonte (il ne couvre plus les visages ni le store)
    et « PARIS · 02:14 » est posé sur une petite pastille sombre, lisible sur la fenêtre allumée comme sur le store."""
    a = min(1, t / 0.4)
    c.select_font_face(K.FONT_TITLE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if sys.platform == "win32" else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(52)
    line = f"{K.ARTISTE} – {K.MORCEAU}"
    e = c.text_extents(line)
    if e.x_advance > W - 220:
        c.set_font_size(52 * (W - 220) / e.x_advance); e = c.text_extents(line)
    note_w = 64
    tw = e.x_advance + note_w
    x, y = (W - tw) / 2, 196
    c.save()
    rrect(c, x - 30, y - 62, tw + 60, 88, 24); c.set_source_rgba(1, 1, 1, 0.95 * a); c.fill()
    ph, _ = beat_phase(t)
    ny = y - 20 - 7 * math.exp(-ph * 5)
    c.set_source_rgba(0.55, 0.2, 0.9, a)
    c.save(); c.translate(x + 16, ny + 11); c.scale(1.2, 0.9); c.arc(0, 0, 12, 0, 2 * math.pi); c.restore(); c.fill()
    c.rectangle(x + 27, ny - 36, 6, 47); c.fill()
    c.move_to(x + 33, ny - 36); c.curve_to(x + 50, ny - 27, x + 54, ny - 18, x + 47, ny - 7); c.set_line_width(5.5); c.stroke()
    c.move_to(x + note_w, y); c.set_source_rgba(*INK, a); c.show_text(line)
    c.set_font_size(30)
    sub = f"{K.VILLE.upper().replace(chr(95), chr(32))} · {K.HEURE}"
    e2 = c.text_extents(sub)
    sx_, sy_ = (W - e2.x_advance) / 2, y + 66
    rrect(c, sx_ - 18, sy_ - 30, e2.x_advance + 36, 42, 21); c.set_source_rgba(0.04, 0.03, 0.08, 0.62 * a); c.fill()
    c.move_to(sx_ + 2, sy_ + 2); c.set_source_rgba(0, 0, 0, 0.6 * a); c.show_text(sub)
    c.move_to(sx_, sy_); c.set_source_rgba(1, 1, 1, 0.95 * a); c.show_text(sub)
    c.restore()


S.caption = caption_s                                       # la vidéo (solo.run) utilise aussi le bandeau local


PATTERN = ["W", "M", "L", "C", "R", "F", "W", "C", "L", "M", "R", "C"]
DURB = {"W": 12, "M": 10, "L": 8, "C": 10, "R": 8, "F": 6}


def planche(out):
    """Grille 3x2 des plans W/M/L/C/R/F (images réduites de moitié)."""
    import subprocess
    here = os.getcwd()
    names = ["W", "M", "L", "C", "R", "F"]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // 2 * 3 + 40, H // 2 * 2 + 30)
    c = cairo.Context(surf); c.set_source_rgb(0.04, 0.035, 0.07); c.paint()
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    CUTS, SEQ = S.cuts_for(PATTERN, DURB)
    done = []
    for i, sh in enumerate(SEQ):
        if sh in done:
            continue
        done.append(sh)
        st = ([0.0] + CUTS)[i]; en = (CUTS + [K.DUR])[i]
        t = st + 0.55 * (en - st)
        u = ease((t - st) / max(0.5, en - st))
        cc = cairo.Context(sf); cc.set_source_rgb(0.04, 0.035, 0.07); cc.paint()
        cc.save(); SHOTS[sh](cc, t, u); cc.restore()
        caption_s(cc, t)
        sf.flush(); sf.write_to_png(f"{out[:-4]}_{sh}.png")
        j = names.index(sh)
        c.save(); c.translate(10 + (j % 3) * (W // 2 + 10), 10 + (j // 3) * (H // 2 + 10)); c.scale(0.5, 0.5)
        c.set_source_surface(sf, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint(); c.restore()
    surf.write_to_png(out)


if __name__ == "__main__":
    if "--planche" in sys.argv:
        planche(sys.argv[sys.argv.index("--planche") + 1])
    else:
        S.run("snack", SHOTS, PATTERN, DURB, tint=(1, 0.5, 0.3))
