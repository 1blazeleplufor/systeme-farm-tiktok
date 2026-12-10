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
import mains as MN                 # 9 déc. (Noë : mains tordues, tél / clopes mal tenus) : bibliothèque commune des mains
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


def contact(c, x, y, rx, a=0.75):
    """v11 : ombre de contact serrée et sombre juste sous la base d'un objet (en plus de l'ombre douce) : l'objet est POSÉ."""
    c.save(); c.translate(x, y); c.scale(1, 0.12); glow(c, 0, 0, rx, (0, 0, 0.02), a); c.restore()
    c.save(); c.translate(x, y + 2); c.scale(1, 0.05); glow(c, 0, 0, rx * 0.8, (0, 0, 0), a); c.restore()


def lit_group(c, draw, ytop, ybot, side=None):
    """v8 : éclairage de nuit sur un perso. Les néons tombent du plafond : haut du corps (tête, épaules) un peu plus clair et froid,
    jambes qui s'assombrissent vers le sol. Le dégradé ne touche que le perso (ATOP sur son propre calque)."""
    c.push_group()
    draw()
    c.save(); c.set_operator(cairo.OPERATOR_ATOP)
    h = max(1.0, ybot - ytop)
    c.set_source(lg(0, ytop, 0, ybot, (0, 0.86, 0.94, 1, 0.09), (0.28, 0.86, 0.94, 1, 0.0), (0.58, 0.01, 0.02, 0.07, 0.0), (1, 0.01, 0.02, 0.07, 0.45)))
    c.paint()
    if side:                                                        # reflet bleuté de la vitrine sur le côté du perso tourné vers elle
        x0, x1 = side
        c.set_source(lg(x0, 0, x1, 0, (0, 0.45, 0.6, 1, 0.0), (1, 0.45, 0.6, 1, 0.16))); c.paint()
    c.restore()
    c.pop_group_to_source(); c.paint()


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
        fs = 15 if w >= 220 else 12.5                                # v18 : tableau plus étroit, texte un peu plus petit
        txt(c, a, x + 16, yy, fs, (0.96, 0.97, 1), align="l")
        txt(c, b, x + w - 16, yy, fs, (1, 0.88, 0.35), align="r")
        c.move_to(x + 20, yy + 10); c.line_to(x + w - 20, yy + 10); c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(2); c.stroke()


def neon_sign(c, x, y):
    c.save(); c.select_font_face(FONT_B, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(88)
    half = c.text_extents("LAVERIE").x_advance / 2; c.restore()
    for xx in (x - half * 0.72, x + half * 0.72):                  # v8 : fils accrochés dans le haut des lettres (plus de fils dans le vide)
        pass
    # v14 (Nora) : les tubes sont montés sur une plaque transparente fumée vissée au mur (4 vis aux coins) : rien ne flotte
    px0, px1, py0, py1 = x - half - 34, x + half + 34, y - 84, y + 82
    c.save(); c.translate(6, 8); rrect(c, px0, py0, px1 - px0, py1 - py0, 12); c.set_source_rgba(0, 0, 0.02, 0.28); c.fill(); c.restore()   # ombre sur le mur
    rrect(c, px0, py0, px1 - px0, py1 - py0, 12); c.set_source_rgba(0.1, 0.06, 0.12, 0.55); c.fill_preserve()
    c.set_source_rgba(0.75, 0.8, 0.9, 0.5); c.set_line_width(2.5); c.stroke()
    for (vx, vy) in ((px0 + 16, py0 + 16), (px1 - 16, py0 + 16), (px0 + 16, py1 - 16), (px1 - 16, py1 - 16)):
        circle(c, vx, vy, 5); c.set_source_rgb(0.7, 0.72, 0.78); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(1.5); c.stroke()
    for text, size, yy in (("LAVERIE", 88, y), ("24h/24", 50, y + 62)):
        c.save(); c.select_font_face(FONT_B, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
        e = c.text_extents(text)
        c.new_path(); c.move_to(x - e.x_advance / 2, yy); c.text_path(text)
        path = c.copy_path()
        for lw, a in ((40, 0.06), (24, 0.12), (13, 0.25), (8, 0.5)):        # v12 (Jade) : vrai néon rose, épais et lumineux
            c.new_path(); c.append_path(path); c.set_source_rgba(1, 0.3, 0.68, a); c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
        c.new_path(); c.append_path(path); c.set_source_rgba(1, 0.55, 0.82, 0.55); c.fill()
        c.new_path(); c.append_path(path); c.set_source_rgb(1, 0.9, 0.96); c.set_line_width(4.2); c.stroke()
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
    # v17 (Jade : haut du plan F vide) : coffre du rideau métallique au-dessus de la vitrine, rideau à demi descendu, néon de vitrine
    piece(c, lambda: rrect(c, x0 - 30, 520, x1 - x0 + 60, 120, 8), lg(0, 520, 0, 640, (0, 0.5, 0.53, 0.6), (1, 0.34, 0.36, 0.43)), lw=3.5, shadow=True)
    for yy in range(536, 640, 18):
        c.move_to(x0 - 18, yy); c.line_to(x1 + 18, yy); c.set_source_rgba(0.12, 0.13, 0.2, 0.45); c.set_line_width(3); c.stroke()
    for (bx, by) in ((x0 - 14, 532), (x1 + 2, 532), (x0 - 14, 614), (x1 + 2, 614)):
        circle(c, bx + 6, by + 6, 5); c.set_source_rgb(0.7, 0.72, 0.78); c.fill()
    piece(c, lambda: rrect(c, x0 - 22, 640, x1 - x0 + 44, 60, 4), (0.36, 0.38, 0.45), lw=3, shadow=False)              # glissière + pied du rideau
    piece(c, lambda: rrect(c, x0 + 170, 470, 18, 50, 4), (0.5, 0.52, 0.6), lw=2.5, shadow=False)                           # boîtier moteur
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
    piece(c, lambda: rrect(c, x0 + 262, y0 + 450, 12, 150, 6), (0.85, 0.86, 0.9), lw=3, shadow=False)                  # barre de la porte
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
    machine(c, xs[3], FLOOR0, 250, 345, "wash", 6, "wash")      # v17 (Jade) : la machine qui s'emballe (mousse), porte fermée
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
    pricing(c, 1546, 512, 186, 222)                                 # v18 : un peu plus étroit (hors champ en F, plus coupé au bord)                                 # v16 : remonté (bas à 734) : entier en W, hors champ en R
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
        if seed == RUN_SEED:                                        # v17 : tambour affolé (3x plus vite, secoué)
            cx += 3 * math.sin(t * 41); cy += 2 * math.sin(t * 37 + 1)
        cols = [(0.86, 0.87, 0.9), (0.45, 0.55, 0.7), (0.32, 0.38, 0.5), (0.8, 0.74, 0.66), (0.6, 0.48, 0.48), (0.66, 0.74, 0.76)]
        om = (1.5 if not warm else 2.0) * dirn * (3.2 if seed == RUN_SEED else 1)
        for i in range(6):
            a = seed * 1.7 + i * 1.05 + t * om
            rad = r * (0.44 + 0.14 * math.sin(i * 2.1 + seed))
            bx, by = cx + math.cos(a) * rad, cy + math.sin(a) * rad
            garment(c, bx, by, r * 0.5, a + 1.1, cols[(i + seed) % 6], i)
        if not warm:
            for i in range(9):
                a = i * 2.3 + seed
                circle(c, cx + math.cos(a) * r * 0.7 * ((i % 3) / 3 + 0.3), cy + r * 0.2 + math.sin(a * 1.7 + t * 1.3) * r * 0.45, 3 + i % 3); c.set_source_rgba(1, 1, 1, 0.5); c.fill()
    if seed == RUN_SEED and state != "off":                         # v17 : la mousse remplit le hublot par le bas
        lvl = cy + r * (0.35 - 0.75 * foam_k(t))
        rr_ = random.Random(5)
        foam_blobs(c, [(cx + rr_.uniform(-1, 1) * r, lvl + rr_.uniform(-0.12, 0.5) * r + 4 * math.sin(t * 9 + i), r * rr_.uniform(0.18, 0.32)) for i in range(16)]
                   + [(cx, cy + r, r * 1.0)], lw=0)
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
    runaway(c, t)


# ------------------------------------------------------------------ v17 (Jade : « un événement clair dès le premier plan ») :
# la machine derrière le pote qui scrolle s'emballe. Elle tremble, son afficheur clignote, la mousse sort du bac à lessive et
# du hublot, coule au sol jusqu'au panneau « sol glissant » (qui a enfin une raison d'être), et des bulles traversent le local,
# devant le visage du héros dès la première seconde (dans le noir, on voit des bulles passer : d'où ça vient ?). Fil rouge des plans.
RUN_SEED = 6
RUN_X, RUN_W, RUN_TOP = 820, 250, FLOOR0 - 345           # machine xs[3]
FOAM_W, FOAM_SH, FOAM_INK = (0.93, 0.94, 0.99), (0.7, 0.74, 0.88), (0.16, 0.17, 0.25)


def foam_k(t):
    """Quantité de mousse : déjà là à 0 s (l'événement est en cours), elle monte pendant tout le clip."""
    return min(1.0, 0.5 + t / 24)


def foam_blobs(c, blobs, lw=3.0, col=FOAM_W, sh=FOAM_SH):
    """Un amas de mousse : union de cercles, contour encre seulement à l'extérieur, ombre douce en bas de chaque bulle."""
    if lw:
        for (x, y, r) in blobs:
            circle(c, x, y, r + lw / 2)
        c.set_source_rgb(*FOAM_INK); c.fill()
    for (x, y, r) in blobs:
        circle(c, x, y, r)
    c.set_source_rgb(*sh); c.fill()
    for (x, y, r) in blobs:
        circle(c, x - r * 0.12, y - r * 0.16, r * 0.84)
    c.set_source_rgb(*col); c.fill()
    for (x, y, r) in blobs[::3]:
        circle(c, x - r * 0.38, y - r * 0.4, r * 0.16); c.set_source_rgba(1, 1, 1, 0.9); c.fill()


def _foam_heap(cx, cy, w, h, n, seed, t, wob=1.0):
    r = random.Random(seed)
    out = []
    for i in range(n):
        u = r.uniform(-1, 1)
        x = cx + u * w
        y = cy - r.uniform(0, 1) * h * (1 - 0.55 * u * u) + wob * 2.5 * math.sin(t * 2.2 + i)
        out.append((x, y, r.uniform(0.32, 0.62) * h * (1 - 0.35 * abs(u)) + 6))
    return out


def soap_trail(c, t):
    """Eau savonneuse au sol : du pied de la machine folle jusqu'au panneau « sol glissant » (690, 1900), avec des îlots de mousse."""
    k = foam_k(t)
    c.save(); c.rectangle(0, FLOOR0, WW, WH - FLOOR0); c.clip()
    pts = [(950, 1462), (905, 1560), (820, 1680), (745, 1790), (700, 1880), (660, 1935)]
    c.new_path()
    for i, (x, y) in enumerate(pts):
        w = 40 + 26 * i
        c.save(); c.translate(x, y); c.scale(1, 0.32); c.new_sub_path(); c.arc(0, 0, w, 0, 2 * math.pi); c.restore()
    c.save(); c.translate(680, 1915); c.scale(1, 0.28); c.new_sub_path(); c.arc(0, 0, 230 * (0.75 + 0.25 * k), 0, 2 * math.pi); c.restore()   # flaque du panneau
    for i, (x, y) in enumerate(((990, 1500), (1040, 1590), (1110, 1680), (1190, 1750), (1270, 1790))):   # v18 : 2e bras vers les pieds du banc
        w = 46 + 22 * i
        c.save(); c.translate(x, y); c.scale(1, 0.32); c.new_sub_path(); c.arc(0, 0, w, 0, 2 * math.pi); c.restore()
    c.save(); c.translate(1230, 1800); c.scale(1, 0.26); c.new_sub_path(); c.arc(0, 0, 300 * (0.7 + 0.3 * k), 0, 2 * math.pi); c.restore()
    c.set_source_rgba(0.45, 0.6, 0.85, 0.4); c.fill_preserve()
    c.set_source_rgba(0.75, 0.85, 1, 0.22); c.set_line_width(3); c.stroke()
    c.save(); c.set_operator(cairo.OPERATOR_ADD)                                                   # reflet du néon dans la flaque
    c.save(); c.translate(690, 1915); c.scale(1, 0.1); glow(c, 0, 0, 200, (0.8, 0.9, 1), 0.3 * min(1.0, lights_k(t))); c.restore()
    c.restore()
    r = random.Random(21)
    for i in range(14):                                                                            # îlots de mousse qui flottent
        j = r.uniform(0, len(pts) - 1.001); a = int(j); f = j - a
        x = pts[a][0] + (pts[a + 1][0] - pts[a][0]) * f + r.uniform(-30, 30)
        y = pts[a][1] + (pts[a + 1][1] - pts[a][1]) * f + r.uniform(-8, 8)
        foam_blobs(c, [(x + dx, y + dy, rr) for (dx, dy, rr) in ((0, 0, 9 + i % 4), (12, 3, 6), (-10, 4, 5))], lw=2)
    for (x, y, sz) in ((1060, 1610, 1), (1150, 1700, 1.3), (1100, 1800, 1.6), (1345, 1812, 1.4), (1430, 1775, 1.2), (1190, 1850, 1.8), (1290, 1880, 1.1)):
        foam_blobs(c, [(x, y, 12 * sz), (x + 15 * sz, y + 3, 8 * sz), (x - 13 * sz, y + 4, 7 * sz)], lw=2)      # v18 : îlots autour des baskets
    c.save(); c.set_line_width(3)                                                                  # ronds dans l'eau autour des baskets du héros
    for (x, y) in ((1255, 1768), (1372, 1768)):
        for j in range(3):
            rr = 40 + 26 * j + 18 * ((t * 0.8 + j * 0.33) % 1)
            c.save(); c.translate(x, y); c.scale(1, 0.3); c.new_sub_path(); c.arc(0, 0, rr, 0, 2 * math.pi); c.restore()
            c.set_source_rgba(0.8, 0.9, 1, 0.35 * (1 - j / 3)); c.stroke()
    c.restore()
    for (x, y) in ((560, 1930), (612, 1958), (790, 1930), (745, 1962)):                            # mousse au pied du panneau
        foam_blobs(c, [(x, y, 13), (x + 16, y + 3, 9), (x - 14, y + 4, 8)], lw=2)
    c.restore()


def runaway(c, t):
    k = foam_k(t)
    x0, x1, top = RUN_X, RUN_X + RUN_W, RUN_TOP
    # traits de vibration de part et d'autre (elle tremble), qui sautent d'une image à l'autre
    ph = int(t * 12) % 2
    c.save(); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for side, xx in ((-1, x0 - 14), (1, x1 + 14)):
        for j, yy in enumerate((top + 70, top + 160, top + 250)):
            off = side * (8 + 6 * ((j + ph) % 2))
            a0 = 0.0 if side > 0 else math.pi
            c.new_path(); c.arc(xx + off - side * 40, yy, 40, a0 - 0.5, a0 + 0.5)
            c.set_source_rgb(*FOAM_INK); c.set_line_width(9); c.stroke_preserve()
            c.set_source_rgb(0.98, 0.86, 0.3); c.set_line_width(4.5); c.stroke()
    c.restore()
    # afficheur qui clignote rouge vif + voyant
    blink = (int(t * 5) % 2 == 0)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, x0 + 56, top + 34, 70, (1, 0.15, 0.1), 0.5 if blink else 0.12)
    c.restore()
    c.rectangle(x0 + 24, top + 21, 64, 26); c.set_source_rgba(1, 0.2, 0.15, 0.55 if blink else 0.1); c.fill()
    # v18 (Nora : « la mousse flotte en l'air ») : tout part de la machine. Le bac à lessive (rectangle blanc en haut à droite)
    # crache la mousse : un tas posé SUR le dessus de la machine (base au ras du capot), une coulée du bac jusqu'au hublot,
    # le hublot déborde par le joint et une langue de mousse descend de la porte jusqu'au tas au sol.
    bx, by = x0 + RUN_W - 93, top + 30                                             # bac à lessive
    cxh, cyh, rh = x0 + RUN_W / 2, top + 210, 90                                   # hublot
    rr_ = random.Random(3)
    heap = []
    for i in range(40):                                                            # tas sur le capot : base y = top, plus haut au-dessus du bac
        u = rr_.uniform(-1, 1)
        x = bx - 5 + u * (70 + 15 * k)                                             # v19 : tas ramassé au-dessus du bac (moins « nuage »)
        hgt = (50 * k + 10) * (1 - 0.7 * abs(u)) * rr_.uniform(0.3, 1.0)
        heap.append((x, top + 4 - hgt + 1.5 * math.sin(t * 2 + i), 10 + 0.45 * (58 * k + 10) * (1 - 0.6 * abs(u)) * rr_.uniform(0.5, 1)))
    foam_blobs(c, heap + [(bx + 19 + dx, by + dy, rr) for (dx, dy, rr) in ((-8, -6, 22), (6, 4, 18), (-14, 10, 16))])   # le bac lui-même déborde
    reach = 1090 + 170 * k                                                         # le tas glisse du capot vers le comptoir (à droite)
    foam_blobs(c, [(x1 - 20 + (reach - x1 + 20) * (i / 26) + rr_.uniform(-6, 6), top + 6 + (1146 - top - 6) * min(1, i / 6) - rr_.uniform(0, 22) * (1 - 0.6 * i / 26)
                    + 1.5 * math.sin(t * 2 + i), rr_.uniform(10, 19) * (1 - 0.4 * i / 26)) for i in range(27)])
    foam_blobs(c, [(bx + 14 + 7 * math.sin(i * 1.9 + t), by + 18 + i * (cyh - rh - by - 18) / 5, 15 - i * 0.8) for i in range(6)])   # coulée du bac au hublot
    # v19 (Nora : « encore posée ») : le tiroir du bac est entrouvert et dégorge ; des coulures descendent sur la façade
    piece(c, lambda: rrect(c, bx - 8, by - 4, 64, 22, 4), (0.86, 0.88, 0.92), lw=3, shadow=True)
    foam_blobs(c, [(bx + 4 + 9 * j, by + 2 - 6 * math.sin(j * 1.7 + t * 2), 13 + 3 * (j % 2)) for j in range(6)])
    for (dx_, ln) in ((-2, 46), (40, 62), (54, 30)):
        foam_blobs(c, [(bx + dx_ + 2 * math.sin(t * 3 + i + dx_), by + 20 + i * ln / 4, 9 - i * 1.2) for i in range(5)], lw=2.4)
    # v19 : cascade bien lisible dans le jour entre la machine et le comptoir, du capot jusqu'au sol, élargie en bas
    cx_c = x1 + 10
    foam_blobs(c, [(cx_c + 8 * math.sin(i * 1.7 + t * 1.8) - 4, top + 8 + i * (FLOOR0 - top - 8) / 13, 15 + 1.1 * i + 3 * math.sin(i * 2.3)) for i in range(14)])
    foam_blobs(c, _foam_heap(cx_c + 20, FLOOR0 + 14, 70 + 20 * k, 40 * k + 18, 20, 13, t, 0.6))
    ring = [(cxh + (rh + 8) * math.cos(a_), cyh + (rh + 8) * math.sin(a_), 13 + 3 * math.sin(a_ * 3 + t * 3)) for a_ in [i * 0.42 for i in range(15)]]
    foam_blobs(c, ring)                                                            # le joint de la porte déborde tout autour
    foam_blobs(c, [(cxh + 10 + i * 13 + 10 * math.sin(i * 1.3 + t * 1.5), cyh + rh + 6 + i * (FLOOR0 + 10 - cyh - rh - 6) / 5, 20 + 4 * i) for i in range(6)])   # langue de mousse vers le sol (v19 : plus épaisse, vers la droite)
    foam_blobs(c, _foam_heap(x0 + RUN_W / 2 - 10, FLOOR0 + 18, 140 + 30 * k, 44 * k + 16, 34, 9, t, 0.6))


def bubbles(c, t, k=1.0, xmin=-1e9, xmax=1e9):
    """Bulles de savon qui partent de la machine folle et traversent le local vers la droite en dérivant (devant les persos)."""
    if _SHOT.get("n") == "C":                                                  # v20 (Jade : « posées au hasard ») : en C, un seul filet
        bubble_train(c, t, k)                                                   # régulier qui vient de la machine (à gauche) et passe derrière la tête
        return
    r = random.Random(77)
    for i in range(16):                                                         # v19 (Jade : « un filtre ») : 34 -> 16 bulles
        life = r.uniform(7, 11); off = r.uniform(0, life)
        y0 = r.uniform(980, 1420); vx = r.uniform(70, 120); vy = r.uniform(-10, 14); rad = r.uniform(9, 26)
        a = (t + off) % life
        x = 1000 + vx * a + 18 * math.sin(a * 1.3 + i)
        y = y0 + vy * a + 22 * math.sin(a * 0.9 + i * 2)
        if not (xmin < x < xmax):
            continue
        fade = min(1.0, a / 0.6, (life - a) / 0.8) * _face_clear(x, y, rad)
        bubble(c, x, y, rad, k * fade, i)
    for (x, y, rad) in ((1150, 1120, 22), (1440, 1010, 15), (1210, 1395, 12)):    # v17 : bulles posées sur le trajet du gros plan d'ouverture
        xx = x + 60 * t + 10 * math.sin(t * 1.7 + x)
        yy = y - 18 * t + 10 * math.sin(t * 1.1 + y)
        if t < 6 and xmin < xx < xmax:
            bubble(c, xx, yy, rad, k * min(1.0, (6 - t) / 1.0), int(x))


_SHOT = {"n": None}


def bubble_train(c, t, k):
    """v20 : 5 bulles espacées régulièrement, de la plus grosse à la plus petite, qui montent en arc depuis la mousse de gauche."""
    for j in range(5):
        u = ((t * 0.11 + j * 0.2) % 1.0)
        x = 1120 + 260 * u
        y = 1150 - 150 * u - 60 * math.sin(u * math.pi)
        rad = 15 - 1.5 * j + 2 * math.sin(t * 2 + j)
        fade = min(1.0, u / 0.15, (1 - u) / 0.2) * _face_clear(x, y, rad)
        bubble(c, x, y, rad, k * fade, j)


FACES = ((1309, 1250, 120), (891, 1275, 95), (1681, 1275, 95))      # v19 : visages (héros, potes du banc) : les bulles éclatent avant


def _face_clear(x, y, rad):
    k = 1.0
    for (fx, fy, fr) in FACES:
        d = math.hypot(x - fx, y - fy) - rad
        k = min(k, max(0.0, min(1.0, (d - fr) / 40)))
    return k


def bubble(c, x, y, rad, a, seed):
    if a <= 0.01:
        return
    circle(c, x, y, rad); c.set_source_rgba(0.75, 0.85, 1, 0.1 * a); c.fill()
    g = cairo.LinearGradient(x - rad, y - rad, x + rad, y + rad)                 # irisé : rose (enseigne) -> bleu (vitrine)
    g.add_color_stop_rgba(0, 1, 0.55, 0.85, 0.85 * a); g.add_color_stop_rgba(0.5, 0.85, 0.95, 1, 0.55 * a); g.add_color_stop_rgba(1, 0.45, 0.75, 1, 0.85 * a)
    circle(c, x, y, rad); c.set_source(g); c.set_line_width(max(2.0, rad * 0.14)); c.stroke()
    c.new_path(); c.arc(x, y, rad * 0.66, math.pi * 1.1, math.pi * 1.45); c.set_source_rgba(1, 1, 1, 0.9 * a); c.set_line_width(max(1.8, rad * 0.13))
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()


# lumière des personnages : liseré froid des néons des deux côtés (plus de violet à gauche / orange à droite), discret
# pour que le haut du bras et l'avant-bras restent de la même valeur (plus d'« anneau au coude »)
PS.RIM.update(l=(0.78, 0.9, 1.0), r=(0.82, 0.92, 1.0), k=0.2)


def lights_k(t):
    """Événement d'ouverture (0-2 s) : les néons sautent (coupure), le local tombe dans le noir —
    il ne reste que les hublots et l'écran du hero — puis tout se rallume d'un coup avec un flash."""
    if t < 0.5:                                                     # v10 : on ouvre sur le visage du hero BIEN éclairé, le néon grésille
        return 1.0 - 0.12 * (math.sin(t * 60) > 0.6) * (t > 0.3)
    if t < 0.58:
        return 0.15
    if t < 0.66:
        return 0.95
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
    if k < 1:                                                       # v9 : vrai noir ; v11 : moins noir sur le visage du hero (éclairé par
        c.restore(); c.save()                                       # son écran) pour qu'il reste lisible, sans aplat bleu par-dessus
        g = cairo.RadialGradient(1300, 1290, 70, 1300, 1290, 230)
        g.add_color_stop_rgba(0, 0.0, 0.01, 0.04, 0.6 * (1 - k)); g.add_color_stop_rgba(1, 0.0, 0.01, 0.04, 0.93 * (1 - k))
        c.set_source(g); c.paint()
    else:
        c.set_operator(cairo.OPERATOR_ADD); c.set_source_rgba(0.85, 0.93, 1, 0.25 * (k - 1)); c.paint()
    c.restore()
    if k < 1:                                                       # ce qui éclaire encore dans le noir
        c.save(); c.set_operator(cairo.OPERATOR_ADD)
        for (cx, cy, r, state, seed, kind) in HUBLOTS:
            if state != "off":
                glow(c, cx, cy, r * 1.5, (1, 0.62, 0.3) if kind == "dry" else (0.45, 0.7, 1), 0.3 * (1 - k))
        glow(c, 1262, 1490, 130, (0.6, 0.7, 1), 0.4 * (1 - k))     # écran du téléphone du hero
        c.save(); c.translate(1300, 1352); c.scale(1, 0.55)         # v11 : sa lumière ne monte que sur le bas du visage (menton, bouche)
        glow(c, 0, 0, 95, (0.62, 0.72, 1), 0.3 * (1 - k)); c.restore()
        phone_glows(c, t, 1.4 * (1 - k))                            # v8 : le pote qui scrolle aussi (un peu plus faible que le hero)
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
        # v8 : plus de cône de lumière dur sous le tube ; juste une flaque de lumière douce au sol, sous le tube
        c.save(); c.translate(cx, FLOOR0 + 170); c.scale(1, 0.3); glow(c, 0, 0, 520, (0.8, 0.92, 1), 0.12 * k); c.restore()
    c.restore()


def floor_streaks(c, t):
    """v8 : reflets sur le carrelage, tous flous (aucun bord net) et tous justifiés par une source :
    - sous chaque néon : une tache allongée qui part du pied du mur, alignée sous le tube ;
    - devant la vitrine : une tache bleutée qui part du bas de la vitrine vers l'avant."""
    kk = min(1.0, lights_k(t))
    c.save(); c.rectangle(0, FLOOR0, WW, WH - FLOOR0); c.clip(); c.set_operator(cairo.OPERATOR_ADD)
    for (cx, cy, w) in TUBES:
        c.save(); c.translate(cx, FLOOR0 + 60); c.scale(0.42, 1.0); glow(c, 0, 0, 380, (0.85, 0.95, 1), 0.13 * kk); c.restore()
    x0, y0, x1, y1 = WIN
    c.save(); c.translate((x0 + x1) / 2, FLOOR0 + 40); c.scale(1.0, 0.55); glow(c, 0, 0, 300, (0.45, 0.6, 1), 0.16); c.restore()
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


def outside_smoker(c, t):
    """v8 : le fumeur est DEHORS, sur le trottoir, sous le lampadaire, vu à travers la vitrine (plus de clope dans la laverie)."""
    x0, y0, x1, y1 = WIN
    c.save(); c.rectangle(x0, y0, x1 - 6 - x0, 1345 - y0); c.clip()      # v14 : coupé au bord intérieur du cadre (il est derrière)
    c.push_group()
    gshadow(c, P_SMOKE["x"], P_SMOKE["y"], 70, 10, 0.5)
    c.push_group()
    _FOLD["on"] = "clope"; person(c, P_SMOKE, t, 0.9); _FOLD["on"] = None
    sil = c.pop_group()
    c.set_source(sil); c.paint()
    # v11 : TOUT NOIR. Plus de voile orange qui reteintait la doudoune et le pantalon en brun : juste le voile bleuté de la nuit,
    # puis un liseré chaud fin uniquement sur le bord tourné vers la braise / le lampadaire (à sa droite).
    c.set_operator(cairo.OPERATOR_ATOP)
    c.set_source_rgba(0.01, 0.012, 0.03, 0.3); c.paint()
    c.set_operator(cairo.OPERATOR_OVER)
    q0 = PS.pose(P_SMOKE, t); s0 = P_SMOKE["s"]; h0 = q0["arms"][1][1]
    bx = P_SMOKE["x"] + (h0[0] + 40) * s0; by = P_SMOKE["y"] + (h0[1] - 12) * s0
    c.push_group()
    g = cairo.RadialGradient(bx, by, 4, bx, by, 70)                       # v15 (Nora) : chaud seulement autour de la braise (main, bas du visage),
    g.add_color_stop_rgba(0, 1, 0.55, 0.22, 0.8); g.add_color_stop_rgba(0.5, 1, 0.5, 0.2, 0.25); g.add_color_stop_rgba(1, 1, 0.5, 0.2, 0.0)   # plus de bande orange sur le bord droit
    c.set_source(g); c.mask(sil)
    c.save(); c.translate(-3, 0); c.set_operator(cairo.OPERATOR_DEST_OUT); c.set_source_rgba(0, 0, 0, 1); c.mask(sil); c.restore()
    c.pop_group_to_source(); c.paint_with_alpha(0.6)
    for (dx_, col_, a_) in ((3, (0.62, 0.72, 0.95), 0.5), (-3, (1, 0.5, 0.78), 0.4)):   # v15 : bleu froid (rue) à droite, rose (enseigne) à gauche, variés
        c.push_group()
        c.set_source_rgba(*col_, a_); c.mask(sil)
        c.save(); c.translate(-dx_, 1.5); c.set_operator(cairo.OPERATOR_DEST_OUT); c.set_source_rgba(0, 0, 0, 1); c.mask(sil); c.restore()
        c.set_operator(cairo.OPERATOR_DEST_IN)
        yy0, yy1 = P_SMOKE["y"] - 640 * s0, P_SMOKE["y"]
        c.set_source(lg(0, yy0, 0, yy1, (0, 0, 0, 0, 1), (0.25, 0, 0, 0, 0.4), (0.45, 0, 0, 0, 0.9), (0.7, 0, 0, 0, 0.35), (1, 0, 0, 0, 0.15))); c.paint()
        c.pop_group_to_source(); c.paint()
    c.save(); c.set_operator(cairo.OPERATOR_ADD); glow(c, bx - 14, by + 4, 34, (1, 0.5, 0.2), 0.16); c.restore()   # la braise éclaire le bas du visage et la main
    c.pop_group_to_source(); c.paint()
    # v10 : braise et fumée bien visibles (par-dessus le voile de la vitre)
    q = PS.pose(P_SMOKE, t); s_ = P_SMOKE["s"]
    h = q["arms"][1][1]
    tip = (h[0] + 36, h[1] - 8) if h[1] <= -455 else (h[0] + 52, h[1] - 22)
    ex, ey = P_SMOKE["x"] + tip[0] * s_, P_SMOKE["y"] + tip[1] * s_
    if "d" in _SMOKE_TIP:                                                   # 9 déc. : braise au vrai bout de la clope (mains.main_clope)
        ex, ey = c.device_to_user(*_SMOKE_TIP["d"])
    puff = q.get("up", 0.0)
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, ex, ey, 16, (1, 0.45, 0.12), 0.6 + 0.2 * puff); glow(c, ex, ey, 6, (1, 0.85, 0.5), 0.95)
    c.restore()
    # v16 (Jade) : il recrache sa fumée : une bouffée sort de la bouche, part vers la droite et monte en s'étalant (cycle de 3,2 s)
    hxw = P_SMOKE["x"] + 4 * s_; hyw = P_SMOKE["y"] + (-515) * s_
    ph = ((t + 1.2) % 3.2) / 3.2
    if ph > 0.25:
        e_ = (ph - 0.25) / 0.75
        for j in range(5):
            uu = max(0.0, min(1.0, e_ * 1.25 - j * 0.07))
            px_ = hxw + (20 + 70 * uu + 10 * math.sin(t * 2 + j)) * 1.0
            py_ = hyw - 6 - 60 * uu * uu - j * 8
            c.save(); c.translate(px_, py_); c.scale(1.3, 0.75)
            glow(c, 0, 0, 14 + 36 * uu, (0.82, 0.85, 0.92), 0.75 * (1 - uu) * (1 - 0.12 * j)); c.restore()
    for j in range(6):                                                      # filet de fumée qui monte en ondulant
        u_ = ((t * 0.35 + j / 6.0) % 1.0)
        fx = ex + 18 * math.sin(t * 1.3 + j * 1.7) * u_ + 30 * u_
        fy = ey - 10 - 190 * u_
        c.save(); c.translate(fx, fy); c.scale(1, 0.8)
        glow(c, 0, 0, 14 + 34 * u_, (0.82, 0.85, 0.92), 0.32 * (1 - u_)); c.restore()
    c.restore()
    # v13 (Nora) : montant et barre de la porte REDESSINÉS devant lui (plus de bout de fond collé en rectangle autour de la barre)
    a, b, cc, d = x0 + 242, y0, 12, y1 - y0
    piece(c, lambda: rrect(c, a, b, cc, d, 4), lg(a, b, a + cc, b + d, (0, 0.82, 0.84, 0.88), (1, 0.55, 0.58, 0.66)), lw=3, shadow=False)
    piece(c, lambda: rrect(c, x0 + 262, y0 + 450, 12, 150, 6), (0.85, 0.86, 0.9), lw=3, shadow=False)
    c.save(); c.rectangle(x0, y0, x1 - x0, y1 - y0); c.clip()              # reflet de la vitre par-dessus
    c.move_to(x0 + 300, y0); c.line_to(x0 + 370, y0); c.line_to(x0 + 120, y1); c.line_to(x0 + 50, y1); c.close_path(); c.set_source_rgba(0.85, 0.95, 1, 0.06); c.fill()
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
        contact(c, sx * 118, 0, 40)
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
    contact(c, 0, 0, 150, 0.6)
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
    """v8 : cabas de laverie souple et rectangulaire, gros carreaux écossais bleu/blanc (pas de damier), deux anses plates. Sans marque."""
    c.save(); c.translate(x, y); c.scale(s, s)
    gshadow(c, 0, 6, 160, 16, 0.55)
    contact(c, 0, 2, 135)

    def body():
        c.new_sub_path(); c.move_to(-128, 0); c.line_to(-120, -200); c.curve_to(-60, -208, 60, -208, 120, -200); c.line_to(128, 0)
        c.curve_to(60, 6, -60, 6, -128, 0); c.close_path()
    for sx in (-1, 1):                                              # anses plates (sangles)
        c.move_to(sx * 70, -196); c.curve_to(sx * 66, -300, sx * 18, -304, sx * 14, -200)
        c.set_source_rgb(*INK); c.set_line_width(24); c.set_line_cap(cairo.LINE_CAP_BUTT); c.stroke_preserve()
        c.set_source_rgb(0.16, 0.3, 0.62); c.set_line_width(17); c.stroke()
    piece(c, body, (0.93, 0.94, 0.97), lw=3.8, shadow=False)
    c.save(); body(); c.clip()
    for i in range(-3, 3):                                          # gros carreaux : bandes bleues qui se croisent (tissu écossais)
        c.rectangle(i * 64 + 10, -220, 34, 240)
    c.set_source_rgba(0.2, 0.38, 0.78, 0.55); c.fill()
    for j in range(0, 4):
        c.rectangle(-140, -186 + j * 58, 280, 30)
    c.set_source_rgba(0.2, 0.38, 0.78, 0.55); c.fill()
    for i in range(-3, 3):
        c.move_to(i * 64 + 52, -220); c.line_to(i * 64 + 52, 20)
    c.set_source_rgba(0.85, 0.2, 0.25, 0.5); c.set_line_width(3); c.stroke()      # fin filet rouge
    c.set_source(lg(-130, 0, 130, 0, (0, 0, 0, 0, 0.25), (0.4, 0, 0, 0, 0), (1, 0, 0, 0, 0.3))); c.paint()
    c.move_to(-60, -150); c.curve_to(-50, -90, -40, -40, -46, 0); c.move_to(70, -170); c.curve_to(60, -110, 74, -50, 66, 0)   # plis du tissu souple
    c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(4); c.stroke()
    c.restore()
    c.move_to(-120, -200); c.curve_to(-60, -186, 60, -186, 120, -200); c.set_source_rgba(0.05, 0.03, 0.1, 0.7); c.set_line_width(4); c.stroke()   # ourlet
    c.restore()


def duffel(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    gshadow(c, 0, 4, 140, 14, 0.55)
    contact(c, 0, 0, 115)
    piece(c, lambda: rrect(c, -110, -118, 220, 118, 40), (0.14, 0.15, 0.19), lw=3.8, shadow=False)
    piece(c, lambda: rrect(c, -110, -118, 220, 40, 30), (0.19, 0.2, 0.26), lw=3, shadow=False)
    piece(c, lambda: rrect(c, -84, -66, 130, 46, 12), (0.18, 0.19, 0.24), lw=2.6, shadow=False)
    c.move_to(-100, -76); c.line_to(100, -76); c.set_source_rgba(0.75, 0.78, 0.85, 0.7); c.set_line_width(3); c.stroke()
    c.move_to(-70, -118); c.curve_to(-60, -162, 60, -162, 70, -118); c.set_source_rgb(*INK); c.set_line_width(14); c.stroke_preserve(); c.set_source_rgb(0.25, 0.26, 0.32); c.set_line_width(8); c.stroke()
    c.restore()


def basket(c, x, y, s, seed=5):
    c.save(); c.translate(x, y); c.scale(s, s)
    gshadow(c, 30, 8, 150, 18, 0.5)                     # v11 : ombre portée un peu vers l'avant (néons derrière, au plafond)
    contact(c, 0, 0, 95, 0.85)
    dress_clothes(c, 0, -104, 0.9, seed)
    piece(c, lambda: (c.move_to(-100, -108), c.line_to(100, -108), c.line_to(82, 0), c.line_to(-82, 0), c.close_path()), (0.95, 0.5, 0.2), lw=3.5, shadow=False)
    for k in range(3):
        piece(c, lambda k=k: rrect(c, -62 + k * 44, -84, 30, 12, 5), (0.6, 0.28, 0.1), lw=2, shadow=False)
    piece(c, lambda: rrect(c, -108, -118, 216, 16, 6), (0.98, 0.58, 0.26), lw=3, shadow=False)
    c.restore()


def mop_bucket(c, x, y, s):
    """v9 : seau jaune à essoreuse + serpillière appuyée (va avec le chevalet « sol glissant »)."""
    c.save(); c.translate(x, y); c.scale(s, s)
    gshadow(c, 30, 12, 150, 20, 0.5)
    contact(c, 0, 15, 100, 0.85)
    c.move_to(30, -110); c.line_to(250, -300); c.set_source_rgb(*INK); c.set_line_width(17); c.stroke()             # manche (couché vers la droite, ne monte pas devant les persos)
    c.move_to(30, -110); c.line_to(250, -300); c.set_source_rgb(0.62, 0.64, 0.7); c.set_line_width(11); c.stroke()
    piece(c, lambda: (c.move_to(-95, -120), c.line_to(95, -120), c.line_to(78, 0), c.line_to(-78, 0), c.close_path()), (0.95, 0.78, 0.15), lw=3.5, shadow=False)
    piece(c, lambda: rrect(c, -104, -132, 208, 18, 6), (0.98, 0.84, 0.25), lw=3, shadow=False)
    piece(c, lambda: rrect(c, -20, -178, 120, 50, 8), (0.3, 0.32, 0.38), lw=3, shadow=False)                       # essoreuse
    for k in range(5):                                                                                              # franges de la serpillière
        c.move_to(4 + k * 13, -150); c.curve_to(0 + k * 14, -128, 8 + k * 12, -118, 2 + k * 15, -104)
        c.set_source_rgb(*INK); c.set_line_width(12); c.stroke()
        c.move_to(4 + k * 13, -150); c.curve_to(0 + k * 14, -128, 8 + k * 12, -118, 2 + k * 15, -104)
        c.set_source_rgb(0.78, 0.8, 0.84); c.set_line_width(7); c.stroke()
    c.move_to(-70, -60); c.line_to(70, -60); c.set_source_rgba(0.6, 0.4, 0.05, 0.6); c.set_line_width(4); c.stroke()
    for sx in (-1, 1):
        circle(c, sx * 66, 6, 11); c.set_source_rgb(*INK); c.fill(); circle(c, sx * 66, 6, 6); c.set_source_rgb(0.3, 0.3, 0.35); c.fill()
    c.restore()


def floor_litter(c):
    """v9 : le sol vit : chaussette perdue, ticket froissé, feuille d'assouplissant, pièces, mouchons de peluche."""
    return floor_litter_min(c)
    piece(c, lambda: (c.move_to(1385, 1862), c.curve_to(1430, 1852, 1462, 1858, 1470, 1872), c.curve_to(1476, 1890, 1452, 1896, 1432, 1888),
                      c.curve_to(1412, 1884, 1396, 1882, 1382, 1880), c.close_path()), (0.85, 0.3, 0.32), lw=2.6, shadow=False)        # chaussette rouge
    c.move_to(1388, 1868); c.line_to(1386, 1878); c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(4); c.stroke()
    c.save(); c.translate(985, 1915); c.rotate(-0.25)                                                                   # ticket de caisse froissé
    piece(c, lambda: (c.move_to(-22, -10), c.line_to(18, -14), c.line_to(24, 8), c.line_to(-4, 14), c.line_to(-24, 6), c.close_path()), (0.92, 0.92, 0.88), lw=2.2, shadow=False)
    c.restore()
    c.save(); c.translate(1640, 2050); c.rotate(0.3)                                                                    # feuille d'assouplissant
    piece(c, lambda: rrect(c, -34, -16, 68, 32, 4), (0.82, 0.88, 0.98), lw=2.2, shadow=False)
    c.restore()
    for (px, py) in ((1520, 1905), (1543, 1912)):                                                                       # pièces
        PS.ell(c, px, py, 10, 4); c.set_source_rgb(*INK); c.fill(); PS.ell(c, px, py - 1, 8, 3); c.set_source_rgb(0.85, 0.75, 0.4); c.fill()
    r = random.Random(11)
    for _ in range(9):                                                                                                  # moutons de poussière / peluches
        x, y = r.uniform(900, 1800), r.uniform(1880, 2120)
        PS.ell(c, x, y, r.uniform(5, 10), r.uniform(3, 5)); c.set_source_rgba(0.75, 0.78, 0.85, 0.45); c.fill()


def floor_litter_min(c):
    """v10 : sol moins encombré (Jade : « des trucs jetés au hasard ») : juste deux pièces et quelques peluches."""
    r = random.Random(11)
    for _ in range(7):
        x, y = r.uniform(900, 1800), r.uniform(1880, 2120)
        PS.ell(c, x, y, r.uniform(5, 9), r.uniform(3, 4)); c.set_source_rgba(0.75, 0.78, 0.85, 0.35); c.fill()


def floor_mood(c, t):
    """v9 : lumière du sol. Le premier plan s'assombrit (loin des néons), une flaque mouillée près du seau renvoie le néon du plafond."""
    c.save(); c.rectangle(0, FLOOR0, WW, WH - FLOOR0); c.clip()
    c.set_source(lg(0, 1760, 0, WH, (0, 0.0, 0.01, 0.05, 0.0), (0.45, 0.0, 0.01, 0.05, 0.22), (1, 0.0, 0.01, 0.05, 0.5))); c.paint()
    kk = min(1.0, lights_k(t))
    c.save(); c.translate(1400, 2060); c.scale(1, 0.18)                                                                 # flaque : bord doux + reflet du tube
    glow(c, 0, 0, 260, (0.08, 0.1, 0.16), 0.5); c.restore()
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    c.save(); c.translate(1390, 2055); c.scale(1, 0.12); glow(c, 0, 0, 200, (0.75, 0.88, 1), 0.3 * kk); c.restore()
    c.save(); c.translate(1390, 2050); c.scale(1, 0.05); glow(c, 0, 0, 120, (0.95, 0.98, 1), 0.35 * kk); c.restore()
    c.restore(); c.restore()


def color_spill(c, t):
    """v13 (Nora, Jade) : les sources colorées débordent sur le décor : halo rose de l'enseigne sur le mur et le banc,
    flaque rose au sol devant le banc, vert de la croix sur l'allège et le sol devant la vitrine, ambre des séchoirs plus franc au sol."""
    k = min(1.0, lights_k(t))
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    c.save(); c.translate(1300, 690); c.scale(1, 0.62); glow(c, 0, 0, 560, PINK, 0.26 * k); c.restore()        # mur sous l'enseigne
    c.save(); c.translate(1300, 690); c.scale(1, 0.5); glow(c, 0, 0, 260, PINK, 0.16 * k); c.restore()
    c.save(); c.translate(1310, 1600); c.scale(1, 0.3); glow(c, 0, 0, 560, PINK, 0.1 * k); c.restore()        # dossier et assise du banc
    c.save(); c.rectangle(0, FLOOR0, WW, WH - FLOOR0); c.clip()
    c.save(); c.translate(1310, 1830); c.scale(1, 0.2); glow(c, 0, 0, 640, PINK, 0.16 * k); c.restore()       # sol devant le banc
    x0, y0, x1, y1 = WIN
    c.save(); c.translate(1930, 1700); c.scale(1, 0.3); glow(c, 0, 0, 380, GREEN, 0.12); c.restore()           # sol devant la vitrine
    for (cx, cy, r, state, seed, kind) in HUBLOTS:
        if kind == "dry" and state != "off":
            c.save(); c.translate(cx, FLOOR0 + 120); c.scale(1, 0.24); glow(c, 0, 0, 330, AMBER, 0.14 * k); c.restore()
    c.restore()
    c.save(); c.translate(1910, 1400); c.scale(1, 0.5); glow(c, 0, 0, 260, GREEN, 0.12); c.restore()          # allège sous la vitrine
    c.restore()


def caution(c, x, y, s):
    """Chevalet jaune « sol glissant »."""
    c.save(); c.translate(x, y); c.scale(s, s)
    gshadow(c, 0, 4, 100, 10, 0.5)
    for sx in (-1, 1):
        contact(c, sx * 56, 0, 26, 0.8)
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
        # v8 : ombre sous le banc (la lumière vient du plafond : sous l'assise, c'est sombre)
        c.save(); c.rectangle(cx - w / 2 - 60, ys + 30, w + 120, BENCH_FLOOR + 400); c.clip()        # v14 : plus de coupe horizontale au sol
        c.translate(cx, ys + BENCH_FLOOR - 10); c.scale(1, 0.16); glow(c, 0, 0, w * 0.62, (0, 0, 0.02), 0.75); c.restore()
        c.save(); c.translate(cx, ys + BENCH_FLOOR + 4); c.scale(1, 0.06); glow(c, 0, 0, w * 0.58, (0, 0, 0.02), 0.6); c.restore()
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


# v8 : noirs variés (noir bleuté, anthracite, noir olive, noir pur), accessoires (sacoche, chaîne), poses différentes sur le banc
# (un affalé sur son téléphone, le hero adossé, un jambe croisée), plus de clope à l'intérieur (canette), fumeur dehors.
HERO = pal(role="listener", x=1310, y=1590, s=1.05, seed=2.3, outfit="survet", fit=(0.11, 0.11, 0.12), stripe="blanc", pants=BLACKS[2], shoes=ACCENTS["blanc"],
           skin=SKINS["metisse"], hair="taper", hc=HAIRCOLS["noir"], hat=None, beard="bouc", armrest=True, phone_hand=True, spread=58, chaine=False,   # v13 (Nora) : plus de chaîne en U au col (trait parasite)
           legs="adosse", head_lean=-0.06)
P_LEFT = pal(role="scroll", x=920,   # v15 : un peu plus à gauche (écart avec le héros : recadrages sans perso coupé)
             y=1590, s=0.98, seed=4.1, outfit="doudoune", fit=(0.075, 0.08, 0.095),   # v11 : plus de bleu marine, noir à peine bleuté
             pants=BLACKS[0], shoes=ACCENTS["orange"], skin=SKINS["ebene"],
             hair="buzz", hat="bonnet", hatcol="orange", beard="courte", spread=76, legs="affale", slump=16)   # v14 : jambes plus ouvertes (avachi)
P_RIGHT = pal(role="rit", x=1645, y=1590, s=0.99, seed=1.3, outfit="sweat", fit=(0.19, 0.19, 0.21), pants=BLACKS[4], shoes=ACCENTS["rouge"], skin=SKINS["claire"],
              hair="taper", hc=HAIRCOLS["chatain"], hat="casquette", hatcol="beige", beard=None, spread=46, legs="pose")   # v14 : genoux plus serrés   # v10 : plus de jambe croisée, deux pieds à plat
P_TALK = pal(role="talker", x=205, y=1600, s=0.84, seed=3.2, view="profil", facing=1, outfit="doudoune", fit=(0.15, 0.15, 0.17), pants=BLACKS[2], shoes=ACCENTS["blanc"],   # v18 (Nora) : doudoune à col montant (de profil, tout autre haut porte une capuche rabattue dans persos.py)
             skin=SKINS["mate"], hair="taper", hat=None, beard="courte")
P_LISTEN = pal(role="canette", x=478, y=1600, s=0.84, seed=6.6, view="profil", facing=-1, outfit="doudoune", fit=(0.1, 0.1, 0.13), pants=BLACKS[3], shoes=ACCENTS["gris"],
               skin=SKINS["foncee"], hair="buzz", hat="bonnet", hatcol="rouge", beard=None)
P_FOLD = pal(role="plie", x=600, y=1710, s=0.9, seed=5.5, outfit="survet", fit=(0.13, 0.12, 0.1), pants=BLACKS[1], shoes=ACCENTS["beige"], skin=SKINS["doree"],
             hair="buzz", hat=None, stripe="gris", beard=None)    # v18 (Nora) : coupe très courte (plus de boucles)
P_PHONE = pal(role="vocal", x=1866, y=1565, s=0.86, seed=8.4, turn=-0.3, outfit="coupevent", fit=(0.1, 0.1, 0.11), pants=BLACKS[4], shoes=ACCENTS["blanc"], skin=SKINS["metisse"],
              hair="bouclettes", hat="casquette", hatcol="vert", beard="courte", sacoche=(0.2, 0.21, 0.24), stance=1.4)
P_SMOKE = pal(role="clope", x=2094, y=1318, s=0.56, view="3/4",   # v14 (Nora) : de trois quarts, il tient dans la vitrine (bras plus coupé)
               seed=7.7, outfit="doudoune", fit=(0.035, 0.035, 0.045), pants=(0.03, 0.03, 0.04), shoes=ACCENTS["gris"], skin=SKINS["mate"],   # v11 : tout noir
              hair="buzz", hat="bonnet", hatcol="bleu", beard="courte")      # dehors, sur le trottoir, vu à travers la vitrine

# v13 (Jade) : couleur des vraies sources sur les persos : (x source, y source, couleur, force, portée, voile)
_PK, _AM, _GR = (1, 0.42, 0.74), (1, 0.62, 0.3), (0.3, 1, 0.55)
P_LEFT["rims"] = ((1300, 650, _PK, 0.7, 950, 0.0),)
P_RIGHT["rims"] = ((1300, 650, _PK, 0.7, 950, 0.0),)
P_TALK["rims"] = ((159, 1334, _AM, 0.75, 520, 0.05),)
P_LISTEN["rims"] = ((683, 1034, _AM, 0.7, 720, 0.04),)
P_FOLD["rims"] = ((683, 1034, _AM, 0.7, 900, 0.05), (1300, 650, _PK, 0.35, 1000, 0.0))
P_PHONE["rims"] = ((1910, 905, _GR, 0.85, 900, 0.0), (1300, 650, _PK, 0.3, 900, 0.0))

# rôle « plie » : il plie une serviette (mains écartées, serviette suspendue entre les deux)
_pose0 = PS.pose
_FOLD = {}


PING = (15.7, 18.6)      # v20 (Jade : « un tiens ? dès le premier plan ») : le téléphone du héros s'allume, les trois têtes du banc y convergent


def ping_k(t):
    a, b = PING
    if not (a < t < b):
        return 0.0
    return min(1.0, (t - a) / 0.25, (b - t) / 0.4)


def _ping_pose(p, q, t):
    role = p.get("role")
    if ping_k(t) < 0.5:
        return q
    if role == "listener":                                          # il ouvre les yeux, baisse la tête vers l'écran qui s'allume, sourcils levés
        q.update(eyes=1.0, gy=0.85, gx=-0.35, brow=0.85, smile=0.0, mouth=0.16, tilt=0.06)
    elif role == "rit":                                             # il se penche vers l'écran du héros
        q.update(eyes=1.0, gx=-1.0, gy=0.7, brow=0.7, smile=0.25, mouth=0.16, tilt=-0.14, lean=-0.08, hx=-10, turn=-0.35)
        q["arms"][-1] = ("libre", (-(p.get("spread", 60) - 6), -238))
    elif role == "scroll":                                          # il lâche son écran des yeux et regarde celui du héros
        q.update(eyes=1.0, gx=1.0, gy=0.65, brow=0.65, smile=0.0, mouth=0.14, tilt=0.12, lean=0.08, hx=9, turn=0.35)
    elif role == "vocal":                                           # il s'arrête de parler et regarde vers le banc
        q.update(gx=-1.0, gy=0.6, brow=0.5, mouth=0.04, hx=-6)
    return q


def _pose(p, t):
    return _ping_pose(p, _pose_v19(p, t), t)


def _pose_v19(p, t):
    role = p.get("role")
    if role == "plie":
        q = _pose0(dict(p, role="listen2"), t)
        w = 112 - 30 * (0.5 + 0.5 * math.sin(t * 1.3 + p["seed"]))
        hy = -380 + 10 * math.sin(t * 2.2)
        q["arms"] = {-1: ("libre", (-w, hy)), 1: ("libre", (w, hy))}
        q.update(gy=0.45, gx=1.0, tilt=0.13 + 0.03 * math.sin(t * 1.7), smile=0.1, brow=0.0, mouth=0.2, hx=16, lean=0.07, turn=0.5)   # v19 (Jade : « photo d'identité ») :
        hy = -372 + 8 * math.sin(t * 2.2); q["arms"] = {-1: ("libre", (-w, hy)), 1: ("libre", (w, hy))}   # tête de 3/4 penchée vers la mousse au sol, sourcils levés, serviette qui retombe
        _FOLD["w"], _FOLD["y"] = w, hy
        return q
    if role == "scroll":                                            # il fait défiler son téléphone (on voit le dos de l'appareil)
        q = _pose0(dict(p, role="listen2"), t)
        hy = -392 + 3 * math.sin(t * 5)
        q["arms"] = {-1: ("libre", (-SCROLL_X, hy)), 1: ("libre", (SCROLL_X, hy))}   # 9 déc. : poignets sur les tranches du tél
        q.update(gy=0.9, tilt=0.09, smile=0.25, mouth=0.0, lean=0.05)     # v13 (Jade) : penché vers le héros (plus de rang d'oignons)
        q["tilt"] = 0.09 + 0.035 * math.sin(t * 4.4)                # v16 (Jade) : la tête bat la mesure, penchée sur l'écran
        a_ = (t + 1.0) % 9.0
        if t > 2.2 and a_ < 5.6:                                    # v18 (Jade) : « tiens ? » : il se retourne vers la machine qui déborde, tel baissé
            hy = -374 + 2 * math.sin(t * 5)
            q["arms"] = {-1: ("libre", (-SCROLL_X, hy)), 1: ("libre", (SCROLL_X, hy))}   # 9 déc. : poignets sur les tranches du tél
            q.update(gy=-0.85, gx=-0.7, tilt=-0.1, smile=0.0, mouth=0.26, brow=0.6, lean=-0.04, hx=-9, eyes=1.0)   # yeux levés vers la mousse, bouche en « o »
        elif a_ > 5.6 or t <= 2.2 and a_ > 4.5:                     # v13 (Jade) : petite histoire : il lève les yeux de son tel et regarde le héros
            hy = -374 + 3 * math.sin(t * 5)                         # v16 : le tel redescend quand il lève la tête
            q["arms"] = {-1: ("libre", (-SCROLL_X, hy)), 1: ("libre", (SCROLL_X, hy))}   # 9 déc. : poignets sur les tranches du tél
            q.update(gy=-0.1, gx=0.85, tilt=0.1 + 0.03 * math.sin(t * 4.4), smile=0.8, mouth=0.1, lean=0.08, hx=7)   # v16 : tête tournée vers le héros
        if 0.45 < t < 2.2:                                          # v9/v10 : coupure des néons : il lève les yeux vers le plafond
            q.update(gy=-0.9, gx=0.3, tilt=-0.03, eyes=1.0, brow=0.6)
        _FOLD["py"] = hy
        return q
    if role == "rit":                                               # il rigole par salves, sourire discret entre les salves
        q = _pose0(dict(p, role="laugher"), t)
        burst = max(0.0, math.sin((t + p["seed"]) * 0.75)) ** 2
        q["mouth"] = 0.1 + 0.32 * burst                           # v8 : rire bouche mi-ouverte (plus de « cri »)
        q["eyes"] = 1.0                                             # v12 : yeux ouverts (il avait l'air de dormir), il regarde le hero en riant
        q["gx"] = -0.6; q["gy"] = 0.1
        q["smile"] = 0.75
        sp = p.get("spread", 60)                                    # v7 : les deux mains posées sur SES genoux (plus de bras qui part sur le hero)
        q["arms"] = {sx: ("libre", (sx * (sp + 2), -262 + 24 - 4 * burst)) for sx in (-1, 1)}   # v10 : mains posées sur les genoux
        q["lean"] = -0.05 + 0.02 * math.sin((t + p["seed"]) * 26) * burst   # v13 (Jade) : penché vers le héros
        q["tilt"] = -0.07 - 0.07 * burst                            # v16 (Jade) : la tête part vers le héros quand il rit
        q["brow"] = 0.35 * burst; q["hx"] = -6 * burst
        slap = burst * abs(math.sin(t * 5.5))                       # v16 (Jade) : il se tape la cuisse en riant (main gauche, côté héros)
        q["arms"][-1] = ("libre", (-(sp - 6), -238 - 46 * slap))
        q["arms"][1] = ("libre", (sp + 34, -252))                  # v13 (Jade) : main droite posée sur le haut de la cuisse, détendue (plus deux poings alignés)
        if 2.5 < t % 10.0 < 5.8 and t > 2.3:                        # v18 (Jade) : il se tourne vers la vitrine, le fumeur dehors le regarde : regard échangé
            q.update(gx=1.0, gy=-0.15, smile=0.45, mouth=0.12, brow=0.55, tilt=0.13, hx=18, lean=0.06, turn=0.45)   # v19 : tête de 3/4 vers la vitrine
            q["arms"][-1] = ("libre", (-(sp - 6), -238))
        if 0.5 < t < 2.3:                                           # v10 : il réagit à la coupure : regarde le plafond, sourcils levés, bouche entrouverte
            q.update(eyes=1.0, gy=-0.8, gx=-0.2, brow=0.8, mouth=0.18, smile=0.2 if t < 1.25 else 0.6, lean=0.0)
        return q
    if role == "vocal":                                             # v8 : il envoie un vocal (téléphone sous le menton) : haut du bras et avant-bras de même longueur
        q = _pose0(dict(p, role="appel"), t)
        th = 1.05 * max(0.0, math.sin(t * 1.1))                      # v16 (Jade) : la main libre ponctue ce qu'il dit (elle remonte devant lui)
        q["arms"] = {-1: ("fixe", ((-108, -352), (-108 + 94 * math.sin(th), -352 + 94 * math.cos(th)))), 1: ("fixe", ((128, -350), (44, -410)))}   # v15 : bras libre le long du corps
        q.update(prop="tel_vocal", gy=0.5, gx=-0.1 + 0.45 * math.sin(t * 0.7), tilt=0.07 - 0.05 * math.sin(t * 0.7),
                 mouth=0.06 + 0.14 * abs(math.sin(t * 7.3)), brow=0.3 * th, hx=4 * math.sin(t * 0.7))   # v16 : il parle dans son vocal, regarde la rue
        return q
    if role == "canette":                                           # v8 : canette à la main (plus de cigarette dans la laverie)
        q = _pose0(dict(p, role="listen2"), t)
        q["smile"] = 0.5
        return q
    q = _pose0(p, t)
    if role == "clope":                                             # v13 (Nora) : main gauche le long du corps (vraie main), plus de main noire en poche
        q["arms"][-1] = ("pend", None)
        up_ = q.get("up", 0.0)                                      # 9 déc. : l'avant-bras finit au poignet de la main levée (filtre aux lèvres)
        mw_, _ = _smoker_mouth_wrist()
        q["arms"][1] = ("tient", (120 + (mw_[0] - 120) * up_, -290 + (mw_[1] + 290) * up_))
        if 2.5 < t % 10.0 < 5.8 and t > 2.3:                        # v18 : il regarde à l'intérieur (vers le pote à la casquette beige)
            # v19 (Nora) : clope baissée, yeux grands ouverts levés vers la vitre, tête tournée vers l'intérieur
            q["arms"][1] = ("tient", (120, -290)); q["up"] = 0.0
            q.update(gx=-1.0, gy=-0.55, eyes=1.0, brow=0.55, mouth=0.0, tilt=0.06, turn=-0.4, hx=-8)
    if role == "listener" and p.get("armrest"):                     # v7 : hero, main droite posée sur son genou (plus sur le genou du voisin)
        q["arms"][1] = ("libre", (p.get("spread", 60) + 2, -238))
        if p.get("phone_hand"):                                     # v11 : main + téléphone remontés (le genou ne les mange plus)
            q["arms"][-1] = ("tient", (-48, -354))
    if role == "listener" and 0.32 < t < 2.4:                       # v9/v10 : accroche : le néon grésille, il ouvre les yeux et regarde les néons, puis sourit au rallumage
        if t < 1.25:
            q.update(eyes=1.0, gy=-0.65, gx=-0.1, tilt=-0.05, brow=0.7, smile=0.0, mouth=0.12)
        else:
            q.update(eyes=1.0 if t < 1.9 else q["eyes"], gy=-0.3 * (1 - (t - 1.25) / 1.15), smile=0.3 + 0.5 * min(1, (t - 1.25) / 0.4))
    return q


PS.pose = _pose
_draw_hand0 = PS.draw_hand


def _can(c, x, y):
    """Canette tenue (sans marque) : corps alu + bandeau de couleur."""
    PS.piece(c, lambda: PS.rrect(c, x - 15, y - 58, 30, 70, 7), (0.72, 0.75, 0.8), lw=2.6, shadow=False)
    c.rectangle(x - 15, y - 40, 30, 26); c.set_source_rgb(0.15, 0.55, 0.45); c.fill()
    c.rectangle(x - 9, y - 54, 5, 62); c.set_source_rgba(1, 1, 1, 0.35); c.fill()
    PS.ell(c, x, y - 58, 13, 4); c.set_source_rgb(0.85, 0.87, 0.9); c.fill()


# ------------------------------------------------------------------ mains (9 déc., Noë : « mains tordues, tél et clopes mal tenus »)
# Toutes les mains du décor passent par mains.py (MN). Repère MN : origine = poignet, +x = vers les doigts, size = poignet -> bout du majeur.
# La main suit l'axe de l'avant-bras (coude -> main, noté dans _FORE par person() / knee_hands()).
_FORE = {}                     # (x, y) arrondis de la main -> coude, dans le repère du perso
_SMOKE_TIP = {}                # braise de la clope du fumeur (coordonnées écran), lue par outside_smoker
HS = 80                        # taille d'une main (unités perso : la tête fait R = 64)
SCROLL_X = 50                  # mains du pote qui scrolle : poignets écartés, la paume sur la tranche du tél
_PROFILE_EL = {"talker": (22, -356), "canette": (14, -352)}   # persos de profil (persos.person_profile) : coude connu par rôle


def _clamp(v, a, b):
    return max(a, min(b, v))


def _wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def _fore_dir(x, y, sx):
    """Direction (unitaire) coude -> main, et son angle."""
    el = _FORE.get((round(x), round(y))) or _PROFILE_EL.get(_FOLD.get("on")) or (x + sx * 20, y - 90)
    dx, dy = x - el[0], y - el[1]
    n = math.hypot(dx, dy) or 1.0
    return dx / n, dy / n, math.atan2(dy, dx)


# 10 déc. (Noë : « les mains encore elles vont pas ») : la COPIE LOCALE de main_poing (doigts en 4 barres = gant, interdit par la charte)
# est supprimée. Toutes les prises passent par la bibliothèque : mains.main_poing (UNE silhouette, 3 plis courts), pouce=False
# quand le pouce est derrière l'objet (côté écran du tél, derrière l'ourlet de la serviette).


def _prise_tel(c, wrist, ang, size, skin, mirror=False, ow=56, objet=None, wrap=34):
    """10 déc. (Noë : « les mains encore elles vont pas » ; charte : jamais de gant à 4 barres). Main qui tient un tél VU DE DOS,
    écrite sur le principe de mains.py (mains._hand : UNE silhouette, mains._crease : plis doux, jamais de contour par doigt).
    Repère mains.py : poignet en (0, 0), +x vers les doigts ; l'objet est centré en x = 58 (comme main_poing), largeur ow.
    Le dos de la main couvre la tranche proche, les quatre doigts serrés passent à plat sur la coque et s'arrêtent avant
    l'autre tranche ; le pouce est côté écran (caché). La main se lit par : poignet plus fin, bosse des jointures,
    bouts de doigts en biais (majeur le plus long), 3 plis courts au bout seulement."""
    lw = MN._lw(size)
    MN._frame(c, wrist, ang, size, mirror)
    if objet is not None:
        c.save(); objet(c); c.restore()
    near, far = 58 - ow / 2, 58 + ow / 2
    tip = max(far - 6, near + wrap)                     # wrap : longueur mini des doigts posés sur la coque
    kn = _clamp(near + 12, 34, tip - 22)                 # ligne des jointures
    fm = (kn + tip) / 2
    def shape():
        MN._smooth(c, [(0, -12.5), (kn * 0.55, -17.5), (kn - 2, -20.5), (kn + 6, -21), (fm, -18.5), (tip - 4, -15.5),
                       (tip + 2, -8), (tip + 3, 2), (tip - 1, 10), (tip - 7, 15.5), (fm, 17.5), (kn, 18.5), (kn * 0.5, 16), (0, 12.5)])
    c.save(); c.translate(1.5, 4); shape(); c.set_source_rgba(0, 0, 0.02, 0.3); c.fill(); c.restore()   # ombre portée sur la coque
    MN._hand(c, [('path', shape, skin)], skin, MN.INK, lw)
    shade = MN.lit(skin, 0.8)
    c.save(); shape(); c.clip()
    g = cairo.LinearGradient(0, -21, 0, 19)
    g.add_color_stop_rgba(0, *MN.lit(skin, 1.12), 0.5); g.add_color_stop_rgba(0.45, *skin, 0.0); g.add_color_stop_rgba(1, *shade, 0.9)
    c.set_source(g); c.paint()
    g = cairo.LinearGradient(0, 0, 14, 0)                                  # poignet un peu dans l'ombre de la manche
    g.add_color_stop_rgba(0, *shade, 0.7); g.add_color_stop_rgba(1, *shade, 0.0); c.set_source(g); c.paint()
    c.restore()
    MN._crease(c, [(kn + 3, -15), (kn + 1, -4), (kn + 3, 8)], skin, lw, 0.35, 0.7)      # jointures, très doux
    for y, L in ((-7.5, 9), (1.5, 10), (9.5, 8)):                                         # 3 plis courts au bout des doigts
        MN._crease(c, [(tip + 2 - (1.5 if y > 5 else 0), y), (tip + 2 - L, y + 0.6)], skin, lw, 0.75, 0.6)
    c.restore()


def _tel_dos(c, x, y, w, h, sheen=False):
    """Dos d'un téléphone (coque, bloc photo trois objectifs, liseré de l'écran qui déborde) : même dessin qu'avant le 9 déc."""
    piece(c, lambda: rrect(c, x, y, w, h, 9), (0.1, 0.1, 0.12), lw=3, shadow=False)
    if sheen:
        c.save(); rrect(c, x, y, w, h, 9); c.clip()
        g = cairo.LinearGradient(x, 0, x + w, 0); g.add_color_stop_rgba(0, 1, 1, 1, 0.12); g.add_color_stop_rgba(0.5, 1, 1, 1, 0); c.set_source(g); c.paint()
        c.restore()
    piece(c, lambda: rrect(c, x + 6, y + 6, 20, 24, 6), (0.16, 0.16, 0.19), lw=2, shadow=False)
    for (lx, ly) in ((12, 13), (12, 23), (21, 18)):
        circle(c, x + lx, y + ly, 3.6); c.set_source_rgb(0.04, 0.04, 0.06); c.fill()
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    rrect(c, x - 1, y - 1, w + 2, h + 2, 10); c.set_source_rgba(0.55, 0.6, 1, 0.55); c.set_line_width(3); c.stroke(); c.restore()


def _draw_hand(c, x, y, skin, sx=1, r=24):
    """9 déc. : aiguillage des mains du décor vers mains.py. (x, y) = bout de l'avant-bras (repère du perso)."""
    role = _FOLD.get("on")
    dx, dy, a = _fore_dir(x, y, sx)
    wrist = (x + dx * 2, y + dy * 2)
    if role == "plie" and "w" in _FOLD and abs(abs(x) - _FOLD["w"]) < 2:
        # il tient la serviette par l'ourlet du haut : poing fermé sur l'ourlet, doigts par-dessus, pouce caché derrière
        k = HS * 0.92 / 100
        fc = (wrist[0] + math.cos(a) * 58 * k, wrist[1] + math.sin(a) * 58 * k)
        if sx == -1:
            w, y0 = abs(fc[0]) + 2, fc[1]
            piece(c, lambda: (c.move_to(-w - 8, y0 - 4), c.line_to(w + 8, y0 - 4), c.line_to(w + 16, y0 + 96), c.curve_to(w * 0.4, y0 + 112, -w * 0.4, y0 + 84, -w - 16, y0 + 100), c.close_path()),
                  (0.86, 0.9, 0.95), lw=3.2, shadow=False)
            for kk in range(2):
                c.move_to(-w - 10 + 5 * kk, y0 + 34 + kk * 34); c.curve_to(-w * 0.3, y0 + 42 + kk * 34, w * 0.3, y0 + 28 + kk * 34, w + 10 - 5 * kk, y0 + 36 + kk * 34)
                c.set_source_rgba(0.3, 0.45, 0.7, 0.8); c.set_line_width(7); c.stroke()
        MN.main_poing(c, wrist, a, HS * 0.92, skin, mirror=(sx == 1), ow=16 / k, pouce=False)
        return
    if role == "scroll" and "py" in _FOLD and abs(abs(x) - SCROLL_X) < 2:
        if sx == -1:                                                # tél + les deux mains dessinés après les DEUX avant-bras
            return
        _scroll_phone(c, skin)
        return
    if role == "vocal" and sx == 1:                                 # main du vocal : dessinée avec le téléphone (_phone_grip)
        return
    if role == "listener" and sx == -1 and HERO.get("phone_hand") and y < -330:   # idem, main du téléphone du héros
        return
    if role == "clope" and sx == 1:                                 # main de la clope : _smoker_hand (après le bras redessiné)
        return
    if role == "canette" and abs(x - 36) < 2 and abs(y + 300) < 2:
        # canette serrée : paume derrière, doigts enroulés devant, index en haut ; la main prolonge l'avant-bras, poignet un peu cassé
        k = HS * 0.9 / 100
        ang = a - 0.8
        def can(c, k=k):
            c.translate(58, 0); c.scale(1 / k, 1 / k)
            PS.piece(c, lambda: PS.rrect(c, -15, -50, 30, 70, 7), (0.72, 0.75, 0.8), lw=2.6, shadow=False)
            c.rectangle(-15, -32, 30, 26); c.set_source_rgb(0.15, 0.55, 0.45); c.fill()
            c.rectangle(-9, -46, 5, 62); c.set_source_rgba(1, 1, 1, 0.35); c.fill()
            PS.ell(c, 0, -50, 13, 4); c.set_source_rgb(0.85, 0.87, 0.9); c.fill()
        MN.main_poing(c, wrist, ang, HS * 0.9, skin, False, objet=can, ow=30 / k)
        return
    if role in ("rit", "listener") and y > -300:
        # main posée sur le genou : dos de la main, doigts qui retombent sur l'avant du genou, pouce côté intérieur
        ang = 0.35 * a + 0.65 * (math.pi / 2)
        c.save(); c.translate(*wrist); c.scale(1, 0.86); c.translate(-wrist[0], -wrist[1])   # raccourci : la main est couchée sur le genou
        MN.main_relax(c, wrist, ang, HS * 0.95, skin, mirror=(sx == 1), curl=0.22)        # 10 déc. : plus ouverte (elle se lisait comme un poing)
        c.restore()
        return
    if role == "talker":                                            # main qui ponctue la discussion : ouverte, pouce en haut
        MN.main_relax(c, wrist, a - 0.15, HS * 0.9, skin, mirror=False, curl=0.2)
        return
    # par défaut (bras qui pend, main libre) : main détendue dans l'axe de l'avant-bras, pouce côté intérieur
    MN.main_relax(c, wrist, a, HS * 0.9, skin, mirror=(sx == 1), curl=0.35)


def _scroll_phone(c, skin):
    """Pote qui scrolle : tél vu de dos. 10 déc. (charte : plus de « gant à barres », tél tenu d'UNE main par le bas) :
    la main droite tient le bas du tél (_prise_tel : une silhouette pleine, 3 plis courts, pouce côté écran donc caché) ;
    la main gauche, plus haut, ne fait que caler la tranche gauche (bouts des doigts à peine posés sur la coque).
    Ordre : tél, main droite, main gauche."""
    hw = 25
    py = _FOLD["py"]
    # main droite (sx = 1) : poignet au bout de l'avant-bras, main un peu inclinée vers le bas : elle tient le BAS du tél
    wr = (SCROLL_X, py + 8)
    ang = math.pi - 0.28
    size = HS * 0.8; k = size / 100
    cx = wr[0] + math.cos(ang) * 58 * k                 # centre de la prise = axe du tél
    cy = wr[1] + math.sin(ang) * 58 * k - 34            # la main tient le bas du tél
    # main gauche : poignet au bout de l'autre avant-bras, main inclinée vers le haut : elle cale la tranche gauche,
    # plus haut que la main droite (les deux mains ne se chevauchent pas)
    wl = (-SCROLL_X, py - 8)
    angl = -0.28
    kl = HS * 0.8 / 100
    dl = ((cx - hw) - wl[0]) / (kl * math.cos(angl))     # poignet -> tranche gauche, en unités main
    _tel_dos(c, cx - hw, cy - 44, 2 * hw, 88)
    _prise_tel(c, wr, ang, size, skin, mirror=True, ow=2 * hw / k)
    # main gauche, plus haut : elle ne fait que caler le tél, le bout des doigts à peine posé sur la coque (pas de 2e poing)
    _prise_tel(c, wl, angl, HS * 0.8, skin, mirror=False, ow=max(10.0, 2 * (58 - dl - 4)), wrap=22)


def _phone_grip(c, skin, s, hw, ytop, ybot, ox, oy, rot, sh, el, sleeve, wsl, phone=None):
    """9 déc. : une main tient un tél vu de DOS (repère du tél = translate(ox, oy) + rotate(rot)). La paume est sur la tranche s, les quatre
    doigts couchés sur la coque, pouce côté écran (caché derrière le tél). La main prolonge l'avant-bras (poignet un peu cassé, borné),
    puis l'avant-bras (manche) est redessiné du coude jusqu'au poignet. phone(c) dessine le tél dans son repère."""
    ca, sa = math.cos(rot), math.sin(rot)
    gy = (ytop + ybot) / 2                                                # milieu de la prise (bas du tél)
    gx, gyw = ox - gy * sa, oy + gy * ca
    ex_, ey_ = el[0] - ox, el[1] - oy                                     # coude dans le repère du tél
    e = (ex_ * ca + ey_ * sa, -ex_ * sa + ey_ * ca)
    phi = math.atan2(gy - e[1], 0 - e[0])                                 # direction coude -> prise
    base = 0.0 if s == -1 else math.pi
    th = base + _clamp(_wrap(phi - base), -0.5, 0.5) * 0.75
    size = HS * 0.98; k = size / 100
    wl = (-math.cos(th) * 58 * k, gy - math.sin(th) * 58 * k)            # poignet (repère du tél)
    c.save(); c.translate(ox, oy); c.rotate(rot)
    Mp = c.get_matrix()
    def obj(c):
        if phone is not None:
            c.set_matrix(Mp); phone(c)
    _prise_tel(c, wl, th, size, skin, mirror=(s == 1), objet=obj, ow=2 * hw / k)
    c.restore()
    bp = (ox + wl[0] * ca - wl[1] * sa, oy + wl[0] * sa + wl[1] * ca)    # poignet (repère du perso)
    dx, dy = el[0] - bp[0], el[1] - bp[1]
    n = math.hypot(dx, dy) or 1.0
    dx, dy = dx / n, dy / n
    # manchette étroite et ouverte : son bord recouvre la racine du poignet (6 px), plus de poignet nu entre manche et paume
    cp = (bp[0] - dx * 6, bp[1] - dy * 6)
    _fade_in_y(c, -445, -400, lambda: PS.chain(c, [(sh, el, wsl[0], wsl[1])], sleeve))   # haut du bras, en fondu (plus de bord horizontal)
    nx, ny = -dy, dx                                                      # normale à l'axe poignet -> coude
    w1, wc = wsl[1] / 2, 17.0
    def fore(close=True):
        c.move_to(el[0] + nx * w1, el[1] + ny * w1)
        c.line_to(cp[0] + nx * wc, cp[1] + ny * wc)
        c.curve_to(cp[0] + nx * wc * 0.4 - dx * 4, cp[1] + ny * wc * 0.4 - dy * 4, cp[0] - nx * wc * 0.4 - dx * 4, cp[1] - ny * wc * 0.4 - dy * 4,
                   cp[0] - nx * wc, cp[1] - ny * wc)
        c.line_to(el[0] - nx * w1, el[1] - ny * w1)
        if close:
            c.close_path()
    mu = ((sh[0] + el[0]) / 2, (sh[1] + el[1]) / 2); mf = (el[0] + (cp[0] - el[0]) * 0.45, el[1] + (cp[1] - el[1]) * 0.45)
    ins = (mu[0] + (mf[0] - mu[0]) * 0.5 + (mf[0] - el[0]) * 0.6, mu[1] + (mf[1] - mu[1]) * 0.5 + (mf[1] - el[1]) * 0.6)
    c.move_to(*el); c.line_to(*mu); c.line_to(*ins); c.line_to(*mf); c.close_path()
    c.set_source_rgb(*sleeve); c.fill()
    fore(); PS.circle(c, el[0], el[1], w1); c.set_source_rgb(*sleeve); c.fill()
    c.set_source_rgb(*PS.INK); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for e_ in (1, -1):
        c.move_to(el[0] + e_ * nx * w1, el[1] + e_ * ny * w1); c.line_to(cp[0] + e_ * nx * wc, cp[1] + e_ * ny * wc); c.stroke()
    c.save(); fore(); c.clip()
    g = cairo.LinearGradient(cp[0] + dx * 30, cp[1] + dy * 30, cp[0], cp[1])
    g.add_color_stop_rgba(0, *PS.lit(sleeve, 1.5, 0.02), 0); g.add_color_stop_rgba(1, *PS.lit(sleeve, 1.5, 0.02), 0.8); c.set_source(g); c.paint()
    c.move_to(cp[0] + nx * (wc - 3), cp[1] + ny * (wc - 3)); c.line_to(cp[0] - nx * (wc - 3), cp[1] - ny * (wc - 3))
    c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(3); c.stroke()
    c.restore()


SMOKE_LIPS = (16, -528)        # coin de la bouche du fumeur (repère du perso)


def _smoker_mouth_wrist(size=HS * 0.9):
    """Poignet tel que le filtre (entre index et majeur) touche les lèvres, main levée à côté de la bouche."""
    ang = -math.pi / 2 + 0.25
    p0 = MN._to_world((0, 0), ang, size, True, (70, 7))
    return (SMOKE_LIPS[0] - p0[0], SMOKE_LIPS[1] - p0[1]), ang


def _smoker_hand(c, hd, el, up, skin):
    """Main de la clope : vue côté pouce, clope coincée entre index et majeur près du filtre, qui dépasse du dos de la main.
    Au repos : main le long de la hanche dans l'axe de l'avant-bras, la clope part vers l'avant. À la bouche : main levée, filtre aux lèvres.
    Note la braise (coordonnées écran) pour la lueur et la fumée de outside_smoker."""
    size = HS * 0.9
    dx, dy = hd[0] - el[0], hd[1] - el[1]
    n = math.hypot(dx, dy) or 1.0
    u = _clamp(up, 0.0, 1.0)
    # repos : doigts vers le bas, clope couchée vers l'intérieur (pas coupée par le montant) ; bouche : main levée, filtre aux lèvres.
    # Entre les deux, la main tourne d'un seul mouvement (par le côté du visage) : plus de saut de pose pendant le geste.
    mw, ma = _smoker_mouth_wrist(size)
    a0 = math.pi / 2 + 0.15
    ang = a0 + (ma + 2 * math.pi - a0) * u
    wrist = (hd[0] + dx / n * 2 * (1 - u), hd[1] + dy / n * 2 * (1 - u))
    if u > 0.999:
        wrist = mw
    mi = True
    tip = MN.main_clope(c, wrist, ang, size, skin, mi, 0.0)
    _SMOKE_TIP["d"] = c.user_to_device(*tip)


PS.draw_hand = _draw_hand


def _sneaker_v10(c, x, y, sx, col):
    """v10 : COPIE LOCALE de persos.sneaker SANS le trait courbe sur le côté (il évoquait une virgule de marque) :
    même forme, semelle claire, deux petits lacets sur le dessus."""
    piece(c, lambda: (c.move_to(x - sx * 30, y - 22), c.curve_to(x - sx * 10, y - 34, x + sx * 30, y - 26, x + sx * 46, y - 6), c.line_to(x + sx * 46, y + 8), c.line_to(x - sx * 40, y + 8), c.curve_to(x - sx * 44, y - 4, x - sx * 40, y - 18, x - sx * 30, y - 22), c.close_path()), col, lw=3, shadow=False)
    c.rectangle(min(x - sx * 40, x + sx * 46), y + 1, 86, 8); c.set_source_rgb(0.96, 0.96, 0.95) if sum(col) < 1.5 else c.set_source_rgb(0.82, 0.82, 0.84); c.fill()
    for k in range(2):
        c.move_to(x - sx * (8 - k * 12), y - 27 + k * 2); c.line_to(x + sx * (2 + k * 12), y - 25 + k * 2)
        c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(3); c.stroke()


def _sneaker_side_v10(c, x, y, col, ink=INK):
    """v10 : COPIE LOCALE de persos.sneaker_side sans le trait courbe (virgule)."""
    piece(c, lambda: (c.move_to(x - 44, y - 6), c.curve_to(x - 46, y - 34, x - 20, y - 46, x + 4, y - 42), c.curve_to(x + 30, y - 32, x + 66, y - 24, x + 80, y - 8),
                      c.line_to(x + 80, y + 10), c.line_to(x - 44, y + 10), c.close_path()), col, lw=3, shadow=False)
    c.rectangle(x - 44, y + 1, 124, 9); c.set_source_rgb(*((0.95, 0.95, 0.94) if sum(col) < 1.5 else (0.8, 0.8, 0.82))); c.fill()


PS.sneaker = _sneaker_v10
PS.sneaker_side = _sneaker_side_v10


def _fade_in_y(c, y0, y1, draw):
    """v15 (Nora) : redessin d'un bout de bras qui apparaît en fondu vertical (transparent en y0, plein en y1) au lieu d'un clip
    rectangulaire : plus de changement de valeur à bord horizontal net en haut des manches."""
    c.push_group(); draw()
    c.set_operator(cairo.OPERATOR_DEST_IN)
    c.set_source(lg(0, y0, 0, y1, (0, 0, 0, 0, 0), (1, 0, 0, 0, 1))); c.paint()
    c.pop_group_to_source(); c.paint()


def person(c, p, t, shade=1.0, legs=True):
    """COPIE LOCALE (v8) de persos.person, pour ne pas toucher persos.py : contour des bras d'un seul tenant (plus d'anneau au coude),
    coude imposé (« fixe »), accessoires (sacoche, chaîne), téléphone tenu devant le menton (« tel_vocal")."""
    q = PS.pose(p, t)
    if "turn" in q:                                         # v19 : la pose peut tourner la tête de 3/4 (lu par persos.face via p["turn"])
        p0 = p.get("turn"); p["turn"] = q["turn"]
        try:
            return _person_turned(c, p, t, shade, legs)
        finally:
            if p0 is None:
                p.pop("turn", None)
            else:
                p["turn"] = p0
    return _person_turned(c, p, t, shade, legs)


def _person_turned(c, p, t, shade=1.0, legs=True):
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
    fit = PS.lit(p["fit"], shade); pants = PS.lit(p["pants"], shade * 1.12, 0.012); skin = p["skin"]
    sleeve = fit
    bulk = {"doudoune": 18, "coupevent": 6}.get(outfit, 0)
    sw = {"doudoune": (66, 58, 50), "coupevent": (58, 50, 44)}.get(outfit, (54, 48, 42))
    if legs:
        c.save(); c.scale(1, 0.18); PS.glow(c, 0, 0, 150, (0, 0, 0), 0.55); c.restore()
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
                c.set_source_rgba(*PS.ACCENTS.get(p["stripe"], (1, 1, 1)), 0.9); c.set_line_width(5); c.stroke()
            PS.folds(c, [((sx * 20, -150), (sx * 40, -130), (sx * 62, -140)), ((sx * 22, -80), (sx * 44, -64), (sx * 64, -76))], (0, 0, 0), 0.3, 3)
            PS.chain(c, [((ank[0], ank[1] - 6), (ank[0], ank[1] + 4), 60, 60)], PS.lit(pants, 0.85), 3)       # bas resserré
            if sx == 1 and q["kick"] > 0.25:                 # talon relevé : on voit le dessous de la basket
                PS.piece(c, lambda: PS.rrect(c, ank[0] - 26, ank[1] - 4, 52, 92, 22), PS.lit(p["shoes"], 0.9), lw=3, shadow=False)
                PS.piece(c, lambda: PS.rrect(c, ank[0] - 21, ank[1] + 6, 42, 78, 18), (0.86, 0.86, 0.84), lw=2.5, shadow=False)
                for yy in range(14, 80, 12):
                    c.move_to(ank[0] - 15, ank[1] + yy); c.line_to(ank[0] + 15, ank[1] + yy)
                c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(3); c.stroke()
            else:
                PS.sneaker(c, ank[0] + sx * 2, ank[1] + 32, sx, p["shoes"])
    # ---------- buste
    c.save(); c.translate(0, -262 + q["bounce"]); c.rotate(q["lean"]); c.translate(0, 262 - q["bounce"] * 0.5)
    SH = {-1: (-94 - bulk * 0.8, -440), 1: (94 + bulk * 0.8, -440)}
    L1, L2 = 114, 108
    front_fore, hands, outer_segs, uppers, arm_segs = [], {}, [], [], {}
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
        elif mode == "fixe":                                 # v8 : coude et main imposés (segments de longueur proche)
            el, hd = tg
        else:
            el, hd = PS.ik(SH[sx], tg, L1, L2, side=sx)
            if el[1] < SH[sx][1] + 70:                     # coude trop haut (aile) : on le pose dehors et bas, l'avant-bras remonte
                el = (sx * (122 + bulk), -362)
        upper = (SH[sx], el, sw[0], sw[1])
        fore = (el, hd, sw[1], sw[2])
        uppers.append(upper)
        arm_segs[sx] = (upper, fore)
        inside = abs(hd[0]) < 98 + bulk and hd[1] > -480
        _FORE[(round(hd[0]), round(hd[1]))] = el                 # 9 déc. : coude de chaque main (orientation de la main = axe de l'avant-bras)
        if mode in ("poche", "croise") or inside:
            front_fore.append((sx, mode, fore, hd))
        else:
            outer_segs.append(fore)
            front_fore.append((sx, mode, None, hd))
    if outfit not in ("doudoune", "sweat"):                  # capuche posée sur les épaules (v16 : plus sur le sweat, col rond)
        if p.get("hat") != "capuche":
            PS.piece(c, lambda: PS.ell(c, 0, -474, 76, 24), PS.lit(fit, 0.85), lw=3, shadow=False)
    PS.piece(c, lambda: PS.rrect(c, -23, -540, 46, 70, 14), PS.lit(skin, 0.86), lw=3, shadow=False)          # cou
    PS.ell(c, 0, -524, 24, 9); c.set_source_rgba(0, 0, 0, 0.3); c.fill()
    tp = lambda: PS.torso_path(c, bulk)
    c.save(); c.translate(5, 6); tp(); c.set_source_rgba(0, 0, 0, 0.3); c.fill(); c.restore()
    segs_all = uppers + outer_segs
    arms_path = lambda: [PS.seg_path(c, *sg) for sg in segs_all]
    PS.union(c, [tp, arms_path], fit)                            # un seul contour : buste + bras
    c.save(); tp(); c.clip()
    hi = PS.lit(fit, 1.0, 0.25)
    if outfit == "doudoune":                                 # matelassage
        for k, yy in enumerate(range(-452, -262, 40)):
            c.move_to(-140, yy + 8); c.curve_to(-60, yy + 20, 60, yy + 20, 140, yy + 8)
            c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(4); c.stroke()
            c.move_to(-80, yy + 22); c.curve_to(-30, yy + 28, 30, yy + 28, 80, yy + 22); c.set_source_rgba(*hi, 0.35); c.set_line_width(6); c.stroke()
        c.move_to(0, -478); c.line_to(0, -262); c.set_source_rgba(0, 0, 0, 0.5); c.set_line_width(3); c.stroke()
    elif outfit == "survet":
        c.move_to(0, -478); c.line_to(0, -262); c.set_source_rgba(*hi, 0.5); c.set_line_width(3); c.stroke()   # zip
        for sx in (-1, 1):
            if sx == -1 and p.get("phone_hand") and not legs:              # v15 : bande cachée sous le bras du téléphone (plus de « V » blanc)
                continue
            c.move_to(sx * 107, -420); c.curve_to(sx * 105, -370, sx * 98, -320, sx * 96, -262 if legs else -372)   # v11 : assis, la bande s'arrête avant la hanche
            c.set_source_rgba(*PS.ACCENTS.get(p.get("stripe") or "blanc"), 0.9); c.set_line_width(5); c.stroke()
    elif outfit == "coupevent":
        PS.folds(c, [((-80, -440), (-40, -400), (-70, -330)), ((70, -430), (30, -380), (60, -300)), ((-20, -360), (10, -340), (40, -360))], hi, 0.4, 4)
        c.move_to(0, -478); c.line_to(0, -262); c.set_source_rgba(0, 0, 0, 0.5); c.set_line_width(3); c.stroke()
    else:
        PS.folds(c, [((-70, -420), (-40, -400), (-20, -420)), ((40, -380), (60, -360), (86, -370))], hi, 0.3, 3)
    c.restore()
    for clipper in ("dehors", "bas"):                         # manches : partout sauf sur le haut du buste (pas d'épaulettes)
        c.save()
        if clipper == "dehors":
            c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.rectangle(-600, -900, 1200, 1400); tp(); c.clip(); c.set_fill_rule(cairo.FILL_RULE_WINDING)
        else:
            c.rectangle(-600, -460, 1200, 900); c.clip()
        arms_path()
        if clipper == "bas":                                  # v14 (Nora) : plus de bord horizontal net, la manche se fond en dégradé
            g_ = cairo.LinearGradient(0, -470, 0, -380); g_.add_color_stop_rgba(0, *sleeve, 0); g_.add_color_stop_rgba(1, *sleeve, 1); c.set_source(g_)
        else:
            c.set_source_rgb(*sleeve)
        c.fill()
        c.restore()
    # v8 : contour des manches d'un seul tenant par bras (haut du bras + avant-bras soudés), puis on remplit par-dessus :
    # le bout arrondi du haut du bras ne laisse plus de cercle au coude (l'« anneau au coude »).
    c.save(); c.rectangle(-600, -445, 1200, 900); c.clip()
    for sx in (-1, 1):
        segs = [arm_segs[sx][0]] + ([arm_segs[sx][1]] if arm_segs[sx][1] in outer_segs else [])
        for sg in segs:
            PS.seg_path(c, *sg)
        c.set_source(lg(0, -440, 0, -400, (0, *PS.INK, 0), (1, *PS.INK, 0.8))); c.set_line_width(6)   # v15 : trait qui apparaît en fondu; c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
        for sg in segs:
            PS.seg_path(c, *sg)
        g_ = cairo.LinearGradient(0, -430, 0, -360); g_.add_color_stop_rgba(0, *sleeve, 0); g_.add_color_stop_rgba(1, *sleeve, 1)   # v15 : fondu plus long
        c.set_source(g_); c.fill()
    c.restore()
    # v10 : le modelé latéral (côtés plus sombres) passe APRÈS les manches, sur buste + bras d'un seul tenant :
    # plus d'aplat d'épaule à bord horizontal net.
    c.save(); tp(); arms_path(); c.clip()
    g = cairo.LinearGradient(-150 - bulk, 0, 150 + bulk, 0)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.3); g.add_color_stop_rgba(0.32, 0, 0, 0, 0); g.add_color_stop_rgba(0.7, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.25)
    c.set_source(g); c.paint(); c.restore()
    xs = [x for sg in segs_all for x in (sg[0][0], sg[1][0])] + [-110 - bulk, 110 + bulk]
    PS.rim(c, lambda: (tp(), arms_path()), min(xs) - 25, max(xs) + 25, 1.3, 0.12)       # liseré sur toute la silhouette
    if back:
        c.move_to(0, -478); c.line_to(0, -300); c.set_source_rgba(0, 0, 0, 0.3); c.set_line_width(3); c.stroke()    # couture du dos
        if outfit != "doudoune":
            PS.piece(c, lambda: PS.ell(c, 0, -470, 70, 34), PS.lit(fit, 1.1), lw=3, shadow=False)                        # capuche rabattue dans le dos
    if outfit == "doudoune":                                 # col montant
        PS.piece(c, lambda: (c.move_to(-50, -470), c.curve_to(-54, -512, 54, -512, 50, -470), c.curve_to(26, -460, -26, -460, -50, -470), c.close_path()), PS.lit(fit, 1.15), lw=3, shadow=False)
    elif outfit == "survet":
        PS.piece(c, lambda: (c.move_to(-40, -478), c.line_to(-34, -502), c.line_to(34, -502), c.line_to(40, -478), c.curve_to(18, -470, -18, -470, -40, -478), c.close_path()), PS.lit(fit, 1.1), lw=3, shadow=False)
    elif outfit == "sweat" and not back:                     # v16 (Nora) : col rond simple en bord-côte, sans cordons ni encolure de capuche
        crew = lambda: (c.move_to(-40, -486), c.curve_to(-30, -452, 30, -452, 40, -486), c.line_to(30, -488),
                        c.curve_to(22, -466, -22, -466, -30, -488), c.close_path())
        PS.piece(c, crew, PS.lit(fit, 1.18, 0.01), lw=3, shadow=False)
        c.save(); crew(); c.clip()
        for k in range(-6, 7):                                                    # côtes du col
            c.move_to(k * 5.6, -490); c.line_to(k * 6.4, -450)
        c.set_source_rgba(0, 0, 0, 0.22); c.set_line_width(1.6); c.stroke(); c.restore()
    elif not back:
        c.move_to(-34, -482); c.curve_to(-22, -452, 22, -452, 34, -482); c.set_source_rgb(*PS.INK); c.set_line_width(4); c.stroke()
    if p.get("chaine") and not back:                         # v8 : fine chaîne argentée
        c.move_to(-30, -486); c.curve_to(-26, -440, 26, -440, 30, -486); c.set_source_rgb(*PS.INK); c.set_line_width(6); c.stroke()
        c.move_to(-30, -486); c.curve_to(-26, -440, 26, -440, 30, -486); c.set_source_rgb(0.82, 0.84, 0.88); c.set_line_width(3); c.stroke()
    if p.get("sacoche") and not back:                        # v8 : sacoche en bandoulière (épaule gauche -> hanche droite), sans marque
        sc_ = p["sacoche"]
        c.move_to(-78, -462); c.curve_to(-30, -420, 30, -370, 70, -330); c.set_source_rgb(*PS.INK); c.set_line_width(17); c.stroke()
        c.move_to(-78, -462); c.curve_to(-30, -420, 30, -370, 70, -330); c.set_source_rgb(*sc_); c.set_line_width(11); c.stroke()
        PS.piece(c, lambda: PS.rrect(c, 34, -352, 86, 62, 12), PS.lit(sc_, 1.1), lw=3, shadow=False)
        c.move_to(40, -332); c.line_to(114, -332); c.set_source_rgba(0.75, 0.77, 0.82, 0.8); c.set_line_width(2.5); c.stroke()     # fermeture éclair
        PS.circle(c, 104, -332, 4); c.set_source_rgb(0.78, 0.8, 0.85); c.fill()
    pocket = lambda: (c.move_to(-58, -338), c.curve_to(-30, -344, 30, -344, 58, -338), c.curve_to(70, -314, 80, -292, 86, -270), c.line_to(-86, -270), c.curve_to(-80, -292, -70, -314, -58, -338), c.close_path())
    back = p.get("back", False)
    if outfit == "sweat" and not back and p.get("kangourou"):   # v16 : col rond = plus de poche kangourou (lecture « sweat à capuche »)
        PS.piece(c, pocket, PS.lit(fit, 0.95), lw=2.6, shadow=False)
    # avant-bras devant le buste + mains
    for (sx, mode, fore, hd) in front_fore:
        if back and mode == "poche":
            continue
        grip_arm = (p.get("phone_hand") and sx == -1) or (q["prop"] == "tel_vocal" and sx == 1)
        if fore is not None and grip_arm:                    # v15 : bras du téléphone dessiné une seule fois, par _phone_grip (manchette ouverte)
            pass
        elif fore is not None:                               # v8 : avant-bras soudé au haut du bras (pas de demi-cercle au coude)
            def arm_(sx=sx, fore=fore):
                (sh_, el_, _, _), (_, hd_, _, _) = arm_segs[sx][0], fore
                c.move_to(*el_); c.line_to((sh_[0] + el_[0]) / 2, (sh_[1] + el_[1]) / 2); c.line_to(el_[0] - sx * 44, el_[1] - 10)
                c.line_to((el_[0] + hd_[0]) / 2, (el_[1] + hd_[1]) / 2); c.close_path()
                c.set_source_rgb(*sleeve); c.fill()                   # v15 : creux du coude comblé (plus de trou entre bras et buste)
                PS.chain(c, [arm_segs[sx][0], fore], sleeve)
            _fade_in_y(c, -440, -400, arm_)                           # v15 (Nora) : fondu, plus de bord horizontal
        if mode == "poche":
            if outfit == "sweat":
                continue
            PS.ell(c, hd[0], hd[1] + 6, 26, 14); c.set_source_rgba(0, 0, 0, 0.5); c.fill()           # main dans la poche du blouson
            continue
        if mode == "croise":
            continue
        PS.draw_hand(c, hd[0], hd[1], skin, sx)
        hands[sx] = hd
    if outfit == "sweat" and not back and p.get("kangourou") and any(m == "poche" for (_, m, _, _) in front_fore):
        PS.piece(c, pocket, PS.lit(fit, 0.95), lw=2.6, shadow=False)
        for sx in (-1, 1):
            c.move_to(sx * 58, -338); c.curve_to(sx * 70, -314, sx * 80, -292, sx * 86, -270); c.set_source_rgba(0, 0, 0, 0.45); c.set_line_width(7); c.stroke()
    if any(m == "croise" for (_, m, _, _) in front_fore):     # bras croisés : manches qui se chevauchent
        for sx in (-1, 1):
            PS.chain(c, [((sx * 116, -352), (-sx * 64, -372 + sx * 14), sw[1], sw[2])], PS.lit(fit, 1.1 if sx > 0 else 1.0))
    if outfit != "doudoune":
        bw_ = 100 if legs else p.get("spread", 60) + 16                 # v11 : assis, bas de veste pas plus large que les cuisses (plus de bloc à la hanche)
        PS.piece(c, lambda: PS.rrect(c, -bw_, -286, 2 * bw_, 28, 10), PS.lit(fit, 0.8), lw=2.6, shadow=False)
    if p.get("apron"):
        PS.piece(c, lambda: (c.move_to(-62, -440), c.line_to(62, -440), c.line_to(80, -150), c.line_to(-80, -150), c.close_path()), (0.95, 0.95, 0.93), lw=3, shadow=False)
    # accessoires tenus
    pr = q["prop"]
    if pr == "tel" and len(hands) == 2:
        h = ((hands[-1][0] + hands[1][0]) / 2, (hands[-1][1] + hands[1][1]) / 2 - 14)
        PS.piece(c, lambda: PS.rrect(c, h[0] - 24, h[1] - 50, 48, 84, 9), (0.08, 0.08, 0.1), lw=3, shadow=False)
        c.rectangle(h[0] - 19, h[1] - 44, 38, 72); c.set_source_rgb(0.6, 0.82, 1); c.fill()
        for sx in (-1, 1):
            PS.draw_hand(c, h[0] + sx * 20, h[1] + 22, skin, sx, 21)
    elif pr == "clope" and p.get("role") == "clope":
        pass                                                      # 9 déc. : la main de la clope est dessinée après le bras redessiné (_smoker_hand)
    elif pr in ("vape", "clope", "roulee") and 1 in hands and hands[1][1] > -455:
        h = hands[1]
        if pr == "vape":
            PS.piece(c, lambda: PS.rrect(c, h[0] - 10, h[1] - 62, 20, 62, 9), (0.15, 0.15, 0.2), lw=3, shadow=False)
            PS.glow(c, h[0], h[1] - 62, 18, (0.5, 0.9, 1), 0.5)
        else:
            PS._cig(c, (h[0] - 2, h[1] - 6), (h[0] + 52, h[1] - 22), t, leaf=(pr == "roulee"))
        PS.draw_hand(c, h[0], h[1], skin, 1)                      # les doigts par-dessus : tenue, pas transpercée
    elif pr == "tel_vocal" and 1 in hands:                   # v8 : il envoie un vocal, téléphone debout sous le menton, dos vers nous
        h = hands[1]
        _phone_grip(c, skin, 1, 22, -2, 38, h[0] - 4, h[1] - 40, -0.12, arm_segs[1][0][0], arm_segs[1][1][0], sleeve, sw,
                    phone=lambda c: _tel_dos(c, -22, -44, 44, 84))   # 9 déc. : tél tenu par mains.py (paume sur la tranche, doigts sur la coque)
    elif pr == "tel_oreille" and 1 in hands:
        PS.piece(c, lambda: PS.rrect(c, hands[1][0] - 22, hands[1][1] - 40, 30, 70, 8), (0.08, 0.08, 0.1), lw=2.5, shadow=False)
        PS.draw_hand(c, hands[1][0], hands[1][1], skin, 1)
    elif pr == "couteau" and 1 in hands:
        h = hands[1]
        PS.piece(c, lambda: (c.move_to(h[0], h[1] - 10), c.line_to(h[0] + 90, h[1] - 30), c.line_to(h[0] + 92, h[1] - 14), c.line_to(h[0], h[1] + 6), c.close_path()), (0.82, 0.84, 0.88), lw=2.5, shadow=False)
        PS.draw_hand(c, h[0], h[1], skin, 1)
    if p.get("role") == "clope" and 1 in arm_segs:                # v13 (Nora) : avant-bras de la clope détaché du buste (noir un peu moins noir + contour)
        PS.chain(c, [arm_segs[1][0], arm_segs[1][1]], PS.lit(sleeve, 1.6, 0.075))   # v14 (Nora) : épaule + coude arrondi + avant-bras, d'un tenant
        if 1 in hands and hands[1][1] > -440:
            _smoker_hand(c, hands[1], arm_segs[1][1][0], q.get("up", 0.0), skin)
    # ---------- tête
    ball = q["ball"]
    if ball and ball[2]:
        PS._ball(c, ball[0], ball[1], t)
    R, hx, hy = 64, q.get("hx", 0.0), -566                    # v16 : petit décalage de tête (elle se tourne vers quelqu'un)
    c.save(); c.translate(hx, hy + 40); c.rotate(q["tilt"] + p.get("head_lean", 0.0)); c.translate(-hx, -(hy + 40))
    PS.headwear(c, p, hx, hy, R, False)
    if p.get("back"):
        for sx in (-1, 1):
            PS.piece(c, lambda sx=sx: PS.ell(c, hx + sx * R * 0.97, hy + R * 0.08, R * 0.15, R * 0.24), PS.lit(skin, 0.85), lw=3, shadow=False)
        PS.piece(c, lambda: head_path(c, hx, hy, R), PS.lit(skin, 0.85), lw=3.5, shadow=False)
        c.save(); head_path(c, hx, hy, R); c.clip()
        c.move_to(hx - 2 * R, hy - 2 * R); c.line_to(hx + 2 * R, hy - 2 * R); c.line_to(hx + 2 * R, hy + R * 0.6)
        c.curve_to(hx + R * 0.5, hy + R * 0.95, hx - R * 0.5, hy + R * 0.95, hx - 2 * R, hy + R * 0.6); c.close_path()
        c.set_source_rgb(*p["hc"]); c.fill()
        for k in range(-5, 6):                                                     # texture de la coupe
            c.move_to(hx + k * R * 0.17, hy - R * 0.9); c.line_to(hx + k * R * 0.19, hy + R * 0.7)
        c.set_source_rgba(*PS.lit(p["hc"], 1.0, 0.15), 0.3); c.set_line_width(2.5); c.stroke()
        c.restore()
        PS.rim(c, lambda: head_path(c, hx, hy, R), hx - R, hx + R)
        if p.get("hat") == "capuche":
            PS.headwear(c, p, hx, hy, R, False)
            c.move_to(hx, hy - R * 1.42); c.line_to(hx, hy + R * 0.9); c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(4); c.stroke()
        elif p.get("hat") in ("bonnet", "casquette", "casquette_dos"):
            PS.headwear(c, p, hx, hy, R, True)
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
            PS.glow(c, hx, hy + 20, 100, (0.5, 0.78, 1), 0.25)
        if q["prop"] == "tel_vocal":                          # v8 : l'écran (tourné vers lui) éclaire le bas de son visage
            c.save(); c.set_operator(cairo.OPERATOR_ADD); PS.glow(c, hx + 10, hy + 50, 90, (0.55, 0.62, 1), 0.2); c.restore()
        if p["role"] == "listener":                          # v15 (Jade) : un vrai casque (arceau + oreillettes), plus de fil d'écouteurs en trop
            c.save(); c.translate(hx, hy + R * 0.12); c.scale(R * 1.07, R * 1.22)
            c.arc(0, 0, 1, math.pi + 0.08, 2 * math.pi - 0.08); c.restore()
            c.set_source_rgb(*PS.INK); c.set_line_width(13); c.stroke_preserve()
            c.set_source_rgb(0.2, 0.2, 0.23); c.set_line_width(7); c.stroke()          # v17 (Nora) : casque noir mat / gris foncé (plus d'accent blanc)
            for sx in (-1, 1):
                PS.piece(c, lambda sx=sx: PS.rrect(c, hx + sx * R * 1.0 - 12, hy - R * 0.08, 24, 40, 10), (0.16, 0.16, 0.19), lw=2.8, shadow=False)
                PS.ell(c, hx + sx * R * 1.0 + sx * 3, hy + R * 0.08 + 6, 4, 11); c.set_source_rgba(0.42, 0.44, 0.5, 0.55); c.fill()   # reflet discret
    c.restore()
    if pr == "clope" and p.get("role") == "clope" and 1 in hands and hands[1][1] <= -440:   # 9 déc. : main levée, filtre aux lèvres
        _smoker_hand(c, hands[1], arm_segs[1][1][0], q.get("up", 0.0), skin)
    elif pr in ("vape", "clope", "roulee") and 1 in hands and hands[1][1] <= -455:     # main à la bouche : devant le visage
        h = hands[1]
        if pr == "vape":
            PS.piece(c, lambda: PS.rrect(c, 8, -540, h[0] - 4, 18, 8), (0.15, 0.15, 0.2), lw=3, shadow=False)
        else:
            PS._cig(c, (14, -530), (h[0] + 36, h[1] - 8), t, leaf=(pr == "roulee"))
        PS.draw_hand(c, h[0], h[1], skin, 1)
    if p.get("phone_hand") and -1 in hands and not p.get("back"):
        ph_ = hands[-1]
        c.save()                                              # v15 (Jade) : casque sans fil (plus de fil blanc qui pendouille); c.set_operator(cairo.OPERATOR_ADD)                    # halo de l'écran (tourné vers lui)
        PS.glow(c, ph_[0] + 4, ph_[1] - 30, 120, (0.55, 0.6, 1.0), 0.32)
        PS.glow(c, 0, -520, 150, (0.5, 0.55, 1.0), 0.06)                    # v14 (Nora) : moins de bleu sur la peau orangée (visage « saumon »)
        c.restore()
        _phone_grip(c, skin, -1, 22, -4, 38, ph_[0], ph_[1] - 14, -0.25, arm_segs[-1][0][0], arm_segs[-1][1][0], sleeve, sw,
                    phone=lambda c: _tel_dos(c, -22, -40, 44, 80, sheen=True))   # 9 déc. : tél tenu par mains.py
    if ball and not ball[2]:
        PS._ball(c, ball[0], ball[1], t)
    c.restore(); c.restore()


def rim_light(c, pat, lx, ly, col, a, r0=200, r1=1100, cx=None, cy=None, w=6, fill=0.0):
    """v13 (Jade, Nora) : lumière colorée d'une VRAIE source (néon rose, croix verte, hublots) sur un perso déjà dessiné (pat).
    Liseré sur le bord de la silhouette tourné vers la source (on décale la silhouette à l'opposé et on la retire),
    plus un très léger voile (fill) sur tout le perso. L'intensité baisse avec la distance à la source."""
    k = a
    g = cairo.RadialGradient(lx, ly, r0, lx, ly, r1)
    g.add_color_stop_rgba(0, *col, k); g.add_color_stop_rgba(0.5, *col, 0.55 * k); g.add_color_stop_rgba(1, *col, 0)
    if fill > 0:
        c.save(); c.set_operator(cairo.OPERATOR_ADD)
        g2 = cairo.RadialGradient(lx, ly, r0, lx, ly, r1)
        g2.add_color_stop_rgba(0, *col, fill); g2.add_color_stop_rgba(1, *col, 0)
        c.set_source(g2); c.mask(pat); c.restore()
    if cx is None:
        return
    dx, dy = cx - lx, cy - ly
    n = math.hypot(dx, dy) or 1.0
    c.push_group()
    c.set_source(g); c.mask(pat)
    c.save(); c.translate(w * dx / n, w * dy / n); c.set_operator(cairo.OPERATOR_DEST_OUT); c.set_source_rgba(0, 0, 0, 1); c.mask(pat); c.restore()
    c.pop_group_to_source(); c.paint()


PINK = (1, 0.42, 0.74)
SIGN_L = (1300, 650)                    # enseigne néon rose
CROSS_L = (1910, 905)                   # croix verte de la pharmacie (dehors, derrière la vitrine)
GREEN = (0.3, 1, 0.55)
AMBER = (1, 0.62, 0.3)


BLUE_COLD = (0.48, 0.68, 1.0)
RIM_PINK = (1, 0.5, 0.8)


def _solid(c, pat, box):
    """v15 : masque « plein » d'une silhouette (alpha seuillé) dans la zone box (x0, y0, x1, y1, repère courant).
    Les ombres douces au sol et le halo, semi-transparents, n'en font pas partie : le liseré ne suit que le bord du perso.
    Renvoie (surface, ox, oy) : la surface est en pixels de la cible, son coin est au pixel (ox, oy)."""
    tgt = c.get_group_target()
    dox, doy = tgt.get_device_offset()
    pts = [c.user_to_device(x, y) for x in (box[0], box[2]) for y in (box[1], box[3])]
    x0 = int(max(0, min(p_[0] for p_ in pts) + dox - 4)); y0 = int(max(0, min(p_[1] for p_ in pts) + doy - 4))
    try:
        tw, th = tgt.get_width(), tgt.get_height()
    except Exception:
        tw, th = 4000, 4000
    x1 = int(min(tw, max(p_[0] for p_ in pts) + dox + 4)); y1 = int(min(th, max(p_[1] for p_ in pts) + doy + 4))
    if x1 - x0 < 2 or y1 - y0 < 2:
        return None
    img = cairo.ImageSurface(cairo.FORMAT_ARGB32, x1 - x0, y1 - y0)
    ic = cairo.Context(img); ic.translate(dox - x0, doy - y0); ic.transform(c.get_matrix()); ic.set_source(pat); ic.paint()
    img.flush()
    a = np.ndarray((img.get_height(), img.get_stride() // 4), np.uint32, img.get_data())
    al = (a >> 24).astype(np.int32)
    sol = al > 200
    for _ in range(2):                                                # fermeture : bouche les fentes d'anticrénelage entre deux pièces
        d = sol.copy(); d[1:] |= sol[:-1]; d[:-1] |= sol[1:]; d[:, 1:] |= sol[:, :-1]; d[:, :-1] |= sol[:, 1:]; sol = d
    for _ in range(2):
        e = sol.copy(); e[1:] &= sol[:-1]; e[:-1] &= sol[1:]; e[:, 1:] &= sol[:, :-1]; e[:, :-1] &= sol[:, 1:]; sol = e
    soft = np.clip((al - 170) * 255 // 85, 0, 255)                     # bord anticrénelé (les ombres au sol, alpha <= 0.65, restent à 0)
    v = np.where(sol & (al <= 200), 255, soft).astype(np.uint32)
    a[:] = (v << 24) | (v << 16) | (v << 8) | v
    img.mark_dirty()
    return img, x0 - dox, y0 - doy


def _wobble(seed, n=13):
    r = random.Random(seed)
    return [r.uniform(0.25, 1.0) for _ in range(n)]


def two_tone_rim(c, pat, p, t, box, pink_from, k=1.0, top_boost=0.0):
    """v15 (Jade, Nora) : liseré de lumière FRANC et VARIÉ : rose du néon d'un côté, bleu froid (vitrine / nuit) de l'autre.
    Largeur et force changent le long du corps (épaules, bras, jambes plus marqués, coupures par endroits) : pas un contour de filtre.
    pink_from = -1 : rose à gauche du perso, +1 : à droite. box = zone du perso (repère courant)."""
    m = _solid(c, pat, box)
    if m is None:
        return
    img, ox, oy = m
    y0, y1 = box[1], box[3]
    seed = int(p.get("seed", 1) * 1000)
    rr = random.Random(seed)
    # v16 (Nora : « encore uniforme, effet de filtre ») : chaque côté a SA variation (plus de stops, vrais trous), sa largeur propre
    # par perso, et une pente : le rose (enseigne, en hauteur) est fort sur la tête et les épaules et s'éteint vers les jambes ;
    # le bleu (vitrine, rue) est faible en haut et monte vers les jambes. Le trait fin lui-même s'interrompt.
    for side, col, a0, wide, slope in ((pink_from, RIM_PINK, 0.95, 7.0 * rr.uniform(0.8, 1.25), -0.6), (-pink_from, BLUE_COLD, 0.8, 5.0 * rr.uniform(0.75, 1.3), 0.55)):
        r2 = random.Random(seed + (17 if side > 0 else 41))
        n = 23
        wob = []
        for i in range(n):
            v = r2.uniform(0.0, 1.0)
            wob.append(0.0 if v < 0.18 else (0.35 + 0.65 * v) if v < 0.8 else 1.0)       # trous francs, plages moyennes, pics
        for (w, aa) in ((wide * 0.45, 1.0), (wide, 0.55)):            # trait fin + trait large qui varie
            ddx, ddy = c.user_to_device_distance(-side * w, w * 0.35)
            c.push_group()
            c.save(); c.identity_matrix()
            c.set_source_rgba(*col, a0 * aa * k); c.mask_surface(img, ox, oy)
            c.set_operator(cairo.OPERATOR_DEST_OUT); c.set_source_rgba(0, 0, 0, 1); c.mask_surface(img, ox + ddx, oy + ddy)
            c.restore()
            c.set_operator(cairo.OPERATOR_DEST_IN)                    # variation le long du corps
            g = cairo.LinearGradient(0, y0, 0, y1)
            for i, v in enumerate(wob):
                u = i / (n - 1)
                v = v if aa < 1 else 0.15 + 0.85 * v                  # le trait fin garde un fil très faible dans les trous
                v *= max(0.15, 1 + slope * (u - 0.35) * 1.6)           # pente haut / bas propre à chaque couleur
                if u < 0.12:
                    v = min(1.0, v + top_boost)
                if u > 0.9:
                    v *= (1 - u) / 0.1                                  # s'éteint vers le sol
                g.add_color_stop_rgba(u, 0, 0, 0, min(1.0, v))
            c.set_source(g); c.paint()
            c.pop_group_to_source(); c.paint()


def person_rims(c, p, t, pat):
    """v13 : chaque perso reçoit la couleur des sources proches (Jade : « faire déborder le rose, le vert, le chaud sur les persos »)."""
    k = min(1.0, lights_k(t))
    x, y, s_ = p["x"], p["y"], p["s"]
    cy = y - 380 * s_
    for (lx, ly, col, a, r1, f) in p.get("rims", ()):
        rim_light(c, pat, lx, ly, col, a * k, 150, r1, x, cy, 6 * s_, f * k)


def person_any(c, p, t, shade=1.0):
    _FOLD["on"] = p.get("role")
    s_ = p["s"]                                                     # v9 : ombre de contact + ombre portée vers l'avant (néons au plafond, derrière)
    gshadow(c, p["x"], p["y"] + 4, 125 * s_, 20 * s_, 0.5)
    gshadow(c, p["x"] + 10 * s_, p["y"] + 34 * s_, 105 * s_, 34 * s_, 0.24)
    c.push_group()
    lit_group(c, lambda: person(c, p, t, shade), p["y"] - 640 * p["s"], p["y"], p.get("side"))
    pat = c.pop_group()
    c.set_source(pat); c.paint()
    s_ = p["s"]
    box = (p["x"] - 260 * s_, p["y"] - 680 * s_, p["x"] + 260 * s_, p["y"] + 20 * s_)
    two_tone_rim(c, pat, p, t, box, 1 if p["x"] < SIGN_L[0] else -1, min(1.0, lights_k(t)))   # v15 : rose côté enseigne, bleu de l'autre
    _FOLD["on"] = None


SEAT_KNEE_Y = 46                       # v10 : genou au bord avant de l'assise (le bord avant du banc est à +36), un peu devant
SEAT_FLOOR_DY = 30                     # v10 : pieds un peu devant le banc, donc un peu plus bas à l'écran


def _seated_leg(c, p, sx, kx, dy, dx, floor, pants):
    """Tibia vertical du genou jusqu'à la cheville, basket à plat. dy > 0 : pied un peu avancé, dy < 0 : un peu ramené."""
    ank = (kx + dx, floor - 44 + dy)
    gshadow(c, ank[0] + sx * 4, floor + 2 + dy, 60, 10, 0.65)
    PS.chain(c, [((kx, SEAT_KNEE_Y + 6), (ank[0], ank[1] - 18), 58, 52)], PS.lit(pants, 0.82))   # tibia : face avant verticale, moins éclairée que la cuisse
    piece(c, lambda: rrect(c, ank[0] - 26, ank[1] - 24, 52, 36, 5), PS.lit(pants, 0.82), lw=3, shadow=False)   # v12 : bas de jambe droit (plus de dôme)
    c.move_to(ank[0] - 24, ank[1] - 2); c.line_to(ank[0] + 24, ank[1] - 2); c.set_source_rgba(0, 0, 0, 0.35); c.set_line_width(3); c.stroke()
    PS.sneaker(c, ank[0] + sx * 2, ank[1] + 32, sx, p["shoes"])


def seated_legs(c, p, shade):
    """v10 : partie ARRIÈRE des jambes assises (dessinée avant le buste) : tibias verticaux + baskets à plat.
    Les cuisses sont dessinées APRÈS le buste (seated_thighs) : elles avancent vers nous, posées sur l'assise."""
    pants = PS.lit(p["pants"], shade * 1.1, 0.01)
    sp = p.get("spread", 60)
    floor = BENCH_FLOOR / p["s"] + SEAT_FLOOR_DY
    feet = {"affale": {-1: (22, -10), 1: (4, 6)}, "adosse": {-1: (-10, 0), 1: (16, 6)}, "pose": {-1: (6, 0), 1: (-4, 4)}}.get(p.get("legs"), {-1: (0, 0), 1: (0, 0)})
    for sx in (-1, 1):
        dy, dx = feet[sx]
        _seated_leg(c, p, sx, sx * sp, dy, sx * dx, floor, pants)


def seated_thighs(c, p, shade):
    """v10 : cuisses en raccourci POSÉES SUR l'assise : elles sortent de sous le bas du blouson et viennent vers nous jusqu'au genou,
    qui déborde un peu le bord avant de l'assise. Le dessus de la cuisse est éclairé par les néons (plus clair que le tibia) : on la lit."""
    pants = PS.lit(p["pants"], shade * 1.1, 0.01)
    sp = p.get("spread", 60)
    y0 = p.get("slump", 0) - 8
    c.push_group()
    ky = SEAT_KNEE_Y - 6
    for sx in (-1, 1):                                                          # v11 : ombre de contact douce sur le bord de l'assise, sous le genou
        kx = sx * sp
        gshadow(c, kx + sx * 4, SEAT_KNEE_Y + 4, 52, 13, 0.55)
        gshadow(c, kx + sx * 34, 18, 38, 11, 0.5)                                # côté extérieur de la cuisse, sur l'assise (10 déc. : plus marquée)
    floor = BENCH_FLOOR / p["s"] + SEAT_FLOOR_DY
    feet = {"affale": {-1: (22, -10), 1: (4, 6)}, "adosse": {-1: (-10, 0), 1: (16, 6)}, "pose": {-1: (6, 0), 1: (-4, 4)}}.get(p.get("legs"), {-1: (0, 0), 1: (0, 0)})
    for sx in (-1, 1):
        kx, ax = sx * sp, sx * (sp - 22)
        # v15 (Nora) : cuisse moins raide. Bord extérieur bombé (muscle), bord intérieur légèrement creusé, rotule arrondie ;
        # sous le genou la forme suit la PENTE du tibia jusqu'à ky + 64, à la même largeur et avec le même trait que lui :
        # plus de décrochement entre genou et tibia.
        dy_f, dx_f = feet[sx]
        tdx = sx * dx_f / max(1.0, (floor - 44 + dy_f - 18) - (SEAT_KNEE_Y + 6))     # pente du tibia (dx par px)
        tib = PS.lit(pants, 0.82)
        yb = ky + 64
        xb = kx + tdx * (yb - SEAT_KNEE_Y - 6)
        xk = kx + tdx * (ky + 16 - SEAT_KNEE_Y - 6)
        o = sx                                                                  # côté extérieur
        def side(e, kx=kx, ax=ax, xk=xk, xb=xb):                                # un bord, de la hanche au bas (e = +1 / -1)
            bulge = 9 if e == o else 2                                  # 10 déc. (Noë : « cuisses plates ») : contour qui gonfle un peu
            c.line_to(ax + e * 34, y0 - 10)
            c.curve_to(ax + e * (34 + bulge), y0 + 14, kx + e * (32 + bulge), ky - 18, kx + e * 32, ky - 2)
            c.curve_to(kx + e * 32, ky + 10, xk + e * 29, ky + 12, xk + e * 29, ky + 22)
            c.line_to(xb + e * 29, yb)
        def leg_front(kx=kx, ax=ax):                                     # cuisse + haut du tibia, un seul tenant
            c.move_to(ax - 34, y0 - 10); side(-1)
            c.line_to(xb + 29, yb)
            # remonte par l'autre bord (même tracé, à l'envers)
            c.line_to(xk + 29, ky + 22); c.curve_to(xk + 29, ky + 12, kx + 32, ky + 10, kx + 32, ky - 2)
            bulge = 9 if o == 1 else 2
            c.curve_to(kx + (32 + bulge), ky - 18, ax + (34 + bulge), y0 + 14, ax + 34, y0 - 10)
            c.close_path()
        def top(kx=kx, ax=ax):                                           # dessus de la cuisse (éclairé), bord avant = rotule arrondie
            c.save(); leg_front(); c.clip()
            c.move_to(ax - 60, y0 - 14); c.line_to(ax + 60, y0 - 14); c.line_to(kx + 50, ky - 4)
            c.curve_to(kx + 30, ky + 10, kx - 30, ky + 10, kx - 50, ky - 4); c.close_path()
            c.set_source(lg(0, y0 - 10, 0, ky + 10, (0, *PS.lit(pants, 1.55, 0.03)), (0.7, *PS.lit(pants, 1.2, 0.015)), (1, *tib))); c.fill()
            c.restore()
        c.set_source_rgb(*INK); c.set_line_width(7); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_BUTT)
        for e in (-1, 1):                                                       # trait des deux bords (même épaisseur que le tibia)
            c.move_to(ax + e * 34, y0 - 10); side(e); c.stroke()
        leg_front(); c.set_source_rgb(*tib); c.fill()
        top()
        c.save(); leg_front(); c.clip()
        # 10 déc. (Noë : « les cuisses sont plates ») : VOLUME. La cuisse est un cylindre couché qui vient vers nous :
        # 1) modelé en travers (bords sombres, dessus clair), le bord extérieur (dessous de la cuisse) plus sombre ;
        mx = (ax + kx) / 2
        c.save(); c.rectangle(-400, y0 - 20, 800, ky + 12 - (y0 - 20)); c.clip()
        g = cairo.LinearGradient(mx - sx * 40, 0, mx + sx * 44, 0)              # de l'intérieur vers l'extérieur
        g.add_color_stop_rgba(0, 0, 0, 0.02, 0.42); g.add_color_stop_rgba(0.22, 0, 0, 0.02, 0.0)
        g.add_color_stop_rgba(0.6, 0, 0, 0.02, 0.0); g.add_color_stop_rgba(1, 0, 0, 0.02, 0.62)
        c.set_source(g); c.paint(); c.restore()
        # 2) reflet léger du néon sur le dessus arrondi, le long de l'axe hanche -> genou (dégradé doux, pas un trait)
        c.save(); c.translate((ax + kx) / 2 - sx * 4, (y0 + ky) / 2 - 8); c.rotate(math.atan2(ky - y0, kx - ax) - math.pi / 2)
        c.scale(13, 30); g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
        g.add_color_stop_rgba(0, 0.72, 0.82, 1, 0.16); g.add_color_stop_rgba(1, 0.72, 0.82, 1, 0)
        c.set_source(g); c.arc(0, 0, 1, 0, 2 * math.pi); c.fill(); c.restore()
        # 3) genou qui fait une forme : rotule bombée (lumière) et ombre portée dessous, creux de chaque côté
        g = cairo.RadialGradient(kx - sx * 3, ky - 6, 0, kx - sx * 3, ky - 6, 22)
        g.add_color_stop_rgba(0, 0.72, 0.82, 1, 0.2); g.add_color_stop_rgba(1, 0.72, 0.82, 1, 0)
        c.set_source(g); c.arc(kx - sx * 3, ky - 6, 22, 0, 2 * math.pi); c.fill()
        c.move_to(kx - 27, ky + 5); c.curve_to(kx - 12, ky + 15, kx + 12, ky + 15, kx + 27, ky + 5)              # dessous de rotule
        c.set_source_rgba(0, 0, 0.02, 0.38); c.set_line_width(7); c.stroke()
        g = cairo.LinearGradient(0, ky + 6, 0, ky + 34)                                                        # ombre sous le genou, sur le tibia
        g.add_color_stop_rgba(0, 0, 0, 0.02, 0.45); g.add_color_stop_rgba(1, 0, 0, 0.02, 0.0)
        c.set_source(g); c.rectangle(-400, ky + 6, 800, 28); c.fill()
        # 4) pli de l'aine : la cuisse sort du bassin, ombre en haut côté intérieur
        g = cairo.RadialGradient(ax - sx * 30, y0 - 6, 0, ax - sx * 30, y0 - 6, 34)
        g.add_color_stop_rgba(0, 0, 0, 0.02, 0.55); g.add_color_stop_rgba(1, 0, 0, 0.02, 0)
        c.set_source(g); c.arc(ax - sx * 30, y0 - 6, 34, 0, 2 * math.pi); c.fill()
        c.move_to(ax - sx * 30, y0 + 8); c.curve_to(ax - sx * 16, y0 + 2, ax + sx * 6, y0 - 4, ax + sx * 24, y0 - 10)   # pli de l'aine
        c.set_source_rgba(0, 0, 0.02, 0.4); c.set_line_width(3.5); c.stroke()
        c.move_to(ax - sx * 8, y0 + 2); c.curve_to(ax + sx * 4, y0 + 14, kx - sx * 6, ky - 22, kx - sx * 12, ky - 10)   # pli du tissu (cuisse qui tourne)
        c.set_source_rgba(0, 0, 0, 0.2); c.set_line_width(3); c.stroke()
        c.restore()
    c.set_operator(cairo.OPERATOR_ATOP)                                         # le haut de la cuisse est dans l'ombre du blouson
    c.set_source(lg(0, y0, 0, y0 + 34, (0, 0, 0, 0.02, 0.5), (1, 0, 0, 0.02, 0.0))); c.paint()
    c.pop_group_to_source(); c.paint()


def seated_at(c, p, t, cx, ys, shade=1.0):
    c.save(); c.translate(cx, ys); c.scale(p["s"], p["s"])
    _FOLD["on"] = p.get("role")
    seated_legs(c, p, shade)                                         # tibias + baskets d'abord (derrière les cuisses)
    c.save(); c.translate(0, 262 + p.get("slump", 0))               # « affalé » = buste plus bas sur l'assise
    person(c, dict(p, x=0, y=0, s=1.0), t, shade, legs=False)
    c.restore()
    seated_thighs(c, p, shade)                                       # v10 : cuisses devant le bas du blouson, genou au bord de l'assise
    c.save(); c.translate(0, 262 + p.get("slump", 0))
    knee_hands(c, p, t, shade)
    c.restore()
    _FOLD["on"] = None
    c.restore()


def knee_hands(c, p, t, shade):
    """Mains posées sur les genoux : la bande du bas du blouson passe PAR-DESSUS l'avant-bras ;
    on redessine ici le bras et la main au premier plan (même calcul que person). v8 : bras soudé (pas de trait au coude)."""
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
        _fade_in_y(c, -322, -290, lambda: PS.chain(c, [(sh, el, sw[0], sw[1]), (el, hd, sw[1], sw[2])], PS.lit(p["fit"], shade * 0.88)))   # v15 (Nora) : fondu
        _FORE[(round(hd[0]), round(hd[1]))] = el
        PS.draw_hand(c, hd[0], hd[1], p["skin"], sx)
    c.restore()


_glow0 = PS.glow


def _glow_soft(c, x, y, r, col, a):
    """Halo du téléphone du hero adouci (blouson qui virait au bleu-violet)."""
    _glow0(c, x, y, r, col, a * (0.45 if col[2] > 0.9 and col[0] < 0.7 else 1.0))


def bench_group(c, t):
    cx, ys, w = 1310, 1590, 1040
    bench(c, cx, ys, w, False)
    for p in (P_LEFT, P_RIGHT, HERO):
        if p is HERO:
            PS.glow = _glow_soft
        s_ = p["s"]
        if p is HERO:
            c.push_group()
        else:
            c.push_group()
        lit_group(c, lambda p=p: seated_at(c, p, t, p["x"], ys, 1.0 if p is HERO else 0.97), ys - 430 * s_, ys + BENCH_FLOOR + 40)
        PS.glow = _glow0
        if p is HERO:
            hero_key(c, c.pop_group(), t)
        else:
            pat = c.pop_group(); c.set_source(pat); c.paint()
            box = (p["x"] - 220 * s_, ys - 450 * s_, p["x"] + 220 * s_, ys + BENCH_FLOOR + 30)
            two_tone_rim(c, pat, p, t, box, 1 if p["x"] < SIGN_L[0] else -1, min(1.0, lights_k(t)))   # v15
    phone_glows(c, t, 1.0)


def hero_key(c, pat, t):
    """v11 (Jade) : le hero ressort, avec une lumière qui vient d'une vraie source : le néon du plafond au-dessus de lui, à gauche
    (x = 1100). Haut du corps un peu plus éclairé de ce côté + liseré froid sur les bords haut/gauche de sa silhouette. Lui seul l'a."""
    c.set_source(pat); c.paint()
    k = min(1.0, lights_k(t))
    # v12 (Jade : « une lumière néon colorée sur le chanteur ») : la source est l'enseigne néon ROSE « LAVERIE », juste au-dessus de lui
    lx, ly = 1300, 660
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    g = cairo.RadialGradient(lx, ly, 300, lx, ly, 1000)
    g.add_color_stop_rgba(0, 1, 0.4, 0.72, 0.0 * k); g.add_color_stop_rgba(0.45, 1, 0.4, 0.72, 0.0 * k); g.add_color_stop_rgba(1, 1, 0.4, 0.72, 0)   # v13 (Nora) : voile rose très faible (visage plus neutre)
    c.set_source(g); c.mask(pat)
    c.restore()
    s_ = HERO["s"]                                                  # v15 (Jade) : rose de l'enseigne à gauche, bleu de la vitrine à droite, varié
    box = (HERO["x"] - 230 * s_, 1590 - 450 * s_, HERO["x"] + 230 * s_, 1590 + BENCH_FLOOR + 30)
    two_tone_rim(c, pat, HERO, t, box, -1, k, 0.3)


def phone_glows(c, t, k):
    """v8 : lueur des écrans de téléphone. Le pote qui scrolle (écran vers lui) éclaire ses mains, son torse et le bas de son visage ;
    léger reflet par en dessous sur le visage du hero."""
    p = P_LEFT; s_ = p["s"]; ys = 1590
    hy = ys + (-400 + 262 + p.get("slump", 0)) * s_
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, p["x"], hy, 95, (0.55, 0.62, 1), 0.26 * k)                       # mains
    glow(c, p["x"], hy - 70, 150, (0.5, 0.58, 1), 0.1 * k)                  # torse
    glow(c, p["x"], ys + (-505 + 262 + p.get("slump", 0)) * s_, 70, (0.55, 0.62, 1), 0.13 * k)   # menton / bas du visage
    glow(c, HERO["x"] - 4, ys + (-500 + 262) * HERO["s"], 70, (0.55, 0.62, 1), 0.05 * k)        # hero : reflet sous le menton
    pk = ping_k(t)
    if pk > 0:                                                               # v20 : l'écran du héros s'allume (vu de dos : la lumière déborde autour)
        fl = pk * (0.85 + 0.15 * math.sin(t * 9))
        px, py = HERO["x"] - 56, 1462
        glow(c, px, py, 260, (0.6, 0.75, 1), 0.42 * fl)
        glow(c, px, py, 95, (0.85, 0.93, 1), 0.7 * fl)
        glow(c, HERO["x"] - 8, 1262, 120, (0.6, 0.75, 1), 0.3 * fl)          # visage du héros éclairé par en dessous
        glow(c, P_RIGHT["x"] - 30, 1290, 100, (0.6, 0.75, 1), 0.12 * fl)     # et un peu ceux des potes penchés
        glow(c, P_LEFT["x"] + 30, 1300, 100, (0.6, 0.75, 1), 0.1 * fl)
    c.restore()


def fx_hero(c, t):
    """Lumière sur le hero : la même lumière blanche froide que les néons (plus de halo violet), pulsée très légèrement sur la basse."""
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, 1310, 1290, 260, (0.85, 0.93, 1), (0.05 + 0.03 * fv(K.BASS, t)) * lights_k(t))
    c.restore()


def hero_spot(c, t):
    """v12 : sur les plans centrés sur le hero (O, W, M, C), le reste du local passe un peu en retrait (vignette autour de lui)."""
    k = min(1.0, lights_k(t))
    g = cairo.RadialGradient(1310, 1330, 260, 1310, 1330, 900)
    g.add_color_stop_rgba(0, 0, 0.005, 0.03, 0); g.add_color_stop_rgba(1, 0, 0.005, 0.03, 0.42 * k)   # v14 : un peu plus marqué
    c.save(); c.set_source(g); c.paint(); c.restore()


def world(c, t, blur=0, spot=False):
    mt = c.get_matrix()
    bg, k = (BG, 1) if blur == 0 else (BG_B1, 3) if blur == 1 else (BG_B2, 7)
    c.save(); c.scale(k, k); c.set_source_surface(bg, 0, 0)
    if k > 1:
        c.get_source().set_filter(cairo.FILTER_BILINEAR)
    c.paint(); c.restore()
    if blur == 0:
        live_machines(c, t); outside_smoker(c, t)
    else:                                              # hublots animés (et fumeur dehors), floutés comme le reste de l'arrière-plan
        kk = 3 if blur == 1 else 6
        tmp = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // kk + 2, H // kk + 2)
        tc = cairo.Context(tmp); tc.scale(1 / kk, 1 / kk); tc.transform(mt)
        live_machines(tc, t)
        c.save(); c.identity_matrix(); c.scale(kk, kk); c.set_source_surface(tmp, 0, 0); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.paint(); c.restore()
        # v11 : le fumeur dehors est moins flouté que le reste du fond (on doit comprendre tout de suite que c'est un mec qui fume)
        k2 = 2
        tmp2 = cairo.ImageSurface(cairo.FORMAT_ARGB32, W // k2 + 2, H // k2 + 2)
        tc2 = cairo.Context(tmp2); tc2.scale(1 / k2, 1 / k2); tc2.transform(mt)
        x0, y0, x1, y1 = WIN
        pat = cairo.SurfacePattern(bg); pat.set_matrix(cairo.Matrix(xx=1 / k, yy=1 / k)); pat.set_filter(cairo.FILTER_BILINEAR)
        tc2.set_source(pat)                                       # le fond (flouté) de la vitrine, sous lui
        tc2.rectangle(x0, y0, x1 - x0, y1 - y0); tc2.fill()
        outside_smoker(tc2, t)
        c.save(); c.identity_matrix(); c.scale(k2, k2); c.set_source_surface(tmp2, 0, 0); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.paint(); c.restore()
    street_car(c, t)
    tubes_glow(c, t)
    floor_streaks(c, t)
    hublot_spill(c, t)
    floor_mood(c, t)
    color_spill(c, t)
    floor_litter(c)
    soap_trail(c, t)                                    # v17 : eau savonneuse de la machine folle jusqu'au panneau
    dust(c, t)
    items = [
        (2045, lambda: mop_bucket(c, 1610, 2045, 0.72)),
        (1565, lambda: _SHOT.get("n") != "F" and person_any(c, P_PHONE, t, 0.96)),   # v20 : hors champ du contrechamp F (sinon coupé au bord)
        (1600, lambda: person_any(c, P_TALK, t, 0.97)),
        (1601, lambda: person_any(c, P_LISTEN, t, 0.97)),
        (1710, lambda: person_any(c, P_FOLD, t, 1.0)),
        (1900, lambda: caution(c, 690, 1900, 0.8)),          # v17 : posé dans la flaque de mousse (raison d'être)
        (1780, lambda: bench_group(c, t)),
        (1905, lambda: bag_check(c, 885, 1905, 0.62)),
        (1960, lambda: basket(c, 965, 1960, 0.8)),
        (1935, lambda: duffel(c, 1800, 1935, 0.7)),
        (2030, lambda: cart_wire(c, 1810, 2030, 0.86)),
        (1990, lambda: cart_canvas(c, 420, 2010, 0.8)),
    ]
    for _, f in sorted(items, key=lambda a: a[0]):
        if spot and f is items[6][1]:                    # banc : la vignette passe avant le banc, le hero et ses potes restent nets
            hero_spot(c, t)
        f()
    fx_hero(c, t)
    blackout(c, t)
    bubbles(c, t, 0.55 + 0.45 * min(1.0, lights_k(t)))  # v17 : visibles même dans le noir (elles accrochent l'écran du héros)


# ------------------------------------------------------------------ pastille titre (v9 : COPIE LOCALE de parking.caption, plus petite)
def caption(c, t):
    """Même contenu que parking.caption (« Artiste – Titre » + ville · heure), mais pastille ~35 % plus petite et un peu transparente,
    pour ne plus cacher le haut de l'image (retour Jade)."""
    a = min(1, t / 0.4) * 0.7                                        # v15 (Jade) : plus discret (plus petit, plus transparent)
    c.save()
    c.translate(W / 2, 180); c.scale(0.72, 0.72); c.translate(-W / 2, -180)
    c.select_font_face(K.FONT_TITLE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if sys.platform == "win32" else cairo.FONT_WEIGHT_NORMAL)
    fs = 38
    c.set_font_size(fs)
    line = f"{K.ARTISTE} – {K.MORCEAU}"
    e = c.text_extents(line)
    if e.x_advance > W - 320:
        fs = fs * (W - 320) / e.x_advance; c.set_font_size(fs); e = c.text_extents(line)
    note_w = 46
    tw = e.x_advance + note_w
    c.set_font_size(26)
    sub = f"{K.VILLE.upper().replace(chr(95), chr(32))} · {K.HEURE}"
    e2 = c.text_extents(sub)
    c.set_font_size(fs)
    tw = max(tw, e2.x_advance)
    x, y = (W - tw) / 2, 200                                         # v13 : cartouche un peu plus haut (232 -> 200)
    rr_, bx, by, bw, bh = 20, x - 24, y - 47, tw + 48, 104
    a *= max(0.0, min(1.0, (caption_room(bx, by, bw, bh) - 38) / 15))   # v13 (Nora) : jamais sur l'enseigne (>= 30 px + roulis caméra)
    if a <= 0.001:
        c.restore(); return         # v10 : « PARIS · 02:14 » dans la pastille, en encre foncée : lisible partout
    c.new_sub_path()
    c.arc(bx + bw - rr_, by + rr_, rr_, -math.pi / 2, 0); c.arc(bx + bw - rr_, by + bh - rr_, rr_, 0, math.pi / 2)
    c.arc(bx + rr_, by + bh - rr_, rr_, math.pi / 2, math.pi); c.arc(bx + rr_, by + rr_, rr_, math.pi, 3 * math.pi / 2)
    c.close_path(); c.set_source_rgba(1, 1, 1, 0.9 * a); c.fill()
    x = (W - e.x_advance - note_w) / 2
    ph, _ = beat_phase(t)
    ny = y - 14 - 5 * math.exp(-ph * 5)
    c.set_source_rgba(0.55, 0.2, 0.9, a)
    c.save(); c.translate(x + 12, ny + 8); c.scale(1.2, 0.9); c.arc(0, 0, 9, 0, 2 * math.pi); c.restore(); c.fill()
    c.rectangle(x + 20, ny - 27, 5, 35); c.fill()
    c.move_to(x + 25, ny - 27); c.curve_to(x + 37, ny - 20, x + 40, ny - 13, x + 35, ny - 5); c.set_line_width(4); c.stroke()
    c.move_to(x + note_w, y); c.set_source_rgba(*INK, a); c.show_text(line)
    c.set_font_size(26)
    c.move_to((W - e2.x_advance) / 2, y + 40); c.set_source_rgba(0.2, 0.2, 0.28, a); c.show_text(sub)
    c.restore()


_camera0 = S.camera
_CAM = {}


def _camera_rec(c, cx, cy, z, t, sway=1.0):
    """v13 : on note la caméra de l'image en cours (le cartouche en a besoin pour éviter l'enseigne). solo.py n'est pas modifié."""
    _CAM.update(cx=cx, cy=cy, z=z)
    _camera0(c, cx, cy, z, t, sway)


S.camera = _camera_rec
SIGN_BOX = (1300 - 330, 545, 1300 + 330, 740)      # enseigne LAVERIE 24h/24 + halo (repère du décor)


def caption_room(bx, by, bw, bh):
    """v13 (Nora) : marge en px écran entre le cartouche et l'enseigne, pour la caméra notée. Grand si l'enseigne est hors cadre."""
    if not _CAM:
        return 999.0
    z, cx, cy = _CAM["z"], _CAM["cx"], _CAM["cy"]
    sx0, sx1 = W / 2 + (SIGN_BOX[0] - cx) * z, W / 2 + (SIGN_BOX[2] - cx) * z
    sy0, sy1 = H / 2 + (SIGN_BOX[1] - cy) * z, H / 2 + (SIGN_BOX[3] - cy) * z
    if sx1 < bx - 40 or sx0 > bx + bw + 40:
        return 999.0
    return max(sy0 - (by + bh), by - sy1)


S.caption = caption          # solo.run appelle sa propre référence : on la remplace en mémoire (solo.py n'est pas modifié)


# ------------------------------------------------------------------ plans
# nom : (centre x, centre y, zoom début, zoom fin, flou de l'arrière-plan, panoramique)
CAM = {
    # v15 (Jade) : plus aucun perso ni objet coupé au bord. Les bords de cadre passent dans les VIDES entre les persos
    # (positions mesurées : bbox de chaque perso / objet, marge >= 14 px décor de chaque côté).
    "W": (1379, 1240, 0.86, 0.88, 0, 0),           # du plieur (exclu) au pote du vocal (inclus) ; le fumeur reste hors cadre
    "M": (930, 1300, 2.62, 2.64, 1, 0),            # v19 (Nora) : resserré, plus de figurant coupé aux bords            # v18 (Jade : W/M/R trop proches) : la réaction. Le pote qui scrolle se retourne vers la machine qui déborde
    "L": (446, 1500, 1.73, 1.75, 1, 0),            # duo de profil + plieur + chariot, bord droit avant le banc
    "C": (1310, 1260, 3.0, 3.25, 2, 10),
    "R": (1850, 1395, 1.45, 1.47, 1, 0),           # v18 (Jade : W/M/R trop proches) : sans le héros. Le pote qui rit se tourne vers la vitrine, le fumeur le regarde
    "F": (2090, 1110, 3.1, 3.15, 0, 0),           # v20 (Jade : « F copie de R ») : contrechamp serré sur le fumeur qui regarde à l'intérieur            # v16 : un peu plus large, le pote au vocal descend au haut des cuisses (bord bas au-dessus du pote qui rit)
             # pote au vocal (plan taille) + fumeur entier derrière la vitrine
}
def _tagged(n, b, sp):
    def w(c, t):
        _SHOT["n"] = n
        try:
            world(c, t, b, sp)
        finally:
            _SHOT["n"] = None
    return w


SHOTS = {k: S.zoom_shot(_tagged(k, v[4], k in "WC"), v[0], v[1], v[2], v[3], v[5]) for k, v in CAM.items()}


def shot_open(c, t, u):
    """v9 : ACCROCHE (premier plan). 0-1,25 s : gros plan sur le visage du hero dans le noir, éclairé par son téléphone ; il lève les yeux
    vers les néons qui grésillent. Au rallumage (flash), la caméra recule d'un coup jusqu'au plan large W. Ensuite = plan W."""
    w = CAM["W"]
    wx, wy, wz = w[0] + w[5] * (u - 0.5), w[1], w[2] + (w[3] - w[2]) * u
    cx0, cy0, z0 = 1300, 1290, 2.55 + 0.12 * min(t, 1.25)
    e = 0.0 if t < 1.2 else ease((t - 1.2) / 1.3)
    e = 1 - (1 - e) ** 2
    zz = math.exp(math.log(z0) * (1 - e) + math.log(wz) * e)
    c.save(); S.camera(c, cx0 + (wx - cx0) * e, cy0 + (wy - cy0) * e, zz, t); world(c, t, 0, True); c.restore()


SHOTS["O"] = shot_open
PATTERN = ["O", "M", "L", "C", "R", "F", "W", "C", "L", "M", "R", "C"]
DURB = {"O": 12, "W": 12, "M": 10, "L": 8, "C": 10, "R": 8, "F": 6}
TINT = (0.7, 0.85, 1.0)


# instants choisis pour la planche : hero yeux fermés (12,4-14,6 s), pote qui rit dans le plan R (8,9 s)
TIMES = {"W": 16.6, "M": 13.4, "L": 13.1, "C": 13.9, "R": 13.2, "F": 13.5}   # v18 : R devient l'insert au sol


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
        # v15 (Jade) : plus de cartouche « Artiste – Titre » sur les plans de planche (il reste, plus discret, dans la vidéo)
        g = cairo.RadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1150)
        g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.55); c.set_source(g); c.paint()
        surf.flush(); surf.write_to_png(f"{base}_{n}.png")
        sc_.save(); sc_.translate(10 + (i % 3) * (W * sc + 10), 10 + (i // 3) * (H * sc + 20)); sc_.scale(sc, sc)
        sc_.set_source_surface(surf, 0, 0); sc_.paint(); sc_.restore()
        sc_.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); sc_.set_font_size(26); sc_.set_source_rgb(1, 1, 0.3)
        sc_.move_to(24 + (i % 3) * (W * sc + 10), 40 + (i // 3) * (H * sc + 20)); sc_.show_text(n)
    sheet.write_to_png(path)
    for (n, t) in (("O", 0.3), ("O", 0.8), ("O", 1.1), ("O", 1.8)):                           # ouverture : la coupure des néons puis le rallumage
        c = cairo.Context(surf); c.set_source_rgb(0.04, 0.035, 0.07); c.paint()
        c.save(); SHOTS[n](c, t, 0.0); c.restore()
        surf.flush(); surf.write_to_png(f"{base}_ouverture_{str(t).replace('.', 's')}.png")


if __name__ == "__main__":
    if "--planche" in sys.argv:
        a = sys.argv.index("--planche")
        planche(sys.argv[a + 1], float(sys.argv[a + 2]) if len(sys.argv) > a + 2 and not sys.argv[a + 2].startswith("-") else 7.7)
    else:
        S.run("laverie", SHOTS, PATTERN, DURB, TINT)
