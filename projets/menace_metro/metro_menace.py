"""moteur/metro.py tel quel, sauf le bandeau « PNL – Menace » : pastille plus sombre dessous pour qu'il reste lisible
même quand le panneau voyageurs (VAL-FLEURI) passe derrière. metro.py n'est pas modifié.
Mêmes arguments que metro.py (sortie, durée, --still ...), lancé depuis le dossier qui contient drive.npz et extract.wav."""
import os, sys, math
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "moteur")))
import cairo
import solo
import metro as M

_base = M.caption_m


def caption_stable(c, t):
    a = min(1, t / 0.4)
    c.save()
    c.select_font_face(M.K.FONT_TITLE, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL if sys.platform != "win32" else cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(40)
    line = f"{M.K.ARTISTE} – {M.K.MORCEAU}"
    e = c.text_extents(line)
    if e.x_advance > M.W - 220:
        c.set_font_size(40 * (M.W - 220) / e.x_advance); e = c.text_extents(line)
    tw = e.x_advance + 56
    x, y = (M.W - tw) / 2, 300
    c.set_source_rgba(0.03, 0.02, 0.08, 0.5 * a)
    M.rrect(c, x - 26, y - 52, tw + 52, 72, 22); c.fill()
    c.restore()
    _base(c, t)


solo.caption = caption_stable

if __name__ == "__main__":
    solo.run("metro", M.SHOTS, M.PATTERN, M.DURB, tint=(0.55, 0.7, 1.0))
