"""Scénario « laverie » : laverie automatique ouverte la nuit à Paris, néons blancs, rangée de machines à hublot.
Un gars (écouteurs filaires) assis sur le banc entre deux potes, d'autres potes qui plient / discutent / téléphonent,
vitrine sur la rue sombre.  Même moteur que parking / solo (papier découpé, cairo).

Usage (dossier de travail avec drive.npz) :
    python laverie.py video.mp4 <durée>                    -> vidéo complète (extract.wav)
    python laverie.py x 20 --shots                         -> une image par plan (via solo)
    python laverie.py x 20 --planche vN.png [t]            -> planche : grille des plans W/M/L/C/R/F
"""
import os, sys
os.environ.setdefault("ARTISTE", "Artiste"); os.environ.setdefault("MORCEAU", "Titre")
os.environ.setdefault("VILLE", "paris"); os.environ.setdefault("HEURE", "02:14")
import cairo, math, random
import numpy as np
import solo as S
import parking as K
import persos as PS
from parking import W, H, INK, fv, beat_phase, ease, circle, ell, rrect, piece, glow, lit, caption
from persos import ACCENTS, BLACKS, SKINS, HAIRCOLS

WW, WH = 2400, 2400
FLOOR0 = 1450                      # pied des machines (sol du fond)
FONT = "Arial" if sys.platform == "win32" else "DejaVu Sans"
FONT_B = K.FONT_TITLE


# ------------------------------------------------------------------ petits outils
def lg(x0, y0, x1, y1, *stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for s in stops:
        if len(s) == 5:
            g.add_color_stop_rgba(*s)
        else:
            g.add_color_stop_rgb(*s)
    return g


def txt(c, s, x, y, size, col=(1, 1, 1), a=1.0, align="c", font=None, bold=True):
    c.save()
    c.select_font_face(font or FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    e = c.text_extents(s)
    ox = x - (e.x_advance / 2 if align == "c" else e.x_advance if align == "r" else 0)
    c.move_to(ox, y); c.set_source_rgba(*col, a); c.show_text(s); c.restore()


def bar(c, x0, y0, x1, y1, col, w):
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x0, y0); c.line_to(x1, y1); c.set_source_rgb(*INK); c.set_line_width(w + 5); c.stroke()
    c.move_to(x0, y0); c.line_to(x1, y1); c.set_source_rgb(*col); c.set_line_width(w); c.stroke(); c.restore()


def gshadow(c, x, y, rx, ry=None, a=0.5):
    """Ombre douce posée au sol."""
    c.save(); c.translate(x, y); c.scale(1, (ry or rx * 0.16) / rx); glow(c, 0, 0, rx, (0, 0, 0), a); c.restore()


# ------------------------------------------------------------------ DÉCOR FIXE (pré-rendu 2200 x 2400)
BG = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW, WH)
HUBLOTS = []          # (cx, cy, r, état, graine, type) : contenu animé dessiné en direct
TUBES = []            # (cx, cy, w) : néons du plafond
WIN = (1790, 700, 2185, 1345)       # vitrine : x0, y0, x1, y1


def dress_clothes(c, x, y, s, seed):
    """Tas de linge coloré (pour chariots, paniers)."""
    r = random.Random(seed)
    cols = [(0.93, 0.93, 0.95), (0.55, 0.75, 0.95), (0.95, 0.72, 0.68), (0.9, 0.84, 0.5), (0.35, 0.45, 0.65), (0.7, 0.88, 0.78), (0.82, 0.5, 0.62), (0.96, 0.6, 0.3)]
    for i in range(7):
        col = r.choice(cols)
        a = r.uniform(-0.6, 0.6)
        rx_, ry_ = r.uniform(36, 52) * s, r.uniform(22, 32) * s
        px, py = x + (i - 3) * 30 * s + r.uniform(-10, 10) * s, y - r.uniform(0, 36) * s
        piece(c, lambda px=px, py=py, a=a, rx_=rx_, ry_=ry_: ell(c, px, py, rx_, ry_, a), col, lw=2.8, shadow=False)
    c.move_to(x + 60 * s, y + 4 * s); c.curve_to(x + 90 * s, y + 20 * s, x + 96 * s, y + 50 * s, x + 84 * s, y + 70 * s)
    c.set_source_rgb(*INK); c.set_line_width(26 * s + 5); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke_preserve(); c.set_source_rgb(0.55, 0.75, 0.95); c.set_line_width(26 * s); c.stroke()


def machine(c, x, yb, w, h, kind, seed, state, door_open=False):
    """Machine à hublot de face. kind : 'wash' (panneau bleu) ou 'dry' (panneau ambre)."""
    top = yb - h
    g = lg(x, 0, x + w, 0, (0, 0.74, 0.77, 0.82), (0.45, 0.95, 0.96, 0.97), (1, 0.66, 0.69, 0.76))
    piece(c, lambda: rrect(c, x, top, w, h, 12), g, lw=3.5, shadow=False)
    ph = h * 0.2
    pc = (0.16, 0.38, 0.66) if kind == "wash" else (0.86, 0.5, 0.18)
    piece(c, lambda: rrect(c, x + 9, top + 9, w - 18, ph, 8), pc, lw=3, shadow=False)
    c.save(); rrect(c, x + 9, top + 9, w - 18, ph, 8); c.clip()
    c.set_source(lg(0, top + 9, 0, top + 9 + ph, (0, 1, 1, 1, 0.3), (1, 1, 1, 1, 0))); c.paint(); c.restore()
    dx, dy = x + 22, top + 19                                                                    # afficheur
    piece(c, lambda: rrect(c, dx, dy, 68, 30, 5), (0.03, 0.05, 0.07), lw=2.5, shadow=False)
    r = random.Random(seed)
    col = (1, 0.25, 0.2) if state != "off" else (0.25, 0.3, 0.3)
    txt(c, f"{r.randint(0, 1)}:{r.randint(10, 59)}" if state != "off" else "--:--", dx + 34, dy + 23, 22, col, font="DejaVu Sans Mono" if sys.platform != "win32" else "Consolas")
    if state != "off":
        glow(c, dx + 34, dy + 15, 46, col, 0.25)
    mx = x + w - 66                                                                              # monnayeur
    piece(c, lambda: rrect(c, mx, top + 15, 44, 40, 5), (0.78, 0.72, 0.5), lw=2.5, shadow=False)
    piece(c, lambda: rrect(c, mx + 18, top + 21, 8, 22, 3), (0.04, 0.04, 0.06), lw=1.5, shadow=False)
    txt(c, "€", mx + 22, top + 51, 12, INK, bold=True)
    for i in range(3):
        piece(c, lambda i=i: circle(c, x + 26 + i * 24, top + 9 + ph - 12, 7), (0.95, 0.95, 0.97) if i != seed % 3 else (0.4, 0.9, 0.5), lw=2, shadow=False)
    if kind == "wash":
        piece(c, lambda: rrect(c, x + w - 112, top + 18, 38, 22, 4), (0.93, 0.94, 0.97), lw=2, shadow=False)
        c.move_to(x + w - 105, top + 29); c.line_to(x + w - 81, top + 29); c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(3); c.stroke()
    piece(c, lambda: rrect(c, x + 3, yb - 22, w - 6, 22, 5), (0.42, 0.45, 0.53), lw=3, shadow=False)     # socle
    avail = h - ph - 9 - 22
    cy = top + 9 + ph + 10 + avail / 2
    rr = min(w * 0.36, avail * 0.46)
    cx = x + w / 2
    piece(c, lambda: circle(c, cx, cy, rr + 15), lg(cx - rr, cy - rr, cx + rr, cy + rr, (0, 0.88, 0.9, 0.94), (1, 0.52, 0.55, 0.62)), lw=3.5, shadow=False)
    piece(c, lambda: circle(c, cx, cy, rr + 5), (0.16, 0.18, 0.24), lw=2.5, shadow=False)
    if door_open:
        piece(c, lambda: circle(c, cx, cy, rr), (0.02, 0.03, 0.05), lw=3, shadow=False)
        for k in (0.82, 0.62, 0.42):
            circle(c, cx, cy, rr * k); c.set_source_rgba(0.35, 0.4, 0.5, 0.5); c.set_line_width(3); c.stroke()
        piece(c, lambda: ell(c, cx + 8, cy + rr * 0.6, rr * 0.78, rr * 0.36, 0.06), (0.93, 0.93, 0.95), lw=3, shadow=False)
        piece(c, lambda: ell(c, cx - rr * 0.35, cy + rr * 0.95, rr * 0.5, rr * 0.28, -0.35), (0.55, 0.75, 0.95), lw=3, shadow=False)
        piece(c, lambda: ell(c, cx - rr * 1.5, cy, rr * 0.32, rr * 1.12), (0.5, 0.65, 0.8), lw=3.5, shadow=False)
        piece(c, lambda: ell(c, cx - rr * 1.5, cy, rr * 0.2, rr * 0.9), (0.14, 0.2, 0.3), lw=2.5, shadow=False)
    else:
        piece(c, lambda: circle(c, cx, cy, rr), (0.04, 0.07, 0.12), lw=3, shadow=False)
        HUBLOTS.append((cx, cy, rr, state, seed, kind))
        piece(c, lambda: rrect(c, cx + rr + 7, cy - 12, 10, 24, 4), (0.55, 0.57, 0.63), lw=2.2, shadow=False)


def counter(c, x, w, ytop=1150):
    """Plan de pliage : caisson clair + plateau, avec du linge plié et des bidons de lessive."""
    piece(c, lambda: rrect(c, x, ytop + 22, w, FLOOR0 - ytop - 22, 6), (0.84, 0.86, 0.89), lw=3.5, shadow=False)
    n = 3
    for i in range(n):
        dx = x + 14 + i * (w - 28) / n
        piece(c, lambda dx=dx: rrect(c, dx, ytop + 44, (w - 28) / n - 10, 250, 6), (0.9, 0.92, 0.94), lw=2.5, shadow=False)
        piece(c, lambda dx=dx: rrect(c, dx + ((w - 28) / n - 10) / 2 - 3, ytop + 60, 6, 56, 3), (0.35, 0.38, 0.45), lw=2, shadow=False)
    piece(c, lambda: rrect(c, x - 12, ytop, w + 24, 26, 6), lg(0, ytop, 0, ytop + 26, (0, 0.5, 0.55, 0.62), (1, 0.3, 0.34, 0.42)), lw=3.5, shadow=False)
    c.rectangle(x - 6, ytop + 3, w + 12, 3); c.set_source_rgba(1, 1, 1, 0.35); c.fill()
    for (px, cols) in ((x + 40, [(0.93, 0.93, 0.95), (0.6, 0.8, 0.95), (0.95, 0.78, 0.72), (0.93, 0.93, 0.95)]), (x + 150, [(0.55, 0.7, 0.9), (0.93, 0.93, 0.95), (0.9, 0.86, 0.6)])):
        for k, col in enumerate(cols):
            piece(c, lambda k=k, px=px: rrect(c, px, ytop - 30 - k * 26, 96, 28, 8), col, lw=2.8, shadow=False)
    for i, (bx, col) in enumerate(((x + 290, (0.2, 0.6, 0.62)), (x + 340, (0.3, 0.45, 0.85)), (x + 390, (0.9, 0.55, 0.7)))):
        bh = 108 - i * 10
        piece(c, lambda bx=bx, bh=bh: rrect(c, bx, ytop - bh, 44, bh, 9), col, lw=3, shadow=False)
        piece(c, lambda bx=bx, bh=bh: rrect(c, bx + 8, ytop - bh - 14, 28, 16, 4), (0.95, 0.95, 0.97), lw=2.5, shadow=False)
        piece(c, lambda bx=bx, bh=bh: rrect(c, bx + 5, ytop - bh * 0.7, 34, 36, 5), (0.97, 0.97, 0.98), lw=2, shadow=False)


def pricing(c, x, y, w, h):
    """Tableau des prix (sans marque). v7 : compact, posé au-dessus du changeur, hors de la zone du titre dans tous les plans."""
    glow(c, x + w / 2, y + h / 2, w * 0.8, (0.7, 0.85, 1), 0.18)
    piece(c, lambda: rrect(c, x, y, w, h, 12), (0.9, 0.92, 0.95), lw=4, shadow=True)
    piece(c, lambda: rrect(c, x + 8, y + 8, w - 16, h - 16, 7), (0.06, 0.13, 0.3), lw=3, shadow=False)
    piece(c, lambda: rrect(c, x + 8, y + 8, w - 16, 44, 7), (0.98, 0.78, 0.18), lw=3, shadow=False)
    txt(c, "TARIFS", x + w / 2, y + 42, 30, INK, font=FONT_B, bold=False)
    rows = [("LAVAGE 7 kg", "4,50 €"), ("LAVAGE 14 kg", "8,00 €"), ("SÉCHAGE", "1,00 €"), ("LESSIVE", "0,80 €")]
    for i, (a, b) in enumerate(rows):
        yy = y + 84 + i * 33
        txt(c, a, x + 18, yy, 15, (0.96, 0.97, 1), align="l")
        txt(c, b, x + w - 18, yy, 15, (1, 0.88, 0.35), align="r")
        c.move_to(x + 20, yy + 10); c.line_to(x + w - 20, yy + 10); c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(2); c.stroke()


def neon_sign(c, x, y):
    for xx in (x - 220, x + 220):                                 # supports
        c.move_to(xx, y - 84); c.line_to(xx, 462); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    for text, size, yy in (("LAVERIE", 88, y), ("24h/24", 42, y + 52)):
        c.save(); c.select_font_face(FONT_B, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
        e = c.text_extents(text)
        c.new_path(); c.move_to(x - e.x_advance / 2, yy); c.text_path(text)
        path = c.copy_path()
        for lw, a in ((26, 0.05), (14, 0.1), (7, 0.2)):
            c.new_path(); c.append_path(path); c.set_source_rgba(0.8, 0.92, 1, a); c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
        c.new_path(); c.append_path(path); c.set_source_rgba(0.9, 0.97, 1, 0.12); c.fill()
        c.new_path(); c.append_path(path); c.set_source_rgb(1, 1, 1); c.set_line_width(3.2); c.stroke()
        c.restore()


def clock(c, x, y, r):
    piece(c, lambda: circle(c, x, y, r + 8), (0.15, 0.17, 0.22), lw=3.5)
    piece(c, lambda: circle(c, x, y, r), (0.97, 0.97, 0.95), lw=2.5, shadow=False)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        c.move_to(x + math.cos(a) * r * 0.84, y + math.sin(a) * r * 0.84); c.line_to(x + math.cos(a) * r * 0.95, y + math.sin(a) * r * 0.95)
        c.set_source_rgb(*INK); c.set_line_width(3 if k % 3 == 0 else 1.8); c.stroke()
    ah = (2 + 14 / 60) / 12 * 2 * math.pi - math.pi / 2          # 2h14
    am = 14 / 60 * 2 * math.pi - math.pi / 2
    for a, l, w in ((ah, 0.5, 6), (am, 0.78, 4)):
        c.move_to(x, y); c.line_to(x + math.cos(a) * r * l, y + math.sin(a) * r * l)
        c.set_source_rgb(*INK); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(w); c.stroke()
    circle(c, x, y, 5); c.set_source_rgb(0.8, 0.1, 0.12); c.fill()


def changeur(c, x, yb, w, h):
    """Changeur de monnaie : afficheur, fente à billets, touches, bac à pièces."""
    top = yb - h
    piece(c, lambda: rrect(c, x, top, w, h, 12), lg(x, 0, x + w, 0, (0, 0.28, 0.3, 0.37), (0.5, 0.4, 0.43, 0.5), (1, 0.24, 0.26, 0.33)), lw=3.8, shadow=True)
    piece(c, lambda: rrect(c, x + 8, top + 8, w - 16, 42, 7), (0.98, 0.78, 0.18), lw=3, shadow=False)
    txt(c, "MONNAIE", x + w / 2, top + 38, 24, INK, font=FONT_B, bold=False)
    piece(c, lambda: rrect(c, x + 14, top + 62, w - 28, 54, 6), (0.55, 0.82, 0.66), lw=2.8, shadow=False)
    txt(c, "INSÉREZ", x + w / 2, top + 86, 17, (0.05, 0.25, 0.15))
    txt(c, "VOS BILLETS", x + w / 2, top + 106, 15, (0.05, 0.25, 0.15))
    glow(c, x + w / 2, top + 90, 80, (0.6, 1, 0.75), 0.16)
    piece(c, lambda: rrect(c, x + 16, top + 134, w - 32, 22, 4), (0.02, 0.02, 0.04), lw=2.8, shadow=False)
    c.move_to(x + 24, top + 145); c.line_to(x + w - 24, top + 145); c.set_source_rgba(0.6, 1, 0.7, 0.9); c.set_line_width(3); c.stroke()
    for i in range(3):
        bx = x + 16 + i * ((w - 32) / 3)
        piece(c, lambda bx=bx: rrect(c, bx, top + 172, (w - 32) / 3 - 6, 30, 6), (0.93, 0.93, 0.95), lw=2.2, shadow=False)
        txt(c, ["5", "10", "20"][i], bx + ((w - 32) / 3 - 6) / 2, top + 193, 17, INK)
    piece(c, lambda: rrect(c, x + 28, top + 222, w - 56, 66, 10), (0.04, 0.04, 0.06), lw=3, shadow=False)
    piece(c, lambda: rrect(c, x + 14, yb - 142, w - 28, 92, 8), (0.07, 0.07, 0.1), lw=3, shadow=False)
    for (px, py) in ((x + 46, yb - 64), (x + 78, yb - 70), (x + 106, yb - 62), (x + 62, yb - 84)):
        piece(c, lambda px=px, py=py: circle(c, px, py, 11), (0.88, 0.8, 0.5), lw=2, shadow=False)
    c.set_source_rgba(1, 1, 1, 0.18); c.rectangle(x + 6, top + 6, 10, h - 12); c.fill()


def pictos(c):
    x, y = 1500, 905                                              # interdiction de fumer
    piece(c, lambda: circle(c, x, y, 37), (0.97, 0.97, 0.97), lw=3, shadow=False)
    c.set_source_rgb(0.1, 0.1, 0.12); c.rectangle(x - 22, y - 5, 34, 9); c.fill()
    c.set_source_rgb(0.95, 0.5, 0.1); c.rectangle(x + 12, y - 5, 10, 9); c.fill()
    circle(c, x, y, 32); c.set_source_rgb(0.85, 0.1, 0.14); c.set_line_width(7); c.stroke()
    c.move_to(x - 23, y - 23); c.line_to(x + 23, y + 23); c.stroke()
    x, yb = 1750, 1180                                            # extincteur
    piece(c, lambda: rrect(c, x - 20, yb - 130, 40, 130, 12), (0.82, 0.12, 0.14), lw=3.2, shadow=True)
    piece(c, lambda: rrect(c, x - 11, yb - 160, 22, 34, 5), (0.15, 0.15, 0.18), lw=3, shadow=False)
    piece(c, lambda: rrect(c, x - 20, yb - 90, 40, 36, 3), (0.97, 0.97, 0.95), lw=2, shadow=False)
    c.move_to(x + 11, yb - 148); c.curve_to(x + 40, yb - 140, x + 38, yb - 110, x + 30, yb - 100); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()


def street(c):
    """La rue sombre vue à travers la vitrine."""
    x0, y0, x1, y1 = WIN
    c.save(); c.rectangle(x0, y0, x1 - x0, y1 - y0); c.clip()
    c.set_source(lg(0, y0, 0, y1, (0, 0.02, 0.025, 0.07), (0.45, 0.07, 0.07, 0.17), (0.7, 0.16, 0.11, 0.24), (1, 0.05, 0.05, 0.1))); c.paint()
    r = random.Random(9)
    for _ in range(26):
        c.set_source_rgba(1, 1, 1, r.uniform(0.15, 0.5)); circle(c, r.uniform(x0, x1), r.uniform(y0, y0 + 150), r.uniform(1, 2)); c.fill()
    for (bx, bw, top_, seed) in ((x0 - 40, 190, 780, 1), (x0 + 130, 220, 750, 2), (x0 + 330, 200, 800, 3), (x0 + 520, 160, 770, 4)):
        rr_ = random.Random(seed * 17)
        c.rectangle(bx, top_, bw, 560); c.set_source_rgb(0.2, 0.17, 0.27); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
        c.move_to(bx - 6, top_); c.line_to(bx + 14, top_ - 56); c.line_to(bx + bw - 14, top_ - 56); c.line_to(bx + bw + 6, top_); c.close_path()
        c.set_source_rgb(0.15, 0.17, 0.26); c.fill_preserve(); c.set_source_rgb(*INK); c.stroke()
        c.rectangle(bx + bw * 0.6, top_ - 96, 20, 44); c.set_source_rgb(0.3, 0.2, 0.2); c.fill()
        for j in range(4):
            c.rectangle(bx + 2, top_ + 58 + j * 96, bw - 4, 8); c.set_source_rgba(0.06, 0.05, 0.1, 0.9); c.fill()
            for i in range(int(bw // 52)):
                wx, wy = bx + 14 + i * 52, top_ + 8 + j * 96
                lit_ = rr_.random() < 0.38
                c.rectangle(wx, wy, 30, 48); c.set_source_rgb(*((1, 0.8, 0.45) if lit_ else (0.09, 0.09, 0.17))); c.fill()
                if lit_:
                    glow(c, wx + 15, wy + 24, 60, (1, 0.75, 0.4), 0.12)
    cx_, cy_ = x0 + 120, 905                                       # croix verte de pharmacie (sans marque)
    glow(c, cx_, cy_, 90, (0.3, 1, 0.5), 0.35)
    piece(c, lambda: (c.move_to(cx_ - 12, cy_ - 36), c.line_to(cx_ + 12, cy_ - 36), c.line_to(cx_ + 12, cy_ - 12), c.line_to(cx_ + 36, cy_ - 12), c.line_to(cx_ + 36, cy_ + 12),
                      c.line_to(cx_ + 12, cy_ + 12), c.line_to(cx_ + 12, cy_ + 36), c.line_to(cx_ - 12, cy_ + 36), c.line_to(cx_ - 12, cy_ + 12), c.line_to(cx_ - 36, cy_ + 12),
                      c.line_to(cx_ - 36, cy_ - 12), c.line_to(cx_ - 12, cy_ - 12), c.close_path()), (0.35, 1, 0.55), lw=2.5, shadow=False)
    c.rectangle(x0, 1228, x1 - x0, y1 - 1228); c.set_source(lg(0, 1228, 0, y1, (0, 0.2, 0.18, 0.27), (1, 0.07, 0.06, 0.11))); c.fill()
    c.rectangle(x0, 1228, x1 - x0, 10); c.set_source_rgba(0.5, 0.45, 0.6, 0.7); c.fill()
    c.rectangle(x0, 1238, x1 - x0, 6); c.set_source_rgba(0, 0, 0, 0.5); c.fill()
    lx = x0 + 300                                                  # lampadaire
    c.move_to(lx, 1235); c.line_to(lx, 860); c.curve_to(lx, 830, lx + 14, 820, lx + 50, 822); c.set_source_rgb(0.1, 0.1, 0.16); c.set_line_width(9); c.stroke()
    piece(c, lambda: rrect(c, lx + 36, 812, 52, 18, 8), (1, 0.88, 0.58), lw=2.5, shadow=False)
    glow(c, lx + 62, 830, 190, (1, 0.7, 0.35), 0.55); glow(c, lx + 62, 830, 70, (1, 0.9, 0.65), 0.7)
    for k in range(6):
        c.save(); c.translate(lx + 60, 1262 + k * 18); c.scale(1, 0.2); glow(c, 0, 0, 40 + k * 4, (1, 0.8, 0.5), 0.18 * (1 - k / 7)); c.restore()
    cx2, cy2 = x0 + 120, 1262                                      # voiture garée
    piece(c, lambda: (c.move_to(cx2 - 120, cy2), c.curve_to(cx2 - 120, cy2 - 52, cx2 - 96, cy2 - 60, cx2 - 70, cy2 - 62), c.curve_to(cx2 - 54, cy2 - 96, cx2 - 20, cy2 - 100, cx2 + 20, cy2 - 98),
                      c.curve_to(cx2 + 60, cy2 - 96, cx2 + 80, cy2 - 66, cx2 + 108, cy2 - 58), c.curve_to(cx2 + 126, cy2 - 50, cx2 + 130, cy2 - 20, cx2 + 128, cy2), c.close_path()), (0.07, 0.07, 0.12), lw=3, shadow=False)
    c.move_to(cx2 - 50, cy2 - 64); c.curve_to(cx2 - 38, cy2 - 90, cx2 - 10, cy2 - 92, cx2 + 20, cy2 - 90); c.line_to(cx2 + 50, cy2 - 64); c.close_path(); c.set_source_rgb(0.16, 0.2, 0.32); c.fill()
    for xx in (cx2 - 76, cx2 + 80):
        piece(c, lambda xx=xx: circle(c, xx, cy2 - 4, 22), (0.04, 0.04, 0.06), lw=2.5, shadow=False)
    c.set_source_rgb(0.95, 0.12, 0.15); c.rectangle(cx2 - 122, cy2 - 38, 14, 10); c.fill(); glow(c, cx2 - 118, cy2 - 33, 40, (1, 0.2, 0.2), 0.55)
    c.restore()


def window(c):
    x0, y0, x1, y1 = WIN
    piece(c, lambda: rrect(c, x0 - 10, y1, x1 - x0 + 20, FLOOR0 - y1, 4), (0.58, 0.64, 0.7), lw=3.5, shadow=False)       # allège
    piece(c, lambda: rrect(c, x0 + 40, y1 + 40, 190, 64, 8), (0.93, 0.94, 0.96), lw=3, shadow=False)                 # radiateur
    for i in range(9):
        c.move_to(x0 + 56 + i * 20, y1 + 48); c.line_to(x0 + 56 + i * 20, y1 + 98); c.set_source_rgba(0.3, 0.33, 0.4, 0.55); c.set_line_width(5); c.stroke()
    street(c)
    c.save(); c.rectangle(x0, y0, x1 - x0, y1 - y0); c.clip()
    for (ox, wd, a) in ((300, 70, 0.06), (460, 26, 0.07), (600, 90, 0.04)):                                         # reflets sur la vitre
        c.move_to(x0 + ox, y0); c.line_to(x0 + ox + wd, y0); c.line_to(x0 + ox - 250 + wd, y1); c.line_to(x0 + ox - 250, y1); c.close_path(); c.set_source_rgba(0.85, 0.95, 1, a); c.fill()
    for yy, a in ((742, 0.2), (758, 0.1)):
        c.rectangle(x0 + 20, yy, 330, 7); c.set_source_rgba(0.9, 0.97, 1, a); c.fill()
    c.restore()
    for (a, b, cc, d) in ((x0 - 12, y0 - 12, x1 - x0 + 24, 16), (x0 - 12, y1 - 4, x1 - x0 + 24, 20), (x0 - 12, y0 - 12, 16, y1 - y0 + 32),
                          (x1 - 4, y0 - 12, 16, y1 - y0 + 32), (x0 + 242, y0, 12, y1 - y0)):
        piece(c, lambda a=a, b=b, cc=cc, d=d: rrect(c, a, b, cc, d, 4), lg(a, b, a + cc, b + d, (0, 0.82, 0.84, 0.88), (1, 0.55, 0.58, 0.66)), lw=3, shadow=False)
    piece(c, lambda: rrect(c, x0 + 262, y0 + 280, 12, 150, 6), (0.85, 0.86, 0.9), lw=3, shadow=False)                  # barre de la porte
    piece(c, lambda: rrect(c, x0 + 250, y1 - 64, 150, 60, 4), (0.6, 0.64, 0.72), lw=3, shadow=False)


def floor_bg(c):
    c.save(); c.rectangle(0, FLOOR0, WW, WH - FLOOR0); c.clip()
    c.set_source(lg(0, FLOOR0, 0, WH, (0, 0.55, 0.6, 0.66), (0.35, 0.68, 0.72, 0.77), (1, 0.5, 0.55, 0.62))); c.paint()
    vp = (1300, 760)
    for k in range(-14, 30):                                       # carrelage en perspective
        xb = k * 150 - 40
        c.move_to(xb, FLOOR0); c.line_to(vp[0] + (xb - vp[0]) * 3.2, WH)
        c.set_source_rgba(0.2, 0.25, 0.35, 0.2); c.set_line_width(2.5); c.stroke()
    y = FLOOR0
    for k in range(1, 30):
        y += 22 + k * 7
        if y > WH:
            break
        c.move_to(0, y); c.line_to(WW, y); c.set_source_rgba(0.2, 0.25, 0.35, 0.2); c.set_line_width(2.5); c.stroke()
    c.restore()
    c.rectangle(0, FLOOR0, WW, 36); c.set_source(lg(0, FLOOR0, 0, FLOOR0 + 36, (0, 0, 0, 0, 0.5), (1, 0, 0, 0, 0))); c.fill()


def build_bg():
    c = cairo.Context(BG)
    c.set_source_rgb(0.1, 0.11, 0.16); c.paint()
    c.set_source(lg(0, 0, 0, 470, (0, 0.2, 0.22, 0.28), (1, 0.55, 0.6, 0.67))); c.rectangle(0, 0, WW, 470); c.fill()          # plafond
    for i in range(0, WW, 220):
        c.move_to(i, 0); c.line_to(i, 470); c.set_source_rgba(0.1, 0.12, 0.18, 0.3); c.set_line_width(3); c.stroke()
    for j in range(0, 470, 110):
        c.move_to(0, j); c.line_to(WW, j); c.stroke()
    c.set_source(lg(0, 470, 0, FLOOR0, (0, 0.74, 0.8, 0.85), (0.5, 0.64, 0.7, 0.76), (1, 0.52, 0.58, 0.66))); c.rectangle(0, 470, WW, FLOOR0 - 470); c.fill()   # mur
    for j, y in enumerate(range(470, FLOOR0, 62)):                  # carreaux de métro
        c.move_to(0, y); c.line_to(WW, y); c.set_source_rgba(0.15, 0.2, 0.3, 0.15); c.set_line_width(2); c.stroke()
        for x in range((j % 2) * 62, WW, 124):
            c.move_to(x, y); c.line_to(x, y + 62); c.stroke()
    piece(c, lambda: c.rectangle(-10, 462, WW + 20, 16), (0.35, 0.4, 0.5), lw=3, shadow=False)
    floor_bg(c)
    xs = [34, 296, 558, 820]
    machine(c, xs[0], FLOOR0, 250, 300, "dry", 1, "dry"); machine(c, xs[0], FLOOR0 - 300, 250, 300, "dry", 2, "dry")
    machine(c, xs[1], FLOOR0, 250, 345, "wash", 3, "wash")
    machine(c, xs[2], FLOOR0, 250, 300, "dry", 4, "off"); machine(c, xs[2], FLOOR0 - 300, 250, 300, "dry", 5, "dry")
    machine(c, xs[3], FLOOR0, 250, 345, "wash", 6, "wash", door_open=True)
    piece(c, lambda: rrect(c, 296, 1040, 250, 14, 3), (0.5, 0.55, 0.64), lw=3, shadow=True)                                  # étagère + bidons
    for (bx, col, bh) in ((316, (0.25, 0.55, 0.9), 70), (366, (0.95, 0.6, 0.2), 60), (416, (0.35, 0.75, 0.55), 78), (466, (0.9, 0.35, 0.45), 64)):
        piece(c, lambda bx=bx, bh=bh: rrect(c, bx, 1040 - bh, 40, bh, 8), col, lw=3, shadow=False)
        piece(c, lambda bx=bx, bh=bh: rrect(c, bx + 9, 1040 - bh - 12, 22, 14, 4), (0.95, 0.95, 0.97), lw=2.2, shadow=False)
        piece(c, lambda bx=bx, bh=bh: rrect(c, bx + 5, 1040 - bh * 0.65, 30, 28, 4), (0.97, 0.97, 0.98), lw=2, shadow=False)
    counter(c, 1090, 440)
    changeur(c, 1560, FLOOR0, 150, 495)
    pictos(c)
    window(c)
    for (px, py, ang) in ((1150, 790, 0.04), (1395, 800, -0.05)):                                                             # règlement punaisé
        c.save(); c.translate(px, py); c.rotate(ang)
        piece(c, lambda: c.rectangle(0, 0, 70, 96), (0.97, 0.96, 0.9), lw=2.5, shadow=True)
        for k in range(6):
            c.rectangle(8, 12 + k * 13, 54 - (k % 3) * 10, 5); c.set_source_rgba(0.2, 0.2, 0.3, 0.6); c.fill()
        circle(c, 35, 5, 4); c.set_source_rgb(0.85, 0.1, 0.14); c.fill()
        c.restore()
    # étalonnage nuit : tout le local est plus sombre, c'est la lumière des néons qui sculpte
    c.set_source_rgba(0.02, 0.04, 0.12, 0.42); c.rectangle(0, 0, WW, WH); c.fill()
    # éléments lumineux : au-dessus de l'étalonnage
    for cx in (330, 1100, 1870):                                   # néons (boîtier + deux tubes)
        TUBES.append((cx, 420, 560))
        piece(c, lambda cx=cx: rrect(c, cx - 290, 396, 580, 50, 8), (0.78, 0.8, 0.86), lw=3.5, shadow=True)
        for yy in (404, 424):
            piece(c, lambda cx=cx, yy=yy: rrect(c, cx - 270, yy, 540, 14, 7), (1, 1, 1), lw=2.2, shadow=False)
    clock(c, 1000, 640, 54)
    pricing(c, 1546, 600, 224, 222)
    neon_sign(c, 1300, 640)


build_bg()


def blurred(src, k):
    small = cairo.ImageSurface(cairo.FORMAT_ARGB32, WW // k, WH // k)
    c = cairo.Context(small); c.scale(1 / k, 1 / k); c.set_source_surface(src, 0, 0); c.get_source().set_filter(cairo.FILTER_GOOD); c.paint()
    return small


BG_B1, BG_B2 = blurred(BG, 3), blurred(BG, 7)


# ------------------------------------------------------------------ animations en direct sur le décor
def hublot_live(c, cx, cy, r, state, seed, t, kind):
    c.save(); circle(c, cx, cy, r); c.clip()
    if state == "off":
        c.set_source(lg(cx - r, cy - r, cx + r, cy + r, (0, 0.14, 0.2, 0.3), (1, 0.03, 0.05, 0.09))); c.paint()
    else:
        warm = kind == "dry"
        g = cairo.RadialGradient(cx, cy, 0, cx, cy, r)
        g.add_color_stop_rgb(0, *((0.42, 0.26, 0.14) if warm else (0.22, 0.34, 0.52))); g.add_color_stop_rgb(1, *((0.12, 0.07, 0.05) if warm else (0.05, 0.1, 0.18)))
        c.set_source(g); c.paint()
        if not warm:
            c.save(); c.rectangle(cx - r, cy + r * 0.25 + 4 * math.sin(t * 2 + seed), 2 * r, r); c.set_source_rgba(0.55, 0.78, 0.95, 0.35); c.fill(); c.restore()
        dirn = 1 if seed % 2 else -1
        cols = [(0.86, 0.87, 0.9), (0.45, 0.55, 0.7), (0.32, 0.38, 0.5), (0.8, 0.74, 0.66), (0.6, 0.48, 0.48), (0.66, 0.74, 0.76)]
        om = (1.5 if not warm else 2.0) * dirn
        for i in range(6):
            a = seed * 1.7 + i * 1.05 + t * om
            rad = r * (0.44 + 0.14 * math.sin(i * 2.1 + seed))
            bx, by = cx + math.cos(a) * rad, cy + math.sin(a) * rad
            garment(c, bx, by, r * 0.5, a + 1.1, cols[(i + seed) % 6], i)
        if not warm:
            for i in range(9):
                a = i * 2.3 + seed
                circle(c, cx + math.cos(a) * r * 0.7 * ((i % 3) / 3 + 0.3), cy + r * 0.2 + math.sin(a * 1.7 + t * 1.3) * r * 0.45, 3 + i % 3); c.set_source_rgba(1, 1, 1, 0.5); c.fill()
    g = cairo.RadialGradient(cx, cy, r * 0.5, cx, cy, r)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0.05, 0.5); c.set_source(g); c.paint()
    c.new_path(); c.arc(cx, cy, r * 0.74, math.pi * 1.1, math.pi * 1.55)
    c.set_source_rgba(1, 1, 1, 0.55); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.restore()
    circle(c, cx, cy, r); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
    if state != "off":
        glow(c, cx, cy, r * 1.6, (1, 0.7, 0.4) if kind == "dry" else (0.6, 0.85, 1), 0.07)


def garment(c, x, y, s, a, col, k=0):
    """Un vêtement qui tourne dans le tambour : corps + deux manches (ou jambes), pas un galet."""
    c.save(); c.translate(x, y); c.rotate(a)
    for sx in (-1, 1):
        piece(c, lambda sx=sx: ell(c, sx * s * 0.62, -s * 0.12 * (1 if k % 2 else -1), s * 0.36, s * 0.17, sx * 0.5), lit(col, 0.92), lw=2.2, shadow=False)
    piece(c, lambda: rrect(c, -s * 0.5, -s * 0.3, s, s * 0.62, s * 0.2), col, lw=2.4, shadow=False)
    c.move_to(-s * 0.3, -s * 0.1); c.line_to(s * 0.28, s * 0.06); c.set_source_rgba(0, 0, 0, 0.2); c.set_line_width(2.4); c.stroke()
    c.restore()


def live_machines(c, t):
    for (cx, cy, r, state, seed, kind) in HUBLOTS:
        hublot_live(c, cx, cy, r, state, seed, t, kind)


# lumière des personnages : liseré froid des néons des deux côtés (plus de violet à gauche / orange à droite), discret
# pour que le haut du bras et l'avant-bras restent de la même valeur (plus d'« anneau au coude »)
PS.RIM.update(l=(0.78, 0.9, 1.0), r=(0.82, 0.92, 1.0), k=0.2)


def lights_k(t):
    """Événement d'ouverture (0-2 s) : les néons sautent (coupure), le local tombe dans le noir —
    il ne reste que les hublots et l'écran du hero — puis tout se rallume d'un coup avec un flash."""
    if t < 0.22:
        return 1.0
    if t < 0.32:
        return 0.15
    if t < 0.4:
        return 0.9
    if t < 1.05:
        return 0.12
    if t < 1.25:
        return 1.35 - 0.35 * (t - 1.05) / 0.2
    return 1.0


def blackout(c, t):
    k = lights_k(t)
    if k >= 0.99:
        return
    c.save(); c.identity_matrix()
    if k < 1:
        c.set_source_rgba(0.0, 0.01, 0.04, 0.78 * (1 - k)); c.paint()
    else:
        c.set_operator(cairo.OPERATOR_ADD); c.set_source_rgba(0.85, 0.93, 1, 0.25 * (k - 1)); c.paint()
    c.restore()
    if k < 1:                                                       # ce qui éclaire encore dans le noir
        c.save(); c.set_operator(cairo.OPERATOR_ADD)
        for (cx, cy, r, state, seed, kind) in HUBLOTS:
            if state != "off":
                glow(c, cx, cy, r * 1.5, (1, 0.62, 0.3) if kind == "dry" else (0.45, 0.7, 1), 0.3 * (1 - k))
        glow(c, 1262, 1520, 150, (0.6, 0.7, 1), 0.45 * (1 - k))    # écran du téléphone du hero
        glow(c, 1310, 1270, 120, (0.6, 0.7, 1), 0.18 * (1 - k))    # qui remonte sur son visage
        c.restore()


def hublot_spill(c, t):
    """Les hublots allumés éclairent un peu le sol devant les machines (ambre pour les séchoirs, bleu pour les lave-linge)."""
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    for (cx, cy, r, state, seed, kind) in HUBLOTS:
        if state == "off" or cy < FLOOR0 - 400:
            continue
        col = (1, 0.66, 0.36) if kind == "dry" else (0.5, 0.75, 1)
        c.save(); c.translate(cx, FLOOR0 + 60); c.scale(1, 0.22); glow(c, 0, 0, r * 2.2, col, 0.16); c.restore()
    c.restore()


def tubes_glow(c, t):
    """Lumière blanche des néons (un tube grésille de temps en temps)."""
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    kk = min(1.0, lights_k(t))
    for i, (cx, cy, w) in enumerate(TUBES):
        k = kk
        if i == 1:
            k = kk * (0.82 + 0.18 * (math.sin(t * 23) > -0.2) * (1 if int(t * 1.1) % 6 else 0.5))
        c.save(); c.translate(cx, cy); c.scale(1, 0.22); glow(c, 0, 0, w * 0.75, (0.85, 0.94, 1), 0.34 * k); c.restore()
        c.move_to(cx - w * 0.4, cy + 18); c.line_to(cx + w * 0.4, cy + 18); c.line_to(cx + w * 0.75, FLOOR0 - 40); c.line_to(cx - w * 0.75, FLOOR0 - 40); c.close_path()
        c.set_source(lg(0, cy, 0, FLOOR0, (0, 0.8, 0.92, 1, 0.03 * k), (1, 0.8, 0.92, 1, 0.0))); c.fill()
        c.save(); c.translate(cx, 1700); c.scale(1, 0.28); glow(c, 0, 0, 480, (0.8, 0.92, 1), 0.2 * k); c.restore()
    c.restore()


def floor_streaks(c, t):
    """Reflet de chaque néon sur le carrelage : une seule traînée verticale douce, juste sous le tube (plus de pile d'ovales)."""
    kk = min(1.0, lights_k(t))
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    for i, (cx, cy, w) in enumerate(TUBES):
        g = lg(0, FLOOR0 + 40, 0, WH, (0, 0.85, 0.95, 1, 0.16 * kk), (0.6, 0.85, 0.95, 1, 0.05 * kk), (1, 0.85, 0.95, 1, 0))
        c.save(); c.translate(cx, 0); c.scale(1.0, 1.0)
        c.move_to(-90, FLOOR0 + 40); c.line_to(90, FLOOR0 + 40); c.line_to(170, WH); c.line_to(-170, WH); c.close_path()
        c.set_source(g); c.fill(); c.restore()
    c.restore()


def street_car(c, t):
    """Une voiture qui passe dans la rue (phares qui balayent la vitrine)."""
    x0, y0, x1, y1 = WIN
    u = ((t + 3.0) % 11.0) / 4.2
    if u > 1:
        return
    c.save(); c.rectangle(x0, y0, x1 - x0, y1 - y0); c.clip()
    x = x1 + 120 - u * (x1 - x0 + 300)
    y = 1288
    c.save(); c.set_operator(cairo.OPERATOR_ADD); c.translate(x - 130, y + 10); c.scale(1, 0.25); glow(c, 0, 0, 330, (1, 0.95, 0.8), 0.5); c.restore()
    piece(c, lambda: (c.move_to(x - 120, y), c.curve_to(x - 118, y - 44, x - 80, y - 56, x - 56, y - 58), c.curve_to(x - 36, y - 86, x + 30, y - 88, x + 56, y - 58),
                      c.curve_to(x + 100, y - 50, x + 124, y - 40, x + 124, y), c.close_path()), (0.06, 0.07, 0.12), lw=3, shadow=False)
    for xx in (x - 70, x + 74):
        piece(c, lambda xx=xx: circle(c, xx, y - 2, 20), (0.03, 0.03, 0.05), lw=2.5, shadow=False)
    c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, x - 120, y - 28, 80, (1, 0.97, 0.85), 0.9); c.restore()
    c.set_source_rgb(0.95, 0.12, 0.14); c.rectangle(x + 116, y - 38, 10, 9); c.fill()
    c.restore()


def dust(c, t):
    r = random.Random(5)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    for i in range(46):
        ph = r.uniform(0, 100); sp = r.uniform(0.04, 0.12)
        x = 100 + r.uniform(0, WW - 200) + 22 * math.sin(ph + t * sp * 3)
        y = 500 + ((ph * 31 + t * sp * 60) % 1500)
        c.set_source_rgba(0.9, 0.96, 1, 0.22); circle(c, x, y, 2.2); c.fill()
    c.restore()


# ------------------------------------------------------------------ accessoires posés au sol
def cart_canvas(c, x, y, s, seed=3):
    """Chariot à linge : cadre métal sur roulettes, grand sac en toile, linge qui déborde."""
    c.save(); c.translate(x, y); c.scale(s, s)
    gshadow(c, 0, 4, 200, 20, 0.55)
    for sx in (-1, 1):
        bar(c, sx * 126, -66, sx * 126, -430, (0.62, 0.65, 0.7), 10)
    bar(c, -126, -430, 126, -430, (0.62, 0.65, 0.7), 10)
    piece(c, lambda: rrect(c, -150, -78, 300, 18, 6), (0.58, 0.6, 0.66), lw=3, shadow=False)
    for sx in (-1, 1):
        piece(c, lambda sx=sx: circle(c, sx * 118, -26, 24), (0.08, 0.08, 0.1), lw=3, shadow=False)
        piece(c, lambda sx=sx: circle(c, sx * 118, -26, 10), (0.6, 0.62, 0.68), lw=2, shadow=False)
    dress_clothes(c, 0, -300, 1.15, seed)

    def sack():
        c.new_sub_path(); c.move_to(-146, -300); c.curve_to(-160, -230, -150, -140, -128, -84); c.line_to(128, -84)
        c.curve_to(150, -140, 160, -230, 146, -300); c.curve_to(60, -286, -60, -286, -146, -300); c.close_path()
    piece(c, sack, lg(-150, 0, 150, 0, (0, 0.5, 0.46, 0.4), (0.5, 0.68, 0.63, 0.54), (1, 0.44, 0.4, 0.34)), lw=3.8, shadow=False)
    c.save(); sack(); c.clip()
    for k in range(-3, 4):
        c.move_to(k * 44, -300); c.line_to(k * 40, -84)
    c.set_source_rgba(0, 0, 0, 0.16); c.set_line_width(3); c.stroke(); c.restore()
    piece(c, lambda: rrect(c, -62, -240, 124, 80, 8), (0.58, 0.53, 0.45), lw=2.8, shadow=False)
    c.move_to(-146, -296); c.curve_to(-60, -282, 60, -282, 146, -296); c.set_source_rgba(1, 1, 1, 0.3); c.set_line_width(4); c.stroke()
    c.restore()


def cart_wire(c, x, y, s, seed=7):
    c.save(); c.translate(x, y); c.scale(s, s)
    gshadow(c, 0, 4, 190, 18, 0.55)
    dress_clothes(c, 0, -262, 1.1, seed)
    piece(c, lambda: rrect(c, -135, -280, 270, 200, 8), (0.55, 0.58, 0.66), lw=3.2, shadow=False)
    c.save(); rrect(c, -135, -280, 270, 200, 8); c.clip()
    c.set_source_rgb(0.22, 0.25, 0.34); c.paint()
    for k in range(-6, 7):
        c.move_to(k * 22, -280); c.line_to(k * 22, -80)
    for k in range(0, 9):
        c.move_to(-135, -280 + k * 25); c.line_to(135, -280 + k * 25)
    c.set_source_rgba(0.85, 0.88, 0.94, 0.85); c.set_line_width(3.5); c.stroke(); c.restore()
    piece(c, lambda: rrect(c, -135, -288, 270, 16, 7), (0.78, 0.8, 0.86), lw=3, shadow=False)
    bar(c, 135, -280, 190, -420, (0.7, 0.72, 0.78), 9)
    bar(c, 190, -420, 150, -430, (0.7, 0.72, 0.78), 9)
    for sx in (-1, 1):
        bar(c, sx * 118, -80, sx * 118, -50, (0.65, 0.67, 0.73), 9)
        piece(c, lambda sx=sx: circle(c, sx * 118, -24, 24), (0.08, 0.08, 0.1), lw=3, shadow=False)
        piece(c, lambda sx=sx: circle(c, sx * 118, -24, 9), (0.6, 0.62, 0.68), lw=2, shadow=False)
    c.restore()


def bag_check(c, x, y, s):
    """Sac de laverie à carreaux bleu et blanc, rebondi, avec anses."""
    c.save(); c.translate(x, y); c.scale(s, s)
    gshadow(c, 0, 6, 150, 16, 0.55)

    def body():
        c.new_sub_path(); c.move_to(-110, 0); c.curve_to(-128, -90, -100, -170, -64, -190); c.curve_to(-20, -206, 30, -206, 66, -190)
        c.curve_to(104, -168, 130, -90, 110, 0); c.close_path()
    for sx in (-1, 1):
        c.move_to(sx * 40, -190); c.curve_to(sx * 36, -290, sx * 4, -300, sx * 2, -282)
        c.set_source_rgb(*INK); c.set_line_width(17); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke_preserve(); c.set_source_rgb(0.12, 0.3, 0.7); c.set_line_width(11); c.stroke()
    piece(c, body, (0.96, 0.96, 0.98), lw=3.8, shadow=False)
    c.save(); body(); c.clip()
    for i in range(-8, 9):
        for j in range(0, 10):
            if (i + j) % 2 == 0:
                c.rectangle(i * 28, -250 + j * 28, 28, 28)
    c.set_source_rgba(0.15, 0.33, 0.72, 0.9); c.fill()
    c.set_source(lg(-120, 0, 120, 0, (0, 0, 0, 0, 0.3), (0.4, 0, 0, 0, 0), (1, 0, 0, 0, 0.35))); c.paint()
    c.restore()
    c.move_to(-60, -190); c.curve_to(-20, -176, 30, -176, 66, -190); c.set_source_rgba(0.05, 0.03, 0.1, 0.8); c.set_line_width(4); c.stroke()
    c.restore()


def duffel(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    gshadow(c, 0, 4, 140, 14, 0.55)
    piece(c, lambda: rrect(c, -110, -118, 220, 118, 40), (0.14, 0.15, 0.19), lw=3.8, shadow=False)
    piece(c, lambda: rrect(c, -110, -118, 220, 40, 30), (0.19, 0.2, 0.26), lw=3, shadow=False)
    piece(c, lambda: rrect(c, -84, -66, 130, 46, 12), (0.18, 0.19, 0.24), lw=2.6, shadow=False)
    c.move_to(-100, -76); c.line_to(100, -76); c.set_source_rgba(0.75, 0.78, 0.85, 0.7); c.set_line_width(3); c.stroke()
    c.move_to(-70, -118); c.curve_to(-60, -162, 60, -162, 70, -118); c.set_source_rgb(*INK); c.set_line_width(14); c.stroke_preserve(); c.set_source_rgb(0.25, 0.26, 0.32); c.set_line_width(8); c.stroke()
    c.restore()


def basket(c, x, y, s, seed=5):
    c.save(); c.translate(x, y); c.scale(s, s)
    gshadow(c, 0, 4, 120, 12, 0.5)
    dress_clothes(c, 0, -104, 0.9, seed)
    piece(c, lambda: (c.move_to(-100, -108), c.line_to(100, -108), c.line_to(82, 0), c.line_to(-82, 0), c.close_path()), (0.95, 0.5, 0.2), lw=3.5, shadow=False)
    for k in range(3):
        piece(c, lambda k=k: rrect(c, -62 + k * 44, -84, 30, 12, 5), (0.6, 0.28, 0.1), lw=2, shadow=False)
    piece(c, lambda: rrect(c, -108, -118, 216, 16, 6), (0.98, 0.58, 0.26), lw=3, shadow=False)
    c.restore()


def caution(c, x, y, s):
    """Chevalet jaune « sol glissant »."""
    c.save(); c.translate(x, y); c.scale(s, s)
    gshadow(c, 0, 4, 100, 10, 0.5)
    piece(c, lambda: (c.move_to(-60, 0), c.line_to(-34, -170), c.line_to(34, -170), c.line_to(60, 0), c.close_path()), (0.98, 0.82, 0.12), lw=3.5, shadow=False)
    piece(c, lambda: (c.move_to(0, -150), c.line_to(-26, -92), c.line_to(26, -92), c.close_path()), (0.98, 0.82, 0.12), lw=3, shadow=False)
    c.move_to(0, -140); c.line_to(0, -112); c.set_source_rgb(*INK); c.set_line_width(7); c.stroke()
    circle(c, 0, -100, 4); c.fill()
    piece(c, lambda: (c.move_to(-50, -48), c.curve_to(-20, -60, 20, -60, 50, -48), c.line_to(54, -20), c.curve_to(20, -32, -20, -32, -54, -20), c.close_path()), (0.9, 0.7, 0.1), lw=2.5, shadow=False)
    c.restore()


BENCH_FLOOR = 168                    # hauteur d'assise : tibia + basket des persos (avant : 226, jambes trop longues)


def bench(c, cx, ys, w, front):
    """Banc de laverie : assise plastique bleue sur tubes métalliques. front=False : dossier + pieds (avant les persos)."""
    if not front:
        gshadow(c, cx, ys + BENCH_FLOOR, w * 0.6, 22, 0.6)
        for sx in (-1, 1):                                          # un seul pied par extrémité, bien à l'écart des jambes des persos
            bx = cx + sx * (w / 2 - 34)
            bar(c, bx, ys + 30, bx, ys + BENCH_FLOOR - 6, (0.74, 0.76, 0.82), 14)
            piece(c, lambda bx=bx: rrect(c, bx - 34, ys + BENCH_FLOOR - 8, 68, 10, 4), (0.15, 0.16, 0.2), lw=2.5, shadow=False)
        piece(c, lambda: rrect(c, cx - w / 2 + 40, ys + 44, w - 80, 14, 5), (0.2, 0.22, 0.28), lw=2.5, shadow=False)    # longeron sous l'assise
        piece(c, lambda: rrect(c, cx - w / 2 + 6, ys - 175, w - 12, 34, 12), (0.17, 0.35, 0.58), lw=3.5, shadow=False)
        piece(c, lambda: rrect(c, cx - w / 2 + 6, ys - 132, w - 12, 34, 12), (0.2, 0.4, 0.65), lw=3.5, shadow=False)
        for sx in (-1, 1):
            bar(c, cx + sx * (w / 2 - 40), ys - 170, cx + sx * (w / 2 - 40), ys - 4, (0.62, 0.65, 0.72), 11)
        piece(c, lambda: rrect(c, cx - w / 2, ys - 6, w, 42, 14), lg(0, ys - 6, 0, ys + 36, (0, 0.28, 0.5, 0.78), (1, 0.14, 0.3, 0.52)), lw=3.8, shadow=False)


# ------------------------------------------------------------------ distribution
def pal(**kw):
    p = dict(role="listen2", x=0, y=0, s=1.0, turn=0.0, seed=1.0, outfit="doudoune", fit=BLACKS[0], pants=BLACKS[1], shoes=ACCENTS["blanc"],
             skin=SKINS["mate"], hair="taper", hc=HAIRCOLS["noir"], hat=None, hatcol="noir", beard=None, stripe=None)
    p.update(kw)
    return p


# v7 : coupe du hero remplacée (l'ancienne est INTERDITE par Noë), tenues variées (2 doudounes, 2 sweats, 2 survêts, 1 coupe-vent),
# trio du banc espacé (coudes qui ne se touchent plus), mains posées sur les genoux.
HERO = pal(role="listener", x=1310, y=1590, s=1.05, seed=2.3, outfit="survet", fit=(0.11, 0.11, 0.12), stripe="blanc", pants=BLACKS[2], shoes=ACCENTS["blanc"],
           skin=SKINS["metisse"], hair="taper", hc=HAIRCOLS["noir"], hat=None, beard="bouc", armrest=True, phone_hand=True, spread=60)
P_LEFT = pal(role="scroll", x=980, y=1590, s=0.98, seed=4.1, outfit="doudoune", fit=BLACKS[1], pants=BLACKS[0], shoes=ACCENTS["orange"], skin=SKINS["ebene"],
             hair="buzz", hat="bonnet", hatcol="noir", beard="rase", spread=54)
P_RIGHT = pal(role="rit", x=1640, y=1590, s=0.99, seed=1.3, outfit="sweat", fit=BLACKS[3], pants=BLACKS[4], shoes=ACCENTS["rouge"], skin=SKINS["claire"],
              hair="taper", hc=HAIRCOLS["chatain"], hat="casquette", hatcol="beige", beard=None, spread=66)
P_TALK = pal(role="talker", x=240, y=1600, s=0.84, seed=3.2, view="profil", facing=1, outfit="sweat", fit=BLACKS[4], pants=BLACKS[2], shoes=ACCENTS["blanc"],
             skin=SKINS["mate"], hair="taper", hat=None, beard="courte")
P_LISTEN = pal(role="vaper", x=548, y=1600, s=0.84, seed=6.6, view="profil", facing=-1, outfit="doudoune", fit=BLACKS[0], pants=BLACKS[3], shoes=ACCENTS["gris"],
               skin=SKINS["foncee"], hair="buzz", hat="bonnet", hatcol="rouge", beard=None)
P_FOLD = pal(role="plie", x=800, y=1710, s=0.9, seed=5.5, outfit="survet", fit=BLACKS[3], pants=BLACKS[1], shoes=ACCENTS["beige"], skin=SKINS["doree"],
             hair="boucles", hat=None, stripe="gris", beard="rase")
P_PHONE = pal(role="appel", x=1950, y=1570, s=0.86, seed=8.4, turn=-0.3, outfit="coupevent", fit=BLACKS[2], pants=BLACKS[4], shoes=ACCENTS["blanc"], skin=SKINS["metisse"],
              hair="bouclettes", hat="casquette", hatcol="vert", beard="courte")

# rôle « plie » : il plie une serviette (mains écartées, serviette suspendue entre les deux)
_pose0 = PS.pose
_FOLD = {}


def _pose(p, t):
    role = p.get("role")
    if role == "plie":
        q = _pose0(dict(p, role="listen2"), t)
        w = 112 - 30 * (0.5 + 0.5 * math.sin(t * 1.3 + p["seed"]))
        hy = -380 + 10 * math.sin(t * 2.2)
        q["arms"] = {-1: ("libre", (-w, hy)), 1: ("libre", (w, hy))}
        q.update(gy=0.7, tilt=0.05, smile=0.3)
        _FOLD["w"], _FOLD["y"] = w, hy
        return q
    if role == "scroll":                                            # il fait défiler son téléphone (on voit le dos de l'appareil)
        q = _pose0(dict(p, role="listen2"), t)
        hy = -392 + 3 * math.sin(t * 5)
        q["arms"] = {-1: ("libre", (-34, hy)), 1: ("libre", (34, hy))}
        q.update(gy=0.9, tilt=0.09, smile=0.25, mouth=0.0)
        _FOLD["py"] = hy
        return q
    if role == "rit":                                               # il rigole par salves, sourire discret entre les salves
        q = _pose0(dict(p, role="laugher"), t)
        burst = max(0.0, math.sin((t + p["seed"]) * 0.75)) ** 2
        q["mouth"] = 0.1 + 0.9 * burst
        q["eyes"] = 0.0 if burst > 0.3 else 1.0
        q["smile"] = 0.75
        sp = p.get("spread", 60)                                    # v7 : les deux mains posées sur SES genoux (plus de bras qui part sur le hero)
        q["arms"] = {sx: ("libre", (sx * (sp + 4), -236 - 4 * burst)) for sx in (-1, 1)}
        q["lean"] = 0.02 * math.sin((t + p["seed"]) * 26) * burst
        return q
    if role == "appel":                                             # v7 : téléphone à l'oreille (avant-bras raccourci), l'autre main visible le long du corps
        q = _pose0(p, t)
        q["arms"] = {-1: ("pend", None), 1: ("tient", (74, -524))}
        return q
    q = _pose0(p, t)
    if role == "listener" and p.get("armrest"):                     # v7 : hero, main droite posée sur son genou (plus sur le genou du voisin)
        q["arms"][1] = ("libre", (p.get("spread", 60) + 4, -236))
    return q


PS.pose = _pose
_draw_hand0 = PS.draw_hand


def _draw_hand(c, x, y, skin, sx=1, r=24):
    """Plieur : serviette tenue par le haut. Scroll : téléphone (dos de l'appareil) tenu à deux mains. Les doigts passent par-dessus."""
    if _FOLD.get("on") == "plie" and sx == -1 and "w" in _FOLD and abs(abs(x) - _FOLD["w"]) < 2:
        w, y0 = _FOLD["w"], _FOLD["y"]
        piece(c, lambda: (c.move_to(-w - 8, y0 - 4), c.line_to(w + 8, y0 - 4), c.line_to(w + 16, y0 + 96), c.curve_to(w * 0.4, y0 + 112, -w * 0.4, y0 + 84, -w - 16, y0 + 100), c.close_path()),
              (0.86, 0.9, 0.95), lw=3.2, shadow=False)
        for k in range(2):
            c.move_to(-w - 10 + 5 * k, y0 + 34 + k * 34); c.curve_to(-w * 0.3, y0 + 42 + k * 34, w * 0.3, y0 + 28 + k * 34, w + 10 - 5 * k, y0 + 36 + k * 34)
            c.set_source_rgba(0.3, 0.45, 0.7, 0.8); c.set_line_width(7); c.stroke()
    if _FOLD.get("on") == "scroll" and sx == -1 and "py" in _FOLD and abs(x + 34) < 2:
        py = _FOLD["py"]
        c.save(); c.translate(0, py - 8)
        piece(c, lambda: rrect(c, -25, -44, 50, 88, 9), (0.1, 0.1, 0.13), lw=3, shadow=False)
        piece(c, lambda: rrect(c, -19, -38, 22, 26, 6), (0.18, 0.18, 0.22), lw=2, shadow=False)
        for (lx, ly) in ((-12, -31), (-12, -19), (-3, -25)):
            circle(c, lx, ly, 3.6); c.set_source_rgb(0.04, 0.04, 0.06); c.fill()
        c.save(); c.set_operator(cairo.OPERATOR_ADD); rrect(c, -26, -45, 52, 90, 10); c.set_source_rgba(0.55, 0.6, 1, 0.5); c.set_line_width(3); c.stroke(); c.restore()
        c.restore()
    _draw_hand0(c, x, y, skin, sx, r)


PS.draw_hand = _draw_hand


def person_any(c, p, t, shade=1.0):
    _FOLD["on"] = p.get("role")
    PS.person(c, p, t, shade)
    _FOLD["on"] = None


def seated_legs(c, p, shade):
    """Jambes assises (copie locale, v7) : cuisse vue en raccourci posée SUR l'assise, genou au bord avant de l'assise,
    tibia vertical jusqu'au sol, basket à plat. Origine = milieu de l'assise (y=0), bord avant de l'assise à y=+36."""
    pants = PS.lit(p["pants"], shade * 1.1, 0.01)
    sp = p.get("spread", 60)
    floor = BENCH_FLOOR / p["s"] + 10                                # le pied est un peu devant le pied du banc : un peu plus bas à l'écran
    for sx in (-1, 1):
        kx = sx * sp
        ank = (kx + sx * 3, floor - 44)
        gshadow(c, ank[0] + sx * 4, floor + 2, 58, 9, 0.6)
        PS.chain(c, [((kx, 28), ank, 58, 52)], PS.lit(pants, 0.9))                 # tibia vertical
        if p.get("stripe"):
            c.move_to(kx + sx * 25, 40); c.line_to(ank[0] + sx * 22, ank[1] - 8)
            c.set_source_rgba(*ACCENTS.get(p["stripe"], (1, 1, 1)), 0.85); c.set_line_width(5); c.stroke()
        PS.chain(c, [((ank[0], ank[1] - 6), (ank[0], ank[1] + 4), 58, 58)], PS.lit(pants, 0.78), 3)
        PS.sneaker(c, ank[0] + sx * 2, ank[1] + 32, sx, p["shoes"])
        PS.chain(c, [((sx * 34, -18), (kx, 16), 70, 64)], pants)                    # cuisse en raccourci, posée sur l'assise
        piece(c, lambda kx=kx: ell(c, kx, 20, 34, 24), PS.lit(pants, 1.12, 0.01), lw=3, shadow=False)   # genou au bord de l'assise
        c.move_to(kx - 24, 34); c.curve_to(kx - 8, 40, kx + 8, 40, kx + 24, 34); c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(3); c.stroke()


def seated_at(c, p, t, cx, ys, shade=1.0):
    c.save(); c.translate(cx, ys); c.scale(p["s"], p["s"])
    _FOLD["on"] = p.get("role")
    seated_legs(c, p, shade)                                         # jambes d'abord : le bas du blouson recouvre le haut des cuisses
    c.save(); c.translate(0, 262)
    PS.person(c, dict(p, x=0, y=0, s=1.0), t, shade, legs=False)
    knee_hands(c, p, t, shade)
    c.restore()
    _FOLD["on"] = None
    c.restore()


def knee_hands(c, p, t, shade):
    """Mains posées sur les genoux : persos.py dessine la bande du bas du blouson PAR-DESSUS l'avant-bras ;
    on redessine ici l'avant-bras et la main au premier plan (même calcul que persos.person)."""
    q = PS.pose(p, t)
    bulk = {"doudoune": 18, "coupevent": 6}.get(p.get("outfit"), 0)
    sw = {"doudoune": (66, 58, 50), "coupevent": (58, 50, 44)}.get(p.get("outfit"), (54, 48, 42))
    c.save(); c.translate(0, -262 + q["bounce"]); c.rotate(q["lean"]); c.translate(0, 262 - q["bounce"] * 0.5)
    for sx in (-1, 1):
        mode, tg = q["arms"][sx]
        if mode != "libre" or tg[1] < -290:
            continue
        sh = (sx * (94 + bulk * 0.8), -440)
        el, hd = PS.ik(sh, tg, 114, 108, side=sx)
        if el[1] < sh[1] + 70:
            el = (sx * (122 + bulk), -362)
        PS.chain(c, [(el, hd, sw[1], sw[2])], PS.lit(p["fit"], shade))
        PS.draw_hand(c, hd[0], hd[1], p["skin"], sx)
    c.restore()


_glow0 = PS.glow


def _glow_soft(c, x, y, r, col, a):
    """Halo du téléphone du hero adouci (blouson qui virait au bleu-violet)."""
    _glow0(c, x, y, r, col, a * (0.45 if col[2] > 0.9 and col[0] < 0.7 else 1.0))


def bench_group(c, t):
    cx, ys, w = 1310, 1590, 1000
    bench(c, cx, ys, w, False)
    for p in (P_LEFT, P_RIGHT, HERO):
        if p is HERO:
            PS.glow = _glow_soft
        seated_at(c, p, t, p["x"], ys, 1.0 if p is HERO else 0.97)
        PS.glow = _glow0


def fx_hero(c, t):
    """Lumière sur le hero : la même lumière blanche froide que les néons (plus de halo violet), pulsée très légèrement sur la basse."""
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, 1310, 1290, 260, (0.85, 0.93, 1), (0.05 + 0.03 * fv(K.BASS, t)) * lights_k(t))
    c.restore()


def world(c, t, blur=0):
    mt = c.get_matrix()
    bg, k = (BG, 1) if blur == 0 else (BG_B1, 3) if blur == 1 else (BG_B2, 7)
    c.save(); c.scale(k, k); c.set_source_surface(bg, 0, 0)
    if k > 1:
        c.get_source().set_filter(cairo.FILTER_BILINEAR)
    c.paint(); c.restore()
    if blur == 0:
        live_machines(c, t)
    else:                                              # hublots animés, floutés comme le reste de l'arrière-plan
        kk = 3 if blur == 1 else 6
        tmp = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // kk + 2, H // kk + 2)
        tc = cairo.Context(tmp); tc.scale(1 / kk, 1 / kk); tc.transform(mt)
        live_machines(tc, t)
        c.save(); c.identity_matrix(); c.scale(kk, kk); c.set_source_surface(tmp, 0, 0); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.paint(); c.restore()
    street_car(c, t)
    tubes_glow(c, t)
    floor_streaks(c, t)
    hublot_spill(c, t)
    dust(c, t)
    items = [
        (1570, lambda: person_any(c, P_PHONE, t, 0.96)),
        (1600, lambda: PS.person(c, P_TALK, t, 0.97)),
        (1601, lambda: PS.person(c, P_LISTEN, t, 0.97)),
        (1710, lambda: person_any(c, P_FOLD, t, 1.0)),
        (1900, lambda: caution(c, 690, 1900, 0.8)),
        (1780, lambda: bench_group(c, t)),
        (1905, lambda: bag_check(c, 835, 1905, 0.62)),
        (1960, lambda: basket(c, 1150, 1960, 0.8)),
        (1935, lambda: duffel(c, 1800, 1935, 0.7)),
        (2030, lambda: cart_wire(c, 1920, 2030, 0.86)),
        (1990, lambda: cart_canvas(c, 420, 2010, 0.8)),
    ]
    for _, f in sorted(items, key=lambda a: a[0]):
        f()
    fx_hero(c, t)
    blackout(c, t)


# ------------------------------------------------------------------ plans
# nom : (centre x, centre y, zoom début, zoom fin, flou de l'arrière-plan, panoramique)
CAM = {
    "W": (1445, 1140, 0.95, 1.02, 0, 50),
    "M": (1310, 1425, 1.55, 1.68, 1, 30),
    "L": (535, 1340, 1.34, 1.42, 1, 30),
    "C": (1310, 1260, 3.0, 3.25, 2, 10),
    "R": (1400, 1428, 1.55, 1.65, 1, 25),
    "F": (2030, 1150, 2.0, 2.1, 2, 30),
}
SHOTS = {k: S.zoom_shot((lambda c, t, b=v[4]: world(c, t, b)), v[0], v[1], v[2], v[3], v[5]) for k, v in CAM.items()}
PATTERN = ["W", "M", "L", "C", "R", "F", "W", "C", "L", "M", "R", "C"]
DURB = {"W": 12, "M": 10, "L": 8, "C": 10, "R": 8, "F": 6}
TINT = (0.7, 0.85, 1.0)


# instants choisis pour la planche : hero yeux fermés (12,4-14,6 s), pote qui rit dans le plan R (8,9 s)
TIMES = {"W": 13.0, "M": 13.4, "L": 13.1, "C": 13.9, "R": 8.9, "F": 13.5}


def planche(path, t0=13.0):
    """Planche de validation : une image par plan W/M/L/C/R/F, en grille 3 x 2 (images complètes enregistrées à côté)."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    names = ["W", "M", "L", "C", "R", "F"]
    sc = 0.5
    sheet = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W * sc * 3) + 40, int(H * sc * 2) + 60)
    sc_ = cairo.Context(sheet); sc_.set_source_rgb(0.02, 0.02, 0.03); sc_.paint()
    base = os.path.splitext(path)[0]
    for i, n in enumerate(names):
        t = TIMES.get(n, t0)
        c = cairo.Context(surf)
        c.set_source_rgb(0.04, 0.035, 0.07); c.paint()
        c.save(); SHOTS[n](c, t, 0.5); c.restore()
        c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, W * 0.5, H * 0.55, 700, TINT, 0.03 + 0.07 * fv(K.BASS, t)); c.restore()
        caption(c, t)
        g = cairo.RadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1150)
        g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.55); c.set_source(g); c.paint()
        surf.flush(); surf.write_to_png(f"{base}_{n}.png")
        sc_.save(); sc_.translate(10 + (i % 3) * (W * sc + 10), 10 + (i // 3) * (H * sc + 20)); sc_.scale(sc, sc)
        sc_.set_source_surface(surf, 0, 0); sc_.paint(); sc_.restore()
        sc_.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); sc_.set_font_size(26); sc_.set_source_rgb(1, 1, 0.3)
        sc_.move_to(24 + (i % 3) * (W * sc + 10), 40 + (i // 3) * (H * sc + 20)); sc_.show_text(n)
    sheet.write_to_png(path)
    for (n, t) in (("W", 0.7), ("W", 1.1)):                           # ouverture : la coupure des néons puis le rallumage
        c = cairo.Context(surf); c.set_source_rgb(0.04, 0.035, 0.07); c.paint()
        c.save(); SHOTS[n](c, t, 0.0); c.restore()
        caption(c, t)
        surf.flush(); surf.write_to_png(f"{base}_ouverture_{str(t).replace('.', 's')}.png")


if __name__ == "__main__":
    if "--planche" in sys.argv:
        a = sys.argv.index("--planche")
        planche(sys.argv[a + 1], float(sys.argv[a + 2]) if len(sys.argv) > a + 2 and not sys.argv[a + 2].startswith("-") else 7.7)
    else:
        S.run("laverie", SHOTS, PATTERN, DURB, TINT)
