"""Villes en plus pour la scène scooter (scooter_gta.py) : Palerme, Amsterdam, Rio, Tokyo, Dubaï.
Même principe que miami.py / paris.py pour la vue route : ciel (S.SKY), skyline (S.NEAR), monument au bout
de l'avenue (S.BRIDGE), couleurs des immeubles (P.BLOCKS), palmiers. Aucun fichier existant n'est modifié.
Chaque fonction setup_xxx() renvoie un dict d'options pour scooter_gta (palmiers, couleur du halo des palmiers)."""
import cairo, math, random
import scene as S
import pov as P
from scene import glow, W, H
import decor_commun as D

BASE = 1060   # sol de la skyline (S.NEAR)
DECK = 990    # sol du monument (S.BRIDGE)


def _skyline(cols, hmin, hmax, seed, lit=0.45, wcols=None, extra=None):
    s, c = D.surf(3000, 1100)
    rr = random.Random(seed)
    x = 0
    while x < 3000:
        w = rr.uniform(60, 140); h = rr.uniform(hmin, hmax)
        D.tower(c, rr, x, BASE, w, h, rr.choice(cols), lit, cols=wcols)
        if extra:
            extra(c, rr, x, w, h)
        x += w + rr.uniform(4, 24)
    c.rectangle(0, BASE - 6, 3000, 80); c.set_source_rgb(0.05, 0.03, 0.08); c.fill()
    return s, c


def _mountain(c, pts, col, base=BASE, lights=0, seed=1, lcol=(1, 0.78, 0.45)):
    c.move_to(pts[0][0], base)
    for p in pts:
        c.line_to(*p)
    c.line_to(pts[-1][0], base); c.close_path()
    c.set_source_rgb(*col); c.fill_preserve()
    if lights:   # lumières des maisons / favelas accrochées à la pente
        c.save(); c.clip()
        rr = random.Random(seed)
        x0, x1 = pts[0][0], pts[-1][0]
        top = min(p[1] for p in pts)
        for _ in range(lights):
            x, y = rr.uniform(x0, x1), rr.uniform(top + 40, base)
            c.arc(x, y, rr.uniform(1.2, 3), 0, 2 * math.pi); c.set_source_rgba(*lcol, rr.uniform(0.4, 1)); c.fill()
        c.restore()
    else:
        c.new_path()


# ------------------------------------------------------------------ PALERME
def teatro_massimo(c, cx, base, w):
    """Teatro Massimo : grand fronton à colonnes, grande coupole, pierre dorée éclairée par en dessous."""
    stone = (0.86, 0.66, 0.42)
    h = w * 0.42
    glow(c, cx, base - h, w * 1.1, (1, 0.75, 0.4), 0.35)
    c.rectangle(cx - w / 2, base - h, w, h); g = cairo.LinearGradient(0, base - h, 0, base)
    g.add_color_stop_rgb(0, *[v * 0.7 for v in stone]); g.add_color_stop_rgb(1, *stone); c.set_source(g); c.fill()
    # escalier
    for i in range(5):
        c.rectangle(cx - w * 0.36 - i * 6, base - 8 - i * 0 - i * 6, w * 0.72 + i * 12, 6); c.set_source_rgb(*[v * 0.9 for v in stone]); c.fill()
    # portique : colonnes + fronton
    pw = w * 0.5; ph = h * 0.75
    for i in range(7):
        x = cx - pw / 2 + i * pw / 6
        c.rectangle(x - 7, base - ph - 30, 14, ph); c.set_source_rgb(0.98, 0.84, 0.6); c.fill()
        c.rectangle(x + 7, base - ph - 30, 6, ph); c.set_source_rgba(0.2, 0.1, 0.05, 0.6); c.fill()
    c.move_to(cx - pw / 2 - 20, base - ph - 30); c.line_to(cx, base - ph - 30 - pw * 0.28); c.line_to(cx + pw / 2 + 20, base - ph - 30); c.close_path()
    c.set_source_rgb(0.95, 0.78, 0.52); c.fill()
    # tambour + coupole
    dy = base - h - 10
    c.rectangle(cx - w * 0.24, dy - 70, w * 0.48, 80); c.set_source_rgb(*[v * 0.85 for v in stone]); c.fill()
    for i in range(10):
        c.rectangle(cx - w * 0.22 + i * w * 0.046, dy - 60, 10, 40); c.set_source_rgb(1, 0.82, 0.5); c.fill()
    c.save(); c.translate(cx, dy - 70); c.scale(w * 0.26, w * 0.2)
    c.arc(0, 0, 1, math.pi, 2 * math.pi); c.restore()
    g = cairo.LinearGradient(cx - w * 0.26, 0, cx + w * 0.26, 0)
    g.add_color_stop_rgb(0, 0.35, 0.3, 0.35); g.add_color_stop_rgb(0.5, 0.75, 0.62, 0.5); g.add_color_stop_rgb(1, 0.3, 0.25, 0.32)
    c.set_source(g); c.fill()
    c.rectangle(cx - 6, dy - 70 - w * 0.2 - 40, 12, 44); c.set_source_rgb(0.9, 0.75, 0.5); c.fill()


def setup_palerme():
    S.SKY = D.sky((0.03, 0.03, 0.12), (0.16, 0.07, 0.25), (0.48, 0.2, 0.34), (0.95, 0.52, 0.35), moon=(870, 470), seed=21, haze=(1, 0.6, 0.3))
    s, c = _skyline([(0.42, 0.3, 0.24), (0.36, 0.26, 0.22)], 60, 170, 31, lit=0.5)
    _mountain(c, [(1500, 1060), (1700, 780), (1850, 640), (2050, 600), (2250, 700), (2500, 900), (2700, 1060)], (0.1, 0.06, 0.14), lights=0)
    S.NEAR = s
    b, cb = D.surf(1600)
    teatro_massimo(cb, 620, DECK, 760)
    S.BRIDGE = b
    rr = random.Random(5)
    D.recolor_blocks(rr, [(0.48, 0.33, 0.24), (0.42, 0.3, 0.26), (0.5, 0.38, 0.28), (0.38, 0.26, 0.24)], [(1, 0.75, 0.4)], low=(0.5, 0.6))
    for b_ in P.BLOCKS:
        b_["wc"] = rr.choice([(1, 0.78, 0.45), (1, 0.7, 0.38)])
        b_["neon"] = rr.random() < 0.12
    return dict(palms=True, rim=(1, 0.65, 0.35), palm_spacing=17)


# ------------------------------------------------------------------ AMSTERDAM
def gable_row(c, rr, x0, x1, base, hmin, hmax):
    """Maisons de canal : façades étroites en brique, pignons à redents / en cloche, fenêtres hautes allumées."""
    x = x0
    while x < x1:
        w = rr.uniform(44, 70); h = rr.uniform(hmin, hmax)
        col = rr.choice([(0.3, 0.14, 0.12), (0.22, 0.12, 0.14), (0.16, 0.12, 0.16), (0.36, 0.2, 0.14)])
        c.rectangle(x, base - h, w, h); c.set_source_rgb(*col); c.fill()
        kind = rr.randrange(3); top = base - h
        if kind == 0:     # pignon à redents
            st = w / 6
            c.move_to(x, top)
            for k in range(3):
                c.line_to(x + st * k, top - st * (k + 1)); c.line_to(x + st * (k + 1), top - st * (k + 1))
            for k in range(3):
                c.line_to(x + w - st * (2 - k) - st, top - st * (3 - k)); c.line_to(x + w - st * (2 - k), top - st * (3 - k))
            c.line_to(x + w, top); c.close_path()
        elif kind == 1:   # pignon en cloche
            c.move_to(x, top); c.curve_to(x, top - w * 0.4, x + w * 0.3, top - w * 0.5, x + w * 0.3, top - w * 0.8)
            c.line_to(x + w * 0.7, top - w * 0.8); c.curve_to(x + w * 0.7, top - w * 0.5, x + w, top - w * 0.4, x + w, top); c.close_path()
        else:             # pignon pointu
            c.move_to(x, top); c.line_to(x + w / 2, top - w * 0.6); c.line_to(x + w, top); c.close_path()
        c.set_source_rgb(*col); c.fill()
        c.rectangle(x + w / 2 - 3, top - w * 0.55, 6, 5); c.set_source_rgb(0.85, 0.85, 0.8); c.fill()   # poulie
        for j in range(int(h / 34)):
            for i in range(2):
                if rr.random() < 0.55:
                    c.rectangle(x + 8 + i * (w / 2), base - h + 12 + j * 34, w / 2 - 14, 22)
                    c.set_source_rgba(1, rr.uniform(0.7, 0.85), 0.45, rr.uniform(0.6, 1)); c.fill()
        x += w + 1


def westertoren(c, cx, base, h):
    """Westertoren : tour de brique, étages de pierre, couronne impériale bleue et dorée, éclairée la nuit."""
    glow(c, cx, base - h * 0.7, h * 0.5, (1, 0.8, 0.5), 0.3)
    w = h * 0.16
    c.rectangle(cx - w / 2, base - h * 0.55, w, h * 0.55); c.set_source_rgb(0.45, 0.2, 0.14); c.fill()
    for k in range(3):
        y = base - h * (0.55 + 0.1 * k); ww = w * (0.9 - 0.15 * k)
        c.rectangle(cx - ww / 2, y - h * 0.1, ww, h * 0.1); c.set_source_rgb(0.9, 0.8, 0.62); c.fill()
        c.rectangle(cx - ww * 0.15, y - h * 0.085, ww * 0.3, h * 0.06); c.set_source_rgb(1, 0.85, 0.5); c.fill()
    y = base - h * 0.85
    c.move_to(cx - w * 0.25, y); c.curve_to(cx - w * 0.3, y - h * 0.06, cx - w * 0.05, y - h * 0.09, cx, y - h * 0.15)
    c.curve_to(cx + w * 0.05, y - h * 0.09, cx + w * 0.3, y - h * 0.06, cx + w * 0.25, y); c.close_path()
    c.set_source_rgb(0.15, 0.3, 0.7); c.fill()
    c.arc(cx, y - h * 0.16, w * 0.06, 0, 2 * math.pi); c.set_source_rgb(1, 0.82, 0.35); c.fill()
    glow(c, cx, y - h * 0.08, w * 0.6, (0.4, 0.6, 1), 0.4)


def setup_amsterdam():
    S.SKY = D.sky((0.02, 0.03, 0.12), (0.08, 0.07, 0.24), (0.3, 0.14, 0.36), (0.7, 0.36, 0.4), moon=(880, 440), seed=27, haze=(1, 0.55, 0.4))
    s, c = D.surf(3000, 1100)
    rr = random.Random(41)
    gable_row(c, rr, 0, 3000, BASE, 150, 230)
    c.rectangle(0, BASE - 6, 3000, 80); c.set_source_rgb(0.05, 0.03, 0.08); c.fill()
    S.NEAR = s
    b, cb = D.surf(1600)
    rr2 = random.Random(42)
    gable_row(cb, rr2, 0, 380, DECK, 160, 240); gable_row(cb, rr2, 860, 1600, DECK, 160, 240)
    westertoren(cb, 620, DECK, 900)
    for i in range(0, 1600, 28):    # guirlande du pont sur le canal
        cb.arc(i + 14, DECK - 10 + 6 * math.sin(i / 90), 3.5, 0, 2 * math.pi); cb.set_source_rgb(1, 0.85, 0.5); cb.fill()
    S.BRIDGE = b
    D.recolor_blocks(rr, [(0.32, 0.15, 0.13), (0.24, 0.13, 0.15), (0.2, 0.14, 0.18)], [(1, 0.8, 0.5)], low=(0.42, 0.5))
    for b_ in P.BLOCKS:
        b_["wc"] = (1, 0.78, 0.45); b_["neon"] = False
    return dict(palms=False)


# ------------------------------------------------------------------ RIO
def corcovado(c, cx, base, h):
    """Le Corcovado et le Christ Rédempteur illuminé au sommet ; le Pain de Sucre à côté."""
    _mountain(c, [(cx - 700, base), (cx - 420, base - h * 0.45), (cx - 160, base - h * 0.8), (cx - 40, base - h * 0.93),
                  (cx + 60, base - h * 0.92), (cx + 260, base - h * 0.62), (cx + 520, base - h * 0.3), (cx + 760, base)],
              (0.08, 0.06, 0.14), lights=260, seed=7)
    ty = base - h * 0.93
    glow(c, cx + 10, ty - 80, 260, (1, 0.95, 0.85), 0.35)
    k = h / 900
    c.rectangle(cx + 10 - 9 * k, ty - 150 * k, 18 * k, 150 * k); c.set_source_rgb(0.95, 0.95, 1); c.fill()      # corps
    c.rectangle(cx + 10 - 75 * k, ty - 135 * k, 150 * k, 12 * k); c.fill()                                    # bras ouverts
    c.arc(cx + 10, ty - 160 * k, 10 * k, 0, 2 * math.pi); c.fill()                                         # tête
    c.move_to(cx + 10 - 14 * k, ty); c.line_to(cx + 10 - 9 * k, ty - 120 * k); c.line_to(cx + 10 + 9 * k, ty - 120 * k); c.line_to(cx + 10 + 14 * k, ty); c.close_path(); c.fill()


def setup_rio():
    S.SKY = D.sky((0.02, 0.04, 0.13), (0.1, 0.06, 0.28), (0.45, 0.18, 0.4), (1, 0.5, 0.38), moon=(860, 420), seed=33, haze=(1, 0.5, 0.35))
    s, c = D.surf(3000, 1100)
    _mountain(c, [(0, 1060), (200, 820), (420, 700), (620, 820), (800, 1060)], (0.07, 0.05, 0.12), lights=300, seed=3)
    _mountain(c, [(2000, 1060), (2150, 700), (2230, 560), (2330, 540), (2420, 640), (2520, 1060)], (0.07, 0.05, 0.12), lights=60, seed=4)   # Pain de Sucre
    c.move_to(2330, 545); c.line_to(2700, 760); c.set_source_rgba(1, 0.9, 0.7, 0.4); c.set_line_width(2); c.stroke()   # téléphérique
    rr = random.Random(51)
    x = 700
    while x < 2000:
        w = rr.uniform(60, 120); h = rr.uniform(80, 220)
        D.tower(c, rr, x, BASE, w, h, rr.choice([(0.22, 0.2, 0.3), (0.3, 0.24, 0.3)]), 0.55)
        x += w + rr.uniform(4, 20)
    c.rectangle(0, BASE - 6, 3000, 80); c.set_source_rgb(0.05, 0.03, 0.08); c.fill()
    S.NEAR = s
    b, cb = D.surf(1600)
    corcovado(cb, 620, DECK, 900)
    S.BRIDGE = b
    D.recolor_blocks(rr, [(0.32, 0.28, 0.36), (0.22, 0.2, 0.3), (0.38, 0.3, 0.32)], [(0.3, 0.95, 0.6), (1, 0.85, 0.2)], low=(0.5, 0.7))
    return dict(palms=True, rim=(1, 0.55, 0.35), palm_spacing=11)


# ------------------------------------------------------------------ TOKYO
def tokyo_tower(c, cx, base, h):
    """Tour de Tokyo : treillis orange et blanc illuminé, deux plateformes."""
    glow(c, cx, base - h * 0.5, h * 0.55, (1, 0.45, 0.2), 0.3)
    orange, white = (1, 0.42, 0.15), (1, 0.92, 0.85)

    def hw(f):
        return h * 0.2 * (1 - f) ** 1.6 + h * 0.008
    n = 14
    for i in range(n):
        f0, f1 = i / n, (i + 1) / n
        y0, y1 = base - h * f0, base - h * f1
        col = orange if (i // 2) % 2 == 0 else white
        for sx in (-1, 1):
            c.move_to(cx + sx * hw(f0), y0); c.line_to(cx + sx * hw(f1), y1)
            c.set_source_rgb(*col); c.set_line_width(max(2, h * 0.012)); c.stroke()
        c.move_to(cx - hw(f0), y0); c.line_to(cx + hw(f1), y1); c.move_to(cx + hw(f0), y0); c.line_to(cx - hw(f1), y1)
        c.set_source_rgba(*col, 0.8); c.set_line_width(max(1, h * 0.005)); c.stroke()
    for f, ww in ((0.33, 0.1), (0.6, 0.06)):
        y = base - h * f
        c.rectangle(cx - h * ww, y - h * 0.035, h * ww * 2, h * 0.035); c.set_source_rgb(*white); c.fill()
        c.rectangle(cx - h * ww, y - h * 0.025, h * ww * 2, h * 0.012); c.set_source_rgb(0.4, 0.7, 1); c.fill()
    c.move_to(cx, base - h); c.line_to(cx, base - h * 1.08); c.set_source_rgb(*white); c.set_line_width(4); c.stroke()
    c.arc(cx, base - h * 1.08, 6, 0, 2 * math.pi); c.set_source_rgb(1, 0.2, 0.2); c.fill()


def _tokyo_signs(c, rr, x, w, h):
    if rr.random() < 0.6:       # panneaux lumineux verticaux (sans texte)
        col = rr.choice([(1, 0.25, 0.5), (0.3, 0.9, 1), (1, 0.85, 0.2), (0.6, 0.4, 1), (0.3, 1, 0.5)])
        sx = x + rr.uniform(0, w - 20); sy = BASE - rr.uniform(60, h)
        c.rectangle(sx, sy, 16, min(120, h * 0.5)); c.set_source_rgb(*col); c.fill()
        glow(c, sx + 8, sy + 40, 60, col, 0.35)


def setup_tokyo():
    S.SKY = D.sky((0.02, 0.02, 0.1), (0.1, 0.05, 0.25), (0.4, 0.14, 0.4), (0.85, 0.35, 0.5), moon=None, stars=30, seed=44, haze=(1, 0.35, 0.6))
    s, c = _skyline([(0.1, 0.09, 0.2), (0.13, 0.1, 0.22), (0.08, 0.08, 0.16)], 200, 560, 61, lit=0.55, wcols=None, extra=_tokyo_signs)
    S.NEAR = s
    b, cb = D.surf(1600)
    tokyo_tower(cb, 620, DECK, 900)
    S.BRIDGE = b
    rr = random.Random(9)
    D.recolor_blocks(rr, [(0.12, 0.1, 0.22), (0.15, 0.1, 0.2), (0.1, 0.1, 0.18)], [(1, 0.25, 0.5), (0.3, 0.9, 1), (1, 0.85, 0.2), (0.6, 0.4, 1)])
    for b_ in P.BLOCKS:
        b_["neon"] = rr.random() < 0.85
    return dict(palms=False)


# ------------------------------------------------------------------ DUBAÏ
def burj(c, cx, base, h):
    """Burj Khalifa : tour en paliers qui s'affine jusqu'à l'aiguille, lignes de lumière bleue/argent."""
    glow(c, cx, base - h * 0.6, h * 0.4, (0.5, 0.7, 1), 0.3)
    steps = [(0.0, 0.11), (0.18, 0.09), (0.33, 0.075), (0.47, 0.06), (0.6, 0.045), (0.72, 0.032), (0.82, 0.02), (0.9, 0.01)]
    for i, (f, ww) in enumerate(steps):
        f2 = steps[i + 1][0] if i + 1 < len(steps) else 0.95
        y0, y1 = base - h * f, base - h * f2
        g = cairo.LinearGradient(cx - h * ww, 0, cx + h * ww, 0)
        g.add_color_stop_rgb(0, 0.25, 0.3, 0.45); g.add_color_stop_rgb(0.5, 0.7, 0.78, 0.95); g.add_color_stop_rgb(1, 0.2, 0.22, 0.35)
        c.rectangle(cx - h * ww, y1, h * ww * 2, y0 - y1); c.set_source(g); c.fill()
        for k in range(int((y0 - y1) / 14)):
            c.rectangle(cx - h * ww + 3, y1 + 6 + k * 14, h * ww * 2 - 6, 3); c.set_source_rgba(0.85, 0.9, 1, 0.5); c.fill()
    c.move_to(cx, base - h * 0.95); c.line_to(cx, base - h * 1.12); c.set_source_rgb(0.85, 0.9, 1); c.set_line_width(5); c.stroke()
    c.arc(cx, base - h * 1.12, 5, 0, 2 * math.pi); c.set_source_rgb(1, 0.3, 0.3); c.fill()


def setup_dubai():
    S.SKY = D.sky((0.02, 0.03, 0.12), (0.1, 0.07, 0.26), (0.42, 0.22, 0.38), (0.95, 0.6, 0.4), moon=(860, 460), seed=55, haze=(1, 0.6, 0.35))
    s, c = _skyline([(0.16, 0.16, 0.26), (0.2, 0.18, 0.28), (0.12, 0.14, 0.24)], 220, 520, 71, lit=0.5, wcols=(0.75, 0.85, 1))
    S.NEAR = s
    b, cb = D.surf(1600)
    burj(cb, 620, DECK, 820)
    S.BRIDGE = b
    rr = random.Random(12)
    D.recolor_blocks(rr, [(0.36, 0.3, 0.28), (0.3, 0.26, 0.28), (0.2, 0.2, 0.28)], [(0.5, 0.7, 1), (1, 0.8, 0.4)], low=(0.6, 0.9))
    return dict(palms=True, rim=(1, 0.7, 0.4), palm_spacing=13)


SETUP = {"palerme": setup_palerme, "amsterdam": setup_amsterdam, "rio": setup_rio, "tokyo": setup_tokyo, "dubai": setup_dubai}
