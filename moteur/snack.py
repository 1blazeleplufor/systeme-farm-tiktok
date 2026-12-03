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
CLOCK = (786, 1410, 26)
LAMP_X = 2090
HEATER_X = 1498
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
        x = 1164 + i * 148
        piece(c, lambda x=x: rrect(c, x, 1296, 140, 48, 7), (0.1, 0.06, 0.08), lw=3, shadow=False)
        rrect(c, x + 5, 1301, 130, 38, 5); c.set_source_rgb(0.75, 0.15, 0.17) if i != 1 else c.set_source_rgb(0.9, 0.55, 0.14); c.fill()
        txt(c, f"{name} {price}", x + 70, 1328, 22, (1, 0.97, 0.88), font=FONT)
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
    piece(c, lambda: circle(c, mx0 + mw + 14, my0 + mh + 22, 38), (0.95, 0.75, 0.12), lw=3, shadow=True)
    txt(c, "8€", mx0 + mw + 14, my0 + mh + 34, 30, (0.4, 0.05, 0.08))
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
    for _ in range(18):                                                                   # flaques
        x, yy = r_.uniform(60, WW - 60), r_.uniform(1720, 1960)
        c.save(); c.set_operator(cairo.OPERATOR_OVER); ell(c, x, yy, r_.uniform(60, 170), r_.uniform(8, 18)); c.set_source_rgba(0.02, 0.02, 0.08, 0.5); c.fill(); c.restore()
    c.restore()
    # --- bordure de trottoir + caniveau + route
    piece(c, lambda: c.rectangle(-20, KERB, WW + 40, 34), (0.46, 0.45, 0.55), lw=3.5, shadow=False)
    c.rectangle(-20, KERB, WW + 40, 8); c.set_source_rgba(1, 1, 1, 0.2); c.fill()
    c.rectangle(-20, KERB + 34, WW + 40, WH - KERB - 34); c.set_source(vgrad(c, 0, KERB + 34, 0, WH, [(0, (0.07, 0.06, 0.12)), (1, (0.03, 0.03, 0.07))])); c.fill()
    c.rectangle(-20, KERB + 34, WW + 40, 22); c.set_source_rgba(0.5, 0.4, 0.6, 0.15); c.fill()
    c.save(); c.rectangle(-20, KERB + 56, WW + 40, WH - KERB - 56); c.clip(); c.set_operator(cairo.OPERATOR_ADD)       # reflets des lumières sur la chaussée mouillée
    for (rx, rw, col, a, ln) in ((1150, 420, (1, 0.3, 0.28), 0.12, 330), (1020, 200, (1, 0.7, 0.4), 0.15, 360), (1380, 220, (1, 0.72, 0.4), 0.12, 330), (HEATER_X, 110, (1, 0.5, 0.2), 0.14, 280),
                                 (LAMP_X, 130, (1, 0.85, 0.5), 0.2, 400), (595, 160, (0.3, 0.9, 1), 0.09, 260), (250, 200, (1, 0.7, 0.4), 0.08, 260)):
        c.save(); c.translate(rx, KERB + 56); c.scale(rw / 200.0, ln / 200.0); glow(c, 0, 90, 200, col, a); c.restore()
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
    steam(c, 1170, COUNTER_Y - 30, t, 0.3, 8, 120, 26, 10, (1, 0.93, 0.8), 0.34, 0.3)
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
    x = HEATER_X
    base = 1888
    c.save(); c.translate(x, base + 6); c.scale(1, 0.2); glow(c, 0, 0, 110, (0, 0, 0), 0.5); c.restore()
    piece(c, lambda: ell(c, x, base, 54, 13), (0.22, 0.23, 0.29), lw=3, shadow=False)
    piece(c, lambda: rrect(c, x - 7, 1590, 14, base - 1590), (0.42, 0.44, 0.52), lw=3, shadow=False)
    piece(c, lambda: rrect(c, x - 20, 1730, 40, 140, 10), (0.34, 0.36, 0.44), lw=3, shadow=False)          # carter de la bouteille
    c.rectangle(x - 5, 1590, 4, base - 1590); c.set_source_rgba(1, 1, 1, 0.16); c.fill()
    fl = 0.85 + 0.15 * math.sin(t * 11 + 1.3)
    # grille chauffante qui rougeoie sous le réflecteur
    piece(c, lambda: rrect(c, x - 30, 1572, 60, 22, 8), (0.18, 0.18, 0.22), lw=3, shadow=False)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    for k in range(5):
        c.move_to(x - 24, 1578 + k * 3.6); c.line_to(x + 24, 1578 + k * 3.6)
    c.set_source_rgba(1, 0.5, 0.15, 0.95 * fl); c.set_line_width(2.4); c.stroke()
    c.restore()
    piece(c, lambda: (c.move_to(x - 64, 1566), c.curve_to(x - 56, 1510, x + 56, 1510, x + 64, 1566), c.line_to(x + 50, 1570), c.curve_to(x + 26, 1558, x - 26, 1558, x - 50, 1570), c.close_path()), (0.3, 0.32, 0.4), lw=3.5, shadow=False)
    c.save(); c.move_to(x - 64, 1566); c.curve_to(x - 56, 1510, x + 56, 1510, x + 64, 1566); c.line_to(x + 50, 1570); c.curve_to(x + 26, 1558, x - 26, 1558, x - 50, 1570); c.close_path(); c.clip()
    g = cairo.LinearGradient(x - 64, 0, x + 64, 0); g.add_color_stop_rgba(0, 0.9, 0.7, 1, 0.5); g.add_color_stop_rgba(0.3, 1, 1, 1, 0.0); g.add_color_stop_rgba(1, 1, 0.6, 0.3, 0.4)
    c.set_source(g); c.paint(); c.restore()
    piece(c, lambda: rrect(c, x - 8, 1518, 16, 12, 5), (0.22, 0.23, 0.29), lw=2.5, shadow=False)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, x, 1620, 150, (1, 0.5, 0.15), 0.3 * fl)
    c.save(); c.translate(x, 1850); c.scale(1, 0.22); glow(c, 0, 0, 280, (1, 0.5, 0.18), 0.2 * fl); c.restore()
    c.restore()


def light_over(c, t):
    """Lumières ajoutées par-dessus les gens : reflets chauds de la vitrine, néon rose, chauffage."""
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    f = flick(t, 0.3, 0.4)
    glow(c, 1150, 1640, 560, (1, 0.68, 0.35), 0.07)
    glow(c, 1150, 1500, 700, (1, 0.35, 0.3), 0.05 * f)
    glow(c, HEATER_X, 1700, 300, (1, 0.5, 0.2), 0.08)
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


def table(c, tx, ty, w, floor_y, top=(0.9, 0.87, 0.8)):
    """Table de terrasse en formica, vue de face légèrement plongeante. (tx, ty) = centre du plateau."""
    d = 62
    lw_ = (0.09, 0.09, 0.13)
    for sx in (-1, 1):                                                       # pieds
        c.move_to(tx + sx * (w / 2 - 24), ty + 12); c.line_to(tx + sx * (w / 2 - 14), floor_y)
        c.move_to(tx + sx * (w * 0.43 - 24), ty - d / 2 + 10); c.line_to(tx + sx * (w * 0.43 - 18), floor_y - 36)
    c.set_source_rgb(*INK); c.set_line_width(14); c.stroke()
    for sx in (-1, 1):
        c.move_to(tx + sx * (w / 2 - 24), ty + 12); c.line_to(tx + sx * (w / 2 - 14), floor_y)
        c.move_to(tx + sx * (w * 0.43 - 24), ty - d / 2 + 10); c.line_to(tx + sx * (w * 0.43 - 18), floor_y - 36)
    c.set_source_rgb(*lw_); c.set_line_width(7); c.stroke()
    c.save(); c.translate(tx, floor_y + 4); c.scale(1, 0.12); glow(c, 0, 0, w * 0.7, (0, 0, 0), 0.5); c.restore()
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
        for i in range(34):
            fx = x + r.uniform(-w * 0.44, w * 0.44); fy = y - h - r.uniform(2, 26)
            ang = r.uniform(-0.45, 0.45)
            c.save(); c.translate(fx, fy); c.rotate(ang)
            piece(c, lambda: c.rectangle(-4.5, -4, 9, 34 + r.uniform(0, 12)), (0.98, 0.8, 0.25) if i % 3 else (0.9, 0.66, 0.18), lw=1.8, shadow=False)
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


def seated_person(c, p, t, shade=1.0):
    c.save(); c.translate(p["x"], p["y"]); c.scale(p["s"], p["s"])
    chair_behind(c)
    PS.seated(c, p, t, shade, "avant")
    c.restore()


def hand_overlay(c, p, hand, sx, prop=None, t=0.0):
    """Redessine l'objet tenu puis la main par-dessus (les doigts devant l'objet, jamais transpercé)."""
    c.save(); c.translate(p["x"], p["y"]); c.scale(p["s"], p["s"]); c.translate(0, 262)
    hx, hy = hand
    if prop:
        prop(c, hx, hy)
    PS.draw_hand(c, hx, hy, p["skin"], sx)
    c.restore()


# ------------------------------------------------------------------ cast
def person_p(role, x, y, s, skin, hair, hc, fit, outfit, shoes, hat=None, hatcol="noir", pants=0, beard=None, **kw):
    p = dict(role=role, x=x, y=y, s=s, turn=0.0, seed=(x * 0.37 + y * 0.11) % 9, outfit=outfit, fit=BLACKS[fit], pants=BLACKS[pants],
             shoes=ACCENTS[shoes], skin=SKINS[skin], hair=hair, hc=HAIRCOLS[hc], hat=hat, hatcol=hatcol, beard=beard, stripe=None)
    p.update(kw)
    return p


T1 = dict(x=1300, y=1688, w=340)
T2 = dict(x=1795, y=1684, w=470)
FLOOR = 1874

HERO = person_p("listener", 1300, 1700, 0.95, "foncee", "taper", "noir", 1, "coupevent", "blanc", beard="rase", snack="hero",
                hand_l=(-52, -330), hand_r=(138, -324), phone_hand=True)
COOK = person_p("cook", 880, 1700, 0.62, "metisse", "taper", "noir", 3, "sweat", "noir", hat="casquette", hatcol="noir", snack="chef", beard="rase")
TALK = person_p("talker", 500, 1800, 0.92, "ebene", "buzz", "noir", 0, "doudoune", "orange", hat="bonnet", hatcol="vert", view="profil", facing=1, pants=2)
CLOP = person_p("clope", 660, 1782, 0.9, "metisse", "taper", "brun", 4, "survet", "blanc", view="profil", facing=-1, beard="courte", stripe="blanc", pants=1)
PH3 = person_p("phone", 1672, 1696, 0.93, "ebene", "tresses", "noir", 2, "doudoune", "rouge", hat=None, snack="phoneback")
LAU4 = person_p("laugher", 1920, 1696, 0.93, "foncee", "boucles_mi", "noir", 3, "survet", "blanc", hat="casquette_dos", hatcol="beige", stripe=None, snack="laugher4",
                hand_l=(-70, -338), hand_r=(132, -322), seated_dir=1)

_pose0 = PS.pose


def blink_ok(t, seed):
    return PS.blink_on(t, seed)


def pose2(p, t):
    sn = p.get("snack")
    if sn == "hero":
        q = _pose0(dict(p, phone_hand=False), t)
        q["arms"] = {-1: ("tient", p["hand_l"]), 1: ("tient", p["hand_r"])}
        q["tilt"] = q["tilt"] * 0.6 + 0.02
        return q
    if sn == "chef":
        q = _pose0(dict(p, role="cook"), t)
        a = t * 5.0 + p["seed"]
        q["arms"] = {-1: ("tient", (-118, -348)), 1: ("tient", (134 + 18 * math.sin(a), -440 + 16 * math.sin(a * 1.3)))}
        q["prop"] = "couteau"
        return q
    if sn == "phoneback":
        q = _pose0(dict(p, role="listen2"), t)
        q["arms"] = {-1: ("tient", (-40, -372)), 1: ("tient", (40, -372))}
        q.update(gy=0.9, gx=0.0, tilt=0.09, smile=0.35, mouth=0.0, eyes=0.0 if blink_ok(t, p["seed"]) else 1.0)
        return q
    if sn == "laugher4":
        q = _pose0(dict(p, role="laugher"), t)
        q["arms"] = {-1: ("tient", p["hand_l"]), 1: ("tient", p["hand_r"])}
        return q
    return _pose0(p, t)


PS.pose = pose2


def ground_light(p):
    return 1.0


def draw_standing(c, p, t):
    PS.person(c, p, t, 1.0)
    if p["role"] == "clope":
        pass


def hero_group(c, t):
    p = HERO
    seated_person(c, p, t)
    table(c, T1["x"], T1["y"], T1["w"], FLOOR)
    # objets sur la table (derrière : serviettes / sauces ; devant : barquette, dürüm)
    napkins(c, 1166, T1["y"] - 6)
    bottle(c, 1206, T1["y"] - 4, (0.82, 0.12, 0.12)); bottle(c, 1230, T1["y"] - 8, (0.96, 0.9, 0.7), 64)
    barquette(c, 1286, T1["y"] + 34)
    durum(c, 1362, T1["y"] + 30)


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
    phone_back(c, 0, -396)
    PS.draw_hand(c, -26, -366, p["skin"], -1, 22)
    PS.draw_hand(c, 26, -366, p["skin"], 1, 22)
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
    piece(c, lambda: circle(c, 112, -150, 14), (1, 0.92, 0.7), lw=2.5, shadow=False)
    c.move_to(-70, -131); c.line_to(100, -184); c.set_source_rgba(1, 1, 1, 0.12); c.set_line_width(5); c.stroke()
    c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, 116, -150, 60, (1, 0.9, 0.6), 0.35); c.restore()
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


def world(blur):
    def f(c, t):
        if blur:
            k = {1: 3, 2: 5}[blur]
            small = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW // k, WH // k)
            sc = cairo.Context(small); sc.scale(1 / k, 1 / k)
            world_bg(sc, t)
            c.save(); c.scale(k, k); c.set_source_surface(small, 0, 0); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.paint(); c.restore()
        else:
            world_bg(c, t)
        lamp_post(c, t)
        scooter(c, 320, 1965, 1.0)
        ardoise(c, 866, 1792, 0.9)
        draw_standing(c, TALK, t); draw_standing(c, CLOP, t)
        heater(c, t)
        # table de droite : deux potes
        seated_person(c, PH3, t); seated_person(c, LAU4, t)
        table(c, T2["x"], T2["y"], T2["w"], FLOOR)
        napkins(c, 1712, T2["y"] - 4)
        bottle(c, 1752, T2["y"] - 6, (0.9, 0.5, 0.12), 66)
        barquette(c, 1812, T2["y"] + 32, 116, 40)
        can(c, 1882, T2["y"] + 8, (0.42, 0.2, 0.62), 62, (0.98, 0.62, 0.2))
        phone_overlay(c, PH3)
        hand_overlay(c, LAU4, LAU4["hand_r"], 1, lambda cc, x, y: can(cc, x, y + 18, (0.9, 0.42, 0.12), 66, (0.2, 0.2, 0.28)))
        hero_group(c, t)
        hand_overlay(c, HERO, HERO["hand_r"], 1, lambda cc, x, y: can(cc, x, y + 20, (0.1, 0.52, 0.55), 70, (0.98, 0.84, 0.3)), t)
        light_over(c, t)
    return f


SHOTS = {
    "W": S.zoom_shot(world(0), 1080, 1280, 1.0, 1.06, 30),
    "M": S.zoom_shot(world(1), 1290, 1560, 1.85, 2.0, -40),
    "C": S.zoom_shot(world(2), 1300, 1420, 3.2, 3.45, 20),
    "L": S.zoom_shot(world(0), 440, 1500, 1.55, 1.68, 40),
    "R": S.zoom_shot(world(0), 1830, 1500, 1.65, 1.78, -40),
    "F": S.zoom_shot(world(0), 940, 1410, 2.4, 2.6, 24),
}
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
        K.caption(cc, t)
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
